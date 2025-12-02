"""
Advanced Risk Scoring Engine
Phase 2 Enhancement
"""
from typing import Dict, Optional
import requests
from datetime import datetime, timedelta

class RiskEngine:
    """
    Advanced risk scoring with multiple factors
    """
    
    # Known safe services (low risk)
    SAFE_SERVICES = {
        'github.com': 2.0,
        'stackoverflow.com': 1.5,
        'google.com': 1.0,
        'microsoft.com': 1.0,
    }
    
    # Known risky services (high risk)
    RISKY_SERVICES = {
        'wetransfer.com': 7.5,
        'sendspace.com': 8.0,
        'mega.nz': 7.0,
    }
    
    # Medium risk by default
    DEFAULT_RISK = 5.0
    
    def __init__(self):
        self.service_activity = {}  # Track activity patterns
        
    def calculate_reputation_score(self, domain: str) -> float:
        """
        Calculate reputation score (0-10)
        Lower is better
        """
        # Check known lists
        if domain in self.SAFE_SERVICES:
            return self.SAFE_SERVICES[domain]
        elif domain in self.RISKY_SERVICES:
            return self.RISKY_SERVICES[domain]
        
        # Check if it's a file sharing service (heuristic)
        file_sharing_keywords = ['transfer', 'share', 'upload', 'send', 'file']
        if any(keyword in domain.lower() for keyword in file_sharing_keywords):
            return 7.0
        
        return self.DEFAULT_RISK
    
    def calculate_data_exposure_risk(self, domain: str) -> float:
        """
        Estimate data exposure risk based on service type
        """
        # File sharing services = high risk
        if any(keyword in domain.lower() for keyword in ['transfer', 'share', 'upload']):
            return 8.0
        
        # Collaboration tools = medium risk
        if any(keyword in domain.lower() for keyword in ['slack', 'teams', 'zoom', 'meet']):
            return 5.0
        
        # Code repositories = low-medium risk
        if any(keyword in domain.lower() for keyword in ['github', 'gitlab', 'bitbucket']):
            return 3.0
        
        return 5.0
    
    def calculate_activity_anomaly(self, domain: str, current_activity: int = 1) -> float:
        """
        Detect unusual activity patterns
        Returns anomaly score (0-10)
        """
        if domain not in self.service_activity:
            self.service_activity[domain] = {
                'first_seen': datetime.now(),
                'total_requests': 0,
                'hourly_average': 0
            }
        
        activity = self.service_activity[domain]
        activity['total_requests'] += current_activity
        
        # Calculate time since first seen
        time_delta = datetime.now() - activity['first_seen']
        hours = max(time_delta.total_seconds() / 3600, 1)
        
        # Update hourly average
        activity['hourly_average'] = activity['total_requests'] / hours
        
        # Anomaly detection: sudden spike
        if current_activity > activity['hourly_average'] * 3:
            return 8.0  # High anomaly
        elif current_activity > activity['hourly_average'] * 2:
            return 5.0  # Medium anomaly
        
        return 2.0  # Normal activity
    
    def calculate_user_role_risk(self, user_role: Optional[str] = None) -> float:
        """
        Calculate risk based on user role
        (Placeholder for future integration with HR/AD)
        """
        if user_role is None:
            return 5.0  # Default
        
        high_risk_roles = ['finance', 'hr', 'executive', 'legal']
        if user_role.lower() in high_risk_roles:
            return 8.0
        
        return 3.0
    
    def calculate_composite_risk(
        self, 
        domain: str,
        user_role: Optional[str] = None,
        activity_count: int = 1
    ) -> Dict[str, float]:
        """
        Calculate composite risk score using weighted factors
        
        Returns dict with breakdown and final score
        """
        # Calculate individual factors
        reputation = self.calculate_reputation_score(domain)
        data_exposure = self.calculate_data_exposure_risk(domain)
        activity_anomaly = self.calculate_activity_anomaly(domain, activity_count)
        role_risk = self.calculate_user_role_risk(user_role)
        
        # Weights (must sum to 1.0)
        weights = {
            'reputation': 0.40,
            'data_exposure': 0.30,
            'role_risk': 0.15,
            'activity_anomaly': 0.15
        }
        
        # Calculate weighted score
        final_score = (
            reputation * weights['reputation'] +
            data_exposure * weights['data_exposure'] +
            role_risk * weights['role_risk'] +
            activity_anomaly * weights['activity_anomaly']
        )
        
        return {
            'final_score': round(final_score, 1),
            'reputation': round(reputation, 1),
            'data_exposure': round(data_exposure, 1),
            'role_risk': round(role_risk, 1),
            'activity_anomaly': round(activity_anomaly, 1),
            'category': self._categorize_risk(final_score)
        }
    
    def _categorize_risk(self, score: float) -> str:
        """Categorize risk level"""
        if score <= 3.5:
            return 'LOW'
        elif score <= 6.5:
            return 'MEDIUM'
        else:
            return 'HIGH'

# Example usage
if __name__ == "__main__":
    engine = RiskEngine()
    
    test_domains = [
        'wetransfer.com',
        'github.com',
        'slack.com',
        'unknown-service.com'
    ]
    
    for domain in test_domains:
        risk = engine.calculate_composite_risk(domain)
        print(f"\n{domain}:")
        print(f"  Final Score: {risk['final_score']} ({risk['category']})")
        print(f"  Reputation: {risk['reputation']}")
        print(f"  Data Exposure: {risk['data_exposure']}")
        print(f"  Role Risk: {risk['role_risk']}")
        print(f"  Activity Anomaly: {risk['activity_anomaly']}")
