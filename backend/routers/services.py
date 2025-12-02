from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
from backend.database import get_supabase
import logging

router = APIRouter()

class ServiceStatusUpdate(BaseModel):
    status: str  # approved, blocked, pending

@router.get("/services")
async def get_services():
    """Get all discovered services"""
    supabase = get_supabase()
    
    try:
        result = supabase.table("services")\
            .select("*")\
            .order("last_seen", desc=True)\
            .execute()
        
        return {"services": result.data, "count": len(result.data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/services/{service_id}")
async def get_service(service_id: str):
    """Get specific service details"""
    supabase = get_supabase()
    
    try:
        result = supabase.table("services")\
            .select("*")\
            .eq("id", service_id)\
            .execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Service not found")
        
        return result.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/services/{service_id}/status")
async def update_service_status(
    service_id: str, 
    update: ServiceStatusUpdate
):
    """Update service status (approve/block)"""
    supabase = get_supabase()
    
    if update.status not in ["approved", "blocked", "pending"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    try:
        result = supabase.table("services")\
            .update({"status": update.status})\
            .eq("id", service_id)\
            .execute()
        
        # Log audit trail
        supabase.table("audit_log").insert({
            "action": f"status_changed_to_{update.status}",
            "service_id": service_id,
            "details": {"new_status": update.status}
        }).execute()
        
        return {"status": "ok", "message": f"Service status updated to {update.status}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/services/{service_id}")
async def delete_service(service_id: str):
    """Delete a service"""
    supabase = get_supabase()
    
    try:
        supabase.table("services")\
            .delete()\
            .eq("id", service_id)\
            .execute()
        
        return {"status": "ok", "message": "Service deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


