from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from backend.database import get_supabase
from backend.validators import SecureTelemetryData
from backend.auth import verify_agent_token
import logging
import random

router = APIRouter()
logger = logging.getLogger(__name__)

def categorize_domain(domain: str) -> str:
    """Simple domain categorization"""
    domain_lower = domain.lower()
    if any(x in domain_lower for x in ["dropbox", "drive", "box", "onedrive"]):
        return "file-sharing"
    elif any(x in domain_lower for x in ["slack", "teams", "zoom"]):
        return "communication"
    elif any(x in domain_lower for x in ["facebook", "twitter", "instagram"]):
        return "social-media"
    elif any(x in domain_lower for x in ["github", "gitlab"]):
        return "developer-tools"
    return "unknown"

@router.post("/telemetry")
async def receive_telemetry(event: SecureTelemetryData, _: bool = Depends(verify_agent_token)):
    """Receive telemetry from agents"""
    supabase = get_supabase()
    
    try:
        # Store telemetry event
        supabase.table("telemetry_events").insert({
            "agent_id": event.agent_id,
            "hostname": event.hostname,
            "username": event.username,
            "domain": event.domain,
            "process_name": event.process_name,
            "event_type": event.event_type,
            "timestamp": datetime.utcnow().isoformat()
        }).execute()
        
        # Check if service already exists
        result = supabase.table("services")\
            .select("*")\
            .eq("domain", event.domain)\
            .execute()
        
        if not result.data:
            # New service discovered
            category = categorize_domain(event.domain)
            risk_score = random.randint(3, 8)  # Simple risk scoring
            
            service_data = {
                "domain": event.domain,
                "service_name": event.domain.split('.')[0].title(),
                "category": category,
                "risk_score": risk_score,
                "status": "pending",
                "first_seen": datetime.utcnow().isoformat(),
                "last_seen": datetime.utcnow().isoformat()
            }
            
            supabase.table("services").insert(service_data).execute()
            logger.info(f"New service discovered: {event.domain}")
        else:
            # Update last_seen timestamp
            supabase.table("services")\
                .update({"last_seen": datetime.utcnow().isoformat()})\
                .eq("domain", event.domain)\
                .execute()
        
        return {"status": "ok", "message": "Telemetry received"}
    
    except Exception as e:
        logger.error(f"Telemetry error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/telemetry/stats")
async def get_telemetry_stats():
    """Get telemetry statistics"""
    supabase = get_supabase()
    
    try:
        result = supabase.table("telemetry_events")\
            .select("*", count="exact")\
            .execute()
        
        return {
            "total_events": result.count or 0,
            "status": "ok"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
