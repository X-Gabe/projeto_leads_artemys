# aws/lambda/process_security_incidents.py
"""
AWS Lambda Function: Process Security Incidents

Triggered by: SNS (artemys-leads-security-alerts)
Purpose: Process security incident events from SNS and store in RDS MySQL
Automatically creates incident records and sends notifications
"""

import json
import boto3
import logging
from datetime import datetime
import os
import sys
import pymysql

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# AWS clients
sns_client = boto3.client('sns')
ssm_client = boto3.client('ssm')

# Database config from Secrets Manager
def get_db_config():
    try:
        response = ssm_client.get_parameter(
            Name='/artemys-leads/db/config',
            WithDecryption=True
        )
        return json.loads(response['Parameter']['Value'])
    except Exception as e:
        logger.error(f"Error retrieving DB config: {str(e)}")
        raise

def lambda_handler(event, context):
    """
    Main Lambda handler for processing security incidents.
    
    Event structure from SNS:
    {
        "Records": [
            {
                "Sns": {
                    "Message": "{
                        'user_id': int,
                        'incident_type': str,
                        'severity': str,
                        'description': str,
                        'url': str (optional)
                    }"
                }
            }
        ]
    }
    """
    
    try:
        db_config = get_db_config()
        connection = None
        incidents_processed = 0
        
        for record in event['Records']:
            try:
                # Parse SNS message
                sns_message = json.loads(record['Sns']['Message'])
                
                # Connect to database
                connection = pymysql.connect(
                    host=db_config['host'],
                    user=db_config['user'],
                    password=db_config['password'],
                    database=db_config['database'],
                    charset='utf8mb4',
                    cursorclass=pymysql.cursors.DictCursor
                )
                
                with connection.cursor() as cursor:
                    # Insert incident into database
                    insert_query = """
                    INSERT INTO security_incidents 
                    (user_id, incident_type, severity, description, timestamp, status)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """
                    
                    cursor.execute(insert_query, (
                        sns_message.get('user_id'),
                        sns_message.get('incident_type'),
                        sns_message.get('severity'),
                        sns_message.get('description'),
                        datetime.utcnow(),
                        'OPEN'
                    ))
                    
                    connection.commit()
                    incidents_processed += 1
                    
                    logger.info(f"Incident processed for user {sns_message.get('user_id')}")
                    
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON in SNS message: {str(e)}")
            except Exception as e:
                logger.error(f"Error processing incident: {str(e)}")
                if connection:
                    connection.rollback()
        
        if connection:
            connection.close()
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Incidents processed successfully',
                'processed_count': incidents_processed
            })
        }
        
    except Exception as e:
        logger.error(f"Lambda execution error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': 'Failed to process incidents',
                'details': str(e)
            })
        }
