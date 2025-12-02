from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="ShadowGuard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import Supabase
from supabase import create_client

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

@app.get("/")
def root():
    return {"status": "ok"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/api/services")
def get_services():
    try:
        result = supabase.table("services").select("*").order("last_seen", desc=True).limit(100).execute()
        return {"services": result.data, "count": len(result.data)}
    except Exception as e:
        return {"services": [], "count": 0, "error": str(e)}

@app.post("/api/telemetry")
def receive_telemetry(data: dict):
    try:
        supabase.table("telemetry_events").insert(data).execute()
        
        # Check if service exists
        result = supabase.table("services").select("*").eq("domain", data["domain"]).execute()
        
        if not result.data:
            # Create new service
            supabase.table("services").insert({
                "domain": data["domain"],
                "service_name": data["domain"].split('.')[0].title(),
                "category": "unknown",
                "risk_score": 5,
                "status": "pending"
            }).execute()
        
        return {"status": "ok"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/analytics/summary")
def get_analytics():
    try:
        services = supabase.table("services").select("*").execute()
        return {
            "total_services": len(services.data),
            "high_risk": len([s for s in services.data if s.get('risk_score', 0) >= 7]),
            "blocked": len([s for s in services.data if s.get('status') == 'blocked']),
            "approved": len([s for s in services.data if s.get('status') == 'approved']),
            "pending": len([s for s in services.data if s.get('status') == 'pending'])
        }
    except:
        return {"total_services": 0, "high_risk": 0, "blocked": 0, "approved": 0, "pending": 0}
