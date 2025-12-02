#!/usr/bin/env python3
"""
ShadowGuard Supabase Setup Helper
Run this after configuring your .env file with Supabase credentials
"""

import os
from dotenv import load_dotenv
from supabase import create_client

def test_supabase_connection():
    """Test Supabase connection and create missing tables"""
    
    load_dotenv()
    
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_KEY")
    
    if not url or not key or "your-project" in url:
        print("ERROR: Please configure SUPABASE_URL and SUPABASE_SERVICE_KEY in .env file")
        print("\nExample:")
        print("SUPABASE_URL=https://your-project-id.supabase.co")
        print("SUPABASE_SERVICE_KEY=your_service_role_key_here")
        return False
    
    try:
        print("Testing Supabase connection...")
        supabase = create_client(url, key)
        
        # Test connection by querying services table
        result = supabase.table("services").select("*").limit(1).execute()
        print("SUCCESS: Supabase connection successful!")
        
        # Check if tables exist
        tables_to_check = ["services", "telemetry_events"]
        for table in tables_to_check:
            try:
                supabase.table(table).select("id").limit(1).execute()
                print(f"SUCCESS: Table '{table}' exists")
            except Exception as e:
                print(f"ERROR: Table '{table}' missing or inaccessible")
                print(f"   Error: {e}")
        
        return True
        
    except Exception as e:
        print(f"ERROR: Supabase connection failed: {e}")
        print("\nPlease check:")
        print("1. Your Supabase URL is correct")
        print("2. Your service role key is correct")
        print("3. You've run the SQL setup script in Supabase")
        return False

def main():
    print("ShadowGuard Supabase Setup")
    print("=" * 40)
    
    if test_supabase_connection():
        print("\nSETUP COMPLETE! You can now start the system:")
        print("   Backend: uvicorn backend.main:app --port 8000")
        print("   Agent:   python agent/agent.py")
        print("   Dashboard: streamlit run dashboard/app.py")
    else:
        print("\nSETUP INCOMPLETE. Please fix the issues above.")

if __name__ == "__main__":
    main()