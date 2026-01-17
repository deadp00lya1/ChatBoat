import streamlit as st


def sidebar(user_info, on_logout=None, logout_key="sidebar_logout_btn"):
    """
    Render the sidebar with user profile picture (circular, centered), user info, and logout button at the bottom.
    :param user_info: dict with user details (full_name, email, Department, etc.)
    :param on_logout: function to call when logout is clicked (optional)
    :param logout_key: unique key for the logout button
    """
    if not user_info:
        return
    if "_sidebar_css_injected" not in st.session_state:
        st.sidebar.markdown("""
            <style>
            
            </style>
        """, unsafe_allow_html=True)
        st.session_state["_sidebar_css_injected"] = True
    profile_pic_url = user_info.get('profile_pic') or "https://ui-avatars.com/api/?name={}&background=random".format(
        user_info.get('full_name', 'User').replace(' ', '+'))
    # Profile picture (circular, centered, robust inline style)
    st.sidebar.markdown(f"""
    <div style='display:flex;justify-content:center;align-items:center;margin-bottom:1.5em;'>
        <img src="{profile_pic_url}" alt="Profile Picture" style="display:block;margin:auto;width:50%;max-width:160px;aspect-ratio:1/1;border-radius:50%;object-fit:cover;border:2px solid #e0e0e0;box-shadow:0 2px 8px rgba(0,0,0,0.04);">
    </div>
    """, unsafe_allow_html=True)
    # User info
    st.sidebar.markdown(f"""
    <div class="sidebar-profile">
        <strong>User Profile</strong><br>
        <b>Name:</b> {user_info.get('full_name', '-')}<br>
        <b>Email:</b> {user_info.get('email', '-')}<br>
        <b>Department:</b> {user_info.get('Department', '-')}
    </div>
    """, unsafe_allow_html=True)
   # Logout button at the bottom (full width, centered)
    st.sidebar.markdown(
        """
        <div class="sidebar-logout-bottom" style="display:flex;justify-content:center;align-items:center;width:100%;">
            <div style="width:100%;display:flex;justify-content:center;">
                <style>
                    .stButton>button {
                        width: 100% !important;
                        max-width: 220px;
                        margin: 0 auto;
                        display: block;
                    }
                </style>
                <!-- The button will be rendered here by Streamlit -->
        """,
        unsafe_allow_html=True
    )
    if st.sidebar.button("Logout", key=logout_key):
        if on_logout:
            on_logout()
        else:
            st.session_state.clear()
            st.rerun()
    st.sidebar.markdown("</div></div>", unsafe_allow_html=True)
