import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="Jobs", layout="wide")
st.title("Jobs and monitoring")
if not st.session_state.get("token"):
    st.switch_page("app.py")

client = ApiClient(st.session_state.token)
status_filter = st.selectbox("Execution status", ["ALL", "QUEUED", "RUNNING", "COMPLETED", "FAILED", "CANCELLED"])
try:
    path = "/jobs" if status_filter == "ALL" else f"/jobs?status={status_filter}"
    result = client.get(path)
    st.dataframe(result["items"], use_container_width=True, hide_index=True)
except Exception:
    st.error("Jobs are unavailable.")
