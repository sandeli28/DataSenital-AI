import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="DataSentinel AI", page_icon="DS", layout="wide")

st.markdown("""
<style>
[data-testid="stSidebar"] { background: #f7f8fa; border-right: 1px solid #e5e7eb; }
.status-pass { color:#15803d; font-weight:700; } .status-fail { color:#b91c1c; font-weight:700; }
</style>
""", unsafe_allow_html=True)

if "token" not in st.session_state:
    st.session_state.token = None

if not st.session_state.token:
    st.title("DataSentinel AI")
    st.caption("Evidence-driven data integrity monitoring")
    with st.form("login"):
        email = st.text_input("Email", "admin@datasentinel.local")
        password = st.text_input("Password", "admin", type="password")
        submitted = st.form_submit_button("Sign in")
    if submitted:
        try:
            auth = ApiClient().login(email, password)
            st.session_state.token = auth["access_token"]
            st.session_state.user = auth["user"]
            st.rerun()
        except Exception as exc:
            st.error("Sign-in failed. Check credentials and confirm the API is running.")
else:
    st.sidebar.title("DataSentinel")
    st.sidebar.caption(st.session_state.user["email"])
    if st.sidebar.button("Sign out"):
        st.session_state.token = None
        st.rerun()
    st.switch_page("pages/01_overview.py")
