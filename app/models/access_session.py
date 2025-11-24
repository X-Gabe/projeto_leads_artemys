from app import db
from datetime import datetime, timedelta
from sqlalchemy.dialects.mysql import JSON


class AccessSession(db.Model):
    """Model for managing user Wi-Fi access sessions.
    
    Represents a user's current internet access grant with phone and email
    verification states. Each session expires after 30 minutes and can be
    renewed indefinitely through email verification.
    """
    
    __tablename__ = 'access_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # User Information
    full_name = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(20), nullable=False, index=True)
    email = db.Column(db.String(120), nullable=False, index=True)
    
    # Verification Status
    phone_verified = db.Column(db.Boolean, default=False)
    phone_verified_at = db.Column(db.DateTime)
    email_verified = db.Column(db.Boolean, default=False)
    email_verified_at = db.Column(db.DateTime)
    
    # LGPD Consent
    lgpd_consent = db.Column(db.Boolean, default=False)
    lgpd_consent_timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    lgpd_consent_ip = db.Column(db.String(45))  # Support IPv4 and IPv6
    
    # Internet Access Control
    internet_active = db.Column(db.Boolean, default=False)
    internet_expires_at = db.Column(db.DateTime)
    access_granted_at = db.Column(db.DateTime)
        mac_address = db.Column(db.String(17), nullable=True)
    access_token = db.Column(db.String(255), nullable=True)
    internet_access_granted_at = db.Column(db.DateTime, nullable=True)
    
    # OTP Management
    phone_otp_attempts = db.Column(db.Integer, default=0)
    email_otp_attempts = db.Column(db.Integer, default=0)
    phone_otp_locked_until = db.Column(db.DateTime)
    email_otp_locked_until = db.Column(db.DateTime)
        otp_code_hash = db.Column(db.String(255), nullable=True)
    otp_expires_at = db.Column(db.DateTime, nullable=True)
    otp_attempts = db.Column(db.Integer, default=0)
    otp_locked_until = db.Column(db.DateTime, nullable=True)
    
    # Renewal Tracking
    renewal_count = db.Column(db.Integer, default=0)
    last_renewal_at = db.Column(db.DateTime)
    
    # Session Metadata
    user_agent = db.Column(db.String(255))
    ip_address = db.Column(db.String(45))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Additional Metadata
    metadata = db.Column(JSON, default={})
    
    def __repr__(self):
        return f'<AccessSession {self.id}: {self.email}>'
    
    def is_phone_otp_locked(self):
        """Check if phone OTP attempts are locked due to max failures."""
        if not self.phone_otp_locked_until:
            return False
        if datetime.utcnow() > self.phone_otp_locked_until:
            self.phone_otp_locked_until = None
            db.session.commit()
            return False
        return True
    
    def is_email_otp_locked(self):
        """Check if email OTP attempts are locked due to max failures."""
        if not self.email_otp_locked_until:
            return False
        if datetime.utcnow() > self.email_otp_locked_until:
            self.email_otp_locked_until = None
            db.session.commit()
            return False
        return True
    
    def is_internet_expired(self):
        """Check if internet access has expired."""
        if not self.internet_active or not self.internet_expires_at:
            return True
        return datetime.utcnow() > self.internet_expires_at
    
    def get_remaining_time(self):
        """Get remaining internet access time in seconds."""
        if self.is_internet_expired():
            return 0
        remaining = (self.internet_expires_at - datetime.utcnow()).total_seconds()
        return max(0, int(remaining))
    
    def grant_internet_access(self, duration_minutes=30):
        """Grant internet access for specified duration (default 30 minutes)."""
        self.internet_active = True
        self.internet_expires_at = datetime.utcnow() + timedelta(minutes=duration_minutes)
        self.access_granted_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        db.session.commit()
    
    def revoke_internet_access(self):
        """Revoke internet access."""
        self.internet_active = False
        self.updated_at = datetime.utcnow()
        db.session.commit()
    
    def renew_internet_access(self, duration_minutes=30):
        """Renew internet access for another session."""
        self.renewal_count += 1
        self.last_renewal_at = datetime.utcnow()
        self.grant_internet_access(duration_minutes)
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'full_name': self.full_name,
            'email': self.email,
            'phone': self.phone,
            'phone_verified': self.phone_verified,
            'email_verified': self.email_verified,
            'internet_active': self.internet_active,
            'internet_expires_at': self.internet_expires_at.isoformat() if self.internet_expires_at else None,
            'remaining_time': self.get_remaining_time(),
            'renewal_count': self.renewal_count,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
