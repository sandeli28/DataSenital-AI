import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="Finding Explorer", layout="wide")
st.title("Finding explorer")
if not st.session_state.get("token"):
    st.switch_page("app.py")
job_id = st.text_input("Job ID", st.session_state.get("last_job_id", ""))
if job_id:
    try:
        result = ApiClient(st.session_state.token).get(f"/jobs/{job_id}/findings")
        findings = result["items"]
        category = st.selectbox("Issue category", ["ALL"] + sorted({row["type"] for row in findings}))
        filtered = findings if category == "ALL" else [row for row in findings if row["type"] == category]
        st.caption(f"{len(filtered)} findings")
        st.dataframe(filtered, use_container_width=True, hide_index=True)
    except Exception:
        st.error("Findings are unavailable.")
