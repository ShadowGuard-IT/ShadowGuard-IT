"""
Enhanced Dashboard with Charts and Analytics
Phase 2 Enhancement
"""
import streamlit as st
import requests
import pandas as pd
import time
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(
    page_title="ShadowGuard Dashboard", 
    layout="wide",
    page_icon="🛡️"
)

API_URL = "http://localhost:8000"

# Custom CSS for better styling
st.markdown("""
<style>
    .risk-high {
        background-color: #ff4444;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .risk-medium {
        background-color: #ffaa00;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .risk-low {
        background-color: #44ff44;
        color: black;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

def get_services():
    try:
        response = requests.get(f"{API_URL}/services", timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []

def update_status(service_id, status):
    try:
        requests.post(f"{API_URL}/services/{service_id}/status", json={"status": status}, timeout=5)
        st.success(f"Service {status}!")
        time.sleep(0.5)
        st.rerun()
    except Exception as e:
        st.error(f"Failed to update status: {e}")

def get_risk_color(risk_score):
    if risk_score <= 3.5:
        return "low"
    elif risk_score <= 6.5:
        return "medium"
    else:
        return "high"

def get_risk_category(risk_score):
    if risk_score <= 3.5:
        return "LOW"
    elif risk_score <= 6.5:
        return "MEDIUM"
    else:
        return "HIGH"

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/150x50/4CAF50/FFFFFF?text=ShadowGuard", use_container_width=True)
    st.markdown("---")
    
    # System Status
    st.header("System Status")
    try:
        response = requests.get(f"{API_URL}/services", timeout=2)
        if response.status_code == 200:
            st.success("🟢 Backend Online")
        else:
            st.error("🔴 Backend Error")
    except:
        st.error("🔴 Backend Offline")
    
    st.info("🟢 Agent Active")
    
    st.markdown("---")
    
    # Navigation
    st.header("Navigation")
    page = st.radio("Go to", ["Dashboard", "Services", "Analytics", "Settings"])
    
    st.markdown("---")
    st.caption(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")

# Main Content
st.title("🛡️ ShadowGuard - Shadow IT Discovery")

if page == "Dashboard":
    # Metrics Row
    services = get_services()
    
    if services:
        df = pd.DataFrame(services)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Services", len(services))
        
        with col2:
            high_risk = len(df[df['risk_score'] > 6.5])
            st.metric("High Risk", high_risk, delta=None if high_risk == 0 else f"{high_risk} alerts")
        
        with col3:
            pending = len(df[df['status'] == 'pending'])
            st.metric("Pending Review", pending)
        
        with col4:
            approved = len(df[df['status'] == 'approved'])
            st.metric("Approved", approved)
        
        st.markdown("---")
        
        # Quick Actions
        st.subheader("⚠️ High Risk Services Requiring Attention")
        high_risk_services = df[df['risk_score'] > 6.5].sort_values('risk_score', ascending=False)
        
        if not high_risk_services.empty:
            for _, service in high_risk_services.head(5).iterrows():
                col1, col2, col3, col4 = st.columns([3, 2, 1, 2])
                
                with col1:
                    st.write(f"**{service['name']}**")
                    st.caption(service['domain'])
                
                with col2:
                    risk_cat = get_risk_category(service['risk_score'])
                    st.markdown(f"<span class='risk-{get_risk_color(service['risk_score'])}'>{risk_cat} - {service['risk_score']}</span>", unsafe_allow_html=True)
                
                with col3:
                    st.write(service['status'].upper())
                
                with col4:
                    if service['status'] == 'pending':
                        col_a, col_b = st.columns(2)
                        with col_a:
                            if st.button("✓", key=f"app_{service['id']}", help="Approve"):
                                update_status(service['id'], "approved")
                        with col_b:
                            if st.button("✗", key=f"blk_{service['id']}", help="Block"):
                                update_status(service['id'], "blocked")
                
                st.divider()
        else:
            st.success("No high-risk services detected!")

elif page == "Services":
    st.subheader("All Discovered Services")
    
    services = get_services()
    
    if services:
        df = pd.DataFrame(services)
        
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            status_filter = st.multiselect("Status", options=['pending', 'approved', 'blocked'], default=['pending', 'approved', 'blocked'])
        
        with col2:
            risk_filter = st.select_slider("Risk Level", options=['All', 'Low', 'Medium', 'High'], value='All')
        
        with col3:
            search = st.text_input("Search", placeholder="Search by domain...")
        
        # Apply filters
        filtered_df = df[df['status'].isin(status_filter)]
        
        if risk_filter != 'All':
            if risk_filter == 'Low':
                filtered_df = filtered_df[filtered_df['risk_score'] <= 3.5]
            elif risk_filter == 'Medium':
                filtered_df = filtered_df[(filtered_df['risk_score'] > 3.5) & (filtered_df['risk_score'] <= 6.5)]
            else:
                filtered_df = filtered_df[filtered_df['risk_score'] > 6.5]
        
        if search:
            filtered_df = filtered_df[filtered_df['domain'].str.contains(search, case=False)]
        
        st.write(f"Showing {len(filtered_df)} of {len(df)} services")
        
        # Display table
        for _, service in filtered_df.iterrows():
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([2, 2, 1, 1, 2])
                
                with col1:
                    st.write(f"**{service['name']}**")
                
                with col2:
                    st.write(service['domain'])
                
                with col3:
                    risk_cat = get_risk_category(service['risk_score'])
                    st.markdown(f"<span class='risk-{get_risk_color(service['risk_score'])}'>{service['risk_score']}</span>", unsafe_allow_html=True)
                
                with col4:
                    st.write(service['status'].upper())
                
                with col5:
                    if service['status'] == 'pending':
                        col_a, col_b = st.columns(2)
                        with col_a:
                            if st.button("Approve", key=f"srv_app_{service['id']}"):
                                update_status(service['id'], "approved")
                        with col_b:
                            if st.button("Block", key=f"srv_blk_{service['id']}"):
                                update_status(service['id'], "blocked")
                    else:
                        st.caption(f"✓ {service['status']}")
                
                st.divider()
    else:
        st.info("No services detected yet. Waiting for agent telemetry...")

elif page == "Analytics":
    st.subheader("📊 Analytics & Insights")
    
    services = get_services()
    
    if services and len(services) > 0:
        df = pd.DataFrame(services)
        
        # Risk Distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Risk Distribution")
            df['risk_category'] = df['risk_score'].apply(get_risk_category)
            risk_counts = df['risk_category'].value_counts()
            
            fig = px.pie(
                values=risk_counts.values,
                names=risk_counts.index,
                color=risk_counts.index,
                color_discrete_map={'LOW': '#44ff44', 'MEDIUM': '#ffaa00', 'HIGH': '#ff4444'},
                title="Services by Risk Level"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### Status Distribution")
            status_counts = df['status'].value_counts()
            
            fig = px.bar(
                x=status_counts.index,
                y=status_counts.values,
                labels={'x': 'Status', 'y': 'Count'},
                title="Services by Status",
                color=status_counts.index
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Top Risky Services
        st.markdown("### Top 10 Riskiest Services")
        top_risky = df.nlargest(10, 'risk_score')[['name', 'domain', 'risk_score', 'status']]
        
        fig = px.bar(
            top_risky,
            x='risk_score',
            y='name',
            orientation='h',
            color='risk_score',
            color_continuous_scale=['green', 'yellow', 'red'],
            title="Risk Scores"
        )
        st.plotly_chart(fig, use_container_width=True)
        
    else:
        st.info("No data available for analytics yet.")

elif page == "Settings":
    st.subheader("⚙️ Settings")
    
    st.markdown("### Risk Scoring Configuration")
    st.info("Risk scoring weights (Phase 2 feature)")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.slider("Reputation Weight", 0, 100, 40, disabled=True)
        st.slider("Data Exposure Weight", 0, 100, 30, disabled=True)
    
    with col2:
        st.slider("User Role Weight", 0, 100, 15, disabled=True)
        st.slider("Activity Anomaly Weight", 0, 100, 15, disabled=True)
    
    st.markdown("---")
    
    st.markdown("### Agent Configuration")
    st.number_input("Check Interval (seconds)", value=5, disabled=True)
    st.checkbox("Enable DNS Monitoring", value=True, disabled=True)
    st.checkbox("Enable Process Monitoring", value=True, disabled=True)
    
    st.markdown("---")
    
    st.markdown("### Database")
    if st.button("Export Data (CSV)"):
        services = get_services()
        if services:
            df = pd.DataFrame(services)
            csv = df.to_csv(index=False)
            st.download_button("Download CSV", csv, "shadowguard_export.csv", "text/csv")
        else:
            st.warning("No data to export")

# Auto-refresh toggle
st.markdown("---")
auto_refresh = st.checkbox("Auto-refresh (5s)", value=False)
if auto_refresh:
    time.sleep(5)
    st.rerun()
