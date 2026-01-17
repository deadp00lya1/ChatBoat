import streamlit as st
from login import load_users, login_ui
from chatbot import chat_ui
from sidebar import sidebar

USERS = load_users("users.csv")

if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "user_info" not in st.session_state:
    st.session_state["user_info"] = None

def handle_logout():
    st.session_state.clear()
    st.rerun()

if not st.session_state["authenticated"]:
    login_ui(USERS)
else:
    sidebar(st.session_state["user_info"], on_logout=handle_logout)
    chat_ui(st.session_state["user_info"])
