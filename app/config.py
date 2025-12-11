import os

class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    OTP_TTL = int(os.getenv("OTP_TTL", 300))
    RATE_LIMIT = os.getenv("RATE_LIMIT", "100/hour")
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    JSON_SORT_KEYS = False

class ProdConfig(BaseConfig):
    DEBUG = False
    TESTING = False
    PREFERRED_URL_SCHEME = "https"
