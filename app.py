# Run Instructions:
# 1. Install dependencies: pip install streamlit requests
# 2. Run the application: streamlit run app.py --server.headless=true --browser.gatherUsageStats=false

import streamlit as st
import requests
import datetime
import json
import os

# Helper to manually load environment variables from a local .env file
if os.path.exists(".env"):
    with open(".env", "r") as f:
        for line in f:
            # Skip empty lines or comments
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.strip().split("=", 1)
                os.environ[k.strip()] = v.strip()

# Set up page configuration
st.set_page_config(
    page_title="Streamlit CRM with Dual HubSpot & Pipedrive Integration",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium UI & UX (Dual Integration Theme: HubSpot Orange & Pipedrive Green)
st.markdown("""
<style>
    /* Google Font Import */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    /* Apply Font and global styles */
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Main App Background */
    .stApp {
        background-color: #F8FAFC;
    }
    
    /* Styled Kanban Columns */
    div[data-testid="column"] {
        background-color: #FFFFFF;
        padding: 1.5rem;
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(108, 93, 211, 0.02);
        border: 1px solid #EEF2F6;
        min-height: 450px;
    }
    
    /* Header card with HubSpot-Pipedrive gradient theme */
    .header-card {
        background: linear-gradient(135deg, #FF7A59 0%, #25D366 100%);
        padding: 2.2rem;
        border-radius: 20px;
        margin-bottom: 2rem;
        color: white;
        text-align: left;
        box-shadow: 0 10px 25px rgba(255, 122, 89, 0.15);
        position: relative;
        overflow: hidden;
    }
    
    .header-card::after {
        content: '';
        position: absolute;
        width: 300px;
        height: 300px;
        background: rgba(255, 255, 255, 0.05);
        border-radius: 50%;
        top: -100px;
        right: -100px;
        pointer-events: none;
    }

    /* Column titles styling */
    .column-title {
        font-size: 1.25rem;
        font-weight: 700;
        margin-bottom: 1.2rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    /* Kanban Lead Card CSS classes */
    .lead-card {
        background-color: #FFFFFF;
        padding: 1.2rem;
        border-radius: 12px;
        border: 1px solid #E4E8F0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.02);
        margin-bottom: 1rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .lead-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 15px rgba(108, 93, 211, 0.08);
        border-color: #6C5DD3;
    }
    
    /* Button custom style (Dual Gradient style) */
    div.stButton > button {
        background: linear-gradient(135deg, #FF7A59 0%, #25D366 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        padding: 0.5rem 1rem !important;
        transition: all 0.3s ease !important;
        width: 100%;
        box-shadow: 0 4px 10px rgba(108, 93, 211, 0.2) !important;
    }
    
    div.stButton > button:hover {
        background: linear-gradient(135deg, #E6613F 0%, #1E9E4C 100%) !important;
        box-shadow: 0 6px 15px rgba(108, 93, 211, 0.3) !important;
        transform: translateY(-1px);
    }
    
    div.stButton > button:active {
        transform: translateY(1px);
    }
    
    /* Stat Badge */
    .stat-badge {
        background-color: rgba(0, 0, 0, 0.05);
        color: #4A5568;
        padding: 2px 8px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    
    /* Platform log badges */
    .platform-badge-hs {
        background-color: #FFEBE5;
        color: #FF7A59;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 4px;
        text-transform: uppercase;
    }
    
    .platform-badge-pd {
        background-color: #E5FFE8;
        color: #25D366;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 4px;
        text-transform: uppercase;
    }
</style>
""", unsafe_allow_html=True)

# API Endpoint Configurations
HUBSPOT_API_URL = "https://api.hubapi.com/crm/v3/objects/contacts"
PIPEDRIVE_ENDPOINT = "https://api.pipedrive.com/v1/persons"

# Database initialization using Streamlit Session State
def init_database(force=False):
    if "prospects" not in st.session_state or force:
        st.session_state.prospects = [
            {
                "id": 1, 
                "name": "Bruce Wayne", 
                "email": "bruce@wayne.com", 
                "company": "Wayne Ent", 
                "status": "Connection Sent"
            },
            {
                "id": 2, 
                "name": "Tony Stark", 
                "email": "tony@stark.com", 
                "company": "Stark Ind", 
                "status": "Connection Sent"
            }
        ]
    if "crm_logs" not in st.session_state or force:
        st.session_state.crm_logs = []

init_database()

# Sidebar Configuration
with st.sidebar:
    st.image("https://img.icons8.com/color/96/api.png", width=55)
    st.markdown("### CRM Dual Sync Settings")
    st.markdown("Tests parallel native integrations with HubSpot & Pipedrive APIs.")
    
    st.divider()
    st.markdown("#### 🔑 API Credentials")
    
    # Load defaults from environment variables (populated by .env file)
    default_hs_pat = os.environ.get("HUBSPOT_PAT", "")
    default_pd_token = os.environ.get("PIPEDRIVE_TOKEN", "")
    
    hubspot_pat = st.text_input("HubSpot Private Access Token (PAT)", value=default_hs_pat, type="password")
    pipedrive_token = st.text_input("Pipedrive API Token", value=default_pd_token, type="password")
    
    if not hubspot_pat or not pipedrive_token:
        st.warning("⚠️ Enter credentials to enable live API delivery.")
    
    st.divider()
    
    # Reset Database
    if st.button("🔄 Reset CRM Board", key="reset_db_btn"):
        init_database(force=True)
        st.toast("Database & logs reset to original Bruce & Tony leads!", icon="🔄")
        st.rerun()

    st.divider()
    st.info("""
    **Security Notice:**
    API credentials are loaded securely from your local `.env` file (which is ignored by Git). You can also edit them directly in the fields above.
    """)

# Native CRM dual sync logic
def push_to_crms(prospect_id, hs_pat, pd_token):
    # Find prospect
    target_prospect = None
    for prospect in st.session_state.prospects:
        if prospect["id"] == prospect_id:
            target_prospect = prospect
            break
            
    if target_prospect:
        # Update local status to Replied
        target_prospect["status"] = "Replied"
        
        # --- HubSpot Integration Push ---
        name_parts = target_prospect["name"].strip().split(maxsplit=1)
        firstname = name_parts[0] if name_parts else ""
        lastname = name_parts[1] if len(name_parts) > 1 else ""
        
        hs_payload = {
            "properties": {
                "firstname": firstname,
                "lastname": lastname,
                "email": target_prospect["email"],
                "company": target_prospect["company"]
            }
        }
        
        if hs_pat:
            try:
                hs_headers = {
                    "Authorization": f"Bearer {hs_pat}",
                    "Content-Type": "application/json"
                }
                response = requests.post(HUBSPOT_API_URL, json=hs_payload, headers=hs_headers, timeout=10)
                
                st.session_state.crm_logs.insert(0, {
                    "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                    "prospect_name": target_prospect["name"],
                    "platform": "HubSpot",
                    "status_code": response.status_code,
                    "response_text": response.text,
                    "payload": hs_payload,
                    "success": (response.status_code == 201)
                })
            except Exception as e:
                st.session_state.crm_logs.insert(0, {
                    "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                    "prospect_name": target_prospect["name"],
                    "platform": "HubSpot",
                    "status_code": "CONNECTION_ERROR",
                    "response_text": str(e),
                    "payload": hs_payload,
                    "success": False
                })
        else:
            st.session_state.crm_logs.insert(0, {
                "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                "prospect_name": target_prospect["name"],
                "platform": "HubSpot",
                "status_code": "SKIPPED",
                "response_text": "Missing HubSpot PAT key. Operations skipped.",
                "payload": hs_payload,
                "success": False
            })

        # --- Pipedrive Integration Push ---
        pd_payload = {
            "name": target_prospect["name"],
            "email": [
                {
                    "value": target_prospect["email"],
                    "primary": True
                }
            ]
        }
        
        if pd_token:
            try:
                pd_url = f"{PIPEDRIVE_ENDPOINT}?api_token={pd_token}"
                response = requests.post(pd_url, json=pd_payload, timeout=10)
                
                st.session_state.crm_logs.insert(0, {
                    "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                    "prospect_name": target_prospect["name"],
                    "platform": "Pipedrive",
                    "status_code": response.status_code,
                    "response_text": response.text,
                    "payload": pd_payload,
                    "success": (response.status_code in [200, 201])
                })
            except Exception as e:
                st.session_state.crm_logs.insert(0, {
                    "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                    "prospect_name": target_prospect["name"],
                    "platform": "Pipedrive",
                    "status_code": "CONNECTION_ERROR",
                    "response_text": str(e),
                    "payload": pd_payload,
                    "success": False
                })
        else:
            st.session_state.crm_logs.insert(0, {
                "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                "prospect_name": target_prospect["name"],
                "platform": "Pipedrive",
                "status_code": "SKIPPED",
                "response_text": "Missing Pipedrive API Token key. Operations skipped.",
                "payload": pd_payload,
                "success": False
            })

# Main Header Title Card
st.markdown("""
<div class="header-card">
    <div style="font-size: 0.85rem; text-transform: uppercase; letter-spacing: 2px; font-weight: 600; opacity: 0.9; margin-bottom: 4px;">CRM Visualizer</div>
    <h1 style="margin: 0; font-size: 2.3rem; font-weight: 700; color: white;">⚡ HubSpot & Pipedrive Dual Sync Board</h1>
    <p style="margin: 8px 0 0 0; opacity: 0.9; font-weight: 300; font-size: 1rem;">
        Testing simultaneous direct API deliveries of replied LinkedIn leads to CRM accounts
    </p>
</div>
""", unsafe_allow_html=True)

# Display toast indicators based on last entries in crm_logs
if st.session_state.crm_logs:
    recent_logs = st.session_state.crm_logs[:2]
    for log in reversed(recent_logs):
        p_name = log["prospect_name"]
        plat = log["platform"]
        if log["success"]:
            st.toast(f"✅ Successful sync: {p_name} pushed to {plat}!", icon="🎉")
        else:
            st.toast(f"⚠️ Failed sync: {p_name} to {plat} (HTTP {log['status_code']})", icon="🚨")

# Kanban Pipeline Columns layout
col_scraped, col_sent, col_replied = st.columns(3)

# Group prospects by status
scraped_leads = [p for p in st.session_state.prospects if p["status"] == "Scraped"]
sent_leads = [p for p in st.session_state.prospects if p["status"] == "Connection Sent"]
replied_leads = [p for p in st.session_state.prospects if p["status"] == "Replied"]

# --- 1. Scraped Column ---
with col_scraped:
    st.markdown("""
    <div class="column-title" style="color: #64748B; border-color: #CBD5E1;">
        <span>📥 Scraped</span>
        <span class="stat-badge">0</span>
    </div>
    """, unsafe_allow_html=True)
    
    if not scraped_leads:
        st.markdown("<p style='color: #94A3B8; text-align: center; margin-top: 3rem; font-style: italic;'>No scraped leads</p>", unsafe_allow_html=True)
    else:
        for lead in scraped_leads:
            st.markdown(f"""
            <div class="lead-card">
                <div style="font-weight: 600; font-size: 1.1rem; color: #1E293B;">{lead['name']}</div>
                <div style="font-size: 0.85rem; color: #64748B; margin: 4px 0 8px 0; font-weight: 500;">🏢 {lead['company']}</div>
                <div style="font-size: 0.8rem; color: #94A3B8; font-family: monospace;">✉️ {lead['email']}</div>
            </div>
            """, unsafe_allow_html=True)

# --- 2. Connection Sent Column ---
with col_sent:
    st.markdown(f"""
    <div class="column-title" style="color: #FF7A59; border-color: #FFC5B5;">
        <span>⚡ Connection Sent</span>
        <span class="stat-badge">{len(sent_leads)}</span>
    </div>
    """, unsafe_allow_html=True)
    
    if not sent_leads:
        st.markdown("<p style='color: #94A3B8; text-align: center; margin-top: 3rem; font-style: italic;'>All leads replied & synced</p>", unsafe_allow_html=True)
    else:
        for lead in sent_leads:
            with st.container():
                st.markdown(f"""
                <div style="font-weight: 600; font-size: 1.1rem; color: #1E293B;">{lead['name']}</div>
                <div style="font-size: 0.85rem; color: #64748B; margin: 4px 0 8px 0; font-weight: 600;">🏢 {lead['company']}</div>
                <div style="font-size: 0.8rem; color: #94A3B8; font-family: monospace; margin-bottom: 12px;">✉️ {lead['email']}</div>
                """, unsafe_allow_html=True)
                
                # Action button to trigger dual CRM push with credentials
                if st.button("💬 Simulate Reply & Push to CRMs", key=f"btn_reply_{lead['id']}", use_container_width=True):
                    push_to_crms(lead["id"], hubspot_pat, pipedrive_token)
                    st.rerun()
                st.markdown("<div style='margin-bottom: 0.5rem;'></div>", unsafe_allow_html=True)

# --- 3. Replied Column ---
with col_replied:
    st.markdown(f"""
    <div class="column-title" style="color: #25D366; border-color: #A7F3D0;">
        <span>🎉 Replied (Synced)</span>
        <span class="stat-badge">{len(replied_leads)}</span>
    </div>
    """, unsafe_allow_html=True)
    
    if not replied_leads:
        st.markdown("<p style='color: #94A3B8; text-align: center; margin-top: 3rem; font-style: italic;'>Waiting for replies...</p>", unsafe_allow_html=True)
    else:
        for lead in replied_leads:
            st.markdown(f"""
            <div class="lead-card" style="border-left: 4px solid #25D366;">
                <div style="font-weight: 600; font-size: 1.1rem; color: #1E293B;">{lead['name']}</div>
                <div style="font-size: 0.85rem; color: #64748B; margin: 4px 0 8px 0; font-weight: 500;">🏢 {lead['company']}</div>
                <div style="font-size: 0.8rem; color: #94A3B8; font-family: monospace; margin-bottom: 6px;">✉️ {lead['email']}</div>
                <span style="background-color: #D1FAE5; color: #065F46; font-size: 0.75rem; padding: 2px 8px; border-radius: 12px; font-weight: 600; text-transform: uppercase;">HubSpot & Pipedrive Synced</span>
            </div>
            """, unsafe_allow_html=True)

# ==========================================
# CRM SYNC LOGS & DEBUGGING SECTION
# ==========================================
st.divider()
st.markdown("### 📋 CRM Transactions API Log")

if st.session_state.crm_logs:
    for idx, log in enumerate(st.session_state.crm_logs):
        status_icon = "🟢" if log["success"] else "🔴"
        status_text = f"HTTP {log['status_code']}" if log["success"] else f"FAILED (HTTP {log['status_code']})"
        
        with st.expander(f"{status_icon} [{log['timestamp']}] {log['prospect_name']} ➡️ {log['platform']} ({status_text})", expanded=(idx < 2)):
            col_req, col_res = st.columns(2)
            with col_req:
                st.markdown("**Dispatched Payload:**")
                st.code(json.dumps(log["payload"], indent=2), language="json")
            with col_res:
                st.markdown("**API Response:**")
                try:
                    parsed_res = json.loads(log["response_text"])
                    st.code(json.dumps(parsed_res, indent=2), language="json")
                except:
                    st.code(log["response_text"])
else:
    st.info("No API syncs performed yet. Click 'Simulate Reply & Push to CRMs' to trigger parallel API deliveries.")
