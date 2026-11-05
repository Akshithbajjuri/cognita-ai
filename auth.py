"""
Authentication and session management for Cognita AI.
"""

import streamlit as st
import data_manager
import theme


def init_session():
    """Initialize necessary session state variables."""
    if "user" not in st.session_state:
        st.session_state["user"] = None
    if "api_key" not in st.session_state:
        st.session_state["api_key"] = ""


def get_current_user():
    """Get the currently logged in user dictionary or None."""
    init_session()
    return st.session_state.get("user")


def login(username, password):
    """Authenticate and set the user in session state."""
    user = data_manager.authenticate_user(username, password)
    if user:
        st.session_state["user"] = user
        return True, user
    return False, "Invalid credentials. Please verify your username and password."


def logout():
    """Clear session state user and related views."""
    st.session_state["user"] = None
    keys_to_clear = [
        "review_quiz", "review_q_idx", "active_quiz", 
        "student_answers", "manual_quiz_questions",
        "student_q_idx", "student_nav_selection",
        "teacher_menu_selection", "admin_nav_selection"
    ]
    for k in keys_to_clear:
        if k in st.session_state:
            del st.session_state[k]
    st.rerun()


def render_login_form():
    """Renders the modern Cognita AI authentication card."""
    init_session()
    theme.apply_theme()
    theme.render_taskbar(user=None)
    
    col1, col2, col3 = st.columns([1, 1.4, 1])
    with col2:
        with st.container(border=True):
            st.markdown(
                """
                <div style="text-align: center; margin-bottom: 24px;">
                    <h2 style="margin: 0 0 6px 0; font-size: 22px; color: #FFFFFF;">Sign in to Cognita</h2>
                    <p style="margin: 0; color: #94A3B8; font-size: 13.5px;">
                        Access your academic examination studio & candidate records
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="e.g. teacher1, student1, or admin")
                password = st.text_input("Password", type="password", placeholder="Enter your account password")
                st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)
                submitted = st.form_submit_button("Continue ➔", type="primary", use_container_width=True)

                if submitted:
                    if not username.strip() or not password.strip():
                        st.error("Please enter both username and password.")
                    else:
                        success, result = login(username, password)
                        if success:
                            st.success(f"Authenticated as {result.get('name')}")
                            st.rerun()
                        else:
                            st.error(result)
