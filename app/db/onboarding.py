# app/db/onboarding.py
# Modelo para trilha de onboarding com 4 etapas sequenciais
from app.db.models import db
from datetime import datetime, timedelta
from enum import Enum

class OnboardingStep(Enum):
    """Etapas da trilha de onboarding."""
    STEP_1_PROFILE = 1  # Nome completo + telefone + LGPD consent
    STEP_2_OTP_PHONE = 2  # Confirmação de telefone via OTP (30 min)
    STEP_3_EMAIL = 3  # Confirmação de e-mail via OTP (30 min)
    STEP_4_CPF = 4  # Confirmação de CPF via OTP (30 min)
    COMPLETED = 5  # Onboarding completo

class Onboarding(db.Model):
    """Rastreamento de progresso de onboarding por usuário."""
    __tablename__ = 'onboarding_progress'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    
    # Identificação do usuário
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False, index=True)
    user_phone = db.Column(db.String(20), nullable=False)  # Chave de referéncia
    
    # Dados do onboarding
    full_name = db.Column(db.String(190))
    email = db.Column(db.String(190))
    cpf = db.Column(db.String(255))  # hash
    phone = db.Column(db.String(20), nullable=False)
    
    # Etapa atual
    current_step = db.Column(db.Integer, default=1, nullable=False)  # 1-5
    current_step_started_at = db.Column(db.DateTime, default=datetime.utcnow)
    current_step_expires_at = db.Column(db.DateTime)  # Para OTP com timeout
    
    # Estados de verificação
    lgpd_consent = db.Column(db.Boolean, default=False)
    lgpd_consent_at = db.Column(db.DateTime)
    phone_verified = db.Column(db.Boolean, default=False)
    phone_verified_at = db.Column(db.DateTime)
    email_verified = db.Column(db.Boolean, default=False)
    email_verified_at = db.Column(db.DateTime)
    cpf_verified = db.Column(db.Boolean, default=False)
    cpf_verified_at = db.Column(db.DateTime)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Índices para queries rápidas
    __table_args__ = (
        db.Index('idx_onboarding_user_id', 'user_id'),
        db.Index('idx_onboarding_current_step', 'current_step'),
        db.Index('idx_onboarding_completed_at', 'completed_at'),
    )
    
    def is_step_expired(self):
        """Verifica se a etapa atual expirou (para OTP com timeout)."""
        if not self.current_step_expires_at:
            return False
        return datetime.utcnow() > self.current_step_expires_at
    
    def advance_to_next_step(self):
        """Avança para a próxima etapa."""
        if self.current_step < 5:
            self.current_step += 1
            self.current_step_started_at = datetime.utcnow()
            # Etapas 2, 3, 4 tém timeout de 30 min
            if self.current_step in [2, 3, 4]:
                self.current_step_expires_at = datetime.utcnow() + timedelta(minutes=30)
            else:
                self.current_step_expires_at = None
            
            if self.current_step == 5:  # Completed
                self.completed_at = datetime.utcnow()
    
    def get_step_description(self):
        """Retorna descrição da etapa atual."""
        descriptions = {
            1: "Crie sua conta: nome completo, telefone e concorde com LGPD",
            2: "Confirme seu telefone via OTP (válido por 30 minutos)",
            3: "Confirme seu e-mail via OTP (válido por 30 minutos)",
            4: "Confirme seu CPF via OTP (válido por 30 minutos)",
            5: "Parabéns! Seu cadastro está completo!"
        }
        return descriptions.get(self.current_step, "Etapa desconhecida")
