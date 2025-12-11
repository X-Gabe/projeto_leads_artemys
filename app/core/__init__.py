"""Core configuration and utilities for Artemys Leads project"""
from .config import Settings
from app.db.security_manager import SecurityManager

__all__ = ['Settings', 'SecurityManager']


from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_cors import CORS

def create_app(config_object="app.config.ProdConfig"):
    app = Flask(__name__, static_folder='../frontend')
    app.config.from_object(config_object)

    # CORS - restringir para domínios de frontend em produção
    CORS(app, resources={r"/api/*": {"origins": ["https://seu-dominio.com"]}})

    # Rate limiting
    Limiter(
        app,
        key_func=get_remote_address,
        default_limits=[app.config.get("RATE_LIMIT", "100/hour")],
    )

    # registro rotas, blueprints, handlers, logger, sentry...
    from . import routes  # exemplo
    app.register_blueprint(routes.bp)

    # health endpoint
    @app.route("/health")
    def health():
        return {"status": "ok"}, 200

    return app
