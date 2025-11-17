# app/api/v1/health.py
from flask import Blueprint, jsonify
from app.db.models import db
from datetime import datetime

bp = Blueprint("health", __name__)

@bp.get("/healthz")
def healthz():
    """Readiness check (startup)."""
    try:
        # Testar conexão com banco de dados
        db.session.execute("SELECT 1")
        db.session.commit()
        status = "healthy"
        http_code = 200
    except Exception as e:
        status = "unhealthy"
        http_code = 503
    
    return jsonify({
        "status": status,
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }), http_code

@bp.get("/livez")
def livez():
    """Liveness check (ongoing)."""
    return jsonify({
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat()
    }), 200
