import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Automation Dashboard", page_icon="🤖")

# st.markdown(
#     """
#     <style>
#     .reportview-container .main footer {visibility: hidden;}
#     </style>
#     """,
#     unsafe_allow_html=True,
# )
st.sidebar.title("Navigation")

st.title("🤖 Automation Dashboard")
st.write(
    "Welcome to the Automation Dashboard! Use the sidebar to navigate through different sections."
)

csv_files = [f for f in os.listdir("inputs") if f.endswith(".csv")]
newest_file = max(csv_files, key=lambda f: os.path.getctime(os.path.join("inputs", f)))

st.write(f"Newest file: {newest_file}")
data = pd.read_csv("inputs/" + newest_file)

st.session_state.data = data
