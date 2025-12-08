from flask import Blueprint, request, jsonify
from app import db
from app.models.access_session import AccessSession
from app.services.otp_service import OTPService
from datetime import datetime, timedelta
import re
import logging

# Configuração de Logger
logger = logging.getLogger(__name__)

access_bp = Blueprint('access', __name__, url_prefix='/api/v1/access')


class AccessValidator:
    """Valida inputs do usuário para os endpoints de acesso."""
    
    @staticmethod
    def is_valid_phone(phone):
        """Valida formato de telefone E.164 (Ex: +5511999999999)."""
        pattern = r'^\+?55\d{10,11}$'
        cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        return bool(re.match(pattern, cleaned))
    
    @staticmethod
    def is_valid_email(email):
        """Valida formato de email."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def is_valid_name(name):
        """Valida nome completo (mínimo 3 caracteres)."""
        return name and len(name.strip()) >= 3 and len(name) <= 150


@access_bp.route('/register', methods=['POST'])
def register():
    """
    Registra um novo usuário e inicia a verificação de telefone (Fase 1).
    
    Payload Esperado:
    {
        "full_name": "João Silva",
        "phone": "+55 11 99999-9999",
        "email": "joao@email.com",
        "lgpd_consent": true
    }
    """
    try:
        data = request.get_json()
        
        # 1. Validação de Campos Obrigatórios
        required_fields = ['full_name', 'phone', 'email', 'lgpd_consent']
        if not data or not all(k in data for k in required_fields):
            return jsonify({'success': False, 'error': 'Campos obrigatórios faltando'}), 400
        
        # 2. Validação de Formato
        if not AccessValidator.is_valid_name(data['full_name']):
            return jsonify({'success': False, 'error': 'Nome inválido (mínimo 3 caracteres)'}), 400
        
        if not AccessValidator.is_valid_phone(data['phone']):
            return jsonify({'success': False, 'error': 'Formato de telefone inválido'}), 400
            
        if not AccessValidator.is_valid_email(data['email']):
            return jsonify({'success': False, 'error': 'Email inválido'}), 400
            
        if not data.get('lgpd_consent'):
            return jsonify({'success': False, 'error': 'Consentimento LGPD é obrigatório'}), 400
            
        # Limpar telefone
        phone = data['phone'].replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        
        # 3. Geração de OTP e Hash
        otp_service = OTPService()
        otp_code = otp_service.generate_otp()
        otp_hash = otp_service.hash_otp(otp_code)
        
        # 4. Criação da Sessão
        session = AccessSession(
            full_name=data['full_name'],
            phone=phone,
            email=data['email'].lower(),
            lgpd_consent=True,
            lgpd_consent_timestamp=datetime.utcnow(),
            lgpd_consent_ip=request.remote_addr,
            user_agent=request.headers.get('User-Agent'),
            ip_address=request.remote_addr,
            # Campos de OTP
            otp_code_hash=otp_hash,
            otp_expires_at=datetime.utcnow() + timedelta(minutes=30), # Validade do código
            otp_attempts=0,
            created_at=datetime.utcnow()
        )
        
        db.session.add(session)
        db.session.commit()
        
        # 5. Envio do OTP (WhatsApp via iAxei)
        sent = otp_service.send_phone_otp(phone, otp_code)
        
        if not sent:
            # Se falhar o envio, removemos a sessão para não deixar "lixo"
            db.session.delete(session)
            db.session.commit()
            return jsonify({'success': False, 'error': 'Falha ao enviar código via WhatsApp'}), 500
        
        return jsonify({
            'success': True,
            'session_id': session.id,
            'message': 'Código de verificação enviado para seu WhatsApp',
            'expires_in': 1800, # 30 min
            'phone_masked': f"***{phone[-4:]}"
        }), 201
    
    except Exception as e:
        logger.error(f"Erro no registro: {str(e)}")
        return jsonify({'success': False, 'error': 'Erro interno do servidor'}), 500


@access_bp.route('/<int:session_id>/verify-phone', methods=['POST'])
def verify_phone(session_id):
    """
    Verifica OTP de telefone e concede acesso à internet (Fase 1).
    
    Payload Esperado:
    { "otp": "123456" }
    """
    try:
        data = request.get_json()
        otp_input = data.get('otp')
        
        if not otp_input:
            return jsonify({'success': False, 'error': 'Código OTP é obrigatório'}), 400
        
        session = AccessSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'error': 'Sessão não encontrada'}), 404
        
        # 1. Verificar se já foi validado
        if session.phone_verified:
            return jsonify({'success': False, 'error': 'Telefone já verificado'}), 400
            
        # 2. Verificar Bloqueio por Tentativas (Brute-force protection)
        if session.otp_locked_until and datetime.utcnow() < session.otp_locked_until:
            wait_seconds = int((session.otp_locked_until - datetime.utcnow()).total_seconds())
            return jsonify({
                'success': False, 
                'error': f'Muitas tentativas. Tente novamente em {wait_seconds} segundos'
            }), 429

        otp_service = OTPService()
        
        # 3. Validar OTP (Hash e Expiração)
        if datetime.utcnow() > session.otp_expires_at:
            return jsonify({'success': False, 'error': 'Código expirado. Solicite um novo.'}), 400

        if not otp_service.verify_otp_hash(otp_input, session.otp_code_hash):
            # Incrementa tentativas falhas
            session.otp_attempts += 1
            
            # Bloqueia após 5 tentativas
            if session.otp_attempts >= 5:
                session.otp_locked_until = datetime.utcnow() + timedelta(minutes=5)
                session.otp_attempts = 0 # Reseta contador após bloquear
            
            db.session.commit()
            return jsonify({'success': False, 'error': 'Código inválido'}), 400
            
        # 4. Sucesso: Liberar Acesso
        session.phone_verified = True
        session.phone_verified_at = datetime.utcnow()
        session.otp_attempts = 0 # Reseta tentativas
        session.otp_locked_until = None
        
        # Concede 30 minutos de internet
        session.grant_internet_access(duration_minutes=30)
        
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': 'Telefone verificado com sucesso!',
            'internet_expires_at': session.internet_expires_at.isoformat(),
            'redirect': 'success.html'
        }), 200
        
    except Exception as e:
        logger.error(f"Erro na verificação de telefone: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@access_bp.route('/<int:session_id>/renew-request', methods=['POST'])
def renew_request(session_id):
    """
    Solicita renovação de acesso via Email (Fase 2).
    Gera novo OTP e envia via SMTP.
    """
    try:
        session = AccessSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'error': 'Sessão não encontrada'}), 404
            
        # Verifica se passou pela Fase 1
        if not session.phone_verified:
            return jsonify({'success': False, 'error': 'Verificação de telefone necessária antes da renovação'}), 400
            
        # Gera novo OTP para Email
        otp_service = OTPService()
        otp_code = otp_service.generate_otp()
        
        # Atualiza Sessão
        session.otp_code_hash = otp_service.hash_otp(otp_code)
        session.otp_expires_at = datetime.utcnow() + timedelta(minutes=30)
        session.otp_attempts = 0 # Reseta tentativas para a nova fase
        session.otp_locked_until = None
        
        db.session.commit()
        
        # Envia Email
        sent = otp_service.send_email_otp(session.email, otp_code)
        
        if not sent:
            return jsonify({'success': False, 'error': 'Erro ao enviar email. Verifique o endereço cadastrado.'}), 500
            
        return jsonify({
            'success': True, 
            'message': f'Código de renovação enviado para {session.email}',
            'expires_in': 1800
        }), 200
        
    except Exception as e:
        logger.error(f"Erro na solicitação de renovação: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@access_bp.route('/<int:session_id>/verify-email', methods=['POST'])
def verify_email(session_id):
    """
    Verifica OTP de email e renova o acesso à internet (Fase 2).
    """
    try:
        data = request.get_json()
        otp_input = data.get('otp')
        
        session = AccessSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'error': 'Sessão não encontrada'}), 404
            
        # Verificar Bloqueio (Brute-force)
        if session.otp_locked_until and datetime.utcnow() < session.otp_locked_until:
            wait_seconds = int((session.otp_locked_until - datetime.utcnow()).total_seconds())
            return jsonify({
                'success': False, 
                'error': f'Muitas tentativas. Aguarde {wait_seconds}s'
            }), 429
            
        otp_service = OTPService()
        
        # Validar OTP
        if datetime.utcnow() > session.otp_expires_at:
            return jsonify({'success': False, 'error': 'Código expirado'}), 400
            
        if not otp_service.verify_otp_hash(otp_input, session.otp_code_hash):
            session.otp_attempts += 1
            if session.otp_attempts >= 5:
                session.otp_locked_until = datetime.utcnow() + timedelta(minutes=5)
                session.otp_attempts = 0
            db.session.commit()
            return jsonify({'success': False, 'error': 'Código inválido'}), 400
            
        # Sucesso: Renovar Acesso
        session.email_verified = True
        session.email_verified_at = datetime.utcnow()
        session.otp_attempts = 0
        session.otp_locked_until = None
        
        # Renova por mais 30 minutos
        session.renew_internet_access(duration_minutes=30)
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': 'Acesso renovado com sucesso!',
            'internet_expires_at': session.internet_expires_at.isoformat(),
            'redirect': 'success.html'
        }), 200

    except Exception as e:
        logger.error(f"Erro na verificação de email: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@access_bp.route('/<int:session_id>/status', methods=['GET'])
def get_status(session_id):
    """Retorna o status atual da sessão (tempo restante, verificações)."""
    try:
        session = AccessSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'error': 'Sessão não encontrada'}), 404
            
        return jsonify({
            'success': True,
            'session': session.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500