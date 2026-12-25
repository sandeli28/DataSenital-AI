import json
import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="Reports", layout="wide")
st.title("Reports and history")
if not st.session_state.get("token"):
    st.switch_page("app.py")
job_id = st.text_input("Job ID", st.session_state.get("last_job_id", ""))
if job_id:
    try:
        report = ApiClient(st.session_state.token).get(f"/jobs/{job_id}/report")
        st.download_button("Download JSON report", json.dumps(report, indent=2),
                           file_name=f"{job_id}-report.json", mime="application/json")
        st.json(report)
    except Exception:
        st.info("Report is not ready.")
