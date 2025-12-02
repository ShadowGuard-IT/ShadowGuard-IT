from typing import Dict, List, Optional
from datetime import datetime
import logging
from backend.database import get_supabase
from backend.services.notifications import send_alert

logger = logging.getLogger(__name__)

class PolicyEngine:
    """Automated policy engine for Shadow IT control"""
    
    def __init__(self):
        self.policies = self._load_policies()
    
    def _load_policies(self) -> List[Dict]:
        """Load active policies from database"""
        try:
            supabase = get_supabase()
            result = supabase.table("policies")\
                .select("*")\
                .eq("enabled", True)\
                .execute()
            return result.data or []
        except Exception as e:
            logger.error(f"Failed to load policies: {e}")
            return []
    
    async def evaluate_service(self, service: Dict) -> str:
        """Evaluate service against all policies and return action"""
        try:
            for policy in self.policies:
                action = await self._evaluate_policy(service, policy)
                if action != "pending":
                    await self._log_policy_action(service, policy, action)
                    return action
            
            return "pending"  # No policy matched
            
        except Exception as e:
            logger.error(f"Policy evaluation failed: {e}")
            return "pending"
    
    async def _evaluate_policy(self, service: Dict, policy: Dict) -> str:
        """Evaluate single policy against service"""
        conditions = policy.get("conditions", {})
        
        # Risk-based policies
        if "risk_threshold" in conditions:
            risk_score = service.get("risk_score", 0)
            threshold = conditions["risk_threshold"]
            operator = conditions.get("risk_operator", ">=")
            
            if self._compare_values(risk_score, threshold, operator):
                return policy["action"]
        
        # Category-based policies
        if "categories" in conditions:
            service_category = service.get("category", "unknown")
            if service_category in conditions["categories"]:
                return policy["action"]
        
        # Domain-based policies
        if "domains" in conditions:
            service_domain = service.get("domain", "")
            for domain_pattern in conditions["domains"]:
                if domain_pattern in service_domain:
                    return policy["action"]
        
        return "pending"
    
    def _compare_values(self, value: float, threshold: float, operator: str) -> bool:
        """Compare values based on operator"""
        if operator == ">=":
            return value >= threshold
        elif operator == ">":
            return value > threshold
        elif operator == "<=":
            return value <= threshold
        elif operator == "<":
            return value < threshold
        elif operator == "==":
            return value == threshold
        return False
    
    async def _log_policy_action(self, service: Dict, policy: Dict, action: str):
        """Log policy action to audit trail"""
        try:
            supabase = get_supabase()
            supabase.table("audit_log").insert({
                "action": f"policy_triggered_{action}",
                "service_id": service.get("id"),
                "policy_id": policy.get("id"),
                "details": f"Policy '{policy.get('name')}' triggered {action} for {service.get('domain')}",
                "timestamp": datetime.utcnow().isoformat(),
                "user": "system"
            }).execute()
            
            # Send notification if configured
            if policy.get("notify", False):
                await send_alert(
                    title=f"Policy Triggered: {policy['name']}",
                    message=f"Service {service['domain']} was {action}ed automatically",
                    severity="high" if action == "blocked" else "medium"
                )
                
        except Exception as e:
            logger.error(f"Failed to log policy action: {e}")

# Default policies for common scenarios
DEFAULT_POLICIES = [
    {
        "name": "Block High-Risk File Sharing",
        "description": "Automatically block high-risk file sharing services",
        "conditions": {
            "categories": ["file-sharing"],
            "risk_threshold": 7,
            "risk_operator": ">="
        },
        "action": "blocked",
        "enabled": True,
        "notify": True
    },
    {
        "name": "Auto-Approve Low Risk Tools",
        "description": "Automatically approve low-risk productivity tools",
        "conditions": {
            "categories": ["productivity", "communication"],
            "risk_threshold": 4,
            "risk_operator": "<="
        },
        "action": "approved",
        "enabled": True,
        "notify": False
    },
    {
        "name": "Alert Social Media Usage",
        "description": "Alert on social media platform usage",
        "conditions": {
            "categories": ["social-media"]
        },
        "action": "pending",
        "enabled": True,
        "notify": True
    }
]

async def evaluate_policies(service: Dict, supabase) -> str:
    """Main function to evaluate service against policies"""
    engine = PolicyEngine()
    return await engine.evaluate_service(service)

async def initialize_default_policies():
    """Initialize default policies in database"""
    try:
        supabase = get_supabase()
        
        # Check if policies already exist
        result = supabase.table("policies").select("id").execute()
        if result.data:
            return  # Policies already exist
        
        # Insert default policies
        for policy in DEFAULT_POLICIES:
            supabase.table("policies").insert(policy).execute()
            
        logger.info("Default policies initialized")
        
    except Exception as e:
        logger.error(f"Failed to initialize policies: {e}")