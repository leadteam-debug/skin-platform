#!/usr/bin/env python3
"""
SKIN Unified Dashboard - Streamlit Frontend
Three-layer platform: Discovery → Development → Operation
Tier-based filtering (no blocking) - users see what their tier enables
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import sys
from pathlib import Path
from datetime import datetime

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.skin.orchestrator import CONCORDIA
from src.skin.orchestrator.models import OrchestratorRequest, AgentType
from src.skin.agents import SOLARA, SENTIUS, VIGILIS
from src.skin.learning import AuditableLearningLoop

# Page configuration
st.set_page_config(
    page_title="SKIN Platform",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        border-radius: 4px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
    }
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 15px;
        text-align: center;
    }
    .upgrade-banner {
        background: linear-gradient(90deg, #ff6b6b, #ff8e53);
        border-radius: 10px;
        padding: 10px;
        text-align: center;
        color: white;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Session state initialization
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = True
if 'user_tier' not in st.session_state:
    st.session_state.user_tier = "free"
if 'user_id' not in st.session_state:
    st.session_state.user_id = "demo_user"
if 'current_project' not in st.session_state:
    st.session_state.current_project = None

# Initialize agents
@st.cache_resource
def get_orchestrator():
    learning = AuditableLearningLoop(Path("./data/learning"))
    solara = SOLARA(learning_loop=learning)
    sentius = SENTIUS(learning_loop=learning)
    vigilis = VIGILIS(learning_loop=learning)
    
    concordia = CONCORDIA()
    concordia.register_agent_handler(AgentType.SOLARA, solara.handle)
    concordia.register_agent_handler(AgentType.SENTIUS, sentius.handle)
    concordia.register_agent_handler(AgentType.VIGILIS, vigilis.handle)
    
    return concordia

concordia = get_orchestrator()

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/color/96/solar-panel.png", width=80)
    st.title("☀️ SKIN Platform")
    st.caption("Solar Knowledge & Intelligence Nexus")
    
    st.divider()
    
    # User info
    st.subheader("👤 User Profile")
    
    # Tier selector (for demo)
    tier_options = ["free", "pro", "enterprise", "government", "ultra"]
    current_tier_index = tier_options.index(st.session_state.user_tier) if st.session_state.user_tier in tier_options else 0
    selected_tier = st.selectbox(
        "Tier (Demo)",
        tier_options,
        index=current_tier_index,
        help="Select tier to see filtering in action (no blocking, just different content)"
    )
    st.session_state.user_tier = selected_tier
    
    # Show tier info
    from src.skin.governance.capability_filter import get_tier_profile
    profile = get_tier_profile(selected_tier)
    st.info(f"**Current Tier:** {profile.name}\n\n**Features:** {', '.join(profile.features[:4])}")
    
    if selected_tier == "free":
        st.markdown("""
        <div class="upgrade-banner">
        💡 Upgrade to Pro for CAD export, financial analysis, and more!
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    # Project selector
    st.subheader("📁 Project")
    projects = ["Namibia Solar Park", "Kenya Wind Farm", "New Project"]
    selected_project = st.selectbox("Select Project", projects)
    st.session_state.current_project = selected_project
    
    st.divider()
    
    # Quick stats
    st.subheader("📊 Quick Stats")
    st.metric("Projects", "3", "+2")
    st.metric("Scenarios", "12", "+5")
    st.metric("API Calls", "847", "+123")

# Main content
st.title(f"☀️ {st.session_state.current_project or 'SKIN Platform'}")
st.caption(f"Tier: {profile.name.upper()} | User: {st.session_state.user_id} | Real-time intelligence with governance")

# Create tabs for three layers
tabs = st.tabs(["📊 Dashboard", "🔍 Discovery (SENTIUS)", "🔧 Development (SOLARA)", "📈 Operation (VIGILIS)", "📄 Reports", "🧠 Learning"])

