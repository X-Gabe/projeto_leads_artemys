# app/utils/user_auto_register.py
import hashlib
from datetime import datetime
from app.db.models import User, db
from sqlalchemy.exc import IntegrityError

def get_or_create_user(phone: str, email: str = None, cpf: str = None) -> tuple:
    """
    Auto-create user on first access via WhatsApp OTP
    
    Args:
        phone: User phone number (e.g., '5511999999999')
        email: Optional email
        cpf: Optional CPF (will be hashed)
    
    Returns:
        Tuple (user, created) - user object and boolean indicating if it was created
    """
    try:
        # Use phone as username for WhatsApp-first access
        username = phone
        
        # Try to find existing user
        user = User.query.filter_by(phone=phone).first()
        
        if user:
            return user, False  # User already exists
        
        # Create new user
        cpf_hash = hashlib.sha256(cpf.encode()).hexdigest() if cpf else None
        
        new_user = User(
            username=username,
            phone=phone,
            email=email,
            cpf_hash=cpf_hash,
            verified_phone_at=datetime.utcnow(),  # Auto-verify via OTP
            created_at=datetime.utcnow()
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        print(f"✅ New user created: {phone}")
        return new_user, True
        
    except IntegrityError as e:
        db.session.rollback()
        print(f"⚠️ Integrity error creating user: {str(e)}")
        # Return existing user if duplicate
        user = User.query.filter_by(phone=phone).first()
        return user, False
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error creating user: {str(e)}")
        raise

def auto_register_on_otp_verify(phone: str, email: str = None) -> User:
    """
    Called after successful OTP verification
    Creates user if doesn't exist
    """
    user, created = get_or_create_user(phone, email)
    if created:
        print(f"🎉 User {phone} registered after OTP verification")
    return user
