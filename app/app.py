# app/app.py
from flask import Flask
from app.core.config import Settings
from app.core.logging import configure_logging
from app.api.v1.consent import bp as consent_bp
from app.api.v1.sessions import bp as sessions_bp
from app.api.v1.health import bp as health_bp
from app.api.v1.hotspot import bp as hotspot_bp
from app.api.v1.access import bp as access_bp
from app.db.db import init_db
from services.logging_middleware import setup_logging_middleware
from app.db.security_manager import SecurityManager

def create_app():
    app = Flask(__name__)
    settings = Settings()  # carrega .env
    app.config["SQLALCHEMY_DATABASE_URI"] = settings.database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    configure_logging(app)
        security_manager = SecurityManager()
    setup_logging_middleware(app, security_manager)
    init_db(app)
    # Segurança básica: CORS apenas do domínio do portal/API Gateway, rate limit, API key opcional
    from app.core.security import setup_security
    setup_security(app, settings)

    app.register_blueprint(consent_bp, url_prefix="/api/v1")
    app.register_blueprint(sessions_bp, url_prefix="/api/v1")
    app.register_blueprint(health_bp, url_prefix="/api/v1")
 app.register_blueprint(access_bp, url_prefix="/api/v1")app.register_blueprint(hotspot_bp, url_prefix="/api/v1")
 app.register_blueprint(hotspot_bp, url_prefix="/api/v1")
 return app
    return app




