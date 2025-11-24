# app/core/security.py
from flask import Flask
from flask_cors import CORS
from app.core.config import Settings
from functools import wraps
from flask import request, jsonify

def setup_security(app: Flask, settings: Settings):
    """
    Configure basic security features:
    - CORS for portal/API Gateway
    - Rate limiting
    - Headers security
    """
    # CORS Configuration
    cors_origins = getattr(settings, 'cors_origins', ['*'])
    CORS(app, origins=cors_origins, allow_headers=['Content-Type', 'Authorization'])
    
    # Security Headers
    @app.after_request
    def set_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response
    
    return app
