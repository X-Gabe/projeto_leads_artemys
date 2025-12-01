# app/services/otp_sms_iaxei_service.py
import os
import requests
import logging
from datetime import datetime
from typing import Tuple, Optional, Dict

logger = logging.getLogger(__name__)

class OTPSMSiAxeiService:
    """
    Servico para envio de OTP via SMS usando iAxei Twilio API.
    
    Integracao com iAxei Integracao Twilio:
    - URL: https://iaxei-integracao-twilio-develop.iaxeipay.com.br/api/v1/sms
    - Metodo: POST
    - Autenticacao: Bearer Token no header Authorization
    """
    
    # Constantes
    IAXEI_API_URL = "https://iaxei-integracao-twilio-develop.iaxeipay.com.br/api/v1/sms"
    REQUEST_TIMEOUT = 10
    
    def __init__(self):
        """Inicializa o servico com configuracoes do .env"""
        self.auth_token = os.getenv('IAXEI_OTP_API_TOKEN')
        
        if not self.auth_token:
            logger.error("IAXEI_OTP_API_TOKEN nao configurado no .env")
            raise ValueError("IAXEI OTP SMS token nao configurado")
        
        logger.info("OTPSMSiAxeiService inicializado com sucesso")
    
    @staticmethod
    def _validate_phone_number(phone: str) -> bool:
        """
        Valida numero de telefone no formato E.164.
        Exemplo: +55859123456789
        """
        import re
        pattern = r'^\+?55\d{10,11}$'
        cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        return bool(re.match(pattern, cleaned))
    
    @staticmethod
    def _normalize_phone_number(phone: str) -> str:
        """
        Normaliza numero de telefone para formato com DD.
        +55 11 99999-9999 -> +5511999999999
        """
        cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        
        # Se nao comeca com +, adiciona +55
        if not cleaned.startswith('+'):
            cleaned = '+55' + cleaned
        
        return cleaned
    
    def send_otp_sms(self, phone: str, otp: str) -> Tuple[bool, Optional[str], Dict]:
        """
        Envia codigo OTP via SMS usando iAxei API.
        
        Args:
            phone: Numero de telefone (+55 11 99999-9999 ou variacoes)
            otp: Codigo OTP de 6 digitos
        
        Returns:
            Tuple[bool, str, dict]: (sucesso, mensagem_erro, resposta_api)
        """
        try:
            # Valida e normaliza numero
            if not self._validate_phone_number(phone):
                error_msg = f"Numero de telefone invalido: {phone}"
                logger.error(error_msg)
                return (False, error_msg, {})
            
            phone_normalized = self._normalize_phone_number(phone)
            
            # Prepara headers com autenticacao
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.auth_token}'
            }
            
            # Prepara corpo da requisicao conforme sua API
            # endpoint: POST /api/v1/sms
            # body: { "destinatario": "+55...", "mensagem": "..." }
            mensagem = f"Seu codigo de verificacao e {otp}. Nao compartilhe."
            
            payload = {
                "destinatario": phone_normalized,
                "mensagem": mensagem
            }
            
            logger.info(f"Enviando OTP via SMS para {phone_normalized}")
            logger.debug(f"Payload: {payload}")
            
            # Faz requisicao a iAxei
            response = requests.post(
                self.IAXEI_API_URL,
                json=payload,
                headers=headers,
                timeout=self.REQUEST_TIMEOUT
            )
            
            # Verifica resposta
            if response.status_code == 200:
                response_data = response.json()
                logger.info(f"OTP enviado com sucesso para {phone_normalized}")
                logger.debug(f"Resposta iAxei: {response_data}")
                return (True, None, response_data)
            
            elif response.status_code == 401:
                error_msg = "Autenticacao falhou: token invalido ou expirado"
                logger.error(error_msg)
                return (False, error_msg, response.json() if response.text else {})
            
            elif response.status_code == 400:
                response_data = response.json() if response.text else {}
                error_msg = response_data.get('message', 'Erro na requisicao (400)')
                logger.error(f"Erro 400 da iAxei: {error_msg}")
                return (False, error_msg, response_data)
            
            elif response.status_code == 429:
                error_msg = "Rate limit excedido. Tente novamente em alguns segundos."
                logger.warning(error_msg)
                return (False, error_msg, {})
            
            else:
                error_msg = f"Erro {response.status_code} da iAxei: {response.text}"
                logger.error(error_msg)
                return (False, error_msg, {})
        
        except requests.exceptions.Timeout:
            error_msg = "Timeout: iAxei nao respondeu dentro do prazo"
            logger.error(error_msg)
            return (False, error_msg, {})
        
        except requests.exceptions.ConnectionError:
            error_msg = "Erro de conexao com iAxei"
            logger.error(error_msg)
            return (False, error_msg, {})
        
        except Exception as e:
            error_msg = f"Erro ao enviar OTP SMS: {str(e)}"
            logger.error(error_msg)
            return (False, error_msg, {})
    
    def send_hotspot_otp(self, phone: str, otp: str) -> Tuple[bool, Optional[str]]:
        """
        Envia OTP para autenticacao de hotspot/portal cativo.
        """
        success, error, _ = self.send_otp_sms(phone, otp)
        return (success, error)
    
    def send_renewal_otp(self, phone: str, otp: str) -> Tuple[bool, Optional[str]]:
        """
        Envia OTP para renovacao de acesso.
        """
        success, error, _ = self.send_otp_sms(phone, otp)
        return (success, error)


class OTPSMSiAxeiLogger:
    """Classe para registrar logs de envios SMS iAxei."""
    
    @staticmethod
    def log_otp_sent(phone: str, session_id: int, success: bool, error: Optional[str] = None):
        """Registra tentativa de envio de OTP SMS."""
        status = "SUCESSO" if success else "FALHA"
        logger.info(
            f"[iAxei SMS OTP] Status: {status} | "
            f"Phone: {phone} | "
            f"Session: {session_id} | "
            f"Erro: {error if error else 'N/A'}"
        )
