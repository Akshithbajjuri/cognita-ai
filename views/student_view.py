"""
Student Dashboard View for Cognita AI.
Includes Exam Task Bar, one-by-one examination mode,
and question-by-question performance scorecards.
"""

import time
import streamlit as st
import streamlit.components.v1 as components
import data_manager


def render_live_exam_timer(remaining_seconds, total_duration_seconds):
    """
    Renders an interactive real-time JavaScript countdown clock.
    Updates second-by-second in the student's browser without page refreshes.
    Auto-triggers submit when time reaches zero. (Anti-cheat restrictions removed).
    """
    pct_left = max(0, min(100, int((remaining_seconds / max(1, total_duration_seconds)) * 100)))

    timer_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
      body {{
        margin: 0;
        padding: 2px 0 6px 0;
        background: transparent;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      }}
      .timer-bar-card {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: rgba(15, 23, 42, 0.95);
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 12px;
        padding: 10px 20px;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5);
        gap: 16px;
      }}
      .timer-left {{
        display: flex;
        align-items: center;
        gap: 12px;
      }}
      .timer-icon {{
        font-size: 24px;
        animation: pulse 2s infinite ease-in-out;
      }}
      .timer-meta {{
        display: flex;
        flex-direction: column;
      }}
      .timer-sub {{
        font-size: 9px;
        font-weight: 800;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        color: #94A3B8;
      }}
      .timer-digits {{
        font-size: 24px;
        font-weight: 800;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        color: #38BDF8;
        letter-spacing: 1.2px;
        line-height: 1.1;
      }}
      .timer-center {{
        flex-grow: 1;
        max-width: 440px;
      }}
      .progress-track {{
        width: 100%;
        height: 7px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 4px;
        overflow: hidden;
      }}
      .progress-fill {{
        height: 100%;
        width: {pct_left}%;
        background: linear-gradient(90deg, #0284C7, #38BDF8);
        border-radius: 4px;
        transition: width 1s linear, background 0.5s ease;
      }}
      .timer-right {{
        display: flex;
        align-items: center;
      }}
      .badge-status {{
        font-size: 11px;
        font-weight: 700;
        color: #38BDF8;
        background: rgba(56, 189, 248, 0.15);
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 6px;
        padding: 5px 12px;
        white-space: nowrap;
      }}
      @keyframes pulse {{
        0%, 100% {{ transform: scale(1); }}
        50% {{ transform: scale(1.08); }}
      }}
    </style>
    </head>
    <body>
    <div class="timer-bar-card">
      <div class="timer-left">
        <span class="timer-icon">⏱️</span>
        <div class="timer-meta">
          <span class="timer-sub">LIVE EXAM TIMER</span>
          <span id="timer-digits" class="timer-digits">--:--</span>
        </div>
      </div>
      <div class="timer-center">
        <div class="progress-track">
          <div id="progress-fill" class="progress-fill"></div>
        </div>
        <div style="display: flex; justify-content: space-between; margin-top: 3px; font-size: 9.5px; color: #64748B;">
          <span>Active Attempt</span>
          <span id="progress-pct">{pct_left}% remaining</span>
        </div>
      </div>
      <div class="timer-right">
        <span id="timer-badge" class="badge-status">⏱️ Countdown Active</span>
      </div>
    </div>

    <script>
    let remaining = {remaining_seconds};
    const total = {max(1, total_duration_seconds)};

    const digitsEl = document.getElementById('timer-digits');
    const fillEl = document.getElementById('progress-fill');
    const pctEl = document.getElementById('progress-pct');
    const badgeEl = document.getElementById('timer-badge');

    let isSubmitted = false;
    let timerInterval = null;

    function triggerExamSubmission() {{
      if (isSubmitted) return;
      isSubmitted = true;
      if (timerInterval) {{
        clearInterval(timerInterval);
        timerInterval = null;
      }}

      if (digitsEl) {{
        digitsEl.textContent = "00:00";
        digitsEl.style.color = "#DC2626";
      }}
      if (badgeEl) {{
        badgeEl.textContent = "TIME EXPIRED";
        badgeEl.style.color = "#EF4444";
      }}
      if (fillEl) {{
        fillEl.style.width = "0%";
      }}
      if (pctEl) {{
        pctEl.textContent = "0% remaining";
      }}

      try {{
        const pDoc = window.parent ? window.parent.document : document;
        const buttons = Array.from(pDoc.querySelectorAll('button'));
        const submitBtn = buttons.find(b => b.innerText && (b.innerText.includes('Submit Examination') || b.innerText.includes('Submit')));
        if (submitBtn) {{
          submitBtn.click();
        }}
      }} catch(e) {{
        // Sandboxed iframe: do NOT reload window; Python handles timeout on next tick
      }}
    }}

    function updateClock() {{
      if (remaining <= 0) {{
        remaining = 0;
        triggerExamSubmission();
        return;
      }}

      const m = Math.floor(remaining / 60);
      const s = remaining % 60;
      if (digitsEl) {{
        digitsEl.textContent = (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
      }}

      const pct = Math.max(0, Math.min(100, Math.round((remaining / total) * 100)));
      if (fillEl) fillEl.style.width = pct + "%";
      if (pctEl) pctEl.textContent = pct + "% remaining";

      if (remaining <= 30) {{
        if (digitsEl) digitsEl.style.color = "#DC2626";
        if (fillEl) fillEl.style.background = "#DC2626";
        if (badgeEl) {{
          badgeEl.textContent = "Hurry: <30s";
          badgeEl.style.color = "#EF4444";
        }}
      }} else if (remaining <= 120) {{
        if (digitsEl) digitsEl.style.color = "#D97706";
        if (fillEl) fillEl.style.background = "#D97706";
        if (badgeEl) {{
          badgeEl.textContent = "Hurry: <2m";
          badgeEl.style.color = "#F59E0B";
        }}
      }} else {{
        if (digitsEl) digitsEl.style.color = "#38BDF8";
        if (fillEl) fillEl.style.background = "linear-gradient(90deg, #0284C7, #38BDF8)";
      }}

      remaining--;
    }}

    updateClock();
    timerInterval = setInterval(updateClock, 1000);

    window.addEventListener('beforeunload', () => {{
      if (timerInterval) clearInterval(timerInterval);
    }});
    </script>
    </body>
    </html>
    """
    components.html(timer_html, height=72)


def render_student_dashboard(user):
    """Main entry point for Student Dashboard."""
    # Sidebar
    with st.sidebar:
        student_profile = data_manager.get_user_by_id(user.get("user_id")) or user
        assigned_t_id = student_profile.get("assigned_teacher_id")
        assigned_t_obj = data_manager.get_user_by_id(assigned_t_id) if assigned_t_id else None
        t_name = assigned_t_obj.get("name") if assigned_t_obj else "⚠️ Unassigned"

        st.markdown(
            f"""
            <div style="padding: 6px 0 14px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.1); margin-bottom: 15px;">
                <div style="font-size: 11px; font-weight: 700; letter-spacing: 1.2px; color: #38BDF8; text-transform: uppercase;">
                    CANDIDATE PORTAL
                </div>
                <div style="font-size: 16px; font-weight: 700; color: #FFFFFF; margin-top: 2px;">{user.get('name')}</div>
                <div style="font-size: 12px; color: #94A3B8;">Candidate ID: {user.get('user_id')}</div>
                <div style="font-size: 11.5px; color: #38BDF8; margin-top: 5px;">
                    👨‍🏫 Instructor: <strong style="color: #F8FAFC;">{t_name}</strong>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.session_state.get("active_quiz"):
            active_q = st.session_state["active_quiz"]
            dur_mins = st.session_state.get("exam_time_limit_minutes", active_q.get("time_limit_minutes", 10))
            st.markdown(
                f"""
                <div style="background: rgba(30, 41, 59, 0.7); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 8px; padding: 12px; margin-bottom: 15px;">
                    <div style="font-size: 10.5px; font-weight: 700; color: #38BDF8; text-transform: uppercase; letter-spacing: 1px;">⏱️ EXAM TIMER ACTIVE</div>
                    <div style="font-size: 13px; color: #FFFFFF; margin-top: 4px;">Time Limit: <strong>{dur_mins} mins</strong></div>
                    <div style="font-size: 11.5px; color: #94A3B8; margin-top: 2px;">Auto-submits when time reaches 00:00.</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        st.info("💡 Complete examinations one item at a time. Your selections are automatically recorded as you progress.")

    nav_options = [
        "Available Quizzes",
        "My Past Results",
        "Logout"
    ]
    
    current_nav = st.session_state.get("student_nav_selection", nav_options[0])

    # Top Student Task Bar
    if not st.session_state.get("active_quiz"):
        render_student_taskbar(current_nav)

    # Route views
    if current_nav == "Logout":
        import auth
        auth.logout()
        return

    if st.session_state.get("active_quiz"):
        render_quiz_attempt(user)
    elif st.session_state.get("latest_quiz_result"):
        render_quiz_result_view(user)
    elif current_nav == "Available Quizzes":
        render_available_quizzes(user)
    elif current_nav == "My Past Results":
        render_student_history(user)


def render_student_taskbar(current_nav):
    """Horizontal Task Bar for candidates."""
    st.markdown(
        """
        <div style="font-size: 11px; font-weight: 700; letter-spacing: 1.2px; color: #0284C7; text-transform: uppercase; margin-bottom: 8px;">
            CANDIDATE TASKBAR
        </div>
        """,
        unsafe_allow_html=True
    )
    col1, col2, col3 = st.columns([1.5, 1.5, 0.8])
    with col1:
        is_active = (current_nav == "Available Quizzes")
        if st.button("📝 Available Examinations", key="tb_s_avail", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state["student_nav_selection"] = "Available Quizzes"
            st.session_state["latest_quiz_result"] = None
            st.rerun()
    with col2:
        is_active = (current_nav == "My Past Results")
        if st.button("📜 Performance Dossier", key="tb_s_history", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state["student_nav_selection"] = "My Past Results"
            st.session_state["latest_quiz_result"] = None
            st.rerun()
    with col3:
        if st.button("Sign Out", key="tb_s_logout", use_container_width=True):
            import auth
            auth.logout()

    st.markdown("<div style='margin-bottom: 18px;'></div>", unsafe_allow_html=True)


def render_available_quizzes(user):
    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="margin: 0;">📝 Available Examinations</h1>
            <p style="color: #94A3B8; font-size: 14.5px; margin-top: 4px;">
                Select a published examination from your assigned instructor below. Each examination can only be attempted once.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    student_profile = data_manager.get_user_by_id(user.get("user_id")) or user
    assigned_t_id = student_profile.get("assigned_teacher_id")

    if not assigned_t_id:
        st.warning("⚠️ **No Instructor Assigned**: Your student account is not currently mapped to an instructor. Please contact your institution administrator to assign your faculty member so your examinations appear here.")
        return

    assigned_t = data_manager.get_user_by_id(assigned_t_id)
    teacher_name = assigned_t.get("name", "Assigned Instructor") if assigned_t else "Assigned Instructor"

    published_quizzes = data_manager.get_published_quizzes_for_student(user.get("user_id"))

    if not published_quizzes:
        st.info(f"Instructor **{teacher_name}** has not published any active examinations yet. Please check back later.")
        return

    # Filter out completed examinations — student can write each exam only one time
    past_results = data_manager.get_results_for_student(user.get("user_id"))
    completed_quiz_ids = {r.get("quiz_id") for r in past_results if r.get("quiz_id")}

    available_quizzes = [q for q in published_quizzes if q.get("quiz_id") not in completed_quiz_ids]

    if not available_quizzes:
        st.success(
            "🎉 **All Assigned Examinations Completed!**\n\n"
            "You have completed all published examinations from your instructor. "
            "Each examination can be written only once. You can view your grades, submitted answers, and detailed pedagogical rationales in the **Performance Dossier** section."
        )
        if st.button("📜 Open Performance Dossier", key="jump_to_dossier", type="primary"):
            st.session_state["student_nav_selection"] = "My Past Results"
            st.session_state["latest_quiz_result"] = None
            st.rerun()
        return

    st.caption(f"Showing unattempted examinations authored by your instructor: **{teacher_name}** (1 attempt permitted per examination)")

    for quiz in available_quizzes:
        with st.container(border=True):
            col1, col2 = st.columns([3.5, 1.3])
            with col1:
                st.markdown(f"### {quiz.get('quiz_title')}")
                dur_m = quiz.get("time_limit_minutes") or max(5, len(quiz.get("questions", [])) * 2)
                st.markdown(
                    f"<span style='color: #38BDF8; font-weight: 600;'>Instructor:</span> {teacher_name} &nbsp;•&nbsp; "
                    f"<span style='color: #38BDF8; font-weight: 600;'>Subject:</span> {quiz.get('subject')} &nbsp;•&nbsp; "
                    f"<span style='color: #38BDF8; font-weight: 600;'>Rigor:</span> {quiz.get('difficulty')} &nbsp;•&nbsp; "
                    f"<span style='color: #38BDF8; font-weight: 600;'>Items:</span> {len(quiz.get('questions', []))} &nbsp;•&nbsp; "
                    f"<span style='color: #38BDF8; font-weight: 600;'>⏱️ Duration:</span> {dur_m} mins",
                    unsafe_allow_html=True
                )
                if quiz.get("source_pdf") and quiz.get("source_pdf") != "Manual Studio":
                    st.caption(f"📄 Source Material: `{quiz.get('source_pdf')}`")
            with col2:
                st.write("")
                if st.button("Begin Examination ✍️", key=f"start_quiz_{quiz.get('quiz_id')}", type="primary", use_container_width=True):
                    dur_m = quiz.get("time_limit_minutes") or max(5, len(quiz.get("questions", [])) * 2)
                    st.session_state["active_quiz"] = quiz
                    st.session_state["student_answers"] = {}
                    st.session_state["student_q_idx"] = 0
                    st.session_state["latest_quiz_result"] = None
                    st.session_state["exam_start_time"] = time.time()
                    st.session_state["exam_duration_seconds"] = int(dur_m * 60)
                    st.session_state["exam_time_limit_minutes"] = int(dur_m)
                    st.rerun()


# -------------------------------------------------------------
# Focused One-By-One Examination Mode
# -------------------------------------------------------------
def render_quiz_attempt(user):
    quiz = st.session_state.get("active_quiz")
    if not quiz:
        st.rerun()
        return

    # Enforce one-time attempt policy
    past_results = data_manager.get_results_for_student(user.get("user_id"))
    completed_quiz_ids = {r.get("quiz_id") for r in past_results if r.get("quiz_id")}
    if quiz.get("quiz_id") in completed_quiz_ids:
        st.warning("⚠️ You have already completed this examination. Each examination can only be taken once.")
        st.session_state["active_quiz"] = None
        st.session_state["student_answers"] = {}
        st.session_state["student_q_idx"] = 0
        st.session_state.pop("exam_start_time", None)
        st.session_state.pop("exam_duration_seconds", None)
        st.session_state.pop("exam_time_limit_minutes", None)
        st.rerun()
        return

    questions = quiz.get("questions", [])
    total_q = len(questions)

    if total_q == 0:
        st.error("This examination paper does not contain any questions.")
        if st.button("Return to Catalog"):
            st.session_state["active_quiz"] = None
            st.rerun()
        return

    if "student_answers" not in st.session_state:
        st.session_state["student_answers"] = {}
    if "student_q_idx" not in st.session_state:
        st.session_state["student_q_idx"] = 0

    curr_idx = st.session_state["student_q_idx"]
    if curr_idx >= total_q:
        curr_idx = total_q - 1
        st.session_state["student_q_idx"] = curr_idx

    current_q = questions[curr_idx]
    q_id = current_q.get("question_id", curr_idx + 1)
    answered_count = len(st.session_state["student_answers"])
    progress_pct = int((answered_count / total_q) * 100)

    # Real-Time Countdown Timer Management
    now = time.time()
    if "exam_start_time" not in st.session_state:
        st.session_state["exam_start_time"] = now
    if "exam_duration_seconds" not in st.session_state:
        dur_mins = quiz.get("time_limit_minutes") or max(5, total_q * 2)
        st.session_state["exam_duration_seconds"] = int(dur_mins * 60)
        st.session_state["exam_time_limit_minutes"] = int(dur_mins)

    start_time = st.session_state["exam_start_time"]
    duration_sec = st.session_state["exam_duration_seconds"]
    elapsed_sec = int(now - start_time)
    remaining_sec = max(0, duration_sec - elapsed_sec)

    # Check timeout condition
    if remaining_sec <= 0:
        st.warning("⏳ Time Expired! The examination time limit has ended. Auto-submitting your paper now...")
        _grade_and_save_quiz(user, quiz, questions, time_expired=True)
        return

    rem_mins = remaining_sec // 60
    rem_secs = remaining_sec % 60

    # Examination Task Bar
    st.markdown(
        f"""
        <div style="background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(56, 189, 248, 0.25); border-radius: 12px; padding: 18px 22px; margin-bottom: 12px; box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 14px;">
                <div>
                    <span style="font-size: 11px; font-weight: 700; letter-spacing: 1.5px; color: #38BDF8; text-transform: uppercase;">
                        EXAMINATION IN PROGRESS
                    </span>
                    <h2 style="margin: 3px 0 0 0; color: #FFFFFF; font-size: 21px;">{quiz.get('quiz_title')}</h2>
                </div>
                <div style="text-align: center; background: rgba(30, 41, 59, 0.8); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 10px; padding: 6px 18px;">
                    <div style="font-size: 10px; font-weight: 700; letter-spacing: 1px; color: #38BDF8; text-transform: uppercase;">
                        ⏱️ TIMED ASSESSMENT
                    </div>
                    <div style="font-size: 12px; font-weight: 700; color: #F8FAFC; margin-top: 2px;">
                        One-Time Attempt
                    </div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 14px; font-weight: 700; color: #38BDF8;">
                        Item {curr_idx + 1} of {total_q}
                    </div>
                    <div style="font-size: 12px; color: #94A3B8;">
                        Completed: {answered_count}/{total_q} ({progress_pct}%)
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Render Client-Side Interactive Second-by-Second Countdown Timer
    render_live_exam_timer(remaining_sec, duration_sec)

    st.progress(answered_count / total_q)

    # Quick Question Jumper Pills
    st.markdown("<div style='font-size: 11.5px; font-weight: 700; color: #64748B; margin: 14px 0 8px 0; text-transform: uppercase; letter-spacing: 0.05em;'>QUESTION NAVIGATOR</div>", unsafe_allow_html=True)
    cols_per_row = 10
    for row_start in range(0, total_q, cols_per_row):
        row_items = list(range(row_start, min(row_start + cols_per_row, total_q)))
        pill_cols = st.columns(len(row_items))
        for col_idx, i in enumerate(row_items):
            is_current = (i == curr_idx)
            is_answered = (questions[i].get("question_id", i + 1) in st.session_state["student_answers"])
            label = f"#{i + 1}" + (" ✓" if is_answered else "")
            with pill_cols[col_idx]:
                button_type = "primary" if is_current else "secondary"
                if st.button(label, key=f"s_jump_{i}", type=button_type, use_container_width=True):
                    st.session_state["student_q_idx"] = i
                    st.rerun()

    st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)

    # Current Question Card
    with st.container(border=True):
        st.markdown(
            f"""
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <span style="font-size: 12px; font-weight: 700; color: #38BDF8; letter-spacing: 0.08em; text-transform: uppercase;">
                    QUESTION {curr_idx + 1:02d}
                </span>
                <span style="background: rgba(56, 189, 248, 0.15); color: #7DD3FC; font-size: 12px; font-weight: 600; padding: 3px 10px; border-radius: 12px; border: 1px solid rgba(56, 189, 248, 0.3);">
                    {current_q.get('topic', 'General')}
                </span>
            </div>
            <h3 style="color: #FFFFFF; font-size: 18px; line-height: 1.5; margin: 0 0 20px 0;">
                {current_q.get('question')}
            </h3>
            """,
            unsafe_allow_html=True
        )

        options = current_q.get("options", {})
        saved_answer = st.session_state["student_answers"].get(q_id, None)

        opt_labels = []
        opt_mapping = {}
        curr_selection_idx = None

        for idx, k in enumerate(["A", "B", "C", "D"]):
            if k in options:
                formatted = f"{k}.  {options[k]}"
                opt_labels.append(formatted)
                opt_mapping[formatted] = k
                if saved_answer == k:
                    curr_selection_idx = idx

        selected_option = st.radio(
            f"Select your answer for Item {curr_idx + 1}:",
            opt_labels,
            index=curr_selection_idx,
            key=f"q_radio_one_by_one_{q_id}",
            label_visibility="collapsed"
        )

        if selected_option:
            st.session_state["student_answers"][q_id] = opt_mapping[selected_option]

    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)

    # Bottom Exam Action Bar (Submit is always available in DOM for auto/manual submission)
    nav_col1, nav_col2, nav_col3, nav_col4 = st.columns([1.2, 1.2, 1.1, 1.5])

    with nav_col1:
        prev_disabled = (curr_idx == 0)
        if st.button("⬅️ Previous Item", disabled=prev_disabled, use_container_width=True):
            st.session_state["student_q_idx"] = curr_idx - 1
            st.rerun()

    with nav_col2:
        next_disabled = (curr_idx == total_q - 1)
        if st.button("Next Item ➡️", disabled=next_disabled, use_container_width=True):
            st.session_state["student_q_idx"] = curr_idx + 1
            st.rerun()

    with nav_col3:
        if st.button("Cancel & Exit", use_container_width=True):
            st.session_state["active_quiz"] = None
            st.session_state["student_answers"] = {}
            st.session_state["student_q_idx"] = 0
            st.session_state.pop("exam_start_time", None)
            st.session_state.pop("exam_duration_seconds", None)
            st.session_state.pop("exam_time_limit_minutes", None)
            st.rerun()

    with nav_col4:
        is_all_answered = (answered_count == total_q)
        submit_btn_type = "primary" if is_all_answered else "secondary"
        if st.button("🏁 Submit Examination", type=submit_btn_type, use_container_width=True):
            _grade_and_save_quiz(user, quiz, questions, time_expired=False)


def _grade_and_save_quiz(user, quiz, questions, time_expired=False):
    """Calculates marks and records answers in results.json & results.csv."""
    total_questions = len(questions)
    student_answers = st.session_state.get("student_answers", {})
    
    answered_count = len(student_answers)
    if not time_expired and answered_count < total_questions:
        st.warning(f"⚠️ You have answered {answered_count} of {total_questions} questions. Please answer all questions before submitting.")
        return

    correct_count = 0
    detailed_breakdown = []

    for idx, q in enumerate(questions):
        q_id = q.get("question_id", idx + 1)
        student_choice = student_answers.get(q_id, "")
        correct_choice = q.get("correct_answer", "").strip().upper()
        is_correct = bool(student_choice and student_choice == correct_choice)

        if is_correct:
            correct_count += 1

        disp_student_answer = student_choice if student_choice else "Unanswered (Timeout)"

        detailed_breakdown.append({
            "question_id": q_id,
            "question": q.get("question"),
            "options": q.get("options", {}),
            "student_answer": disp_student_answer,
            "correct_answer": correct_choice,
            "is_correct": is_correct,
            "explanation": q.get("explanation", ""),
            "topic": q.get("topic", "General")
        })

    incorrect_count = total_questions - correct_count
    percentage = round((correct_count / total_questions) * 100, 2)
    total_marks = correct_count

    result_record = {
        "student_id": user.get("user_id"),
        "student_name": user.get("name"),
        "quiz_id": quiz.get("quiz_id"),
        "quiz_title": quiz.get("quiz_title"),
        "subject": quiz.get("subject"),
        "total_questions": total_questions,
        "correct_count": correct_count,
        "incorrect_count": incorrect_count,
        "total_marks": total_marks,
        "percentage": percentage,
        "time_expired": time_expired,
        "answers": detailed_breakdown
    }

    data_manager.save_result(result_record)

    st.session_state["latest_quiz_result"] = result_record
    st.session_state["active_quiz"] = None
    st.session_state["student_answers"] = {}
    st.session_state["student_q_idx"] = 0
    st.session_state.pop("exam_start_time", None)
    st.session_state.pop("exam_duration_seconds", None)
    st.session_state.pop("exam_time_limit_minutes", None)
    st.rerun()


# -------------------------------------------------------------
# Detailed Scorecard View (High-Contrast, Accessible)
# -------------------------------------------------------------
def render_quiz_result_view(user):
    result = st.session_state.get("latest_quiz_result")
    if not result:
        st.session_state["latest_quiz_result"] = None
        st.rerun()
        return

    pct = result.get("percentage", 0)

    # Scorecard Hero
    st.markdown(
        f"""
        <div style="background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(56, 189, 248, 0.25); border-radius: 14px; padding: 22px; margin-bottom: 22px; box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);">
            <div style="font-size: 11px; font-weight: 700; letter-spacing: 1.5px; color: #38BDF8; text-transform: uppercase;">
                OFFICIAL EXAMINATION DOSSIER
            </div>
            <h1 style="margin: 4px 0 0 0; color: #FFFFFF; font-size: 24px;">{result.get('quiz_title')}</h1>
            <div style="font-size: 13px; color: #94A3B8; margin-top: 4px;">
                Candidate: <strong style="color: #FFFFFF;">{result.get('student_name')}</strong> &nbsp;•&nbsp; 
                Subject: <strong style="color: #FFFFFF;">{result.get('subject')}</strong> &nbsp;•&nbsp; 
                Date: {result.get('timestamp', 'Recent')}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if result.get("time_expired"):
        st.markdown(
            """
            <div style="background: rgba(239, 68, 68, 0.15); border: 1px solid #EF4444; border-radius: 8px; padding: 12px 16px; color: #FCA5A5; font-weight: 600; margin-bottom: 16px;">
                ⏱️ <strong>Time Expired:</strong> The examination countdown reached 00:00. Unanswered questions were auto-recorded and graded.
            </div>
            """,
            unsafe_allow_html=True
        )

    # Metrics Summary
    with st.container(border=True):
        m1, m2, m3, m4, m5 = st.columns(5)
        with m1:
            st.metric("Total Items", result.get("total_questions"))
        with m2:
            st.metric("Correct", f"✓ {result.get('correct_count')}")
        with m3:
            st.metric("Incorrect", f"✗ {result.get('incorrect_count')}")
        with m4:
            st.metric("Score", f"{result.get('total_marks')} / {result.get('total_questions')}")
        with m5:
            st.metric("Percentage", f"{pct}%")

        if pct >= 75:
            st.markdown("<div style='background: rgba(16, 185, 129, 0.15); border: 1px solid #10B981; border-radius: 8px; padding: 10px 14px; color: #6EE7B7; font-weight: 600; margin-top: 10px;'>🌟 Distinction: Mastered the evaluated concepts.</div>", unsafe_allow_html=True)
        elif pct >= 50:
            st.markdown("<div style='background: rgba(99, 102, 241, 0.15); border: 1px solid #818CF8; border-radius: 8px; padding: 10px 14px; color: #C7D2FE; font-weight: 600; margin-top: 10px;'>✓ Passing Grade: Satisfactory comprehension demonstrated.</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='background: rgba(239, 68, 68, 0.15); border: 1px solid #EF4444; border-radius: 8px; padding: 10px 14px; color: #FCA5A5; font-weight: 600; margin-top: 10px;'>⚠️ Review Advised: Please examine the detailed rationale for missed questions below.</div>", unsafe_allow_html=True)

    st.markdown("### Question Breakdown & Explanations")

    answers = result.get("answers", [])
    for idx, ans in enumerate(answers):
        is_corr = ans.get("is_correct")
        badge_html = "<span class='badge-correct'>✓ Correct</span>" if is_corr else "<span class='badge-incorrect'>✗ Incorrect</span>"

        with st.container(border=True):
            st.markdown(
                f"""
                <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px;">
                    <div>
                        <span style="font-size: 11px; font-weight: 700; color: #818CF8; letter-spacing: 0.05em; text-transform: uppercase;">
                            QUESTION {idx + 1:02d} &nbsp;•&nbsp; {ans.get('topic', 'General')}
                        </span>
                        <h4 style="margin: 4px 0 0 0; color: #FFFFFF; font-size: 16px; font-weight: 600; line-height: 1.5;">
                            {ans.get('question')}
                        </h4>
                    </div>
                    <div>
                        {badge_html}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            options = ans.get("options", {})
            for k in ["A", "B", "C", "D"]:
                if k in options:
                    is_student = (k == ans.get("student_answer"))
                    is_correct_ans = (k == ans.get("correct_answer"))

                    if is_correct_ans and is_student:
                        card_class = "option-card option-card-correct"
                        icon = "✓"
                        tag = "<strong>(Your Selected Choice — Correct)</strong>"
                    elif is_correct_ans:
                        card_class = "option-card option-card-correct"
                        icon = "✓"
                        tag = "<strong>(Correct Answer)</strong>"
                    elif is_student:
                        card_class = "option-card option-card-incorrect"
                        icon = "✗"
                        tag = "<strong>(Your Selected Choice — Incorrect)</strong>"
                    else:
                        card_class = "option-card option-card-neutral"
                        icon = "•"
                        tag = ""

                    st.markdown(
                        f"""
                        <div class="{card_class}">
                            <div style="font-weight: 700; width: 22px;">{k}.</div>
                            <div style="flex: 1;">{options[k]} {tag}</div>
                            <div style="font-weight: 700;">{icon}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            st.markdown(
                f"""
                <div class="explanation-box">
                    <strong style="color: #A5B4FC;">💡 Pedagogical Explanation:</strong>
                    <div style="margin-top: 4px; color: #E2E8F0;">{ans.get('explanation')}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("<div style='margin-top: 25px;'></div>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("⬅️ Return to Catalog", use_container_width=True):
            st.session_state["latest_quiz_result"] = None
            st.session_state["student_nav_selection"] = "Available Quizzes"
            st.rerun()
    with c2:
        if st.button("📜 View All Past Attempts", use_container_width=True):
            st.session_state["latest_quiz_result"] = None
            st.session_state["student_nav_selection"] = "My Past Results"
            st.rerun()


def render_student_history(user):
    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="margin: 0;">📜 Candidate Dossier</h1>
            <p style="color: #94A3B8; font-size: 14.5px; margin-top: 4px;">
                Historical record of your completed examination attempts and scores.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    history = data_manager.get_results_for_student(user.get("user_id"))

    if not history:
        st.info("No examination attempts are currently on record for your candidate account.")
        return

    for res in reversed(history):
        pct = res.get("percentage", 0)
        score_color = "#34D399" if pct >= 60 else "#F87171"

        with st.container(border=True):
            h_col1, h_col2 = st.columns([3.5, 1.2])
            with h_col1:
                st.markdown(f"### {res.get('quiz_title')}")
                st.caption(f"📅 Timestamp: {res.get('timestamp')} &nbsp;•&nbsp; Domain: {res.get('subject')}")
            with h_col2:
                st.markdown(
                    f"""
                    <div style='text-align: right;'>
                        <span style='font-size: 22px; font-weight: 800; color: {score_color};'>
                            {res.get('correct_count')}/{res.get('total_questions')}
                        </span>
                        <div style='color: #94A3B8; font-size: 12.5px;'>({pct}%)</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with st.expander("👁️ Inspect Detailed Responses"):
                for idx, ans in enumerate(res.get("answers", [])):
                    badge = "✓" if ans.get("is_correct") else "✗"
                    color = "#34D399" if ans.get("is_correct") else "#F87171"
                    st.markdown(f"<span style='color: {color}; font-weight: bold;'>[{badge}]</span> **Q{idx + 1}: {ans.get('question')}**", unsafe_allow_html=True)
                    st.markdown(f"- Selected: `{ans.get('student_answer')}` &nbsp;|&nbsp; Correct: `{ans.get('correct_answer')}`")
                    st.caption(f"💡 {ans.get('explanation')}")
