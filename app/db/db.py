# app/db/db.py
from flask_sqlalchemy import SQLAlchemy
from app.db.models import db

def init_db(app):
    """
    Initialize database with Flask app
    Supports both SQLite (local) and MySQL (AWS RDS)
    """
    # Configure database connection
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database initialized successfully")
    
    return db
