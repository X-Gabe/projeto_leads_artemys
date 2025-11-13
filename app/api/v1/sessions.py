# app/api/v1/consent.py
from flask import Blueprint, request, jsonify
from app.db.models import db, User, Consent
from datetime import datetime

bp = Blueprint("consent", __name__)

@bp.post("/consent")
def consent():
    data = request.get_json(force=True, silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or None)
    consent_marketing = bool(data.get("consent_marketing"))
    ts = data.get("ts") or datetime.utcnow().isoformat()

    if not username:
        return jsonify({"error": "username required"}), 400

    # upsert user
    user = User.query.filter_by(username=username).one_or_none()
    if not user:
        user = User(username=username, email=email)
        db.session.add(user)
    elif email and not user.email:
        user.email = email

    consent = Consent(
        user_username=username,
        consent_marketing=consent_marketing,
        source="hotspot",
        captured_at=datetime.fromisoformat(ts.replace("Z","")),
        ip=request.headers.get("X-Forwarded-For", request.remote_addr),
        user_agent=request.headers.get("User-Agent")
    )
    db.session.add(consent)
    db.session.commit()
    return jsonify({"id": consent.id}), 201
