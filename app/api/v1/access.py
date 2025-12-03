from flask import Blueprint, request, jsonify
from app import db
from app.models.access_session import AccessSession
from app.services.otp_service import OTPService
from datetime import datetime, timedelta
import re

access_bp = Blueprint('access', __name__, url_prefix='/api/v1/access')


class AccessValidator:
    """Validates user input for access endpoints."""
    
    @staticmethod
    def is_valid_phone(phone):
        """Validate phone number format (E.164)."""
        pattern = r'^\+?55\d{10,11}$'
        cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        return bool(re.match(pattern, cleaned))
    
    @staticmethod
    def is_valid_email(email):
        """Validate email format."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def is_valid_name(name):
        """Validate full name."""
        return len(name.strip()) >= 3 and len(name) <= 150


@access_bp.route('/register', methods=['POST'])
def register():
    """Register a new user and initiate phone OTP verification.
    
    Request JSON:
    {
        "full_name": "John Doe",
        "phone": "+55 11 99999-9999",
        "email": "john@example.com",
        "lgpd_consent": true
    }
    
    Returns:
    {
        "success": true,
        "session_id": 1,
        "message": "Code sent to phone",
        "expires_in": 600
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or not all(k in data for k in ['full_name', 'phone', 'email', 'lgpd_consent']):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        # Validate inputs
        if not AccessValidator.is_valid_name(data['full_name']):
            return jsonify({'success': False, 'error': 'Invalid full name'}), 400
        
        if not AccessValidator.is_valid_phone(data['phone']):
            return jsonify({'success': False, 'error': 'Invalid phone number format'}), 400
        
        if not AccessValidator.is_valid_email(data['email']):
            return jsonify({'success': False, 'error': 'Invalid email format'}), 400
        
        if not data.get('lgpd_consent'):
            return jsonify({'success': False, 'error': 'LGPD consent is required'}), 400
        
        # Clean phone number
        phone = data['phone'].replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        
        # Create new access session
        session = AccessSession(
            full_name=data['full_name'],
            phone=phone,
            email=data['email'].lower(),
            lgpd_consent=True,
            lgpd_consent_timestamp=datetime.utcnow(),
            lgpd_consent_ip=request.remote_addr,
            user_agent=request.headers.get('User-Agent'),
            ip_address=request.remote_addr
        )
        
        db.session.add(session)
        db.session.commit()
        
        # Send phone OTP
        otp_service = OTPService()
        otp_sent = otp_service.send_phone_otp(session.id, phone)
        
        if not otp_sent:
            db.session.delete(session)
            db.session.commit()
            return jsonify({'success': False, 'error': 'Failed to send OTP'}), 500
        
        return jsonify({
            'success': True,
            'session_id': session.id,
            'message': 'Verification code sent to your phone',
            'expires_in': 600,
            'phone_masked': phone[-4:]
        }), 201
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@access_bp.route('/<int:session_id>/verify-phone', methods=['POST'])
def verify_phone(session_id):
    """Verify phone OTP and grant 30-minute internet access.
    
    Request JSON:
    {
        "otp": "123456"
    }
    
    Returns:
    {
        "success": true,
        "message": "Phone verified. Internet access granted for 30 minutes.",
        "internet_expires_at": "2024-01-15T10:30:00"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'otp' not in data:
            return jsonify({'success': False, 'error': 'OTP code required'}), 400
        
        session = AccessSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'error': 'Session not found'}), 404
        
        # Check if already verified
        if session.phone_verified:
            return jsonify({'success': False, 'error': 'Phone already verified'}), 400
        
        # Verify OTP
        otp_service = OTPService()
        is_valid = otp_service.verify_phone_otp(session_id, data['otp'])
        
        if not is_valid:
            session.phone_otp_attempts += 1
            if session.phone_otp_attempts >= 5:
                session.phone_otp_locked_until = datetime.utcnow() + timedelta(minutes=5)
            db.session.commit()
            return jsonify({'success': False, 'error': 'Invalid OTP'}), 400
        
        # Mark phone as verified and grant internet access
        session.phone_verified = True
        session.phone_verified_at = datetime.utcnow()
        session.phone_otp_attempts = 0
        session.grant_internet_access(duration_minutes=30)
        
        return jsonify({
            'success': True,
            'message': 'Phone verified! Internet access granted for 30 minutes.',
            'internet_expires_at': session.internet_expires_at.isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@access_bp.route('/<int:session_id>/renew-request', methods=['POST'])
def renew_request(session_id):
    """Request email OTP for renewal when access expires.
    
    Returns:
    {
        "success": true,
        "message": "Verification code sent to email",
        "expires_in": 600
    }
    """
    try:
        session = AccessSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'error': 'Session not found'}), 404
        
        # Check if phone is verified
        if not session.phone_verified:
            return jsonify({'success': False, 'error': 'Phone verification required first'}), 400
        
        # Send email OTP
        otp_service = OTPService()
        otp_sent = otp_service.send_email_otp(session.id, session.email)
        
        if not otp_sent:
            return jsonify({'success': False, 'error': 'Failed to send OTP to email'}), 500
        
        return jsonify({
            'success': True,
            'message': 'Verification code sent to your email',
            'expires_in': 600
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@access_bp.route('/<int:session_id>/verify-email', methods=['POST'])
def verify_email(session_id):
    """Verify email OTP and renew internet access for another 30 minutes.
    
    Request JSON:
    {
        "otp": "123456"
    }
    
    Returns:
    {
        "success": true,
        "message": "Email verified. Access renewed for 30 minutes.",
        "internet_expires_at": "2024-01-15T11:00:00"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'otp' not in data:
            return jsonify({'success': False, 'error': 'OTP code required'}), 400
        
        session = AccessSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'error': 'Session not found'}), 404
        
        # Verify OTP
        otp_service = OTPService()
        is_valid = otp_service.verify_email_otp(session_id, data['otp'])
        
        if not is_valid:
            session.email_otp_attempts += 1
            if session.email_otp_attempts >= 5:
                session.email_otp_locked_until = datetime.utcnow() + timedelta(minutes=5)
            db.session.commit()
            return jsonify({'success': False, 'error': 'Invalid OTP'}), 400
        
        # Mark email as verified and renew access
        session.email_verified = True
        session.email_verified_at = datetime.utcnow()
        session.email_otp_attempts = 0
        session.renew_internet_access(duration_minutes=30)
        
        return jsonify({
            'success': True,
            'message': 'Email verified! Access renewed for another 30 minutes.',
            'internet_expires_at': session.internet_expires_at.isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@access_bp.route('/<int:session_id>/status', methods=['GET'])
def get_status(session_id):
    """Get current access session status.
    
    Returns:
    {
        "success": true,
        "session": {
            "id": 1,
            "full_name": "John Doe",
            "email": "john@example.com",
            "phone_verified": true,
            "email_verified": true,
            "internet_active": true,
            "internet_expires_at": "2024-01-15T10:30:00",
            "remaining_time": 1234,
            "renewal_count": 3
        }
    }
    """
    try:
        session = AccessSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'error': 'Session not found'}), 404
        
        return jsonify({
            'success': True,
            'session': session.to_dict()
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
