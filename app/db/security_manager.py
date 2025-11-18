"""Security Manager - Central Hub for All Security Operations

This module orchestrates all security operations including:
- User access logging and tracking
- Illicit content detection and blocking
- Incident reporting and escalation
- Compliance with LGPD regulations
- Real-time alerting and monitoring
"""

import hashlib
import json
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from urllib.parse import urlparse
from app.db.security_models import UserAccessLog, SecurityIncident, ContentBlacklist, AnomalyDetection
from app.db.illicit_content_detector import IllicitContentDetector
from app.db.db import db


class SecurityManager:
    """Central security operations manager"""
    
    def __init__(self):
        """Initialize security manager with detectors and handlers"""
        self.illicit_detector = IllicitContentDetector()
        self.logger = None  # Will be set by audit logger
        self.alert_handler = None  # Will be set by alert service
        
    def log_user_access(self,
                       user_id: str,
                       session_id: str,
                       url: str,
                       ip_address: str,
                       user_agent: str,
                       device_fingerprint: str,
                       country: str = None,
                       city: str = None) -> Tuple[UserAccessLog, bool]:
        """Log user access with full tracking
        
        Args:
            user_id: User ID
            session_id: Session ID
            url: Full URL accessed
            ip_address: Full IP address (will be anonymized)
            user_agent: User-Agent header
            device_fingerprint: Device identifier
            country: ISO country code if available
            city: City if available
            
        Returns:
            Tuple of (log_record, was_flagged)
        """
        try:
            parsed_url = urlparse(url)
            domain = parsed_url.netloc
            path = parsed_url.path or '/'
            query = parsed_url.query or ''
            
            # ANONYMIZE IP (keep only first 3 octets)
            ip_parts = ip_address.split('.')
            ip_partial = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.0" if len(ip_parts) >= 3 else ip_address
            
            # HASH full IP for comparison without storing
            ip_hash = hashlib.sha256(ip_address.encode()).hexdigest()
            
            # HASH User-Agent
            ua_hash = hashlib.sha256(user_agent.encode()).hexdigest()
            
            # Detect illicit content
            classification = self.illicit_detector.classify_incident(url)
            is_flagged = classification['flagged']
            risk_score = classification['risk_score']
            
            # Create access log entry
            access_log = UserAccessLog(
                user_id=user_id,
                session_id=session_id,
                url=url,
                domain=domain,
                path=path,
                query_params=query,
                ip_address_partial=ip_partial,
                ip_address_hash=ip_hash,
                user_agent_hash=ua_hash,
                user_agent_original=user_agent,
                device_fingerprint=device_fingerprint,
                country=country,
                city=city,
                access_timestamp=datetime.utcnow(),
                risk_score=risk_score,
                flagged_suspicious=is_flagged,
                flagged_reason=classification['incident_type'] if is_flagged else None,
                ttl_expires_at=datetime.utcnow() + timedelta(days=90),  # LGPD 90-day retention
            )
            
            db.session.add(access_log)
            db.session.commit()
            
            # If flagged, create security incident
            if is_flagged:
                self._create_security_incident(
                    user_id=user_id,
                    session_id=session_id,
                    url=url,
                    domain=domain,
                    incident_type=classification['incident_type'],
                    risk_score=risk_score,
                    ip_hash=ip_hash,
                    device_fingerprint=device_fingerprint,
                    country=country,
                    escalate=classification['escalate_to_admin']
                )
            
            return access_log, is_flagged
            
        except Exception as e:
            print(f"Error logging user access: {e}")
            return None, False
    
    def _create_security_incident(self,
                                  user_id: str,
                                  session_id: str,
                                  url: str,
                                  domain: str,
                                  incident_type: str,
                                  risk_score: float,
                                  ip_hash: str,
                                  device_fingerprint: str,
                                  country: str = None,
                                  escalate: bool = False) -> SecurityIncident:
        """Create security incident record"""
        incident_id = f"{user_id}_{domain}_{datetime.utcnow().timestamp()}"
        
        incident = SecurityIncident(
            incident_id=incident_id,
            user_id=user_id,
            session_id=session_id,
            incident_type=incident_type,
            severity='CRITICAL' if risk_score >= 0.8 else 'HIGH' if risk_score >= 0.6 else 'MEDIUM',
            description=f"Suspicious access attempt to {domain}. Risk score: {risk_score:.2%}",
            related_url=url,
            related_domain=domain,
            ip_address_hash=ip_hash,
            detection_method='illicit_content_detector',
            detection_confidence=risk_score,
            device_fingerprint=device_fingerprint,
            geolocation_info=json.dumps({'country': country}) if country else None,
            action_taken='logged',
            escalated_to_admin=escalate,
            detected_at=datetime.utcnow(),
            ttl_expires_at=datetime.utcnow() + timedelta(days=365*7),  # 7 years for legal protection
        )
        
        db.session.add(incident)
        db.session.commit()
        
        # Send alert if escalated
        if escalate and self.alert_handler:
            self.alert_handler.send_critical_alert(
                subject=f"CRITICAL: Illicit Content Access Attempt - {domain}",
                user_id=user_id,
                incident_id=incident_id,
                risk_score=risk_score,
                url=url
            )
        
        return incident
    
    def check_content_blacklist(self, url: str) -> Optional[ContentBlacklist]:
        """Check if URL/domain is in blacklist"""
        parsed = urlparse(url)
        domain = parsed.netloc
        
        # Query blacklist
        blacklist_entry = ContentBlacklist.query.filter(
            ContentBlacklist.is_active == True,
            (ContentBlacklist.entry_value == domain) |
            (ContentBlacklist.entry_type == 'domain')
        ).first()
        
        return blacklist_entry
    
    def detect_behavioral_anomaly(self,
                                 user_id: str,
                                 session_id: str,
                                 current_behavior: Dict) -> Optional[AnomalyDetection]:
        """Detect behavioral anomalies for user"""
        try:
            # Get user's baseline behavior from recent history
            recent_access = UserAccessLog.query.filter(
                UserAccessLog.user_id == user_id,
                UserAccessLog.access_timestamp >= datetime.utcnow() - timedelta(days=7)
            ).limit(100).all()
            
            if not recent_access:
                return None  # Not enough data
            
            # Calculate baseline
            baseline_domains = {}
            for access in recent_access:
                baseline_domains[access.domain] = baseline_domains.get(access.domain, 0) + 1
            
            # Compare with current
            baseline_behavior = json.dumps(baseline_domains)
            
            # Calculate deviation
            deviation = abs(len(set(current_behavior.keys()) - set(baseline_domains.keys())) / len(baseline_domains)) if baseline_domains else 0
            
            if deviation > 0.5:  # 50% deviation threshold
                anomaly = AnomalyDetection(
                    user_id=user_id,
                    session_id=session_id,
                    anomaly_type='unusual_access_pattern',
                    description=f"User accessing unusual domains. Deviation: {deviation:.2%}",
                    baseline_behavior=baseline_behavior,
                    current_behavior=json.dumps(current_behavior),
                    deviation_percentage=deviation * 100,
                    anomaly_score=min(deviation * 100, 100),
                    detected_at=datetime.utcnow(),
                )
                
                db.session.add(anomaly)
                db.session.commit()
                
                return anomaly
            
            return None
            
        except Exception as e:
            print(f"Error detecting anomaly: {e}")
            return None
    
    def generate_security_report(self, user_id: str, days: int = 30) -> Dict:
        """Generate security report for user"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        access_logs = UserAccessLog.query.filter(
            UserAccessLog.user_id == user_id,
            UserAccessLog.access_timestamp >= start_date
        ).all()
        
        incidents = SecurityIncident.query.filter(
            SecurityIncident.user_id == user_id,
            SecurityIncident.detected_at >= start_date
        ).all()
        
        return {
            'user_id': user_id,
            'period_days': days,
            'total_accesses': len(access_logs),
            'flagged_accesses': len([a for a in access_logs if a.flagged_suspicious]),
            'unique_domains': len(set(a.domain for a in access_logs)),
            'total_incidents': len(incidents),
            'critical_incidents': len([i for i in incidents if i.severity == 'CRITICAL']),
            'high_incidents': len([i for i in incidents if i.severity == 'HIGH']),
            'average_risk_score': sum(a.risk_score for a in access_logs) / len(access_logs) if access_logs else 0,
            'incidents': [{
                'incident_id': i.incident_id,
                'type': i.incident_type,
                'severity': i.severity,
                'domain': i.related_domain,
                'detected_at': i.detected_at.isoformat(),
            } for i in incidents],
        }
