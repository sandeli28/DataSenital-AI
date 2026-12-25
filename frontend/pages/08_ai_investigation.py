import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="AI Investigation", layout="wide")
st.title("AI investigation")
if not st.session_state.get("token"):
    st.switch_page("app.py")
job_id = st.text_input("Job ID", st.session_state.get("last_job_id", ""))
if job_id:
    client = ApiClient(st.session_state.token)
    try:
        report = client.get(f"/jobs/{job_id}/investigation")
        st.metric("Investigation status", report["status"])
        st.subheader("Hypotheses")
        st.dataframe(report["hypotheses"], use_container_width=True, hide_index=True)
        st.subheader("Evidence")
        st.dataframe(report["evidence"], use_container_width=True, hide_index=True)
        if st.button("Retry AI investigation"):
            st.success(client.post(f"/jobs/{job_id}/investigation/retry")["status"])
    except Exception:
        st.error("Investigation unavailable.")
