import os
import secrets
import hashlib
import smtplib
import logging
from email.message import EmailMessage
from app.services.whatsapp_service import WhatsAppService

logger = logging.getLogger(__name__)

class OTPService:
    """
    Serviço robusto para gestão de OTPs (Email SMTP e WhatsApp).
    """
    
    OTP_LENGTH = 6
    OTP_EXPIRY_MINUTES = 30
    
    # Configurações SMTP (Gmail)
    SMTP_SERVER = 'smtp.gmail.com'
    SMTP_PORT = 587
    
    def __init__(self):
        self.smtp_email = os.getenv('SMTP_EMAIL')
        self.smtp_password = os.getenv('SMTP_PASSWORD')
        self.whatsapp_service = WhatsAppService()

    def generate_otp(self):
        """Gera código numérico seguro de 6 dígitos."""
        return ''.join([str(secrets.randbelow(10)) for _ in range(self.OTP_LENGTH)])
    
    def hash_otp(self, otp):
        """Gera hash SHA256 do OTP para armazenamento seguro."""
        return hashlib.sha256(otp.encode()).hexdigest()
    
    def verify_otp_hash(self, provided_otp, stored_hash):
        """Verifica hash de forma segura."""
        if not provided_otp or not stored_hash:
            return False
        return self.hash_otp(provided_otp) == stored_hash

    def send_phone_otp(self, phone, otp):
        """Envia OTP via WhatsApp (iAxei)."""
        logger.info(f"Iniciando envio de OTP WhatsApp para {phone}")
        success, error, _ = self.whatsapp_service.send_otp_whatsapp(phone, otp)
        
        if not success:
            logger.error(f"Falha crítica no envio WhatsApp: {error}")
            return False
        return True

    def send_email_otp(self, target_email, otp):
        """Envia OTP via Email (SMTP)."""
        if not self.smtp_email or not self.smtp_password:
            logger.critical("Credenciais SMTP não configuradas! O envio de e-mail falhará.")
            return False

        msg = EmailMessage()
        msg.set_content(f"""
Olá,

Seu código de verificação para acesso ao Wi-Fi é:

{otp}

Este código é válido por {self.OTP_EXPIRY_MINUTES} minutos.
Se você não solicitou este código, ignore este e-mail.
        """)

        msg['Subject'] = 'Código de Acesso Wi-Fi - Confirmação'
        msg['From'] = self.smtp_email
        msg['To'] = target_email

        try:
            with smtplib.SMTP(self.SMTP_SERVER, self.SMTP_PORT) as server:
                server.starttls()
                server.login(self.smtp_email, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email OTP enviado com sucesso para {target_email}")
            return True
            
        except smtplib.SMTPAuthenticationError:
            logger.error("Erro de Autenticação SMTP: Verifique o email e a Senha de App no .env")
            return False
        except Exception as e:
            logger.error(f"Erro inesperado no envio de email: {str(e)}")
            return False