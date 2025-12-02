from pydantic import BaseModel, validator
import re

class SecureTelemetryData(BaseModel):
    """Validated telemetry data from agents"""
    agent_id: str
    hostname: str
    username: str
    domain: str
    process_name: str
    event_type: str = "dns_query"
    
    @validator('domain')
    def validate_domain(cls, v):
        """Validate domain format"""
        if not v or len(v) > 253:
            raise ValueError('Invalid domain length')
        # Basic domain validation
        if not re.match(r'^[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$', v):
            raise ValueError('Invalid domain format')
        return v.lower()
    
    @validator('process_name')
    def validate_process_name(cls, v):
        """Sanitize process name"""
        if len(v) > 255:
            raise ValueError('Process name too long')
        return v[:255]
