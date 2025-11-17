# app/db/models.py
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    username = db.Column(db.String(190), unique=True, nullable=False, index=True)
    email = db.Column(db.String(190))
    phone = db.Column(db.String(20))
    cpf_hash = db.Column(db.String(255))
    verified_email_at = db.Column(db.DateTime)
    verified_phone_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    consents = db.relationship('Consent', backref='user', lazy=True)
    sessions = db.relationship('Session', backref='user', lazy=True)

class Consent(db.Model):
    __tablename__ = 'consents'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_username = db.Column(db.String(190), db.ForeignKey('users.username'), nullable=False)
    consent_marketing = db.Column(db.Boolean, default=False)
    source = db.Column(db.String(50), default='hotspot')
    captured_at = db.Column(db.DateTime, nullable=False)
    ip = db.Column(db.String(45))
    user_agent = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.Index('idx_consents_captured_at', 'captured_at'),
    )

class Session(db.Model):
    __tablename__ = 'sessions'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    session_id = db.Column(db.String(190), unique=True, nullable=False, index=True)
    user_username = db.Column(db.String(190), db.ForeignKey('users.username'), nullable=False)
    ip = db.Column(db.String(45))
    mac = db.Column(db.String(32))
    profile = db.Column(db.String(100))
    ts_login = db.Column(db.DateTime, nullable=False)
    ts_logout = db.Column(db.DateTime)
    bytes_in = db.Column(db.BigInteger, default=0)
    bytes_out = db.Column(db.BigInteger, default=0)
    uptime_sec = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.Index('idx_sessions_login', 'ts_login'),
    )

class Verification(db.Model):
    __tablename__ = 'verifications'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    transaction_id = db.Column(db.String(190), unique=True, nullable=False, index=True)
    cpf = db.Column(db.String(255), nullable=False)  # hash
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(190))
    otp_hash = db.Column(db.String(255), nullable=False)
    channel = db.Column(db.String(50), nullable=False)  # 'sms' ou 'email'
    expires_at = db.Column(db.DateTime, nullable=False)
    attempts = db.Column(db.Integer, default=0)
    verified_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.Index('idx_verifications_expires_at', 'expires_at'),
    )
