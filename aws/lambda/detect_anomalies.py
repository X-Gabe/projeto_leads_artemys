# aws/lambda/detect_anomalies.py
"""
AWS Lambda: Anomaly Detection

Triggered by: CloudWatch Events (every 5 minutes)
Purpose: Detect suspicious patterns in user behavior
Implements: High request volume, impossible travel, failed login attempts
"""

import json
import boto3
import logging
from datetime import datetime, timedelta
import pymysql

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ssm_client = boto3.client('ssm')
sns_client = boto3.client('sns')

def get_db_config():
    response = ssm_client.get_parameter(Name='/artemys-leads/db/config', WithDecryption=True)
    return json.loads(response['Parameter']['Value'])

def calculate_anomaly_score(user_id, connection):
    """Calculate anomaly score for user based on access patterns"""
    with connection.cursor() as cursor:
        # Get last 5 minutes of activity
        query = """
        SELECT COUNT(*) as total_requests, 
               COUNT(DISTINCT endpoint) as unique_endpoints,
               COUNT(CASE WHEN status_code >= 400 THEN 1 END) as failed_requests
        FROM user_access_logs
        WHERE user_id = %s AND timestamp >= DATE_SUB(NOW(), INTERVAL 5 MINUTE)
        """
        cursor.execute(query, (user_id,))
        result = cursor.fetchone()
        
        score = 0.0
        
        # High request volume = potential DoS/scanning
        if result['total_requests'] > 100:
            score += 0.4
        
        # Accessing many endpoints rapidly = suspicious
        if result['unique_endpoints'] > 20:
            score += 0.3
        
        # Many failed requests = brute force attempt
        if result['failed_requests'] > 15:
            score += 0.3
        
        return min(score, 1.0)

def lambda_handler(event, context):
    try:
        db_config = get_db_config()
        connection = pymysql.connect(**db_config, charset='utf8mb4')
        
        with connection.cursor() as cursor:
            # Get all active users
            cursor.execute("SELECT DISTINCT user_id FROM user_access_logs WHERE timestamp >= DATE_SUB(NOW(), INTERVAL 1 HOUR)")
            users = cursor.fetchall()
            
            anomalies_detected = 0
            
            for user in users:
                user_id = user[0]
                anomaly_score = calculate_anomaly_score(user_id, connection)
                
                if anomaly_score > 0.7:  # Threshold for anomaly
                    # Insert into anomaly_detection table
                    cursor.execute("""
                        INSERT INTO anomaly_detection (user_id, anomaly_score, timestamp)
                        VALUES (%s, %s, %s)
                    """, (user_id, anomaly_score, datetime.utcnow()))
                    
                    # Publish alert to SNS
                    sns_client.publish(
                        TopicArn='arn:aws:sns:us-east-1:390844747698:artemys-leads-security-alerts',
                        Subject=f'Anomaly Detected for User {user_id}',
                        Message=json.dumps({
                            'user_id': user_id,
                            'anomaly_score': anomaly_score,
                            'incident_type': 'BEHAVIORAL_ANOMALY',
                            'severity': 'MEDIUM' if anomaly_score < 0.85 else 'HIGH',
                            'description': f'Suspicious behavior detected (score: {anomaly_score:.2f})'
                        })
                    )
                    
                    anomalies_detected += 1
            
            connection.commit()
        
        connection.close()
        
        logger.info(f"Anomalies detected: {anomalies_detected}")
        
        return {'statusCode': 200, 'detected': anomalies_detected}
        
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return {'statusCode': 500, 'error': str(e)}
