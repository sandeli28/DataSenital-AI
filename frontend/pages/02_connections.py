import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="Connections", layout="wide")
st.title("Connections")
if not st.session_state.get("token"):
    st.switch_page("app.py")
client = ApiClient(st.session_state.token)

tab1, tab2 = st.tabs(["Connection list", "Add connection"])
with tab1:
    try:
        rows = client.get("/connections")
        st.dataframe(rows, use_container_width=True, hide_index=True)
    except Exception:
        st.error("Could not retrieve connections.")
with tab2:
    with st.form("connection"):
        name = st.text_input("Name")
        kind = st.selectbox("Kind", ["postgresql", "json"])
        host = st.text_input("Host", "localhost")
        port = st.number_input("Port", 1, 65535, 5432)
        db_name = st.text_input("Database", "app")
        username = st.text_input("Username", "readonly")
        secret = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Add")
    if submitted:
        try:
            row = client.post("/connections", {"name": name, "kind": kind, "host": host, "port": port,
                                               "db_name": db_name, "username": username, "secret": secret})
            st.success(f"Created connection {row['id']}")
        except Exception:
            st.error("Connection registration failed.")