# ============================================================================
# TAB 1: Dashboard
# ============================================================================
with tabs[0]:
    st.header("Executive Dashboard")
    
    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Energy", "125,000 MWh", "+2.5%")
    with col2:
        st.metric("IRR", "14.2%", "+0.3%")
    with col3:
        st.metric("Capacity Factor", "28.5%", "-1.2%")
    with col4:
        st.metric("Weather Confidence", "95%", "+2%")
    
    # Cash flow chart
    st.subheader("💰 Cash Flow Projection")
    years = list(range(1, 21))
    cashflow = [-15_000_000] + [2_500_000] * 5 + [4_500_000] * 10 + [6_000_000] * 4
    
    fig = go.Figure()
    colors = ['lightcoral' if cf < 0 else 'lightgreen' for cf in cashflow]
    fig.add_trace(go.Bar(x=years, y=cashflow, marker_color=colors, name="Net Cash Flow"))
    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    fig.update_layout(title="Annual Net Cash Flow (USD)", xaxis_title="Year", yaxis_title="USD Millions", height=400)
    st.plotly_chart(fig, use_container_width=True)
    
    # Two-column layout for metrics
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Financial Metrics")
        fin_data = {
            "Metric": ["NPV", "IRR", "DSCR Min", "Payback", "LCOE"],
            "Value": ["$42.3M", "14.2%", "1.42x", "8.5 years", "$42.50/MWh"]
        }
        st.dataframe(pd.DataFrame(fin_data), hide_index=True, use_container_width=True)
    
    with col2:
        st.subheader("🌍 Impact Metrics")
        impact_data = {
            "Metric": ["CO₂ Avoided", "Jobs Created", "Local Content", "Land Use"],
            "Value": ["45,000 tons/year", "265", "65%", "125 hectares"]
        }
        st.dataframe(pd.DataFrame(impact_data), hide_index=True, use_container_width=True)
    
    # Tier-based upgrade prompts (no blocking, just helpful hints)
    if profile.name == "Free":
        st.info("💡 **Upgrade to Pro** to see detailed financial analysis, CAD export, and multi-source weather validation.")

# ============================================================================
# TAB 2: Discovery (SENTIUS)
# ============================================================================
with tabs[1]:
    st.header("🔍 Discovery Intelligence (SENTIUS)")
    st.caption("Market synthesis, opportunity scoring, policy analysis - with full governance")
    
    # Search/query input
    query = st.text_area(
        "Ask about opportunities, trends, or markets",
        "What are the best opportunities for solar in Southeast Asia?",
        height=100
    )
    
    if st.button("🔍 Analyze Opportunities", type="primary", use_container_width=True):
        with st.spinner("SENTIUS is analyzing market data..."):
            request = OrchestratorRequest(
                user_id=st.session_state.user_id,
                user_tier=st.session_state.user_tier,
                intent="discover",
                query=query,
                preferred_agent=AgentType.SENTIUS
            )
            response = concordia.process(request)
            
            if response.status == "success":
                opportunities = response.data.get("opportunities", [])
                
                if opportunities:
                    st.success(f"Found {len(opportunities)} opportunities")
                    
                    for opp in opportunities:
                        with st.expander(f"📍 {opp.get('location', 'Unknown')} - Score: {opp.get('score', 0)}/100"):
                            st.write(f"**Confidence:** {opp.get('confidence', 0):.1%}")
                            st.write(f"**Tier Info:** {response.data.get('governance', {}).get('user_tier', 'N/A')}")
                            
                            # Upgrade hint for free tier
                            if profile.name == "Free" and len(opportunities) > 1:
                                st.info("💡 Upgrade to Pro to see more opportunities and detailed analysis")
                else:
                    st.info("No opportunities found. Try a different query.")
                
                # Show governance metadata
                with st.expander("🔒 Governance & Provenance"):
                    st.json(response.data.get("governance", {}))
            else:
                st.error(f"Analysis failed: {response.message}")
    
    # Pre-built queries for discovery
    st.subheader("Quick Discovery Queries")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🌏 Southeast Asia Opportunities", use_container_width=True):
            st.session_state.discovery_query = "Opportunities in Southeast Asia"
            st.rerun()
        if st.button("📈 Solar Market Trends", use_container_width=True):
            st.session_state.discovery_query = "Solar market trends 2025"
            st.rerun()
    with col2:
        if st.button("🏛️ Policy Analysis", use_container_width=True):
            st.session_state.discovery_query = "Renewable energy policy analysis"
            st.rerun()
        if st.button("⚠️ Risk Assessment", use_container_width=True):
            st.session_state.discovery_query = "Risk assessment for solar projects"
            st.rerun()

