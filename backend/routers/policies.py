from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.database import get_supabase

router = APIRouter()

class PolicyCreate(BaseModel):
    name: str
    rule_type: str
    conditions: dict
    action: str
    enabled: bool = True

@router.get("/policies")
async def get_policies():
    """Get all policies"""
    supabase = get_supabase()
    try:
        result = supabase.table("policies").select("*").execute()
        return {"policies": result.data, "count": len(result.data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/policies")
async def create_policy(policy: PolicyCreate):
    """Create new policy"""
    supabase = get_supabase()
    try:
        result = supabase.table("policies").insert(policy.dict()).execute()
        return {"status": "ok", "policy": result.data[0]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/policies/{policy_id}")
async def update_policy(policy_id: str, policy: PolicyCreate):
    """Update existing policy"""
    supabase = get_supabase()
    try:
        result = supabase.table("policies").update(policy.dict()).eq("id", policy_id).execute()
        return {"status": "ok", "policy": result.data[0]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/policies/{policy_id}")
async def delete_policy(policy_id: str):
    """Delete policy"""
    supabase = get_supabase()
    try:
        supabase.table("policies").delete().eq("id", policy_id).execute()
        return {"status": "ok", "message": "Policy deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
