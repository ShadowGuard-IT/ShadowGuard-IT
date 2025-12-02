import psutil
import time
from typing import Callable, Set

class ProcessMonitor:
    """Monitor process network connections"""
    
    def __init__(self, callback: Callable):
        self.callback = callback
        self.running = False
        self.seen_connections: Set[tuple] = set()
    
    def start(self):
        """Start monitoring process connections"""
        self.running = True
        print("[Process Monitor] Starting process network monitoring...")
        
        while self.running:
            try:
                self.scan_processes()
                time.sleep(10)  # Check every 10 seconds
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"[Process Monitor] Error: {e}")
                time.sleep(5)
    
    def scan_processes(self):
        """Scan all processes for network connections"""
        for proc in psutil.process_iter(['pid', 'name', 'connections']):
            try:
                connections = proc.info.get('connections')
                if not connections:
                    continue
                
                process_name = proc.info.get('name', 'unknown')
                
                for conn in connections:
                    # Only track established connections
                    if conn.status != 'ESTABLISHED':
                        continue
                    
                    # Skip if no remote address
                    if not conn.raddr:
                        continue
                    
                    # Create unique identifier
                    conn_id = (process_name, conn.raddr.ip, conn.raddr.port)
                    
                    # Skip if already seen
                    if conn_id in self.seen_connections:
                        continue
                    
                    self.seen_connections.add(conn_id)
                    
                    # Try to resolve IP to domain (optional)
                    # For now, just track the IP
                    self.callback(conn.raddr.ip, process_name)
                    
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
    
    def stop(self):
        """Stop process monitoring"""
        self.running = False
