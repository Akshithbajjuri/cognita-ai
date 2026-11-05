"""
Cognita AI — Intelligent Assessment Studio.
Main Application Entry Point with modern UI/UX design and interactive task bar.
"""

import os
import streamlit as st
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))
if not os.environ.get("GROQ_API_KEY"):
    load_dotenv(os.path.join(BASE_DIR, ".env.example"))

import data_manager
import auth
import theme
from views.admin_view import render_admin_dashboard
from views.teacher_view import render_teacher_dashboard
from views.student_view import render_student_dashboard


def main():
    st.set_page_config(
        page_title="COGNITA AI — Quiz Portal",
        page_icon="✦",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Ensure persistence data directories and JSON/CSV files exist
    data_manager.ensure_directories_and_files()

    # Apply global modern UI/UX design system
    theme.apply_theme()

    # Initialize session
    auth.init_session()
    current_user = auth.get_current_user()

    if not current_user:
        auth.render_login_form()
        return

    # Render modern top Task Bar
    theme.render_taskbar(current_user)

    # Route based on role
    role = current_user.get("role")
    if role == "Admin":
        render_admin_dashboard(current_user)
    elif role == "Teacher":
        render_teacher_dashboard(current_user)
    elif role == "Student":
        render_student_dashboard(current_user)
    else:
        st.error(f"Unknown user role: {role}")
        if st.button("Log Out"):
            auth.logout()


if __name__ == "__main__":
    main()
