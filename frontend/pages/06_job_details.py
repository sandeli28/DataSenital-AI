import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="Job Details", layout="wide")
st.title("Job details")
if not st.session_state.get("token"):
    st.switch_page("app.py")
job_id = st.text_input("Job ID", st.session_state.get("last_job_id", ""))
if job_id:
    client = ApiClient(st.session_state.token)
    try:
        job = client.get(f"/jobs/{job_id}")
        c1, c2, c3 = st.columns(3)
        c1.metric("Execution", job["execution_status"])
        c2.metric("Integrity", job["integrity_status"])
        c3.metric("Investigation", job["investigation_status"])
        st.json(job)
    except Exception:
        st.error("Job not found or unavailable.")
