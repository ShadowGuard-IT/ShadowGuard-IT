from scapy.all import sniff, DNS, DNSQR, IP
import asyncio
from typing import Callable

class DNSMonitor:
    """Monitor DNS queries using Scapy packet sniffing"""
    
    def __init__(self, callback: Callable):
        self.callback = callback
        self.running = False
    
    def start(self):
        """Start DNS monitoring (requires admin/root privileges)"""
        self.running = True
        print("[DNS Monitor] Starting DNS packet capture...")
        
        try:
            # Capture UDP port 53 (DNS)
            sniff(
                filter="udp port 53",
                prn=self.process_packet,
                store=0,
                stop_filter=lambda x: not self.running
            )
        except PermissionError:
            print("[DNS Monitor] ERROR: Requires administrator privileges")
        except Exception as e:
            print(f"[DNS Monitor] Error: {e}")
    
    def process_packet(self, packet):
        """Process captured DNS packet"""
        try:
            if packet.haslayer(DNS) and packet.haslayer(DNSQR):
                # Extract domain from DNS query
                domain = packet[DNSQR].qname.decode('utf-8').rstrip('.')
                
                # Filter relevant domains
                if self.is_relevant(domain):
                    # Get process info if available
                    process_name = "unknown"
                    
                    # Send to callback (synchronous)
                    self.callback(domain, process_name)
        except Exception as e:
            pass  # Silently ignore packet processing errors
    
    def is_relevant(self, domain: str) -> bool:
        """Filter out noise and local domains"""
        # Skip patterns
        skip_patterns = [
            'local', 'localhost', 'arpa', 'internal',
            'wpad', 'isatap', '_msdcs', 'in-addr'
        ]
        
        domain_lower = domain.lower()
        
        # Skip if contains noise patterns
        if any(pattern in domain_lower for pattern in skip_patterns):
            return False
        
        # Skip if no TLD
        if '.' not in domain:
            return False
        
        # Skip Microsoft/Windows internal
        if domain_lower.endswith('.microsoft.com') or domain_lower.endswith('.windows.com'):
            return False
        
        return True
    
    def stop(self):
        """Stop DNS monitoring"""
        self.running = False
