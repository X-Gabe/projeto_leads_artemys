"""Illicit Content Detection Service

Comprehensive system for detecting and flagging attempts to access
illicit or illegal content including child abuse, illegal sales, malware, etc.
"""

import re
import hashlib
from typing import Tuple, Dict, List
from datetime import datetime
from urllib.parse import urlparse
import json


class IllicitContentDetector:
    """Detects illicit content access attempts with multiple detection methods"""
    
    def __init__(self):
        """Initialize detector with keyword and domain blacklists"""
        # CRITICAL KEYWORDS FOR ILLEGAL CONTENT
        self.illegal_keywords = [
            # Child exploitation
            'cp_', 'child_', 'child abuse', 'pedophil', 'loli', 'shota',
            'cp_link', 'cp_board', 'cp_tracker', 'csam', 'child safety',
            # Drug trafficking
            'heroin', 'cocaine', 'methamphetamine', 'dark market',
            'silk road', 'alphabay', 'dream market',
            # Weapons trafficking
            'illegal weapons', 'ghost gun', 'untraceable weapon',
            # Human trafficking
            'escort service', 'sex trafficking', 'human trafficking',
            # Fraud/Phishing
            'credit card dump', 'phishing kit', 'stolen data',
        ]
        
        # COMMON TLD DOMAINS FOR ILLEGAL MARKETPLACES
        self.illegal_domain_patterns = [
            r'.onion',  # Tor hidden services
            r'dark.*market',
            r'illegal.*',
            r'.*phishing.*',
            r'.*crack.*',
            r'.*keygen.*',
        ]
        
        # THREAT CATEGORIES
        self.threat_categories = {
            'child_abuse': {'keywords': ['cp', 'child', 'loli'], 'severity': 'CRITICAL'},
            'drug_trafficking': {'keywords': ['heroin', 'cocaine', 'darknet'], 'severity': 'HIGH'},
            'weapons': {'keywords': ['illegal weapon', 'gun', 'bomb'], 'severity': 'HIGH'},
            'malware': {'keywords': ['ransomware', 'trojan', 'botnet'], 'severity': 'MEDIUM'},
            'phishing': {'keywords': ['phishing', 'credential'], 'severity': 'MEDIUM'},
            'fraud': {'keywords': ['credit card', 'stolen data', 'fraud'], 'severity': 'MEDIUM'},
        }
        
        self.detection_confidence_threshold = 0.6  # 60% confidence for flagging
        
    def analyze_url(self, url: str) -> Tuple[bool, float, Dict]:
        """Analyze URL for illicit content indicators
        
        Args:
            url: URL to analyze
            
        Returns:
            Tuple of (is_flagged, risk_score, details)
        """
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            path = parsed.path.lower()
            query = parsed.query.lower()
            
            full_url = url.lower()
            
            # Check 1: Domain blacklist patterns
            domain_risk = self._check_domain_patterns(domain)
            
            # Check 2: URL path analysis
            path_risk = self._analyze_path_content(path, query)
            
            # Check 3: Keyword matching
            keyword_risk = self._match_keywords(full_url)
            
            # Check 4: Entropy analysis (randomized domain names)
            entropy_risk = self._calculate_url_entropy(domain)
            
            # Combine risks
            combined_risk = max(domain_risk, path_risk, keyword_risk, entropy_risk)
            is_flagged = combined_risk >= self.detection_confidence_threshold
            
            details = {
                'domain_risk': domain_risk,
                'path_risk': path_risk,
                'keyword_risk': keyword_risk,
                'entropy_risk': entropy_risk,
                'combined_risk': combined_risk,
                'domain': domain,
                'analysis_timestamp': datetime.utcnow().isoformat(),
            }
            
            return is_flagged, combined_risk, details
            
        except Exception as e:
            return False, 0.0, {'error': str(e)}
    
    def _check_domain_patterns(self, domain: str) -> float:
        """Check domain against illegal patterns"""
        risk_score = 0.0
        
        # Check for Tor domains
        if domain.endswith('.onion'):
            risk_score += 0.4  # High suspicion but not definitive
        
        # Check for suspicious TLDs
        suspicious_tlds = ['.tk', '.ml', '.ga']
        if any(domain.endswith(tld) for tld in suspicious_tlds):
            risk_score += 0.1
        
        # Check common dark market names
        dark_markets = ['dark', 'market', 'illegal', 'underground']
        if any(word in domain for word in dark_markets):
            risk_score += 0.3
        
        return min(risk_score, 1.0)
    
    def _analyze_path_content(self, path: str, query: str) -> float:
        """Analyze URL path and query for suspicious patterns"""
        risk_score = 0.0
        
        suspicious_paths = [
            '/buy/',
            '/sale/',
            '/illegal',
            '/dark',
            '/drugs/',
            '/weapons/',
        ]
        
        for suspicious_path in suspicious_paths:
            if suspicious_path in path:
                risk_score += 0.2
        
        # Check query parameters
        if any(keyword in query for keyword in ['product=illegal', 'category=drugs']):
            risk_score += 0.3
        
        return min(risk_score, 1.0)
    
    def _match_keywords(self, url_text: str) -> float:
        """Match URL against illegal keywords"""
        risk_score = 0.0
        
        for category, config in self.threat_categories.items():
            for keyword in config['keywords']:
                if re.search(rf'\b{re.escape(keyword)}\b', url_text, re.IGNORECASE):
                    severity_weights = {'CRITICAL': 0.9, 'HIGH': 0.7, 'MEDIUM': 0.5}
                    risk_score += severity_weights.get(config['severity'], 0.5)
        
        return min(risk_score, 1.0)
    
    def _calculate_url_entropy(self, domain: str) -> float:
        """Detect randomized/obfuscated domain names"""
        # Calculate Shannon entropy
        entropy = 0
        domain_clean = domain.replace('.', '').replace('-', '')
        
        if len(domain_clean) == 0:
            return 0.0
        
        for char in set(domain_clean):
            p = domain_clean.count(char) / len(domain_clean)
            entropy -= p * (p ** 0.5)  # Simplified entropy
        
        # High entropy (randomized) domains are suspicious
        if entropy > 2.5:
            return 0.2  # Moderate suspicion
        
        return 0.0
    
    def classify_incident(self, url: str, headers: Dict = None) -> Dict:
        """Full incident classification
        
        Args:
            url: URL to classify
            headers: HTTP headers if available
            
        Returns:
            Incident classification details
        """
        is_flagged, risk_score, analysis_details = self.analyze_url(url)
        
        incident_type = 'unknown'
        if risk_score >= 0.8:
            incident_type = 'CRITICAL_ILLICIT_CONTENT'
        elif risk_score >= 0.6:
            incident_type = 'suspicious_access_attempt'
        else:
            incident_type = 'low_risk'
        
        return {
            'flagged': is_flagged,
            'incident_type': incident_type,
            'risk_score': risk_score,
            'analysis': analysis_details,
            'action_recommended': 'BLOCK' if is_flagged else 'ALLOW',
            'escalate_to_admin': is_flagged and risk_score >= 0.8,
            'classified_at': datetime.utcnow().isoformat(),
        }
