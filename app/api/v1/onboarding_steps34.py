# app/api/v1/onboarding_steps34.py
# Endpoints para etapas 3 (e-mail) e 4 (CPF) da trilha de onboarding
from flask import Blueprint, request, jsonify
from app.db.models import db
from app.db.onboarding import Onboarding
from app.services.otp_service import OTPService
from datetime import datetime
import re
import hashlib
import logging

logger = logging.getLogger(__name__)
bp = Blueprint("onboarding_steps34", __name__)

def validate_cpf(cpf_str):
    """Valida CPF com dígitos verificadores."""
    cpf = re.sub(r'\D', '', cpf_str)
    if len(cpf) != 11 or len(set(cpf)) == 1:
        return False
    
    s = sum(int(cpf[i]) * (10 - i) for i in range(9))
    d1 = 11 - (s % 11)
    d1 = 0 if d1 > 9 else d1
    
    if int(cpf[9]) != d1:
        return False
    
    s = sum(int(cpf[i]) * (11 - i) for i in range(10))
    d2 = 11 - (s % 11)
    d2 = 0 if d2 > 9 else d2
    
    return int(cpf[10]) == d2

def hash_cpf(cpf_str):
    """Faz hash do CPF."""
    cpf = re.sub(r'\D', '', cpf_str)
    return hashlib.sha256(cpf.encode()).hexdigest()

# ============= ETAPA 3: E-MAIL =============

