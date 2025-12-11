# app/services/whatsapp_service.py
import os
import requests
import logging
from datetime import datetime
from typing import Dict, Tuple, Optional

logger = logging.getLogger(__name__)

class WhatsAppService:
    """
    Serviço para envio de OTP via WhatsApp usando iAxei API.
    """
    
    # Constantes
    IAXEI_BASE_URL = "https://iaxei-integracao-twilio-develop.iaxeipay.com.br"
    IAXEI_ENDPOINT = "/api/v1/whatsapp/modelo"
    
    def __init__(self):
        """Inicializa o serviço com configurações do .env"""
        # CORREÇÃO: Usando os nomes das variáveis do seu .env atual
        self.auth_token = os.getenv('IAXEI_WHATSAPP_TOKEN')
        self.otp_template_id = os.getenv('IAXEI_WHATSAPP_MODEL_ID')
        
        if not self.auth_token:
            logger.error("IAXEI_WHATSAPP_TOKEN não configurado no .env")
            # Não levantamos erro aqui para não travar o app inteiro, mas o envio falhará
    
    @staticmethod
    def _validate_phone_number(phone: str) -> bool:
        """Valida número de telefone no formato E.164."""
        import re
        pattern = r'^\+?55\d{10,11}$'
        cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        return bool(re.match(pattern, cleaned))
    
    @staticmethod
    def _normalize_phone_number(phone: str) -> str:
        """Normaliza número de telefone para formato com +55."""
        cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        if not cleaned.startswith('+'):
            cleaned = '+55' + cleaned
        return cleaned
    
    def send_otp_whatsapp(self, phone: str, otp: str) -> Tuple[bool, Optional[str], Dict]:
        """
        Função principal de envio.
        """
        try:
            if not self._validate_phone_number(phone):
                error_msg = f"Número inválido: {phone}"
                logger.error(error_msg)
                return (False, error_msg, {})
            
            phone_normalized = self._normalize_phone_number(phone)
            
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.auth_token}'
            }
            
            # Payload para a API da iAxei
            payload = {
                "destinatario": phone_normalized,
                "variaveis": {
                    "1": otp 
                },
                "modelo": self.otp_template_id
            }
            
            url = f"{self.IAXEI_BASE_URL}{self.IAXEI_ENDPOINT}"
            
            logger.info(f"Enviando WhatsApp para {phone_normalized}")
            
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code in [200, 201]:
                return (True, None, response.json())
            
            elif response.status_code == 401:
                return (False, "Token iAxei inválido ou expirado", {})
            
            else:
                error_msg = f"Erro API iAxei ({response.status_code}): {response.text}"
                logger.error(error_msg)
                return (False, error_msg, {})
        
        except Exception as e:
            error_msg = f"Exceção no envio: {str(e)}"
            logger.error(error_msg)
            return (False, error_msg, {})
    
    # --- MÉTODOS MANTIDOS PARA COMPATIBILIDADE COM HOTSPOT.PY ---
    
    def send_hotspot_auth_otp(self, phone: str, otp: str) -> Tuple[bool, Optional[str]]:
        """Wrapper usado pelo hotspot.py"""
        success, error, _ = self.send_otp_whatsapp(phone, otp)
        return (success, error)
    
    def send_renewal_otp(self, phone: str, otp: str) -> Tuple[bool, Optional[str]]:
        """Wrapper para renovação"""
        success, error, _ = self.send_otp_whatsapp(phone, otp)
        return (success, error)


class WhatsAppLogger:
    """
    Classe mantida pois é usada pelo hotspot.py para logs.
    """
    @staticmethod
    def log_otp_sent(phone: str, session_id: int, success: bool, error: Optional[str] = None):
        status = "SUCESSO" if success else "FALHA"
        logger.info(
            f"[WhatsApp OTP] Status: {status} | "
            f"Phone: {phone} | "
            f"Session: {session_id} | "
            f"Erro: {error if error else 'N/A'}"
        )