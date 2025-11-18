# aws/lambda/archive_access_logs.py
"""
AWS Lambda: Archive Access Logs

Triggered by: CloudWatch Events (daily at 2 AM UTC)
Purpose: Move logs older than 90 days to S3 (LGPD compliance)
Implements: Data retention policy and archival to long-term storage
"""

import json
import boto3
import logging
from datetime import datetime, timedelta
import pymysql
import io
import gzip

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3_client = boto3.client('s3')
ssm_client = boto3.client('ssm')

S3_BUCKET = 'artemys-leads-audit-storage'

def get_db_config():
    response = ssm_client.get_parameter(Name='/artemys-leads/db/config', WithDecryption=True)
    return json.loads(response['Parameter']['Value'])

def lambda_handler(event, context):
    """
    Archive access logs older than 90 days to S3
    """
    try:
        db_config = get_db_config()
        connection = pymysql.connect(**db_config, charset='utf8mb4')
        
        archive_date = datetime.utcnow() - timedelta(days=90)
        
        with connection.cursor() as cursor:
            # Get logs older than 90 days
            query = """
            SELECT * FROM user_access_logs 
            WHERE timestamp < %s
            ORDER BY timestamp DESC
            LIMIT 10000
            """
            cursor.execute(query, (archive_date,))
            logs = cursor.fetchall()
            
            if not logs:
                logger.info("No logs to archive")
                return {'statusCode': 200, 'archived': 0}
            
            # Convert to CSV format
            csv_data = "id,user_id,timestamp,endpoint,http_method,status_code\n"
            for log in logs:
                csv_data += f"{log[0]},{log[1]},{log[2]},{log[3]},{log[4]},{log[5]}\n"
            
            # Compress with gzip
            compressed = io.BytesIO()
            with gzip.GzipFile(fileobj=compressed, mode='wb') as gz:
                gz.write(csv_data.encode('utf-8'))
            
            # Upload to S3
            timestamp = datetime.utcnow().isoformat()
            s3_key = f"logs/archived/{archive_date.strftime('%Y/%m/%d')}/logs_{timestamp}.csv.gz"
            
            s3_client.put_object(
                Bucket=S3_BUCKET,
                Key=s3_key,
                Body=compressed.getvalue(),
                ContentEncoding='gzip',
                ServerSideEncryption='aws:kms'
            )
            
            logger.info(f"Archived {len(logs)} logs to S3: {s3_key}")
            
            # Delete from database (cleanup)
            delete_query = "DELETE FROM user_access_logs WHERE timestamp < %s LIMIT 10000"
            cursor.execute(delete_query, (archive_date,))
            connection.commit()
            
            logger.info(f"Deleted {cursor.rowcount} old logs from database")
        
        connection.close()
        
        return {'statusCode': 200, 'archived': len(logs)}
        
    except Exception as e:
        logger.error(f"Archive error: {str(e)}")
        return {'statusCode': 500, 'error': str(e)}
