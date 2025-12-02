import enum
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ServiceStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    BLOCKED = "blocked"

# Pydantic Models
class TelemetryData(BaseModel):
    domain: str
    process_name: str
    ip_address: Optional[str] = None

class ServiceResponse(BaseModel):
    id: int
    name: str
    domain: str
    risk_score: float
    status: str
    first_seen: datetime
    last_seen: Optional[datetime]

    class Config:
        orm_mode = True

class ServiceUpdate(BaseModel):
    status: str
