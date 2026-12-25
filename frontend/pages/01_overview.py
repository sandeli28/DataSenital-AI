import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="Overview", layout="wide")
st.title("Overview")
if not st.session_state.get("token"):
    st.switch_page("app.py")

try:
    metrics = ApiClient(st.session_state.token).get("/dashboard/metrics")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Completed jobs", metrics["completed_jobs"])
    c2.metric("PASS", metrics["pass"])
    c3.metric("FAIL", metrics["fail"])
    c4.metric("Unresolved findings", metrics["unresolved_findings"])
    st.caption("Completed jobs and integrity breakdown")
except Exception:
    st.error("Dashboard metrics are unavailable. Confirm the backend is running.")
