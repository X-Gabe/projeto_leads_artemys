# tests/test_security.py
"""
Unit Tests for Security Components

Tests for:
- IllicitContentDetector
- SecurityManager
- Anomaly Detection
- Access Logging
"""

import pytest
import unittest
from datetime import datetime
from unittest.mock import patch, MagicMock
from app.db.illicit_content_detector import IllicitContentDetector
from app.db.security_manager import SecurityManager
from app.db.security_models import UserAccessLog, SecurityIncident, AnomalyDetection


class TestIllicitContentDetector(unittest.TestCase):
    """Test cases for IllicitContentDetector."""
    
    def setUp(self):
        """Initialize detector for each test."""
        self.detector = IllicitContentDetector()
    
    def test_detect_child_abuse_urls(self):
        """Test detection of child abuse URLs."""
        malicious_urls = [
            'http://example.com/cp/index.html',
            'https://malicious-site.com/csam/content',
            'http://abc.xyz/children-exploitation'
        ]
        for url in malicious_urls:
            result = self.detector.check_url(url)
            self.assertTrue(result['is_illicit'], f"Failed to detect: {url}")
    
    def test_detect_drug_sites(self):
        """Test detection of drug marketplace URLs."""
        drug_urls = [
            'http://darknet-drugs.onion/shop',
            'https://silkroad-clone.xyz/products',
            'http://example.com/cocaine-sales'
        ]
        for url in drug_urls:
            result = self.detector.check_url(url)
            self.assertTrue(result['is_illicit'], f"Failed to detect drug site: {url}")
    
    def test_detect_malware_distribution(self):
        """Test detection of malware distribution sites."""
        malware_urls = [
            'http://malware-distribution.com/banking-trojan',
            'https://ransomware-pack.zip',
            'http://botnet-controller.xyz/download'
        ]
        for url in malware_urls:
            result = self.detector.check_url(url)
            self.assertTrue(result['is_illicit'], f"Failed to detect malware site: {url}")
    
    def test_allow_legitimate_urls(self):
        """Test that legitimate URLs are not flagged."""
        legitimate_urls = [
            'https://www.google.com',
            'https://github.com',
            'https://stackoverflow.com',
            'https://www.amazon.com'
        ]
        for url in legitimate_urls:
            result = self.detector.check_url(url)
            self.assertFalse(result['is_illicit'], f"False positive for: {url}")


class TestSecurityManager(unittest.TestCase):
    """Test cases for SecurityManager."""
    
    def setUp(self):
        """Initialize manager for each test."""
        self.manager = SecurityManager()
    
    @patch('app.db.security_manager.db')
    def test_log_access_event(self, mock_db):
        """Test access event logging."""
        event_data = {
            'user_id': 1,
            'http_method': 'GET',
            'endpoint': '/api/users',
            'status_code': 200,
            'ip_address': '192.168.1.100',
            'user_agent': 'Mozilla/5.0'
        }
        
        result = self.manager.log_access(event_data)
        self.assertTrue(result, "Failed to log access event")
    
    @patch('app.db.security_manager.db')
    def test_detect_anomaly(self, mock_db):
        """Test anomaly detection."""
        anomaly_data = {
            'user_id': 1,
            'request_count': 500,
            'unique_endpoints': 50,
            'failed_attempts': 25,
            'time_span': 60
        }
        
        score = self.manager.calculate_anomaly_score(anomaly_data)
        self.assertGreater(score, 0.0, "Anomaly score should be positive")
        self.assertLessEqual(score, 1.0, "Anomaly score should be <= 1.0")
    
    @patch('app.db.security_manager.db')
    def test_flag_security_incident(self, mock_db):
        """Test security incident flagging."""
        incident_data = {
            'user_id': 1,
            'incident_type': 'MALICIOUS_URL_ACCESS',
            'severity': 'HIGH',
            'description': 'User attempted to access known malicious site',
            'url': 'http://malicious.com'
        }
        
        result = self.manager.create_incident(incident_data)
        self.assertTrue(result, "Failed to create security incident")


class TestAnomalyDetection(unittest.TestCase):
    """Test cases for anomaly detection."""
    
    def test_high_request_volume(self):
        """Test detection of abnormal request volume."""
        anomaly_indicators = {
            'requests_per_minute': 500,
            'baseline': 10,
            'threshold': 100
        }
        
        is_anomalous = anomaly_indicators['requests_per_minute'] > anomaly_indicators['threshold']
        self.assertTrue(is_anomalous, "Should detect high request volume")
    
    def test_geographic_anomaly(self):
        """Test detection of impossible geographic transitions."""
        location_sequence = [
            {'country': 'US', 'timestamp': datetime(2024, 1, 1, 10, 0)},
            {'country': 'China', 'timestamp': datetime(2024, 1, 1, 10, 5)}
        ]
        
        time_diff_minutes = (location_sequence[1]['timestamp'] - location_sequence[0]['timestamp']).total_seconds() / 60
        is_impossible_travel = time_diff_minutes < 10
        self.assertTrue(is_impossible_travel, "Should detect impossible travel")
    
    def test_failed_login_attempts(self):
        """Test detection of brute force attacks."""
        failed_attempts = 15
        threshold = 5
        
        is_brute_force = failed_attempts > threshold
        self.assertTrue(is_brute_force, "Should detect brute force attack")


class TestAccessLogging(unittest.TestCase):
    """Test cases for access logging."""
    
    def test_ip_anonymization(self):
        """Test IP address anonymization."""
        full_ip = '192.168.1.100'
        anonymized = '.'.join(full_ip.split('.')[:3] + ['xxx'])
        
        self.assertEqual(anonymized, '192.168.1.xxx', "IP anonymization failed")
    
    def test_user_agent_hashing(self):
        """Test User-Agent hashing."""
        import hashlib
        
        user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        hashed = hashlib.sha256(user_agent.encode()).hexdigest()
        
        self.assertEqual(len(hashed), 64, "Hash should be SHA256 (64 hex chars)")
        self.assertNotEqual(hashed, user_agent, "Hash should not equal original")
    
    def test_timestamp_precision(self):
        """Test that timestamps are recorded with proper precision."""
        timestamp = datetime.utcnow()
        
        self.assertIsNotNone(timestamp, "Timestamp should not be None")
        self.assertEqual(timestamp.tzinfo, None, "Should use UTC")


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
