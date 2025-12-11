# app/services/otp_service.py
import os
import secrets
import hashlib
import smtplib
import logging
from email.message import EmailMessage
from datetime import datetime, timedelta

# IMPORTANTE: Importamos o serviço de WhatsApp, não o de SMS
from app.services.whatsapp_service import WhatsAppService

logger = logging.getLogger(__name__)

class OTPService:
    """
    Serviço central de OTP.
    - FASE 1: WhatsApp (via iAxei)
    - FASE 2: Email Gratuito (via SMTP Gmail)
    """
    
    OTP_LENGTH = 6
    OTP_EXPIRY_MINUTES = 30
    MAX_ATTEMPTS = 5
    
    # Configurações de Email Gratuito (Gmail)
    SMTP_SERVER = 'smtp.gmail.com'
    SMTP_PORT = 587
    
    def __init__(self):
        # Credenciais de Email
        self.smtp_email = os.getenv('SMTP_EMAIL')
        self.smtp_password = os.getenv('SMTP_PASSWORD')
        
        # Inicializa o serviço de WhatsApp
        self.whatsapp_service = WhatsAppService()

    def generate_otp(self):
        """Gera código numérico de 6 dígitos."""
        return ''.join([str(secrets.randbelow(10)) for _ in range(self.OTP_LENGTH)])
    
    def hash_otp(self, otp):
        """Cria hash SHA256 do OTP para salvar no banco."""
        return hashlib.sha256(otp.encode()).hexdigest()
    
    def verify_otp_hash(self, provided_otp, stored_hash):
        """Verifica se o OTP bate com o hash."""
        if not provided_otp or not stored_hash:
            return False
        return self.hash_otp(provided_otp) == stored_hash

    def send_phone_otp(self, phone, otp):
        """
        [FASE 1] Envia OTP via WhatsApp.
        Esta função é chamada pelo access.py no registro.
        """
        logger.info(f"Enviando OTP via WhatsApp para {phone}")
        
        # CHAMA O SERVIÇO DE WHATSAPP (iAxei)
        success, error, _ = self.whatsapp_service.send_otp_whatsapp(phone, otp)
        
        if not success:
            logger.error(f"Falha no envio WhatsApp: {error}")
            return False
        return True

    def send_email_otp(self, target_email, otp):
        """
        [FASE 2] Envia OTP via Email Gratuito (SMTP).
        Esta função é chamada pelo access.py na renovação.
        """
        if not self.smtp_email or not self.smtp_password:
            logger.error("Credenciais SMTP não configuradas no .env")
            return False

        msg = EmailMessage()
        msg.set_content(f"""
Olá!

Seu código de verificação para renovar o Wi-Fi é:

{otp}

Este código é válido por {self.OTP_EXPIRY_MINUTES} minutos.
        """)

        msg['Subject'] = 'Renovação de Acesso Wi-Fi'
        msg['From'] = self.smtp_email
        msg['To'] = target_email

        try:
            # Conexão segura com Gmail
            server = smtplib.SMTP(self.SMTP_SERVER, self.SMTP_PORT)
            server.starttls()
            server.login(self.smtp_email, self.smtp_password)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email OTP enviado para {target_email}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao enviar email via SMTP: {str(e)}")
            return False