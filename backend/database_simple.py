import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "shadowguard.db"

def get_db():
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain TEXT UNIQUE NOT NULL,
            service_name TEXT,
            category TEXT,
            risk_score REAL DEFAULT 5.0,
            status TEXT DEFAULT 'pending',
            first_seen TEXT,
            last_seen TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS telemetry_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_id TEXT,
            hostname TEXT,
            username TEXT,
            domain TEXT,
            process_name TEXT,
            event_type TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()
