import asyncio
import httpx
import socket
import os
import sys
from threading import Thread
from config import API_URL, AGENT_ID, CHECK_INTERVAL, AGENT_TOKEN, USE_TLS
import requests
from monitors.dns_monitor import DNSMonitor
from monitors.process_monitor import ProcessMonitor
from monitors.browser_monitor import BrowserMonitor
import ssl
import logging

# Generate agent ID if not set
if not AGENT_ID:
    AGENT_ID_VALUE = f"{socket.gethostname()}-{os.getpid()}"
else:
    AGENT_ID_VALUE = AGENT_ID

print(f"""
╔═══════════════════════════════════════╗
║     ShadowGuard Agent v2.0            ║
║     Shadow IT Detection Agent         ║
╚═══════════════════════════════════════╝

Agent ID: {AGENT_ID_VALUE}
Backend:  {API_URL}
Mode:     Real-time DNS + Process Monitoring
""")

# Track sent domains to avoid duplicates
sent_domains = set()

def send_telemetry(domain: str, process_name: str = "unknown"):
    """Send telemetry to backend API with authentication"""
    
    # Skip duplicates
    if domain in sent_domains:
        return
    
    sent_domains.add(domain)
    
    try:
        payload = {
            "agent_id": AGENT_ID_VALUE,
            "hostname": socket.gethostname(),
            "username": os.getenv("USERNAME", "unknown"),
            "domain": domain,
            "process_name": process_name,
            "event_type": "dns_query"
        }
        
        headers = {
            "Authorization": f"Bearer {AGENT_TOKEN}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(
            f"{API_URL}/api/telemetry",
            json=payload,
            headers=headers,
            timeout=3
        )
        
        if response.status_code == 200:
            print(f"✓ Detected: {domain} ({process_name})")
        else:
            print(f"✗ Failed: {domain} - {response.status_code}")
            
    except Exception as e:
        pass

def sync_callback(domain: str, process: str):
    """Synchronous callback wrapper for monitors"""
    try:
        import threading
        thread = threading.Thread(target=lambda: send_telemetry(domain, process))
        thread.daemon = True
        thread.start()
    except Exception as e:
        pass

async def main():
    """Main agent loop"""
    
    print("\n[*] Starting monitoring modules...\n")
    
    # 1. Browser History Scan (one-time on startup)
    try:
        browser_monitor = BrowserMonitor(sync_callback)
        browser_monitor.start()
    except Exception as e:
        print(f"[Browser Monitor] Skipped: {e}")
    
    # 2. DNS Monitor (requires admin privileges)
    dns_monitor = DNSMonitor(sync_callback)
    dns_thread = Thread(target=dns_monitor.start, daemon=True)
    
    try:
        dns_thread.start()
        print("[DNS Monitor] Started (requires admin privileges)")
    except Exception as e:
        print(f"[DNS Monitor] Failed: {e}")
        print("[!] Run as Administrator for DNS monitoring")
    
    # 3. Process Monitor (fallback if DNS fails)
    process_monitor = ProcessMonitor(sync_callback)
    process_thread = Thread(target=process_monitor.start, daemon=True)
    process_thread.start()
    print("[Process Monitor] Started")
    
    print("\n[✓] Agent running. Press Ctrl+C to stop.\n")
    
    # Keep alive
    try:
        while True:
            await asyncio.sleep(60)
    except KeyboardInterrupt:
        print("\n[*] Shutting down agent...")
        dns_monitor.stop()
        process_monitor.stop()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[*] Agent stopped.")
        sys.exit(0)
