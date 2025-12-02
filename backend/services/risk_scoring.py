from backend.services.threat_intel import check_domain_reputation
from supabase import Client
import logging

logger = logging.getLogger(__name__)

CATEGORY_RISK = {
    "file-sharing": 7,
    "social-media": 4,
    "productivity": 3,
    "communication": 3,
    "developer-tools": 4,
    "unknown": 6
}

async def calculate_risk_score(domain: str, category: str = "unknown", supabase: Client = None) -> int:
    """Calculate comprehensive risk score for a domain"""
    
    # Factor 1: Threat intelligence (40%)
    intel = await check_domain_reputation(domain)
    intel_score = intel.get("reputation_score", 5)
    
    # Factor 2: Category risk (30%)
    category_score = CATEGORY_RISK.get(category, 5)
    
    # Factor 3: Usage patterns (30%)
    usage_score = await analyze_usage_patterns(domain, supabase) if supabase else 5
    
    # Weighted average
    final_score = int(
        (intel_score * 0.4) + 
        (category_score * 0.3) + 
        (usage_score * 0.3)
    )
    
    return min(max(final_score, 1), 10)

async def analyze_usage_patterns(domain: str, supabase: Client) -> int:
    """Analyze usage patterns to determine risk"""
    try:
        result = supabase.table("telemetry_events")\
            .select("*", count="exact")\
            .eq("domain", domain)\
            .execute()
        
        event_count = result.count or 0
        
        # High usage = potentially higher risk
        if event_count > 100:
            return 8
        elif event_count > 50:
            return 6
        elif event_count > 10:
            return 5
        
        return 4  # Low usage
    except Exception as e:
        logger.error(f"Usage analysis error: {str(e)[:100]}")
        return 5

def categorize_domain(domain: str) -> str:
    """Simple domain categorization based on keywords"""
    domain_lower = domain.lower()
    
    if any(x in domain_lower for x in ["dropbox", "drive", "box", "onedrive", "mega"]):
        return "file-sharing"
    elif any(x in domain_lower for x in ["slack", "teams", "zoom", "discord"]):
        return "communication"
    elif any(x in domain_lower for x in ["facebook", "twitter", "instagram", "linkedin"]):
        return "social-media"
    elif any(x in domain_lower for x in ["github", "gitlab", "bitbucket"]):
        return "developer-tools"
    elif any(x in domain_lower for x in ["notion", "trello", "asana", "jira"]):
        return "productivity"
    
    return "unknown"
