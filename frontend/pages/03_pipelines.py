import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="Pipelines", layout="wide")
st.title("Pipelines")
if not st.session_state.get("token"):
    st.switch_page("app.py")
client = ApiClient(st.session_state.token)
try:
    rows = client.get("/pipelines")
    st.dataframe(rows, use_container_width=True, hide_index=True)
except Exception:
    st.error("Could not retrieve pipelines.")
with st.expander("Create pipeline"):
    name = st.text_input("Pipeline name")
    source_id = st.text_input("Source connection ID")
    destination_id = st.text_input("Destination connection ID")
    keys = st.text_input("Matching keys", "order_id")
    if st.button("Create"):
        try:
            config = {"name": name, "source": {"connection_id": source_id},
                      "destination": {"connection_id": destination_id},
                      "matching_keys": [v.strip() for v in keys.split(",") if v.strip()]}
            st.success(client.post("/pipelines", config)["id"])
        except Exception:
            st.error("Could not create pipeline.")
