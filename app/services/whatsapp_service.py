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
    
    Integração com iAxei Integracao Twilio:
    - URL: https://iaxei-integracao-twilio-develop.iaxeipay.com.br/api/v1/whatsapp/modelo
    - Método: POST
    - Autenticação: Bearer Token no header Authorization
    """
    
    # Constantes
    IAXEI_BASE_URL = "https://iaxei-integracao-twilio-develop.iaxeipay.com.br"
    IAXEI_ENDPOINT = "/api/v1/whatsapp/modelo"
    
    def __init__(self):
        """Inicializa o serviço com configurações do .env"""
        self.auth_token = os.getenv('IAXEI_WHATSAPP_AUTH_TOKEN')
        self.otp_template_id = os.getenv('IAXEI_WHATSAPP_TEMPLATE_ID', 'HX2289bca1b23b629e2f94d36ee43ff14a')
        
        if not self.auth_token:
            logger.error("IAXEI_WHATSAPP_AUTH_TOKEN não configurado no .env")
            raise ValueError("IAXEI WhatsApp token não configurado")
    
    @staticmethod
    def _validate_phone_number(phone: str) -> bool:
        """
        Valida número de telefone no formato E.164.
        Exemplo: +55859123456789
        """
        import re
        pattern = r'^\+?55\d{10,11}$'
        cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        return bool(re.match(pattern, cleaned))
    
    @staticmethod
    def _normalize_phone_number(phone: str) -> str:
        """
        Normaliza número de telefone para formato com DD.
        +55 11 99999-9999 -> +5511999999999
        """
        cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        
        # Se não começar com +, adiciona +55
        if not cleaned.startswith('+'):
            cleaned = '+55' + cleaned
        
        return cleaned
    
    def send_otp_whatsapp(self, phone: str, otp: str) -> Tuple[bool, Optional[str], Dict]:
        """
        Envia código OTP via WhatsApp usando iAxei API.
        
        Args:
            phone: Número de telefone (+55 11 99999-9999 ou variações)
            otp: Código OTP de 6 dígitos
        
        Returns:
            Tuple[bool, str, dict]: (sucesso, mensagem_erro, resposta_api)
        """
        try:
            # Valida e normaliza número
            if not self._validate_phone_number(phone):
                error_msg = f"Número de telefone inválido: {phone}"
                logger.error(error_msg)
                return (False, error_msg, {})
            
            phone_normalized = self._normalize_phone_number(phone)
            
            # Prepara headers com autenticação
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.auth_token}'
            }
            
            # Prepara corpo da requisição
            # A variável 1 do template recebe o código OTP
            payload = {
                "destinatario": phone_normalized,
                "variaveis": {
                    "1": otp  # Substitui varável {{1}} pelo OTP
                },
                "modelo": self.otp_template_id
            }
            
            url = f"{self.IAXEI_BASE_URL}{self.IAXEI_ENDPOINT}"
            
            logger.info(f"Enviando OTP via WhatsApp para {phone_normalized}")
            logger.debug(f"Payload: {payload}")
            
            # Faz requisição à iAxei
            response = requests.post(
                url,
                json=payload,
                headers=headers,
                timeout=10
            )
            
            # Verifica resposta
            if response.status_code == 200:
                response_data = response.json()
                logger.info(f"OTP enviado com sucesso para {phone_normalized}")
                logger.debug(f"Resposta iAxei: {response_data}")
                return (True, None, response_data)
            
            elif response.status_code == 401:
                error_msg = "Autenticação falhou: token inválido ou expirado"
                logger.error(error_msg)
                return (False, error_msg, response.json() if response.text else {})
            
            elif response.status_code == 400:
                response_data = response.json() if response.text else {}
                error_msg = response_data.get('message', 'Erro na requisição (400)')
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
            error_msg = "Timeout: iAxei não respondeu dentro do prazo"
            logger.error(error_msg)
            return (False, error_msg, {})
        
        except requests.exceptions.ConnectionError:
            error_msg = "Erro de conexão com iAxei"
            logger.error(error_msg)
            return (False, error_msg, {})
        
        except Exception as e:
            error_msg = f"Erro ao enviar OTP: {str(e)}"
            logger.error(error_msg)
            return (False, error_msg, {})
    
    def send_hotspot_auth_otp(self, phone: str, otp: str) -> Tuple[bool, Optional[str]]:
        """
        Envia OTP para autenticação de hotspot/portal cativo.
        
        Args:
            phone: Número de telefone
            otp: Código OTP
        
        Returns:
            Tuple[bool, str]: (sucesso, mensagem_erro)
        """
        success, error, _ = self.send_otp_whatsapp(phone, otp)
        return (success, error)
    
    def send_renewal_otp(self, phone: str, otp: str) -> Tuple[bool, Optional[str]]:
        """
        Envia OTP para renovação de acesso.
        
        Args:
            phone: Número de telefone
            otp: Código OTP de renovação
        
        Returns:
            Tuple[bool, str]: (sucesso, mensagem_erro)
        """
        success, error, _ = self.send_otp_whatsapp(phone, otp)
        return (success, error)


class WhatsAppLogger:
    """
    Classe para registrar logs de envios WhatsApp.
    """
    
    @staticmethod
    def log_otp_sent(phone: str, session_id: int, success: bool, error: Optional[str] = None):
        """
        Registra tentativa de envio de OTP.
        """
        status = "SUCESSO" if success else "FALHA"
        logger.info(
            f"[WhatsApp OTP] Status: {status} | "
            f"Phone: {phone} | "
            f"Session: {session_id} | "
            f"Erro: {error if error else 'N/A'}"
        )
