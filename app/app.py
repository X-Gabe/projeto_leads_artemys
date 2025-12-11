import os
from flask import Flask
from app.core.config import Settings
from app.core.logging import configure_logging
# Importação dos Blueprints
from app.api.v1.health import bp as health_bp
from app.api.v1.hotspot import hotspot_bp
from app.api.v1.access import access_bp 
from app.db.db import init_db
from app.services.logging_middleware import setup_logging_middleware
from app.db.security_manager import SecurityManager

def create_app():
    # Pega o diretório atual (app/) e sobe um nível para encontrar frontend/
    # Isso garante que o Flask encontre os arquivos HTML/JS/CSS corretamente
    frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../frontend'))
    
    # Configura o Flask para servir arquivos estáticos dessa pasta na raiz
    app = Flask(__name__, static_folder=frontend_dir, static_url_path='')

    settings = Settings()  # Carrega variáveis do .env
    
    # Configuração do Banco de Dados
    app.config["SQLALCHEMY_DATABASE_URI"] = settings.DATABASE_URL
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    configure_logging(app)
    
    # Inicializa gerenciadores de segurança e banco
    security_manager = SecurityManager()
    setup_logging_middleware(app)
    init_db(app)
    
    # Segurança básica (Headers, CORS, etc)
    from app.core.security import setup_security
    setup_security(app, settings)

    # Registro de Blueprints
    # O prefixo /api/v1 é definido aqui. 
    # Os blueprints não devem ter /api/v1 em seus arquivos individuais para evitar duplicação.
    app.register_blueprint(health_bp, url_prefix="/api/v1")
    app.register_blueprint(access_bp, url_prefix="/api/v1")
    app.register_blueprint(hotspot_bp, url_prefix="/api/v1")
    
    return app