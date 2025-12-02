import os
import sqlite3
import json
from pathlib import Path
from typing import Callable, List, Set
from datetime import datetime, timedelta

class BrowserMonitor:
    """Monitor browser history for cloud service usage"""
    
    def __init__(self, callback: Callable):
        self.callback = callback
        self.seen_domains: Set[str] = set()
    
    def get_chrome_history_path(self) -> Path:
        """Get Chrome history database path"""
        if os.name == 'nt':  # Windows
            base = Path(os.getenv('LOCALAPPDATA'))
            return base / 'Google' / 'Chrome' / 'User Data' / 'Default' / 'History'
        else:  # macOS/Linux
            base = Path.home()
            return base / '.config' / 'google-chrome' / 'Default' / 'History'
    
    def get_edge_history_path(self) -> Path:
        """Get Edge history database path"""
        if os.name == 'nt':  # Windows
            base = Path(os.getenv('LOCALAPPDATA'))
            return base / 'Microsoft' / 'Edge' / 'User Data' / 'Default' / 'History'
        return None
    
    def extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc
        except:
            return ""
    
    def scan_browser_history(self, history_path: Path, hours_back: int = 24) -> List[str]:
        """Scan browser history for recent domains"""
        domains = []
        
        if not history_path.exists():
            return domains
        
        try:
            # Copy database to avoid lock issues
            temp_path = history_path.parent / 'History_temp'
            import shutil
            shutil.copy2(history_path, temp_path)
            
            conn = sqlite3.connect(str(temp_path))
            cursor = conn.cursor()
            
            # Get recent URLs (Chrome/Edge use webkit timestamp)
            cutoff_time = (datetime.now() - timedelta(hours=hours_back)).timestamp() * 1000000
            
            query = """
                SELECT url, title, visit_count 
                FROM urls 
                WHERE last_visit_time > ?
                ORDER BY last_visit_time DESC
                LIMIT 1000
            """
            
            cursor.execute(query, (cutoff_time,))
            
            for row in cursor.fetchall():
                url = row[0]
                domain = self.extract_domain(url)
                
                if domain and domain not in self.seen_domains:
                    domains.append(domain)
                    self.seen_domains.add(domain)
            
            conn.close()
            
            # Clean up temp file
            temp_path.unlink()
            
        except Exception as e:
            print(f"[Browser Monitor] Error scanning history: {e}")
        
        return domains
    
    def start(self):
        """Start browser history monitoring"""
        print("[Browser Monitor] Scanning browser history...")
        
        # Scan Chrome
        chrome_path = self.get_chrome_history_path()
        chrome_domains = self.scan_browser_history(chrome_path)
        
        for domain in chrome_domains:
            self.callback(domain, "chrome.exe")
        
        # Scan Edge
        edge_path = self.get_edge_history_path()
        if edge_path:
            edge_domains = self.scan_browser_history(edge_path)
            for domain in edge_domains:
                self.callback(domain, "msedge.exe")
        
        print(f"[Browser Monitor] Found {len(chrome_domains) + len(edge_domains if edge_path else [])} unique domains")
