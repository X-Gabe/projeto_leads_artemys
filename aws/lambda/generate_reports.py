# aws/lambda/generate_reports.py
"""
AWS Lambda: Generate Daily Security Reports

Triggered by: CloudWatch Events (daily at 8 AM UTC)
Purpose: Generate and send daily security reports to admins
"""

import json
import boto3
import logging
from datetime import datetime, timedelta
import pymysql

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ses_client = boto3.client('ses')
ssm_client = boto3.client('ssm')

ADMIN_EMAIL = 'security@artemys-leads.com'

def get_db_config():
    response = ssm_client.get_parameter(Name='/artemys-leads/db/config', WithDecryption=True)
    return json.loads(response['Parameter']['Value'])

def generate_report():
    """Generate daily security report from database statistics"""
    try:
        db_config = get_db_config()
        connection = pymysql.connect(**db_config, charset='utf8mb4')
        
        with connection.cursor() as cursor:
            yesterday = datetime.utcnow() - timedelta(days=1)
            
            # Get statistics for yesterday
            queries = {
                'total_requests': 'SELECT COUNT(*) FROM user_access_logs WHERE DATE(timestamp) = DATE(%s)',
                'incidents': 'SELECT COUNT(*) FROM security_incidents WHERE DATE(timestamp) = DATE(%s)',
                'anomalies': 'SELECT COUNT(*) FROM anomaly_detection WHERE DATE(timestamp) = DATE(%s)',
                'high_severity': "SELECT COUNT(*) FROM security_incidents WHERE DATE(timestamp) = DATE(%s) AND severity = 'HIGH'",
                'unique_users': 'SELECT COUNT(DISTINCT user_id) FROM user_access_logs WHERE DATE(timestamp) = DATE(%s)',
                'blocked_urls': "SELECT COUNT(*) FROM security_incidents WHERE DATE(timestamp) = DATE(%s) AND incident_type = 'ILLICIT_CONTENT_ACCESS'"
            }
            
            stats = {}
            for key, query in queries.items():
                cursor.execute(query, (yesterday,))
                stats[key] = cursor.fetchone()[0]
            
            # Build report
            report = f"""
            ============================================================
            DAILY SECURITY REPORT - {yesterday.strftime('%Y-%m-%d')}
            ============================================================
            
            SUMMARY STATISTICS:
            - Total API Requests: {stats['total_requests']}
            - Unique Users Active: {stats['unique_users']}
            - Security Incidents: {stats['incidents']}
            - High Severity Incidents: {stats['high_severity']}
            - Behavioral Anomalies Detected: {stats['anomalies']}
            - Illicit Content Access Attempts: {stats['blocked_urls']}
            
            STATUS: {'🔴 ALERT' if stats['high_severity'] > 0 else '🟢 NORMAL'}
            
            Please review the admin console for detailed information.
            Report generated at: {datetime.utcnow().isoformat()}
            """
            
            connection.close()
            return report, stats
            
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        raise

def lambda_handler(event, context):
    try:
        report, stats = generate_report()
        
        # Send email
        ses_client.send_email(
            Source='noreply@artemys-leads.com',
            Destination={'ToAddresses': [ADMIN_EMAIL]},
            Message={
                'Subject': {'Data': f"Daily Security Report - {datetime.utcnow().strftime('%Y-%m-%d')}"},
                'Body': {'Text': {'Data': report}}
            }
        )
        
        logger.info(f"Report sent. Stats: {stats}")
        
        return {'statusCode': 200, 'message': 'Report generated and sent', 'stats': stats}
        
    except Exception as e:
        logger.error(f"Lambda error: {str(e)}")
        return {'statusCode': 500, 'error': str(e)}
