import streamlit as st
import requests
import pandas as pd
import time

st.set_page_config(page_title="ShadowGuard Dashboard", layout="wide")

API_URL = "http://localhost:8000"

st.title("🛡️ ShadowGuard - Shadow IT Discovery")

# Sidebar for stats
st.sidebar.header("System Status")
st.sidebar.success("Backend: Online")
st.sidebar.info("Agent: Active")

def get_services():
    try:
        response = requests.get(f"{API_URL}/services")
        if response.status_code == 200:
            return response.json()
        return []
    except:
        st.error("Could not connect to backend.")
        return []

def update_status(service_id, status):
    requests.post(f"{API_URL}/services/{service_id}/status", json={"status": status})
    st.rerun()

# Main Content
st.subheader("Discovered Cloud Services")

services = get_services()

if services:
    # Convert to DataFrame for better display
    df = pd.DataFrame(services)
    
    # Reorder columns
    cols = ["name", "domain", "risk_score", "status", "first_seen", "id"]
    df = df[cols]
    
    # Display as a table with some formatting
    # We'll use columns to create a custom row layout for actions
    
    # Header
    c1, c2, c3, c4, c5 = st.columns([2, 2, 1, 1, 2])
    c1.markdown("**Service Name**")
    c2.markdown("**Domain**")
    c3.markdown("**Risk Score**")
    c4.markdown("**Status**")
    c5.markdown("**Actions**")
    
    for service in services:
        c1, c2, c3, c4, c5 = st.columns([2, 2, 1, 1, 2])
        c1.write(service["name"])
        c2.write(service["domain"])
        
        # Color code risk
        risk = service["risk_score"]
        color = "green"
        if risk > 4: color = "orange"
        if risk > 7: color = "red"
        c3.markdown(f":{color}[{risk}]")
        
        c4.write(service["status"])
        
        with c5:
            if service["status"] == "pending":
                if st.button("Approve", key=f"app_{service['id']}"):
                    update_status(service['id'], "approved")
                if st.button("Block", key=f"blk_{service['id']}"):
                    update_status(service['id'], "blocked")
            else:
                st.write(f"marked as {service['status']}")
        
        st.divider()

else:
    st.info("No services detected yet. Waiting for agent telemetry...")

# Auto-refresh
if st.checkbox("Auto-refresh (5s)", value=True):
    time.sleep(5)
    st.rerun()
