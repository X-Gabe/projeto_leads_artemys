"""
Middleware para logging e auditoria de requisições HTTP
Integra com o AuditLogger para rastrear todas as atividades
"""

from flask import request, g
from functools import wraps
from datetime import datetime
import time
import uuid
# Correção do import para usar caminho absoluto
from app.services.audit_logger import audit_logger

def setup_logging_middleware(app):
    """Registrar middleware de logging na aplicação Flask"""
    
    @app.before_request
    def log_request_start():
        """Registrar início da requisição"""
        g.start_time = time.time()
        g.request_id = str(uuid.uuid4())
        
        # Log da requisição HTTP
        request_info = {
            'request_id': g.request_id,
            'method': request.method,
            'path': request.path,
            'source_ip': get_client_ip(),
            'user_agent': request.headers.get('User-Agent', 'unknown')
        }
        
        audit_logger.log_http_request(request_info)
    
    @app.after_request
    def log_request_end(response):
        """Registrar fim da requisição"""
        if hasattr(g, 'start_time'):
            response_time_ms = (time.time() - g.start_time) * 1000
            
            request_info = {
                'request_id': getattr(g, 'request_id', 'unknown'),
                'method': request.method,
                'path': request.path,
                'status_code': response.status_code,
                'response_time_ms': int(response_time_ms),
                'source_ip': get_client_ip(),
                'user_agent': request.headers.get('User-Agent', 'unknown')
            }
            
            # Log de requisição concluída
            audit_logger.log_http_request(request_info)
        
        return response

def log_activity(activity_type: str):
    """Decorator para registrar atividades de usuários"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_id = 'anonymous'
            if request.is_json and request.json:
                user_id = request.json.get('user_id', 'anonymous')
            elif request.args.get('user_id'):
                user_id = request.args.get('user_id')
            
            # Log de tentativa
            metadata = {
                'session_id': getattr(g, 'request_id', 'unknown'),
                'ip_address': get_client_ip(),
                'endpoint': request.path,
                'method': request.method
            }
            
            audit_logger.log_user_activity(user_id, activity_type, **metadata)
            
            try:
                result = f(*args, **kwargs)
                return result
            except Exception as e:
                # Log de erro
                audit_logger.log_security_event(
                    event_type=f'{activity_type}_ERROR',
                    severity='HIGH',
                    details={
                        'user_id': user_id,
                        'error': str(e),
                        'endpoint': request.path
                    }
                )
                raise
        return decorated_function
    return decorator

def log_otp_attempt(otp_type: str):
    """Decorator específico para rastrear tentativas de OTP"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_id = 'unknown'
            if request.is_json and request.json:
                user_id = request.json.get('user_id', 'unknown')
            elif request.args.get('user_id'):
                user_id = request.args.get('user_id')

            ip_address = get_client_ip()
            
            try:
                result = f(*args, **kwargs)
                audit_logger.log_otp_attempt(user_id, otp_type, success=True, ip_address=ip_address)
                return result
            except Exception as e:
                audit_logger.log_otp_attempt(user_id, otp_type, success=False, ip_address=ip_address)
                check_otp_brute_force(user_id, ip_address)
                raise
        return decorated_function
    return decorator

def check_otp_brute_force(user_id: str, ip_address: str, threshold: int = 5, window_minutes: int = 10):
    pass

def get_client_ip() -> str:
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    elif request.headers.get('X-Real-IP'):
        return request.headers.get('X-Real-IP')
    else:
        return request.remote_addr