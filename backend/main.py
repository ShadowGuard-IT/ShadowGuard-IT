from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import telemetry, services, policies, analytics

app = FastAPI(
    title="ShadowGuard API",
    description="Shadow IT Detection & Control Platform",
    version="2.0.0"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Include routers
app.include_router(telemetry.router, prefix="/api", tags=["telemetry"])
app.include_router(services.router, prefix="/api", tags=["services"])
app.include_router(policies.router, prefix="/api", tags=["policies"])
app.include_router(analytics.router, prefix="/api", tags=["analytics"])

@app.get("/")
async def root():
    return {
        "name": "ShadowGuard API",
        "version": "2.0.0",
        "status": "operational"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}
