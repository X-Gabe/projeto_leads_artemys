# app/api/v1/admin.py
"""
Admin Dashboard REST API Endpoints

Provides endpoints for security monitoring and incident management.
Protected by admin authentication.
"""

from flask import Blueprint, request, jsonify
from functools import wraps
from datetime import datetime, timedelta
from sqlalchemy import desc, and_
from app.db.security_models import (
    UserAccessLog, SecurityIncident, ContentBlacklist,
    AnomalyDetection
)
from app.db import db
import logging

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')
logger = logging.getLogger(__name__)


def admin_required(f):
    """Decorator to require admin role for endpoint access."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Check admin authorization from request headers or session
        auth_header = request.headers.get('X-Admin-Token')
        if not auth_header:
            return jsonify({'error': 'Admin authorization required'}), 401
        # TODO: Validate token against admin users table
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/incidents', methods=['GET'])
@admin_required
def get_security_incidents():
    """
    GET /admin/incidents
    Retrieve security incidents with optional filtering.
    
    Query Parameters:
    - severity: HIGH, MEDIUM, LOW
    - status: OPEN, RESOLVED, INVESTIGATING
    - days: Number of past days to retrieve (default: 30)
    - limit: Maximum results (default: 100)
    """
    try:
        severity = request.args.get('severity')
        status = request.args.get('status')
        days = int(request.args.get('days', 30))
        limit = int(request.args.get('limit', 100))
        
        date_from = datetime.utcnow() - timedelta(days=days)
        
        query = SecurityIncident.query.filter(
            SecurityIncident.timestamp >= date_from
        )
        
        if severity:
            query = query.filter(SecurityIncident.severity == severity)
        if status:
            query = query.filter(SecurityIncident.status == status)
        
        incidents = query.order_by(
            desc(SecurityIncident.timestamp)
        ).limit(limit).all()
        
        result = [{
            'id': inc.id,
            'user_id': inc.user_id,
            'incident_type': inc.incident_type,
            'severity': inc.severity,
            'status': inc.status,
            'description': inc.description,
            'timestamp': inc.timestamp.isoformat(),
            'resolved_at': inc.resolved_at.isoformat() if inc.resolved_at else None
        } for inc in incidents]
        
        return jsonify({
            'count': len(result),
            'incidents': result
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving incidents: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@admin_bp.route('/users/<int:user_id>/activity', methods=['GET'])
@admin_required
def get_user_activity(user_id):
    """
    GET /admin/users/{id}/activity
    Retrieve user access log and activity history.
    """
    try:
        days = int(request.args.get('days', 7))
        limit = int(request.args.get('limit', 500))
        
        date_from = datetime.utcnow() - timedelta(days=days)
        
        logs = UserAccessLog.query.filter(
            UserAccessLog.user_id == user_id,
            UserAccessLog.timestamp >= date_from
        ).order_by(
            desc(UserAccessLog.timestamp)
        ).limit(limit).all()
        
        result = []
        for log in logs:
            entry = {
                'id': log.id,
                'timestamp': log.timestamp.isoformat(),
                'method': log.http_method,
                'endpoint': log.endpoint,
                'status_code': log.status_code,
                'ip_address': log.anonymized_ip
            }
            result.append(entry)
        
        return jsonify({
            'user_id': user_id,
            'count': len(result),
            'activity': result
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving user {user_id} activity: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@admin_bp.route('/users/high-risk', methods=['GET'])
@admin_required
def get_high_risk_users():
    """
    GET /admin/users/high-risk
    Retrieve users flagged as high-risk based on anomaly detection.
    """
    try:
        days = int(request.args.get('days', 7))
        limit = int(request.args.get('limit', 50))
        
        date_from = datetime.utcnow() - timedelta(days=days)
        
        anomalies = AnomalyDetection.query.filter(
            AnomalyDetection.timestamp >= date_from
        ).order_by(
            desc(AnomalyDetection.anomaly_score)
        ).limit(limit).all()
        
        high_risk_user_ids = {a.user_id for a in anomalies}
        
        result = []
        for user_id in list(high_risk_user_ids)[:limit]:
            recent_incidents = SecurityIncident.query.filter(
                SecurityIncident.user_id == user_id,
                SecurityIncident.timestamp >= date_from
            ).count()
            
            max_anomaly = AnomalyDetection.query.filter(
                AnomalyDetection.user_id == user_id
            ).order_by(
                desc(AnomalyDetection.anomaly_score)
            ).first()
            
            result.append({
                'user_id': user_id,
                'recent_incidents': recent_incidents,
                'max_anomaly_score': max_anomaly.anomaly_score if max_anomaly else 0.0
            })
        
        return jsonify({
            'count': len(result),
            'high_risk_users': result
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving high-risk users: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@admin_bp.route('/incidents/<int:incident_id>/resolve', methods=['PUT'])
@admin_required
def resolve_incident(incident_id):
    """
    PUT /admin/incidents/{id}/resolve
    Mark a security incident as resolved.
    """
    try:
        data = request.get_json()
        incident = SecurityIncident.query.get(incident_id)
        
        if not incident:
            return jsonify({'error': 'Incident not found'}), 404
        
        incident.status = 'RESOLVED'
        incident.resolved_at = datetime.utcnow()
        incident.notes = data.get('resolution_notes', '')
        
        db.session.commit()
        
        logger.info(f"Incident {incident_id} marked as resolved")
        
        return jsonify({
            'id': incident.id,
            'status': incident.status,
            'resolved_at': incident.resolved_at.isoformat()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error resolving incident {incident_id}: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@admin_bp.route('/security-report', methods=['GET'])
@admin_required
def get_security_report():
    """
    GET /admin/security-report
    Get comprehensive security report with statistics.
    """
    try:
        days = int(request.args.get('days', 30))
        date_from = datetime.utcnow() - timedelta(days=days)
        
        total_incidents = SecurityIncident.query.filter(
            SecurityIncident.timestamp >= date_from
        ).count()
        
        critical_incidents = SecurityIncident.query.filter(
            SecurityIncident.timestamp >= date_from,
            SecurityIncident.severity == 'HIGH'
        ).count()
        
        total_anomalies = AnomalyDetection.query.filter(
            AnomalyDetection.timestamp >= date_from
        ).count()
        
        total_access_logs = UserAccessLog.query.filter(
            UserAccessLog.timestamp >= date_from
        ).count()
        
        return jsonify({
            'report_period_days': days,
            'generated_at': datetime.utcnow().isoformat(),
            'statistics': {
                'total_incidents': total_incidents,
                'critical_incidents': critical_incidents,
                'total_anomalies': total_anomalies,
                'total_access_logs': total_access_logs
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error generating security report: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print(f"Admin API endpoints registered: {admin_bp.name}")
