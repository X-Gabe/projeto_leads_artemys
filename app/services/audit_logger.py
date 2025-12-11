"""
Serviço de Auditoria e Logging para Projeto Leads Artemys
Rastreia todas as atividades de usuários, acesso à rede e segurança
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import hashlib
import os

# Tenta importar boto3 para AWS, mas funciona sem ele localmente
try:
    import boto3
    HAS_AWS = True
except ImportError:
    HAS_AWS = False

class AuditLogger:
    """Logger centralizado para auditoria e compliance"""
    
    def __init__(self, env: str = 'development'):
        self.env = env
        self.logger = logging.getLogger('artemys_audit')
        
        # Configurar logger
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
        
        # Inicializar variáveis como None
        self.dynamodb = None
        self.s3 = None
        self.cloudwatch = None
        
        # Inicializar AWS services se disponível e configurado
        if HAS_AWS:
            try:
                # Tenta inicializar apenas se as credenciais estiverem presentes
                self.dynamodb = boto3.resource('dynamodb')
                self.s3 = boto3.client('s3')
                self.cloudwatch = boto3.client('cloudwatch')
            except Exception as e:
                # Falha silenciosa se AWS não estiver configurado localmente
                self.logger.warning(f"AWS services not available: {e}")
                self.dynamodb = None
                self.s3 = None
        
        self.table_name = os.getenv('DYNAMODB_LOGS_TABLE', 'artemys-user-access-logs')
        self.bucket_name = os.getenv('S3_AUDIT_BUCKET', 'artemys-leads-audit-logs')
    
    def log_user_activity(self, user_id: str, activity_type: str, **metadata):
        """Registrar atividade de usuário"""
        log_entry = {
            'user_id': user_id,
            'timestamp': datetime.utcnow().isoformat(),
            'activity_type': activity_type,
            'metadata': metadata,
            'session_id': metadata.get('session_id', 'unknown')
        }
        
        self.logger.info(f'User Activity: {activity_type} for {user_id}')
        
        if self.dynamodb:
            self._store_in_dynamodb(log_entry)
        
        return log_entry
    
    def log_http_request(self, request_info: Dict[str, Any]):
        """Registrar requisição HTTP para auditoria"""
        log_entry = {
            'request_id': request_info.get('request_id'),
            'timestamp': datetime.utcnow().isoformat(),
            'http_method': request_info.get('method'),
            'path': request_info.get('path'),
            'source_ip': request_info.get('source_ip'),
            'user_agent': self._hash_user_agent(request_info.get('user_agent', '')),
            'status_code': request_info.get('status_code'),
            'response_time_ms': request_info.get('response_time_ms')
        }
        
        self.logger.info(f'HTTP Request: {log_entry["http_method"]} {log_entry["path"]}')
        
        if self.dynamodb:
            self._store_in_dynamodb(log_entry)
    
    def log_otp_attempt(self, user_id: str, otp_type: str, success: bool, ip_address: str):
        """Registrar tentativas de OTP (email/SMS)"""
        log_entry = {
            'user_id': user_id,
            'timestamp': datetime.utcnow().isoformat(),
            'activity_type': f'OTP_{otp_type}_ATTEMPT',
            'success': success,
            'ip_address': self._anonymize_ip(ip_address)
        }
        
        self.logger.info(f'OTP Attempt: {otp_type} for {user_id} - Success: {success}')
        
        if self.dynamodb:
            self._store_in_dynamodb(log_entry)
    
    def log_security_event(self, event_type: str, severity: str, details: Dict[str, Any]):
        """Registrar eventos de segurança críticos"""
        log_entry = {
            'event_type': event_type,
            'severity': severity,
            'timestamp': datetime.utcnow().isoformat(),
            'details': details
        }
        
        self.logger.warning(f'Security Event [{severity}]: {event_type} - {details}')
        
        if self.dynamodb:
            self._store_in_dynamodb(log_entry)
    
    def _store_in_dynamodb(self, log_entry: Dict[str, Any]):
        """Armazenar log em DynamoDB"""
        try:
            if not self.dynamodb: return
            table = self.dynamodb.Table(self.table_name)
            log_entry['ttl'] = int(datetime.utcnow().timestamp()) + (90 * 24 * 60 * 60)
            table.put_item(Item=log_entry)
        except Exception as e:
            self.logger.error(f'Erro ao armazenar em DynamoDB: {e}')

    @staticmethod
    def _hash_user_agent(user_agent: str) -> str:
        return hashlib.sha256(user_agent.encode()).hexdigest()
    
    @staticmethod
    def _anonymize_ip(ip: str) -> str:
        parts = ip.split('.')
        if len(parts) == 4:
            parts[-1] = '0'
            return '.'.join(parts)
        return ip

# Instância global do logger
audit_logger = AuditLogger()