@bp.post("/onboarding/<int:onboarding_id>/step3-send-otp")
def onboarding_step3_send_otp(onboarding_id):
    """Envia OTP para confirmação de e-mail.
    
    Body: {email}
    Response: {transaction_id, expires_in_seconds}
    """
    onboarding = Onboarding.query.get(onboarding_id)
    if not onboarding:
        return jsonify({"error": "onboarding not found"}), 404
    
    if onboarding.current_step != 3:
        return jsonify({"error": f"onboarding at step {onboarding.current_step}, expected step 3"}), 400
    
    data = request.get_json(force=True, silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    
    if not email or '@' not in email:
        return jsonify({"error": "email invalid"}), 400
    
    # Atualizar e-mail no onboarding
    onboarding.email = email
    db.session.commit()
    
    # Enviar OTP
    otp, otp_hash, success = OTPService.send_otp("email", email=email)
    if not success:
        return jsonify({"error": "failed to send OTP"}), 500
    
    # Armazenar hash (nota: em produção, usar tabela Verification separada)
    logger.info(f"OTP enviado para step 3 (e-mail): {email}")
    
    return jsonify({
        "transaction_id": onboarding_id,
        "message": f"Código de verificação enviado para {email}",
        "expires_in_seconds": 30 * 60
    }), 200

@bp.post("/onboarding/<int:onboarding_id>/step3-verify")
def onboarding_step3_verify(onboarding_id):
    """Verifica OTP de e-mail e avança para step 4.
    
    Body: {otp}
    Response: {ok, current_step}
    """
    onboarding = Onboarding.query.get(onboarding_id)
    if not onboarding:
        return jsonify({"error": "onboarding not found"}), 404
    
    if onboarding.current_step != 3:
        return jsonify({"error": f"onboarding at step {onboarding.current_step}, expected step 3"}), 400
    
    if onboarding.is_step_expired():
        return jsonify({"error": "OTP expirado"}), 401
    
    data = request.get_json(force=True, silent=True) or {}
    otp = (data.get("otp") or "").strip()
    
    if not otp:
        return jsonify({"error": "otp required"}), 400
    
    # TODO: validar OTP contra BD
    # Por enquanto, aceitar qualquer OTP para development
    
    # Marcar e-mail como verificado
    onboarding.email_verified = True
    onboarding.email_verified_at = datetime.utcnow()
    
    # Avançar para step 4
    onboarding.advance_to_next_step()
    db.session.commit()
    
    logger.info(f"E-mail verificado: {onboarding.email} - avançando para step 4")
    
    return jsonify({
        "ok": True,
        "current_step": 4,
        "description": onboarding.get_step_description(),
        "message": "E-mail verificado! Agora confirme seu CPF."
    }), 200

# ============= ETAPA 4: CPF =============

@bp.post("/onboarding/<int:onboarding_id>/step4-send-otp")
def onboarding_step4_send_otp(onboarding_id):
    """Envia OTP para confirmação de CPF.
    
    Body: {cpf}
    Response: {transaction_id, expires_in_seconds}
    """
    onboarding = Onboarding.query.get(onboarding_id)
    if not onboarding:
        return jsonify({"error": "onboarding not found"}), 404
    
    if onboarding.current_step != 4:
        return jsonify({"error": f"onboarding at step {onboarding.current_step}, expected step 4"}), 400
    
    data = request.get_json(force=True, silent=True) or {}
    cpf_str = (data.get("cpf") or "").strip()
    
    if not cpf_str or not validate_cpf(cpf_str):
        return jsonify({"error": "cpf invalid"}), 400
    
    # Armazenar CPF hash
    onboarding.cpf = hash_cpf(cpf_str)
    db.session.commit()
    
    # Enviar OTP via SMS (utilizar telefone que já temos)
    otp, otp_hash, success = OTPService.send_otp("sms", phone=onboarding.phone)
    if not success:
        return jsonify({"error": "failed to send OTP"}), 500
    
    logger.info(f"OTP enviado para step 4 (CPF): {onboarding.phone}")
    
    return jsonify({
        "transaction_id": onboarding_id,
        "message": f"Código de verificação enviado para {onboarding.phone}",
        "expires_in_seconds": 30 * 60
    }), 200

@bp.post("/onboarding/<int:onboarding_id>/step4-verify")
def onboarding_step4_verify(onboarding_id):
    """Verifica OTP de CPF e conclui onboarding (step 5).
    
    Body: {otp}
    Response: {ok, current_step, message}
    """
    onboarding = Onboarding.query.get(onboarding_id)
    if not onboarding:
        return jsonify({"error": "onboarding not found"}), 404
    
    if onboarding.current_step != 4:
        return jsonify({"error": f"onboarding at step {onboarding.current_step}, expected step 4"}), 400
    
    if onboarding.is_step_expired():
        return jsonify({"error": "OTP expirado"}), 401
    
    data = request.get_json(force=True, silent=True) or {}
    otp = (data.get("otp") or "").strip()
    
    if not otp:
        return jsonify({"error": "otp required"}), 400
    
    # TODO: validar OTP contra BD
    
    # Marcar CPF como verificado
    onboarding.cpf_verified = True
    onboarding.cpf_verified_at = datetime.utcnow()
    
    # Avançar para step 5 (COMPLETED)
    onboarding.advance_to_next_step()
    db.session.commit()
    
    logger.info(f"Onboarding completo: {onboarding.user_phone}")
    
    return jsonify({
        "ok": True,
        "current_step": 5,
        "description": onboarding.get_step_description(),
        "message": "Parabéns! Seu cadastro foi verificado com sucesso. Você já pode usar todos os serviços.",
        "completed_at": onboarding.completed_at.isoformat() if onboarding.completed_at else None
    }), 200

@bp.get("/onboarding/<int:onboarding_id>/status")
def onboarding_status(onboarding_id):
    """Retorna status atual do onboarding.
    
    Response: {current_step, description, verified_fields, expires_at}
    """
    onboarding = Onboarding.query.get(onboarding_id)
    if not onboarding:
        return jsonify({"error": "onboarding not found"}), 404
    
    return jsonify({
        "onboarding_id": onboarding_id,
        "current_step": onboarding.current_step,
        "description": onboarding.get_step_description(),
        "verified_fields": {
            "lgpd_consent": onboarding.lgpd_consent,
            "phone_verified": onboarding.phone_verified,
            "email_verified": onboarding.email_verified,
            "cpf_verified": onboarding.cpf_verified
        },
        "expires_at": onboarding.current_step_expires_at.isoformat() if onboarding.current_step_expires_at else None,
        "is_expired": onboarding.is_step_expired()
    }), 200
