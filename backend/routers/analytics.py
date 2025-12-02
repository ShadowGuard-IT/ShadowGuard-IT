from fastapi import APIRouter, HTTPException
from backend.database import get_supabase

router = APIRouter()

@router.get("/analytics/summary")
async def get_analytics_summary():
    """Get analytics summary"""
    supabase = get_supabase()
    try:
        services = supabase.table("services").select("*").execute()
        telemetry = supabase.table("telemetry_events").select("*", count="exact").execute()
        
        services_data = services.data or []
        
        return {
            "total_services": len(services_data),
            "high_risk": len([s for s in services_data if s.get('risk_score', 0) >= 7]),
            "blocked": len([s for s in services_data if s.get('status') == 'blocked']),
            "approved": len([s for s in services_data if s.get('status') == 'approved']),
            "pending": len([s for s in services_data if s.get('status') == 'pending']),
            "total_events": telemetry.count or 0
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/by-department")
async def get_analytics_by_department(department: str = None):
    """Get analytics filtered by department"""
    supabase = get_supabase()
    try:
        query = supabase.table("telemetry_events").select("*")
        if department:
            query = query.eq("department", department)
        
        result = query.execute()
        return {"department": department, "events": result.data, "count": len(result.data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
