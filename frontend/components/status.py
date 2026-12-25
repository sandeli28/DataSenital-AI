import streamlit as st


def status_badge(status: str):
    status = status or "UNKNOWN"
    color = "#15803d" if status in ("PASS", "COMPLETED", "READY", "CONNECTED") else (
        "#b45309" if status in ("QUEUED", "RUNNING", "UNDETERMINED") else "#b91c1c"
    )
    st.markdown(f'<span style="background:{color}18;color:{color};border:1px solid {color};padding:4px 8px;border-radius:999px;font-size:12px;font-weight:700">{status}</span>', unsafe_allow_html=True)
