# app/api/v1/hotspot.py
from flask import Blueprint, request, jsonify
from app import db
from app.models.access_session import AccessSession
from app.services.otp_service import OTPService
from app.services.whatsapp_service import WhatsAppService, WhatsAppLogger
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

hotspot_bp = Blueprint('hotspot', __name__, url_prefix='/api/v1/hotspot')


class HotspotValidator:
    """Validators for hotspot endpoints."""
    
    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        """Validate phone number format (E.164)."""
        import re
        pattern = r'^\+?55\d{10,11}$'
        cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        return bool(re.match(pattern, cleaned))
    
    @staticmethod
    def normalize_phone(phone: str) -> str:
        """Normalize phone number."""
        return phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')


@hotspot_bp.route('/request-otp', methods=['POST'])
def request_otp():
    """
    Request OTP via WhatsApp for hotspot authentication.
    
    This endpoint is used by the captive portal to:
    1. Receive phone number from user
    2. Generate OTP
    3. Send OTP via WhatsApp using iAxei API
    4. Create session for authentication tracking
    
    Request JSON:
    {
        "phone_number": "+55 11 99999-9999",
        "mac_address": "aa:bb:cc:dd:ee:ff",
        "ip_address": "192.168.89.100"
    }
    
    Response (200):
    {
        "success": true,
        "message": "OTP enviado para WhatsApp",
        "session_id": 1,
        "expires_in": 600,
        "phone_masked": "***99999"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'JSON body required'
            }), 400
        
        phone_number = data.get('phone_number')
        mac_address = data.get('mac_address')
        ip_address = data.get('ip_address', request.remote_addr)
        
        # Validate phone
        if not phone_number:
            return jsonify({
                'success': False,
                'error': 'phone_number required'
            }), 400
        
        if not HotspotValidator.is_valid_phone(phone_number):
            return jsonify({
                'success': False,
                'error': 'Invalid phone number format'
            }), 400
        
        phone_normalized = HotspotValidator.normalize_phone(phone_number)
        
        # Generate OTP
        otp_service = OTPService()
        otp_code = otp_service.generate_otp()
        otp_hash = otp_service.hash_otp(otp_code)
        otp_expires_at = datetime.utcnow() + timedelta(minutes=OTPService.OTP_EXPIRY_MINUTES)
        
        # Create access session for hotspot
        session = AccessSession(
            phone=phone_normalized,
            ip_address=ip_address,
            mac_address=mac_address,
            otp_code_hash=otp_hash,
            otp_expires_at=otp_expires_at,
            user_agent=request.headers.get('User-Agent')
        )
        
        db.session.add(session)
        db.session.commit()
        
        # Send OTP via WhatsApp
        try:
            whatsapp_service = WhatsAppService()
            success, error_msg = whatsapp_service.send_hotspot_auth_otp(
                phone_number,
                otp_code
            )
            
            # Log the attempt
            WhatsAppLogger.log_otp_sent(
                phone_number,
                session.id,
                success,
                error_msg
            )
            
            if not success:
                db.session.delete(session)
                db.session.commit()
                logger.error(f"Failed to send OTP to {phone_number}: {error_msg}")
                return jsonify({
                    'success': False,
                    'error': error_msg or 'Falha ao enviar OTP'
                }), 500
            
            logger.info(f"OTP sent successfully to {phone_normalized}. Session: {session.id}")
            
            return jsonify({
                'success': True,
                'message': 'Código de verificação enviado via WhatsApp',
                'session_id': session.id,
                'expires_in': OTPService.OTP_EXPIRY_MINUTES * 60,
                'phone_masked': f"***{phone_normalized[-4:]}"
            }), 200
        
        except Exception as e:
            db.session.delete(session)
            db.session.commit()
            logger.error(f"Error in WhatsApp service: {str(e)}")
            return jsonify({
                'success': False,
                'error': 'Erro ao conectar com serviço de mensagens'
            }), 500
    
    except Exception as e:
        logger.error(f"Error in request_otp: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@hotspot_bp.route('/<int:session_id>/verify-otp', methods=['POST'])
def verify_otp(session_id):
    """
    Verify OTP and grant WiFi access.
    
    Request JSON:
    {
        "otp": "123456"
    }
    
    Response (200):
    {
        "success": true,
        "message": "WiFi access granted for 30 minutes",
        "access_token": "eyJhbGc...",
        "expires_at": "2025-11-24T04:00:00",
        "internet_expires_in": 1800
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'otp' not in data:
            return jsonify({
                'success': False,
                'error': 'OTP code required'
            }), 400
        
        session = AccessSession.query.get(session_id)
        if not session:
            return jsonify({
                'success': False,
                'error': 'Session not found'
            }), 404
        
        # Check if already verified
        if session.phone_verified:
            return jsonify({
                'success': False,
                'error': 'Phone already verified'
            }), 400
        
        # Verify OTP
        otp_service = OTPService()
        is_valid, error_msg = otp_service.verify_otp(
            data['otp'],
            session.otp_code_hash,
            session.otp_expires_at
        )
        
        if not is_valid:
            session.otp_attempts = session.otp_attempts + 1 if session.otp_attempts else 1
            
            # Lock after 5 attempts
            if session.otp_attempts >= OTPService.MAX_ATTEMPTS:
                session.otp_locked_until = datetime.utcnow() + timedelta(minutes=5)
                db.session.commit()
                return jsonify({
                    'success': False,
                    'error': 'Too many attempts. Try again in 5 minutes.',
                    'attempts_remaining': 0
                }), 429
            
            db.session.commit()
            return jsonify({
                'success': False,
                'error': error_msg or 'Invalid OTP',
                'attempts_remaining': OTPService.MAX_ATTEMPTS - session.otp_attempts
            }), 401
        
        # OTP is valid - grant internet access
        session.phone_verified = True
        session.phone_verified_at = datetime.utcnow()
        session.otp_attempts = 0
        
        # Grant 30 minutes of WiFi access
        access_duration_minutes = 30
        session.internet_access_granted_at = datetime.utcnow()
        session.internet_expires_at = datetime.utcnow() + timedelta(minutes=access_duration_minutes)
        session.internet_access_active = True
        
        # Generate access token (could use JWT)
        import secrets
        access_token = secrets.token_urlsafe(32)
        session.access_token = access_token
        
        db.session.commit()
        
        logger.info(f"WiFi access granted to {session.phone}. Session: {session.id}")
        
        return jsonify({
            'success': True,
            'message': f'Acesso à internet concedido por {access_duration_minutes} minutos',
            'access_token': access_token,
            'expires_at': session.internet_expires_at.isoformat(),
            'internet_expires_in': access_duration_minutes * 60
        }), 200
    
    except Exception as e:
        logger.error(f"Error in verify_otp: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@hotspot_bp.route('/status/<token>', methods=['GET'])
def check_status(token):
    """
    Check current WiFi access status.
    
    Response (200):
    {
        "success": true,
        "authenticated": true,
        "internet_active": true,
        "expires_at": "2025-11-24T04:00:00",
        "time_remaining": 1200
    }
    """
    try:
        session = AccessSession.query.filter_by(access_token=token).first()
        
        if not session:
            return jsonify({
                'success': False,
                'authenticated': False,
                'error': 'Invalid or expired token'
            }), 401
        
        # Check if internet access expired
        if session.internet_expires_at and datetime.utcnow() > session.internet_expires_at:
            session.internet_access_active = False
            db.session.commit()
        
        time_remaining = 0
        if session.internet_access_active and session.internet_expires_at:
            remaining = session.internet_expires_at - datetime.utcnow()
            time_remaining = max(0, int(remaining.total_seconds()))
        
        return jsonify({
            'success': True,
            'authenticated': session.phone_verified,
            'internet_active': session.internet_access_active,
            'expires_at': session.internet_expires_at.isoformat() if session.internet_expires_at else None,
            'time_remaining': time_remaining,
            'phone_masked': f"***{session.phone[-4:]}"
        }), 200
    
    except Exception as e:
        logger.error(f"Error in check_status: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
