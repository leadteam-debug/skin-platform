import streamlit as st

st.set_page_config(page_title="SKIN Admin", page_icon="⚙️", layout="wide")
st.title("⚙️ Admin Console")
st.info("Admin features available in Enterprise tier and above")

# Tier check
if st.session_state.get('user_tier', 'free') not in ['enterprise', 'government', 'ultra']:
    st.warning("This page requires Enterprise tier. Upgrade to access admin features.")
    st.stop()

st.subheader("System Status")
col1, col2, col3 = st.columns(3)
col1.metric("API Calls (Month)", "847", "+123")
col2.metric("Active Users", "12", "+3")
col3.metric("Storage Used", "2.4 GB", "+0.3 GB")

st.subheader("Audit Log")
st.json({"recent_events": ["User login", "Scenario created", "CAD generated"]})
