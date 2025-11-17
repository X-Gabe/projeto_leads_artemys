# app/api/v1/identity.py
from flask import Blueprint, request, jsonify
from app.db.models import db, User, Verification
from app.services.otp_service import OTPService
from datetime import datetime, timedelta
import re
import hashlib
import logging

logger = logging.getLogger(__name__)

bp = Blueprint("identity", __name__)

def validate_cpf(cpf_str):
    """Valida CPF com dígitos verificadores."""
    cpf = re.sub(r'\D', '', cpf_str)
    if len(cpf) != 11 or len(set(cpf)) == 1:
        return False
    
    # Cálculo do primeiro dígito verificador
    s = sum(int(cpf[i]) * (10 - i) for i in range(9))
    d1 = 11 - (s % 11)
    d1 = 0 if d1 > 9 else d1
    
    if int(cpf[9]) != d1:
        return False
    
    # Cálculo do segundo dígito verificador
    s = sum(int(cpf[i]) * (11 - i) for i in range(10))
    d2 = 11 - (s % 11)
    d2 = 0 if d2 > 9 else d2
    
    return int(cpf[10]) == d2

def normalize_phone(phone_str):
    """Normaliza número de telefone para E.164."""
    phone = re.sub(r'\D', '', phone_str)
    if not phone.startswith('55'):
        phone = '55' + phone
    if len(phone) != 13:
        return None
    return '+' + phone

def hash_cpf(cpf_str):
    """Faz hash do CPF para armazenamento seguro."""
    cpf = re.sub(r'\D', '', cpf_str)
    return hashlib.sha256(cpf.encode()).hexdigest()

@bp.post("/identity/start")
def start_identity_verification():
    """Inicia verificação de identidade com OTP.
    
    Body: {cpf, phone, email?}
    Response: {transaction_id, message}
    """
    data = request.get_json(force=True, silent=True) or {}
    
    cpf_str = (data.get("cpf") or "").strip()
    phone_str = (data.get("phone") or "").strip()
    email = (data.get("email") or "").strip() or None
    
    # Validação
    if not cpf_str:
        return jsonify({"error": "cpf required"}), 400
    if not validate_cpf(cpf_str):
        return jsonify({"error": "cpf invalid"}), 400
    
    if not phone_str:
        return jsonify({"error": "phone required"}), 400
    phone = normalize_phone(phone_str)
    if not phone:
        return jsonify({"error": "phone invalid (use E.164 format or DDD+number)"}), 400
    
    # Prioridade: SMS como canal principal
    channel = "sms"
    otp, otp_hash, success = OTPService.send_otp(channel, phone=phone)
    
    if not success:
        return jsonify({"error": "failed to send OTP"}), 500
    
    # Criar entrada de verificação
    transaction_id = OTPService.generate_transaction_id()
    expires_at = datetime.utcnow() + timedelta(minutes=OTPService.OTP_EXPIRY_MINUTES)
    
    verification = Verification(
        transaction_id=transaction_id,
        cpf=hash_cpf(cpf_str),
        phone=phone,
        email=email,
        otp_hash=otp_hash,
        channel=channel,
        expires_at=expires_at
    )
    
    db.session.add(verification)
    db.session.commit()
    
    logger.info(f"OTP iniciado para {phone} (txn: {transaction_id})")
    
    return jsonify({
        "transaction_id": transaction_id,
        "message": f"OTP enviado para {phone}",
        "expires_in_seconds": OTPService.OTP_EXPIRY_MINUTES * 60
    }), 201

@bp.post("/identity/verify")
def verify_identity():
    """Valida OTP e confirma identidade.
    
    Body: {transaction_id, otp}
    Response: {ok, user_id, message}
    """
    data = request.get_json(force=True, silent=True) or {}
    
    transaction_id = (data.get("transaction_id") or "").strip()
    otp = (data.get("otp") or "").strip()
    
    if not transaction_id or not otp:
        return jsonify({"error": "transaction_id and otp required"}), 400
    
    # Localizar verificação
    verification = Verification.query.filter_by(transaction_id=transaction_id).one_or_none()
    if not verification:
        return jsonify({"error": "transaction not found"}), 404
    
    # Verificar tentativas
    if verification.attempts >= OTPService.MAX_ATTEMPTS:
        return jsonify({"error": "max attempts exceeded"}), 429
    
    verification.attempts += 1
    
    # Validar OTP
    is_valid, error_msg = OTPService.verify_otp(otp, verification.otp_hash, verification.expires_at)
    if not is_valid:
        db.session.commit()  # Atualizar tentativas
        return jsonify({"error": error_msg}), 401
    
    # Marcar como verificado
    verification.verified_at = datetime.utcnow()
    
    # Criar ou atualizar usuário
    user = User.query.filter_by(username=verification.phone).one_or_none()
    if not user:
        user = User(
            username=verification.phone,
            phone=verification.phone,
            email=verification.email,
            cpf_hash=verification.cpf,
            verified_phone_at=datetime.utcnow()
        )
        db.session.add(user)
    else:
        user.verified_phone_at = datetime.utcnow()
        if verification.email and not user.email:
            user.email = verification.email
    
    db.session.commit()
    
    logger.info(f"Identidade verificada: {verification.phone}")
    
    return jsonify({
        "ok": True,
        "username": user.username,
        "message": "Identidade verificada com sucesso"
    }), 200
