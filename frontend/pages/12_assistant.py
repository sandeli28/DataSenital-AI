import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="AI Assistant", layout="wide")
st.title("Incident assistant")
if not st.session_state.get("token"):
    st.switch_page("app.py")
job_id = st.text_input("Selected job ID", st.session_state.get("last_job_id", ""))
question = st.text_input("Question")
if st.button("Ask"):
    try:
        result = ApiClient(st.session_state.token).post("/assistant/chat",
                                                        {"job_id": job_id, "question": question})
        st.write(result["answer"])
        if result.get("caveat"):
            st.caption(result["caveat"])
    except Exception:
        st.error("Assistant unavailable.")
