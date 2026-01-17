import streamlit as st
import csv

def load_users(csv_path="users.csv"):
    users = {}
    try:
        with open(csv_path, newline="") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                users[row["username"]] = row
    except Exception as e:
        st.error(f"Failed to load users: {e}")
    return users

def login_ui(users):
    st.markdown("<span style='font-weight:bold;'>🔒 Please log in to chat with Parth</span>", unsafe_allow_html=True)
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    left, center, right = st.columns([1, 2, 1])
    with center:
        if st.button("Login", use_container_width=True):
            user = users.get(username)
            if user and user["password"] == password:
                st.session_state["authenticated"] = True
                st.session_state["user_info"] = user
                st.success(f"Login successful! Welcome, {user['full_name']}.")
                st.rerun()
            else:
                st.error("Invalid username or password.")
    st.stop()

def logout_ui():
    left, center, right = st.columns([1, 5, 1])
    with right:
        if st.button("Logout"):
            st.session_state["authenticated"] = False
            st.session_state["user_info"] = None
            st.rerun()
