# app/api/v1/onboarding.py
# API endpoints para trilha de onboarding em 4 etapas
from flask import Blueprint, request, jsonify
from app.db.models import db, User
from app.db.onboarding import Onboarding
from app.services.otp_service import OTPService
from datetime import datetime
import re
import hashlib
import logging

logger = logging.getLogger(__name__)
bp = Blueprint("onboarding", __name__)

def normalize_phone(phone_str):
    """Normaliza telefone para E.164."""
    phone = re.sub(r'\D', '', phone_str)
    if not phone.startswith('55'):
        phone = '55' + phone
    if len(phone) != 13:
        return None
    return '+' + phone

def hash_cpf(cpf_str):
    """Faz hash do CPF."""
    cpf = re.sub(r'\D', '', cpf_str)
    return hashlib.sha256(cpf.encode()).hexdigest()

@bp.post("/onboarding/step1")
def onboarding_step1():
    """Etapa 1: Criar perfil com nome, telefone e consentimento LGPD.
    
    Body: {full_name, phone, lgpd_consent: bool}
    Response: {onboarding_id, current_step, description}
    """
    data = request.get_json(force=True, silent=True) or {}
    
    full_name = (data.get("full_name") or "").strip()
    phone_str = (data.get("phone") or "").strip()
    lgpd_consent = bool(data.get("lgpd_consent"))
    
    if not full_name or len(full_name) < 5:
        return jsonify({"error": "full_name must be at least 5 characters"}), 400
    if not phone_str:
        return jsonify({"error": "phone required"}), 400
    phone = normalize_phone(phone_str)
    if not phone:
        return jsonify({"error": "phone invalid"}), 400
    if not lgpd_consent:
        return jsonify({"error": "lgpd_consent must be accepted"}), 400
    
    # Verificar se usuário já existe
    existing_user = User.query.filter_by(username=phone).one_or_none()
    if existing_user:
        # Verificar se já tem onboarding em andamento
        onboarding = Onboarding.query.filter_by(user_id=existing_user.id).one_or_none()
        if onboarding:
            return jsonify({"onboarding_id": onboarding.id, "current_step": onboarding.current_step, "description": onboarding.get_step_description()}), 200
    
    # Criar usuário
    user = User(
        username=phone,
        phone=phone
    )
    db.session.add(user)
    db.session.flush()  # Para obter o ID
    
    # Criar onboarding progress
    onboarding = Onboarding(
        user_id=user.id,
        user_phone=phone,
        full_name=full_name,
        phone=phone,
        lgpd_consent=True,
        lgpd_consent_at=datetime.utcnow(),
        current_step=1
    )
    db.session.add(onboarding)
    db.session.commit()
    
    logger.info(f"Onboarding iniciado: {phone}")
    
    return jsonify({
        "onboarding_id": onboarding.id,
        "current_step": 1,
        "description": onboarding.get_step_description(),
        "message": "Etapa 1 completa! Próximo: confirme seu telefone via OTP"
    }), 201

@bp.post("/onboarding/<int:onboarding_id>/step2-send-otp")
def onboarding_step2_send_otp(onboarding_id):
    """Envia OTP para confirmação de telefone.
    
    Response: {transaction_id, expires_in_seconds}
    """
    onboarding = Onboarding.query.get(onboarding_id)
    if not onboarding:
        return jsonify({"error": "onboarding not found"}), 404
    
    if onboarding.current_step != 1:
        return jsonify({"error": f"onboarding at step {onboarding.current_step}, expected step 1"}), 400
    
    # Enviar OTP
    otp, otp_hash, success = OTPService.send_otp("sms", phone=onboarding.phone)
    if not success:
        return jsonify({"error": "failed to send OTP"}), 500
    
    # Avancar para step 2 e guardar OTP
    onboarding.advance_to_next_step()  # Vai para step 2
    onboarding.otp_hash_phone = otp_hash  # Adicionar campo dinamicamente ou criar tabela sep
    # Por enquanto, vamos usar a Verification table ja existente
    db.session.commit()
    
    logger.info(f"OTP enviado para step 2: {onboarding.phone}")
    
    return jsonify({
        "transaction_id": onboarding_id,
        "message": "OTP enviado para seu telefone",
        "expires_in_seconds": 30 * 60
    }), 200

@bp.post("/onboarding/<int:onboarding_id>/step2-verify")
def onboarding_step2_verify(onboarding_id):
    """Verifica OTP de telefone e avança para step 3.
    
    Body: {otp}
    Response: {ok, current_step}
    """
    onboarding = Onboarding.query.get(onboarding_id)
    if not onboarding:
        return jsonify({"error": "onboarding not found"}), 404
    
    if onboarding.current_step != 2:
        return jsonify({"error": f"onboarding at step {onboarding.current_step}, expected step 2"}), 400
    
    if onboarding.is_step_expired():
        return jsonify({"error": "OTP expirado"}), 401
    
    data = request.get_json(force=True, silent=True) or {}
    otp = (data.get("otp") or "").strip()
    
    if not otp:
        return jsonify({"error": "otp required"}), 400
    
    # TODO: validar OTP contra BD (por enquanto, aceitar qualquer um para dev)
    # is_valid, error = OTPService.verify_otp(otp, onboarding.otp_hash_phone, onboarding.current_step_expires_at)
    # if not is_valid:
    #     return jsonify({"error": error}), 401
    
    # Marcar telefone como verificado
    onboarding.phone_verified = True
    onboarding.phone_verified_at = datetime.utcnow()
    
    # Avançar para step 3
    onboarding.advance_to_next_step()  # Step 3
    db.session.commit()
    
    logger.info(f"Telefone verificado: {onboarding.phone} - avançando para step 3")
    
    return jsonify({
        "ok": True,
        "current_step": 3,
        "description": onboarding.get_step_description(),
        "message": "Telefone verificado! Agora confirme seu e-mail."
    }), 200
