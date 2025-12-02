"""
Advanced Agent with Real DNS Sniffing and Process Monitoring
Phase 2 Enhancement
"""
import time
import requests
import psutil
import socket
import logging
from scapy.all import sniff, DNS, DNSQR
import threading
from collections import defaultdict

# Configuration
BACKEND_URL = "http://localhost:8000/telemetry"
CHECK_INTERVAL = 5  # seconds
DNS_CAPTURE_DURATION = 5  # seconds per capture cycle

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

# Known SaaS domains (simplified list for demo)
KNOWN_SAAS = {
    'dropbox.com': 'Dropbox',
    'slack.com': 'Slack',
    'wetransfer.com': 'WeTransfer',
    'github.com': 'GitHub',
    'notion.so': 'Notion',
    'airtable.com': 'Airtable',
    'figma.com': 'Figma',
    'miro.com': 'Miro',
    'asana.com': 'Asana',
    'trello.com': 'Trello',
}

class DNSMonitor:
    def __init__(self):
        self.dns_queries = defaultdict(int)
        self.lock = threading.Lock()
        
    def packet_handler(self, packet):
        """Handle captured DNS packets"""
        if packet.haslayer(DNS) and packet.haslayer(DNSQR):
            query = packet[DNSQR].qname.decode('utf-8').rstrip('.')
            with self.lock:
                self.dns_queries[query] += 1
    
    def capture_dns(self, duration=5):
        """Capture DNS queries for a specified duration"""
        try:
            logging.info(f"Starting DNS capture for {duration} seconds...")
            sniff(filter="udp port 53", prn=self.packet_handler, timeout=duration, store=0)
        except Exception as e:
            logging.error(f"DNS capture error: {e}")
    
    def get_and_clear_queries(self):
        """Get captured queries and clear the buffer"""
        with self.lock:
            queries = dict(self.dns_queries)
            self.dns_queries.clear()
        return queries

def get_process_connections():
    """
    Get active network connections with process information
    """
    connections = []
    try:
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED' and conn.raddr:
                try:
                    process = psutil.Process(conn.pid)
                    process_name = process.name()
                    
                    # Try to resolve IP to hostname
                    try:
                        hostname = socket.gethostbyaddr(conn.raddr.ip)[0]
                    except:
                        hostname = conn.raddr.ip
                    
                    connections.append({
                        'domain': hostname,
                        'process_name': process_name,
                        'ip_address': conn.raddr.ip,
                        'port': conn.raddr.port
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
    except Exception as e:
        logging.error(f"Error scanning connections: {e}")
    
    return connections

def match_saas_service(domain):
    """
    Match domain to known SaaS services
    """
    for saas_domain, saas_name in KNOWN_SAAS.items():
        if saas_domain in domain.lower():
            return saas_name
    return None

def send_telemetry(data):
    """Send telemetry to backend"""
    try:
        response = requests.post(BACKEND_URL, json=data, timeout=5)
        if response.status_code != 200:
            logging.error(f"Failed to send telemetry: {response.text}")
    except Exception as e:
        logging.error(f"Connection error: {e}")

def run_advanced_agent():
    """
    Advanced agent with DNS monitoring and process tracking
    """
    logging.info("ShadowGuard Advanced Agent Started...")
    logging.info("Monitoring DNS queries and network connections...")
    
    dns_monitor = DNSMonitor()
    
    # Start DNS capture in background thread
    def dns_capture_loop():
        while True:
            dns_monitor.capture_dns(DNS_CAPTURE_DURATION)
    
    dns_thread = threading.Thread(target=dns_capture_loop, daemon=True)
    dns_thread.start()
    
    while True:
        # 1. Get DNS queries
        dns_queries = dns_monitor.get_and_clear_queries()
        for domain, count in dns_queries.items():
            service_name = match_saas_service(domain)
            if service_name:
                logging.info(f"Detected SaaS via DNS: {service_name} ({domain})")
                send_telemetry({
                    'domain': domain,
                    'process_name': 'dns_query',
                    'ip_address': None
                })
        
        # 2. Get active connections
        connections = get_process_connections()
        seen_domains = set()
        
        for conn in connections:
            if conn['domain'] not in seen_domains:
                service_name = match_saas_service(conn['domain'])
                if service_name:
                    logging.info(f"Detected SaaS via connection: {service_name} ({conn['domain']}) - {conn['process_name']}")
                    send_telemetry(conn)
                    seen_domains.add(conn['domain'])
        
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    try:
        run_advanced_agent()
    except KeyboardInterrupt:
        logging.info("Agent stopped by user")
    except Exception as e:
        logging.error(f"Agent crashed: {e}")
