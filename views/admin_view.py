"""
Admin Dashboard View for Cognita AI.
Provides system analytics, user management, examination oversight, and CSV exports.
"""

import os
import streamlit as st
import data_manager


def render_admin_dashboard(user):
    """Main entry point for Admin Dashboard."""
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding: 6px 0 14px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.1); margin-bottom: 15px;">
                <div style="font-size: 11px; font-weight: 700; letter-spacing: 1.2px; color: #38BDF8; text-transform: uppercase;">
                    SYSTEM ADMINISTRATION
                </div>
                <div style="font-size: 16px; font-weight: 700; color: #FFFFFF; margin-top: 2px;">{user.get('name')}</div>
                <div style="font-size: 12px; color: #94A3B8;">Admin ID: {user.get('user_id')}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    nav_options = [
        "System Overview",
        "User Management",
        "All Quizzes",
        "All Results & Export",
        "Logout"
    ]

    current_nav = st.session_state.get("admin_nav_selection", nav_options[0])

    # Top Admin Task Bar
    render_admin_taskbar(current_nav)

    if current_nav == "Logout":
        import auth
        auth.logout()
        return
    elif current_nav == "System Overview":
        render_overview()
    elif current_nav == "User Management":
        render_user_management()
    elif current_nav == "All Quizzes":
        render_all_quizzes()
    elif current_nav == "All Results & Export":
        render_all_results()


