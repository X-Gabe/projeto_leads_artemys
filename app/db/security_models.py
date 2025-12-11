"""Security and Audit Models for User Access Tracking

This module defines SQLAlchemy models for comprehensive security logging,
user access tracking, and detection of illicit content access.
"""

from datetime import datetime
# Adicionei 'JSON' aqui para garantir compatibilidade
from sqlalchemy import Column, String, DateTime, Integer, Text, Boolean, Float, Index, JSON
# REMOVIDO: from sqlalchemy.dialects.mysql import LONGTEXT (Incompatível com SQLite)
from app.db.models import db
import hashlib
import json


class UserAccessLog(db.Model):
    """Tracks every URL and domain accessed by users"""
    __tablename__ = 'user_access_logs'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(String(255), nullable=False, index=True)
    session_id = Column(String(255), nullable=False, index=True)
    
    # URL/Domain Information
    # CORREÇÃO: LONGTEXT -> Text
    url = Column(Text, nullable=False)
    domain = Column(String(255), nullable=False, index=True)
    path = Column(Text)
    query_params = Column(Text)  # JSON-encoded query parameters
    
    # Device and Connection Information
    ip_address_partial = Column(String(15), nullable=False)  # First 3 octets only
    ip_address_hash = Column(String(64), nullable=False, index=True)  # SHA256 hash of full IP
    user_agent_hash = Column(String(64), nullable=False, index=True)  # SHA256 hash
    user_agent_original = Column(Text)  # Full User-Agent for analysis
    
    # Device Fingerprinting
    device_fingerprint = Column(String(64), nullable=False, index=True)  # Device identifier
    os_type = Column(String(50))  # Windows, macOS, Linux, iOS, Android
    browser_type = Column(String(50))  # Chrome, Firefox, Safari, etc.
    browser_version = Column(String(50))
    
    # Geolocation
    country = Column(String(2))  # ISO country code
    city = Column(String(100))
    latitude = Column(Float)
    longitude = Column(Float)
    
    # Timing Information
    access_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    duration_seconds = Column(Integer)  # How long user spent on page
    
    # Content Analysis
    page_title = Column(String(500))
    meta_description = Column(Text)
    content_hash = Column(String(64))  # Hash of page content for comparison
    
    # Risk Assessment
    risk_score = Column(Float, default=0.0)  # 0-100 risk score
    flagged_suspicious = Column(Boolean, default=False, index=True)
    flagged_reason = Column(String(500))  # Why flagged as suspicious
    
    # Compliance
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    ttl_expires_at = Column(DateTime)  # For LGPD compliance (90 days)
    archived_to_s3 = Column(Boolean, default=False)  # Whether data was archived
    
    __table_args__ = (
        Index('idx_user_access_time', 'user_id', 'access_timestamp'),
        Index('idx_domain_time', 'domain', 'access_timestamp'),
        Index('idx_flagged_suspicious', 'flagged_suspicious', 'access_timestamp'),
        Index('idx_risk_score', 'risk_score'),
    )


class SecurityIncident(db.Model):
    """Records detected security incidents and suspicious activities"""
    __tablename__ = 'security_incidents'
    
    id = Column(Integer, primary_key=True)
    incident_id = Column(String(255), nullable=False, unique=True, index=True)
    
    # User Information
    user_id = Column(String(255), nullable=False, index=True)
    session_id = Column(String(255), nullable=False, index=True)
    
    # Incident Details
    incident_type = Column(String(100), nullable=False, index=True)  # e.g., 'illicit_content', 'brute_force', 'anomaly'
    severity = Column(String(20), nullable=False)  # 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'
    description = Column(Text, nullable=False)
    
    # Related Access
    related_url = Column(Text)
    related_domain = Column(String(255), index=True)
    ip_address_hash = Column(String(64), nullable=False, index=True)
    
    # Detection Method
    detection_method = Column(String(100))  # e.g., 'keyword_filter', 'domain_blacklist', 'pattern_analysis'
    detection_confidence = Column(Float)  # 0-100 confidence percentage
    matched_rules = Column(Text)  # JSON array of rules that matched
    
    # Metadata
    device_fingerprint = Column(String(64), index=True)
    geolocation_info = Column(Text)  # JSON with location data
    
    # Response Actions
    action_taken = Column(String(100))  # 'blocked', 'warned', 'logged', 'escalated'
    escalated_to_admin = Column(Boolean, default=False, index=True)
    admin_notes = Column(Text)
    
    # Timeline
    detected_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    first_occurrence = Column(DateTime)
    last_occurrence = Column(DateTime)
    occurrence_count = Column(Integer, default=1)
    
    # Archival
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    ttl_expires_at = Column(DateTime)  # 7 years for legal protection
    archived_to_s3 = Column(Boolean, default=False)
    
    __table_args__ = (
        Index('idx_incident_user_time', 'user_id', 'detected_at'),
        Index('idx_incident_type_severity', 'incident_type', 'severity'),
        Index('idx_escalated_incidents', 'escalated_to_admin', 'detected_at'),
    )


class ContentBlacklist(db.Model):
    """Blacklist of domains and keywords for illicit content"""
    __tablename__ = 'content_blacklist'
    
    id = Column(Integer, primary_key=True)
    
    # Blacklist Entry Type
    entry_type = Column(String(50), nullable=False, index=True)  # 'domain', 'keyword', 'pattern'
    
    # Entry Data
    entry_value = Column(String(500), nullable=False, unique=True, index=True)
    entry_regex_pattern = Column(String(500))  # For complex pattern matching
    
    # Categorization
    category = Column(String(100), nullable=False, index=True)  # 'child_abuse', 'illegal_sales', 'malware', etc.
    threat_level = Column(String(20), nullable=False)  # 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'
    
    # Source Information
    source = Column(String(100))  # Where this entry came from
    source_url = Column(String(500))  # URL to source documentation
    
    # Management
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    notes = Column(Text)
    
    __table_args__ = (
        Index('idx_active_entries', 'is_active', 'entry_type'),
    )


class AnomalyDetection(db.Model):
    """Tracks behavioral anomalies for statistical analysis"""
    __tablename__ = 'anomaly_detection'
    
    id = Column(Integer, primary_key=True)
    
    # User Behavior
    user_id = Column(String(255), nullable=False, index=True)
    session_id = Column(String(255), nullable=False, index=True)
    
    # Anomaly Type
    anomaly_type = Column(String(100), nullable=False, index=True)  # 'unusual_access_pattern', 'rapid_domain_switching', etc.
    description = Column(Text, nullable=False)
    
    # Anomaly Metrics
    baseline_behavior = Column(Text)  # JSON with baseline
    current_behavior = Column(Text)  # JSON with current behavior
    deviation_percentage = Column(Float)  # % deviation from baseline
    anomaly_score = Column(Float)  # 0-100 anomaly score
    
    # Detection
    detected_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    is_confirmed = Column(Boolean, default=False, index=True)
    
    # Associated Data
    related_incident_id = Column(String(255), index=True)  # Link to security incident
    ip_address_hash = Column(String(64), index=True)
    device_fingerprint = Column(String(64), index=True)
    
    # Timeline
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_anomaly_user_time', 'user_id', 'detected_at'),
    )