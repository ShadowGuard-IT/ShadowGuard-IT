import requests
import time
import random
import socket
import os
from datetime import datetime

# Configuration
API_URL = "http://localhost:8000"
AGENT_TOKEN = "shadowguard-agent-token-2024-secure"
AGENT_ID = f"{socket.gethostname()}-{random.randint(1000, 9999)}"

# Mock domains for demo
MOCK_DOMAINS = [
    "dropbox.com", "slack.com", "notion.so", "discord.com",
    "wetransfer.com", "github.com", "figma.com", "canva.com",
    "zoom.us", "teams.microsoft.com", "trello.com", "asana.com",
    "drive.google.com", "onedrive.live.com", "box.com",
    "telegram.org", "whatsapp.com", "facebook.com", "twitter.com"
]

def send_telemetry(domain, process_name="unknown"):
    """Send telemetry to backend"""
    payload = {
        "agent_id": AGENT_ID,
        "hostname": socket.gethostname(),
        "username": os.getenv("USERNAME", "unknown"),
        "domain": domain,
        "process_name": process_name,
        "event_type": "service_access"
    }
    
    try:
        response = requests.post(
            f"{API_URL}/api/telemetry",
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            print(f"✓ Sent: {domain}")
            return True
        else:
            print(f"✗ Failed: {domain} - {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    print(f"""
╔═══════════════════════════════════════╗
║     ShadowGuard Simple Agent          ║
║     Mock Service Discovery            ║
╚═══════════════════════════════════════╝

Agent ID: {AGENT_ID}
Backend:  {API_URL}
Mode:     Mock Discovery (No Admin Required)
""")
    
    # Test backend connection
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✓ Backend connection successful")
        else:
            print("✗ Backend connection failed")
            return
    except Exception as e:
        print(f"✗ Cannot connect to backend: {e}")
        return
    
    print("\n[*] Starting mock service discovery...\n")
    
    try:
        while True:
            # Randomly select a domain to "discover"
            domain = random.choice(MOCK_DOMAINS)
            process_name = f"{domain.split('.')[0]}.exe"
            
            print(f"🔍 Discovered: {domain}")
            send_telemetry(domain, process_name)
            
            # Wait 5-15 seconds between discoveries
            sleep_time = random.randint(5, 15)
            print(f"💤 Waiting {sleep_time} seconds...\n")
            time.sleep(sleep_time)
            
    except KeyboardInterrupt:
        print("\n[*] Agent stopped by user")

if __name__ == "__main__":
    main()