def render_admin_taskbar(current_nav):
    """Horizontal Task Bar for administrators."""
    st.markdown(
        """
        <div style="font-size: 11px; font-weight: 700; letter-spacing: 1.2px; color: #0284C7; text-transform: uppercase; margin-bottom: 8px;">
            ADMINISTRATOR TASKBAR
        </div>
        """,
        unsafe_allow_html=True
    )
    col1, col2, col3, col4, col5 = st.columns([1.2, 1.3, 1.2, 1.4, 0.8])
    with col1:
        is_active = (current_nav == "System Overview")
        if st.button("📊 Overview", key="tb_a_overview", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state["admin_nav_selection"] = "System Overview"
            st.rerun()
    with col2:
        is_active = (current_nav == "User Management")
        if st.button("👥 User Directory", key="tb_a_users", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state["admin_nav_selection"] = "User Management"
            st.rerun()
    with col3:
        is_active = (current_nav == "All Quizzes")
        if st.button("📚 All Papers", key="tb_a_quizzes", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state["admin_nav_selection"] = "All Quizzes"
            st.rerun()
    with col4:
        is_active = (current_nav == "All Results & Export")
        if st.button("📥 Results & Export", key="tb_a_results", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state["admin_nav_selection"] = "All Results & Export"
            st.rerun()
    with col5:
        if st.button("Sign Out", key="tb_a_logout", use_container_width=True):
            import auth
            auth.logout()

    st.markdown("<div style='margin-bottom: 18px;'></div>", unsafe_allow_html=True)


def render_overview():
    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="margin: 0;">📊 System Analytics & Metrics</h1>
            <p style="color: #94A3B8; font-size: 14.5px; margin-top: 4px;">
                High-level operational metrics across candidates, faculty, and examination activities.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    users = data_manager.load_users()
    quizzes = data_manager.load_quizzes()
    results = data_manager.load_results()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Users", len(users))
    with col2:
        published_q = sum(1 for q in quizzes if q.get("status") == "Published")
        st.metric("Published Papers", published_q)
    with col3:
        draft_q = sum(1 for q in quizzes if q.get("status") == "Draft")
        st.metric("Staged Drafts", draft_q)
    with col4:
        st.metric("Total Submissions", len(results))

    st.markdown("<div style='margin-top: 25px;'></div>", unsafe_allow_html=True)
    st.markdown("### User Distribution by Role")
    r_admins = sum(1 for u in users if u.get("role") == "Admin")
    r_teachers = sum(1 for u in users if u.get("role") == "Teacher")
    r_students = sum(1 for u in users if u.get("role") == "Student")

    u_col1, u_col2, u_col3 = st.columns(3)
    with u_col1:
        st.info(f"🛡️ **Administrators:** {r_admins}")
    with u_col2:
        st.success(f"👨‍🏫 **Faculty / Teachers:** {r_teachers}")
    with u_col3:
        st.warning(f"🧑‍🎓 **Candidates / Students:** {r_students}")


def render_user_management():
    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="margin: 0;">👥 User Directory & Accounts</h1>
            <p style="color: #94A3B8; font-size: 14.5px; margin-top: 4px;">
                Provision new institutional accounts or manage active user credentials.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    users = data_manager.load_users()
    teachers = data_manager.get_teachers()
    students = data_manager.get_students()
    teacher_name_map = {t["user_id"]: t["name"] for t in teachers}

    # 1. Provision Account
    with st.expander("➕ Provision New Account (Teacher or Student)"):
        with st.form("add_user_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                new_username = st.text_input("Username", placeholder="e.g. jsmith or student2")
                new_password = st.text_input("Password", type="password", placeholder="Set account password")
            with col2:
                new_name = st.text_input("Full Legal Name", placeholder="e.g. Prof. John Smith or Candidate Name")
                new_role = st.selectbox("Assigned Role", ["Student", "Teacher", "Admin"])

            # Teacher mapping option for students
            teacher_options = ["None (Unassigned)"] + [f"{t['name']} (@{t['username']})" for t in teachers]
            assigned_sel = st.selectbox("Assign Instructor (Applies if creating Student):", teacher_options, index=0)

            submit_add = st.form_submit_button("Create Account ➔", type="primary", use_container_width=True)
            if submit_add:
                if not new_username.strip() or not new_password.strip() or not new_name.strip():
                    st.error("All account fields are required.")
                else:
                    assigned_teacher_id = None
                    if new_role == "Student" and assigned_sel != "None (Unassigned)":
                        sel_idx = teacher_options.index(assigned_sel) - 1
                        assigned_teacher_id = teachers[sel_idx]["user_id"]

                    success, msg = data_manager.add_user(new_username, new_password, new_role, new_name, assigned_teacher_id=assigned_teacher_id)
                    if success:
                        st.success(f"Account for '{new_username}' created successfully.")
                        st.rerun()
                    else:
                        st.error(msg)

    # 2. Student - Instructor Mapping Matrix
    with st.expander("🔗 Student - Faculty Mapping Manager (Restrict Quizzes by Teacher)"):
        st.markdown(
            """
            <div style="font-size: 13.5px; color: #94A3B8; margin-bottom: 12px;">
                Map students to specific instructors. When an instructor publishes an examination, <strong>only their mapped students can view and attempt that exam</strong>.
            </div>
            """,
            unsafe_allow_html=True
        )
        if not students:
            st.info("No students are currently registered.")
        elif not teachers:
            st.warning("No teachers are currently registered. Please create a teacher account first.")
        else:
            for s in students:
                curr_t_id = s.get("assigned_teacher_id")
                curr_t_name = teacher_name_map.get(curr_t_id, "None (Unassigned)")

                map_col1, map_col2, map_col3 = st.columns([2.5, 3, 1.5])
                with map_col1:
                    st.markdown(f"**{s.get('name')}** (`@{s.get('username')}`)")
                    st.caption(f"Student ID: `{s.get('user_id')}`")
                with map_col2:
                    teacher_opts = ["None (Unassigned)"] + [t["name"] for t in teachers]
                    curr_index = 0
                    if curr_t_id and curr_t_id in teacher_name_map:
                        curr_index = teacher_opts.index(teacher_name_map[curr_t_id])

                    new_t_choice = st.selectbox(
                        f"Instructor for {s.get('username')}",
                        teacher_opts,
                        index=curr_index,
                        key=f"map_t_for_{s.get('user_id')}",
                        label_visibility="collapsed"
                    )
                with map_col3:
                    if st.button("Save Link", key=f"btn_save_map_{s.get('user_id')}", use_container_width=True):
                        if new_t_choice == "None (Unassigned)":
                            target_t_id = None
                        else:
                            target_t = next((t for t in teachers if t["name"] == new_t_choice), None)
                            target_t_id = target_t["user_id"] if target_t else None

                        data_manager.update_student_teacher(s.get("user_id"), target_t_id)
                        st.toast(f"Updated instructor for {s.get('name')} to {new_t_choice}!", icon="🔗")
                        st.rerun()

    # 3. User Directory
    st.markdown(f"### Registered Users Directory ({len(users)})")
    for u in users:
        with st.container(border=True):
            col_info, col_del = st.columns([4, 1])
            with col_info:
                st.markdown(f"**{u.get('name')}** &nbsp;•&nbsp; <span style='color: #38BDF8; font-weight: 600;'>@{u.get('username')}</span>", unsafe_allow_html=True)
                
                role = u.get("role")
                if role == "Student":
                    t_id = u.get("assigned_teacher_id")
                    t_name = teacher_name_map.get(t_id, "⚠️ Unassigned")
                    st.caption(f"Role: **Student** | Mapped Instructor: <strong style='color: #38BDF8;'>{t_name}</strong> | ID: `{u.get('user_id')}`", unsafe_allow_html=True)
                elif role == "Teacher":
                    mapped_students = [s for s in students if s.get("assigned_teacher_id") == u.get("user_id")]
                    st.caption(f"Role: **Teacher / Faculty** | Mapped Students: **{len(mapped_students)}** | ID: `{u.get('user_id')}`")
                else:
                    st.caption(f"Role: **{role}** | ID: `{u.get('user_id')}`")

            with col_del:
                if u.get("username") == "admin":
                    st.caption("🔒 Superadmin")
                else:
                    if st.button("🗑️ Delete", key=f"del_user_{u.get('user_id')}", use_container_width=True):
                        data_manager.delete_user(u.get("user_id"))
                        st.toast(f"Account @{u.get('username')} deleted.", icon="🗑️")
                        st.rerun()


def render_all_quizzes():
    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="margin: 0;">📚 All System Examinations</h1>
            <p style="color: #94A3B8; font-size: 14.5px; margin-top: 4px;">
                System-wide repository of authored examinations and staged drafts.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    quizzes = data_manager.load_quizzes()

    if not quizzes:
        st.info("No examination papers registered in the system.")
        return

    for q in quizzes:
        with st.container(border=True):
            c1, c2 = st.columns([4, 1])
            with c1:
                badge_html = "<span class='badge-correct'>✓ Published</span>" if q.get("status") == "Published" else "<span class='badge-draft'>Staged Draft</span>"
                st.markdown(f"### {q.get('quiz_title')} &nbsp;{badge_html}", unsafe_allow_html=True)
                st.caption(f"Domain: {q.get('subject')} | Rigor: {q.get('difficulty')} | Total Items: {len(q.get('questions', []))} | Author ID: `{q.get('teacher_id')}`")
            with c2:
                if st.button("🗑️ Delete", key=f"admin_del_q_{q.get('quiz_id')}", use_container_width=True):
                    data_manager.delete_quiz(q.get("quiz_id"))
                    st.toast("Examination deleted.", icon="🗑️")
                    st.rerun()


def render_all_results():
    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="margin: 0;">📈 Submission Records & Analytics Export</h1>
            <p style="color: #94A3B8; font-size: 14.5px; margin-top: 4px;">
                Download complete system-wide attempt records in CSV format or inspect individual results.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    results = data_manager.load_results()

    if os.path.exists(data_manager.RESULTS_CSV_FILE):
        with open(data_manager.RESULTS_CSV_FILE, "r", encoding="utf-8") as f:
            csv_content = f.read()
        st.download_button(
            label="📥 Download results.csv Dataset",
            data=csv_content,
            file_name="cognita_results.csv",
            mime="text/csv",
            type="primary",
            use_container_width=True
        )

    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
    if not results:
        st.info("No submission records logged in the database yet.")
        return

    for res in reversed(results):
        pct = res.get("percentage", 0)
        score_color = "#34D399" if pct >= 60 else "#F87171"
        with st.container(border=True):
            c1, c2 = st.columns([3.5, 1.2])
            with c1:
                st.markdown(f"**{res.get('student_name')}** submitted **{res.get('quiz_title')}**")
                st.caption(f"Domain: {res.get('subject')} | Timestamp: {res.get('timestamp')}")
            with c2:
                st.markdown(
                    f"<div style='text-align: right; font-size: 20px; font-weight: 800; color: {score_color};'>{res.get('correct_count')}/{res.get('total_questions')} ({pct:.1f}%)</div>",
                    unsafe_allow_html=True
                )
