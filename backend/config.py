from pydantic_settings import BaseSettings
from functools import lru_cache
import os
import secrets

class Settings(BaseSettings):
    # Database
    supabase_url: str
    supabase_service_key: str
    
    # Security
    jwt_secret_key: str = "shadowguard-jwt-secret-key-2024"
    agent_token: str = "shadowguard-agent-token-2024"
    
    # External APIs
    virustotal_api_key: str = ""
    
    # Infrastructure
    redis_url: str = "redis://localhost:6379"
    aws_region: str = "us-east-1"
    
    @property
    def allowed_origins(self) -> list:
        return [
            "http://localhost:8501",
            "https://localhost:8501",
            "http://localhost:5173",
            "http://localhost:3000"
        ]
    
    class Config:
        env_file = ".env"
        extra = "ignore"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.supabase_url or not self.supabase_service_key:
            print("WARNING: Supabase credentials not configured")

@lru_cache()
def get_settings():
    return Settings()

settings = get_settings()