# ============================================================================
# TAB 3: Development (SOLARA)
# ============================================================================
with tabs[2]:
    st.header("🔧 Development Engine (SOLARA)")
    st.caption("Technical simulation, financial analysis, CAD generation - with governance")
    
    # Project parameters
    col1, col2 = st.columns(2)
    with col1:
        capacity = st.number_input("Capacity (MW)", min_value=1, max_value=1000, value=50)
        latitude = st.number_input("Latitude", value=-22.57, format="%.4f")
        module_tilt = st.slider("Module Tilt (°)", 0, 45, 20)
    with col2:
        ppa_price = st.number_input("PPA Price (USD/MWh)", min_value=30, max_value=80, value=45)
        longitude = st.number_input("Longitude", value=17.08, format="%.4f")
        module_azimuth = st.slider("Module Azimuth (°)", 0, 360, 180)
    
    # Simulation type selection
    sim_type = st.radio(
        "Analysis Type",
        ["Technical Simulation", "Financial Analysis", "CAD Generation", "Complete Package"],
        horizontal=True
    )
    
    if st.button("🚀 Run Analysis", type="primary", use_container_width=True):
        with st.spinner("SOLARA is processing your request..."):
            query_map = {
                "Technical Simulation": f"Simulate a {capacity}MW solar plant at {latitude}, {longitude}",
                "Financial Analysis": f"Calculate IRR for {capacity}MW plant at ${ppa_price}/MWh",
                "CAD Generation": f"Generate CAD layout for {capacity}MW solar plant",
                "Complete Package": f"Design complete {capacity}MW solar plant"
            }
            
            request = OrchestratorRequest(
                user_id=st.session_state.user_id,
                user_tier=st.session_state.user_tier,
                intent="design",
                query=query_map.get(sim_type, "Design a solar plant"),
                preferred_agent=AgentType.SOLARA
            )
            response = concordia.process(request)
            
            if response.status == "success":
                st.success("Analysis complete!")
                
                # Display results based on type
                if "simulation" in response.data:
                    sim = response.data["simulation"]
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Annual Energy", f"{sim.get('annual_energy_mwh', 0):,.0f} MWh")
                    col2.metric("Capacity Factor", f"{sim.get('capacity_factor', 0):.1%}")
                    col3.metric("Tier", sim.get('tier_info', {}).get('your_tier', 'N/A'))
                
                if "financial" in response.data:
                    fin = response.data["financial"]
                    col1, col2, col3 = st.columns(3)
                    col1.metric("IRR", f"{fin.get('irr', 0):.1%}")
                    col2.metric("NPV", f"${fin.get('npv_usd', 0)/1e6:.1f}M")
                    col3.metric("DSCR", f"{fin.get('dscr_min', 0):.2f}x")
                
                if "cad" in response.data:
                    cad = response.data["cad"]
                    if cad.get("available", False):
                        st.success(f"✅ CAD files generated: {', '.join(cad.get('formats', []))}")
                        st.info(f"📁 Files saved to: ./data/designs/")
                    else:
                        st.info(f"💡 {cad.get('message', 'CAD export available in higher tiers')}")
                
                # Show governance
                with st.expander("🔒 Governance & Provenance"):
                    st.json(response.data.get("governance", {}))
            else:
                st.error(f"Analysis failed: {response.message}")

# ============================================================================
# TAB 4: Operation (VIGILIS)
# ============================================================================
with tabs[3]:
    st.header("📊 Operational Monitoring (VIGILIS)")
    st.caption("Performance tracking, SLA compliance, alerts - with governance")
    
    # Asset selection
    assets = ["Namibia Solar Park", "Kenya Wind Farm"]
    selected_asset = st.selectbox("Select Asset", assets)
    
    # Monitoring options
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📈 View Performance", use_container_width=True):
            st.session_state.monitor_query = "Show performance metrics"
    with col2:
        if st.button("⚠️ View Alerts", use_container_width=True):
            st.session_state.monitor_query = "Show active alerts"
    
    query = st.text_area("Monitoring Query", st.session_state.get("monitor_query", "Generate monthly performance report"), height=80)
    
    if st.button("📊 Run Monitoring", type="primary", use_container_width=True):
        with st.spinner("VIGILIS is monitoring asset performance..."):
            request = OrchestratorRequest(
                user_id=st.session_state.user_id,
                user_tier=st.session_state.user_tier,
                intent="monitor",
                query=query,
                preferred_agent=AgentType.VIGILIS
            )
            response = concordia.process(request)
            
            if response.status == "success":
                if "metrics" in response.data:
                    metrics = response.data["metrics"]
                    st.subheader("Performance Metrics")
                    for m in metrics:
                        color = "🟢" if m.get("status") == "normal" else "🟡" if m.get("status") == "warning" else "🔴"
                        st.metric(f"{color} {m.get('name')}", f"{m.get('actual')} {m.get('unit')}", f"vs {m.get('expected')}")
                
                if "report" in response.data:
                    report = response.data["report"]
                    st.subheader(f"Monthly Report - {report.get('period', 'N/A')}")
                    st.write(report.get("executive_summary", "No summary available"))
                    
                    # Key metrics table
                    metrics_df = pd.DataFrame([report.get("key_metrics", {})]).T
                    metrics_df.columns = ["Value"]
                    st.dataframe(metrics_df, use_container_width=True)
                
                with st.expander("🔒 Governance & Provenance"):
                    st.json(response.data.get("governance", {}))
            else:
                st.error(f"Monitoring failed: {response.message}")

