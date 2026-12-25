import streamlit as st


def dataframe(items, columns=None):
    if not items:
        st.info("No records available.")
        return
    import pandas as pd
    frame = pd.DataFrame(items)
    if columns:
        frame = frame[[column for column in columns if column in frame.columns]]
    st.dataframe(frame, use_container_width=True, hide_index=True)
