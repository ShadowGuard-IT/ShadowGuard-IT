import os
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("SHADOWGUARD_API", "http://localhost:8000")
AGENT_ID = os.getenv("AGENT_ID", None)
AGENT_TOKEN = os.getenv("AGENT_TOKEN", "shadowguard-agent-token-2024-secure")
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "10"))
USE_TLS = os.getenv("USE_TLS", "true").lower() == "true"

# Employee information
EMPLOYEE_NAME = os.getenv("EMPLOYEE_NAME", "Unknown")
EMPLOYEE_EMAIL = os.getenv("EMPLOYEE_EMAIL", "unknown@company.com")
EMPLOYEE_ID = os.getenv("EMPLOYEE_ID", "EMP-000")
DEPARTMENT = os.getenv("DEPARTMENT", "Unknown")
