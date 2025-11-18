# aws/lambda/send_alerts.py
"""
AWS Lambda: Send Security Alerts

Triggered by: SNS (artemys-leads-security-alerts)
Purpose: Send notifications to admins via email/SMS about security incidents
"""

import json
import boto3
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ses_client = boto3.client('ses')
sms_client = boto3.client('sns')
ssm_client = boto3.client('ssm')

ADMIN_EMAIL = 'security@artemys-leads.com'
ADMIN_PHONE = '+5585988888888'

def format_alert(incident):
    """Format incident data into human-readable alert message"""
    return f"""
    SECURITY ALERT - Artemys Leads
    =============================
    Type: {incident.get('incident_type', 'UNKNOWN')}
    Severity: {incident.get('severity', 'MEDIUM')}
    User ID: {incident.get('user_id')}
    Time: {incident.get('timestamp', 'N/A')}
    Description: {incident.get('description', 'No description')}
    
    Please review and take action in the admin console.
    """

def lambda_handler(event, context):
    try:
        for record in event['Records']:
            message = json.loads(record['Sns']['Message'])
            alert_text = format_alert(message)
            
            # Send email via SES
            ses_client.send_email(
                Source='noreply@artemys-leads.com',
                Destination={'ToAddresses': [ADMIN_EMAIL]},
                Message={
                    'Subject': {'Data': f"Security Alert: {message.get('incident_type')}"},
                    'Body': {'Text': {'Data': alert_text}}
                }
            )
            
            # Send SMS if severity is HIGH
            if message.get('severity') == 'HIGH':
                sms_client.publish(
                    PhoneNumber=ADMIN_PHONE,
                    Message=f"URGENT: Security incident - {message.get('incident_type')} for user {message.get('user_id')}"
                )
            
            logger.info(f"Alert sent for incident type: {message.get('incident_type')}")
        
        return {'statusCode': 200, 'message': 'Alerts sent successfully'}
        
    except Exception as e:
        logger.error(f"Error sending alerts: {str(e)}")
        return {'statusCode': 500, 'error': str(e)}
