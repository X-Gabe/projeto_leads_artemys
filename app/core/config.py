"""Configuration management with Pydantic validation"""
import os
from pydantic_settings import BaseSettings
from pydantic import validator

class Settings(BaseSettings):
    """Application settings with environment validation"""
    
    # Database
    DATABASE_URL: str = os.getenv('DATABASE_URL', 'mysql://user:pass@localhost/artemys')
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    
    # JWT/Security
    SECRET_KEY: str = os.getenv('SECRET_KEY', 'your-secret-key-change-in-prod')
    JWT_ALGORITHM: str = 'HS256'
    JWT_EXPIRATION_HOURS: int = 24
    ADMIN_TOKEN_HEADER: str = 'X-Admin-Token'
    
    # Rate Limiting
    RATELIMIT_ENABLED: bool = True
    RATELIMIT_OTP: str = '5/minute'
    RATELIMIT_REGISTER: str = '10/hour'
    
    # Twilio (SMS)
    TWILIO_ACCOUNT_SID: str = os.getenv('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN: str = os.getenv('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE: str = os.getenv('TWILIO_PHONE', '+1234567890')
    
    # Email (SendGrid)
    SENDGRID_API_KEY: str = os.getenv('SENDGRID_API_KEY', '')
    SENDGRID_FROM_EMAIL: str = os.getenv('SENDGRID_FROM_EMAIL', 'noreply@artemys.com')
    
    # AWS
    AWS_REGION: str = os.getenv('AWS_REGION', 'us-east-1')
    
    # OTP
    OTP_EXPIRATION_MINUTES: int = 5
    OTP_LENGTH: int = 6
    
    # CORS
    CORS_ORIGINS: list = ['http://localhost:5000', 'https://your-domain.com']
    
    class Config:
        env_file = '.env'
        case_sensitive = True
        extra = 'ignore'
    
    @validator('SECRET_KEY')
    def validate_secret_key(cls, v):
        if len(v) < 32:
            raise ValueError('SECRET_KEY must be at least 32 characters')
        return v

# Instance global de settings
settings = Settings()
