import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="Recommendations", layout="wide")
st.title("Recommendations")
if not st.session_state.get("token"):
    st.switch_page("app.py")
job_id = st.text_input("Job ID", st.session_state.get("last_job_id", ""))
if job_id:
    try:
        report = ApiClient(st.session_state.token).get(f"/jobs/{job_id}/investigation")
        for recommendation in report["recommendations"]:
            with st.container(border=True):
                st.write(recommendation["action"])
                st.caption(f"Risk: {recommendation['risk']}")
                decision = st.selectbox("Decision", ["", "APPROVED", "REJECTED"], key=recommendation["id"])
                reason = st.text_input("Rationale", key=f"reason-{recommendation['id']}")
                if st.button("Submit review", key=f"review-{recommendation['id']}"):
                    if not decision:
                        st.warning("Select a decision.")
                    else:
                        ApiClient(st.session_state.token).post(
                            f"/recommendations/{recommendation['id']}/review",
                            {"decision": decision, "reason": reason})
                        st.success("Review recorded")
    except Exception:
        st.error("Recommendations unavailable.")
