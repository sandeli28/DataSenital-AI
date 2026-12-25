import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="Simulator", layout="wide")
st.title("Transfer simulator")
if not st.session_state.get("token"):
    st.switch_page("app.py")

scenario = st.selectbox("Scenario", ["S0", "S1", "S2", "S3", "S4", "S5", "S7", "S8", "S9", "S10", "S12", "S13", "S14"])
seed = st.number_input("Seed", 1, 999999, 1001)
record_count = st.number_input("Record count", 1, 100000, 100)
if st.button("Run simulated transfer", type="primary"):
    try:
        result = ApiClient(st.session_state.token).post("/simulator/runs",
                                                        {"scenario": scenario, "seed": seed, "record_count": record_count})
        st.success(f"Created job {result['job_id']}")
        st.session_state["last_job_id"] = result["job_id"]
    except Exception:
        st.error("Simulator failed.")