# ============================================================================
# TAB 5: Reports
# ============================================================================
with tabs[4]:
    st.header("📄 Reports & Exports")
    
    report_type = st.selectbox("Report Type", ["Executive Summary", "Technical Report", "Financial Report", "DFI Compliance Report"])
    
    if st.button("📑 Generate Report", type="primary"):
        st.info(f"Generating {report_type}... (PDF export coming soon)")
        st.success("✅ Report generation initiated. You will be notified when ready.")
    
    st.divider()
    
    st.subheader("📁 Recent Reports")
    reports = [
        {"name": "Namibia Solar Park - Monthly Report May 2026", "date": "2026-05-25", "size": "2.4 MB"},
        {"name": "Technical Simulation Results - 50MW Plant", "date": "2026-05-24", "size": "1.8 MB"},
        {"name": "Financial Analysis - PPA Sensitivity", "date": "2026-05-23", "size": "3.1 MB"},
    ]
    for r in reports:
        col1, col2, col3 = st.columns([3, 1, 1])
        col1.write(f"📄 {r['name']}")
        col2.write(r['date'])
        col3.download_button("Download", data="Mock data", file_name=f"{r['name']}.pdf", key=r['name'])

# ============================================================================
# TAB 6: Learning
# ============================================================================
with tabs[5]:
    st.header("🧠 Learning Loop")
    st.caption("Lessons learned, feedback collection, continuous improvement")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📝 Record a Lesson")
        lesson_title = st.text_input("Lesson Title", "Optimal panel tilt for high latitudes")
        lesson_desc = st.text_area("Description", "35-degree tilt maximizes winter production")
        lesson_type = st.selectbox("Type", ["insight", "success", "warning", "correction"])
        
        if st.button("Save Lesson"):
            from src.skin.learning import AuditableLearningLoop
            from src.skin.learning.lessons_db import LessonType
            
            loop = AuditableLearningLoop(Path("./data/learning"))
            lesson = loop.record_lesson({
                "type": lesson_type,
                "title": lesson_title,
                "description": lesson_desc,
                "observed_outcome": "15% better winter performance",
                "impact_score": 85
            }, user_id=st.session_state.user_id)
            st.success(f"Lesson '{lesson.title}' recorded!")
    
    with col2:
        st.subheader("⭐ Submit Feedback")
        feedback_target = st.selectbox("What are you giving feedback on?", ["Simulation", "CAD", "Financial Analysis", "Recommendations"])
        rating = st.slider("Rating", 1, 5, 5)
        feedback_comment = st.text_area("Comment (optional)")
        
        if st.button("Submit Feedback"):
            from src.skin.learning import AuditableLearningLoop
            loop = AuditableLearningLoop(Path("./data/learning"))
            result = loop.submit_feedback(
                user_id=st.session_state.user_id,
                user_tier=st.session_state.user_tier,
                target_type=feedback_target.lower(),
                target_id="demo_001",
                rating=rating,
                comment=feedback_comment
            )
            st.success(f"Feedback recorded! Rating: {rating}/5")
    
    st.divider()
    
    st.subheader("📊 Learning Statistics")
    from src.skin.learning import AuditableLearningLoop
    loop = AuditableLearningLoop(Path("./data/learning"))
    stats = loop.get_learning_report()
    
    if stats:
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Lessons", stats.get('statistics', {}).get('total_lessons', 0))
        col2.metric("Validated", stats.get('statistics', {}).get('validated_lessons', 0))
        col3.metric("Success Rate", "85%")

# Footer
st.divider()
st.caption(f"SKIN Platform v1.0 | Tier: {profile.name} | All outputs governed with audit trails | {datetime.now().strftime('%Y-%m-%d %H:%M')}")
