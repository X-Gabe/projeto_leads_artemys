# app/services/otp_service.py
import os
import secrets
import hashlib
from datetime import datetime, timedelta
import logging
from app.services.whatsapp_service import WhatsAppService

logger = logging.getLogger(__name__)

class OTPService:
    """Serviço para gerar, enviar e validar OTP."""
    
    OTP_LENGTH = 6
    OTP_EXPIRY_MINUTES = 5
    MAX_ATTEMPTS = 5
    
    @staticmethod
    def generate_otp():
        """Gera um código OTP de 6 dígitos."""
        return ''.join([str(secrets.randbelow(10)) for _ in range(OTPService.OTP_LENGTH)])
    
    @staticmethod
    def generate_transaction_id():
        """Gera um ID de transação único."""
        return secrets.token_hex(16)
    
    @staticmethod
    def hash_otp(otp):
        """Faz hash do OTP para armazenamento seguro."""
        return hashlib.sha256(otp.encode()).hexdigest()
    
    @staticmethod
    def send_otp_sms(phone, otp):
        """Envia OTP via SMS.
        Implementação básica: usa console para testes.
        Em produção, usar Twilio, AWS SNS, etc.
        """
        logger.info(f"[OTP-SMS] Enviando para {phone}: {otp}")
        print(f"\n[TEST] SMS OTP para {phone}: {otp}")
        return True
    
    @staticmethod
    def send_otp_email(email, otp):
        """Envia OTP via e-mail.
        Implementação básica: usa console para testes.
        Em produção, usar SendGrid, AWS SES, etc.
        """
        logger.info(f"[OTP-EMAIL] Enviando para {email}: {otp}")
        print(f"\n[TEST] Email OTP para {email}: {otp}")
        return True
    
    @staticmethod
    def send_otp(channel, phone=None, email=None):
        """Dispara OTP por canal especificado.
        
        Args:
            channel: 'sms' ou 'email'
            phone: número de telefone (se channel='sms')
            email: endereço de e-mail (se channel='email')
        
        Returns:
            tuple: (otp, otp_hash, success)
        """
        otp = OTPService.generate_otp()
        otp_hash = OTPService.hash_otp(otp)
        success = False
        
        if channel == 'sms' and phone:
            success = WhatsAppService.send_otp_message(phone, otp)
        elif channel == 'email' and email:
            success = OTPService.send_otp_email(email, otp)
        else:
            logger.warning(f"Canal OTP inválido: {channel}")
        
        return (otp, otp_hash, success)
    
    @staticmethod
    def verify_otp(provided_otp, stored_hash, otp_expiry_datetime):
        """Valida o OTP fornecido.
        
        Args:
            provided_otp: código OTP do usuário
            stored_hash: hash do OTP correto (armazenado no BD)
            otp_expiry_datetime: datetime de expiração do OTP
        
        Returns:
            tuple: (is_valid, error_message)
        """
        # Verifica se expirou
        if datetime.utcnow() > otp_expiry_datetime:
            return (False, "OTP expirado")
        
        # Verifica se o OTP fornecido está correto
        provided_hash = OTPService.hash_otp(provided_otp)
        if provided_hash != stored_hash:
            return (False, "OTP inválido")
        
        return (True, None)
