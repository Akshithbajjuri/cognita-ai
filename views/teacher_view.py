"""
Teacher Dashboard View for Cognita AI.
Includes Top Task Bar navigation, AI-Powered PDF generation,
interactive question review dashboard, manual studio, and student performance analytics.
"""

import os
import streamlit as st
import data_manager
import pdf_processor
import ai_generator


def render_teacher_dashboard(user):
    """Main entry point for Teacher Dashboard."""
    # Sidebar: Dedicated Engine Settings & Configuration
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding: 6px 0 14px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.1); margin-bottom: 15px;">
                <div style="font-size: 11px; font-weight: 700; letter-spacing: 1.2px; color: #38BDF8; text-transform: uppercase;">
                    FACULTY CONSOLE
                </div>
                <div style="font-size: 16px; font-weight: 700; color: #FFFFFF; margin-top: 2px;">{user.get('name')}</div>
                <div style="font-size: 12px; color: #94A3B8;">ID: {user.get('user_id')}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("#### ⚡ AI Engine Configuration")
        ai_provider = st.selectbox(
            "Provider",
            ["Groq (Ultra-Fast)", "Gemini"],
            index=0,
            help="Groq utilizes ultra-fast Llama & GPT-OSS models for near-instant question generation."
        )
        provider_name = "Groq" if "Groq" in ai_provider else "Gemini"
        st.session_state["ai_provider"] = provider_name

        env_var_hint = f"{provider_name.upper()}_API_KEY"
        env_key = os.environ.get(env_var_hint, "").strip()
        stored_key = (
            st.session_state.get(f"{provider_name.lower()}_api_key")
            or st.session_state.get("api_key", "")
            or env_key
        )
        if stored_key and not st.session_state.get("api_key"):
            st.session_state[f"{provider_name.lower()}_api_key"] = stored_key
            st.session_state["api_key"] = stored_key

        user_api_key = st.text_input(
            f"{provider_name} Key",
            value=stored_key,
            type="password",
            placeholder=f"Enter key or set {env_var_hint}",
            help=f"Get your key from console.groq.com/keys" if provider_name == "Groq" else "Get key from Google AI Studio"
        )
        if user_api_key:
            st.session_state[f"{provider_name.lower()}_api_key"] = user_api_key
            st.session_state["api_key"] = user_api_key

        if provider_name == "Groq":
            groq_model_choice = st.selectbox(
                "Model",
                [
                    "Auto-Detect Best Available",
                    "openai/gpt-oss-120b",
                    "qwen/qwen3.8-27b",
                    "openai/gpt-oss-20b",
                    "llama-3.3-70b-versatile"
                ],
                index=0,
                help="Automatically detects available models on your Groq key."
            )
            st.session_state["groq_model"] = None if groq_model_choice.startswith("Auto-Detect") else groq_model_choice

        # Engine Status Pill
        has_key = bool(st.session_state.get(f"{provider_name.lower()}_api_key") or st.session_state.get("api_key"))
        status_color = "#10B981" if has_key else "#F59E0B"
        status_text = "Online & Ready" if has_key else "Key Required"
        st.markdown(
            f"""
            <div style="display: flex; align-items: center; gap: 8px; margin-top: 14px; padding: 8px 12px; background: rgba(255, 255, 255, 0.05); border-radius: 8px; border: 1px solid rgba(255, 255, 255, 0.1); font-size: 12px;">
                <span style="width: 8px; height: 8px; border-radius: 50%; background: {status_color}; display: inline-block;"></span>
                <span style="color: #94A3B8;">Engine Status:</span>
                <strong style="color: {status_color};">{status_text}</strong>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
        if st.session_state.get("review_quiz"):
            st.info("📝 You have a quiz currently staged in review.")
            if st.button("Return to Review Dashboard", use_container_width=True):
                st.session_state["teacher_menu_selection"] = "2. Generate Quiz from PDF"
                st.rerun()

    # Default selection
    menu_options = [
        "1. Create Quiz Manually",
        "2. Generate Quiz from PDF",
        "3. View My Quizzes",
        "4. View Student Results",
        "5. Logout"
    ]
    current_selection = st.session_state.get("teacher_menu_selection", menu_options[1])

    # TOP TASK BAR DOCK
    render_teacher_taskbar(current_selection)

    # Route sub-views
    if current_selection == "1. Create Quiz Manually":
        render_manual_quiz_creation(user)
    elif current_selection == "2. Generate Quiz from PDF":
        render_pdf_quiz_generator(user)
    elif current_selection == "3. View My Quizzes":
        render_my_quizzes(user)
    elif current_selection == "4. View Student Results":
        render_student_results(user)
    elif current_selection == "5. Logout":
        import auth
        auth.logout()


def render_teacher_taskbar(current_selection):
    """Horizontal Task Bar Dock for quick view switching."""
    st.markdown(
        """
        <div style="font-size: 11px; font-weight: 700; letter-spacing: 1.2px; color: #0284C7; text-transform: uppercase; margin-bottom: 8px;">
            STUDIO WORKSPACE TASKBAR
        </div>
        """,
        unsafe_allow_html=True
    )
    col1, col2, col3, col4, col5 = st.columns([1.3, 1.2, 1.1, 1.2, 0.8])
    
    with col1:
        is_active = (current_selection == "2. Generate Quiz from PDF")
        if st.button("⚡ AI PDF Studio", key="tb_gen_pdf", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state["teacher_menu_selection"] = "2. Generate Quiz from PDF"
            st.rerun()
            
    with col2:
        is_active = (current_selection == "1. Create Quiz Manually")
        if st.button("✏️ Manual Studio", key="tb_manual", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state["teacher_menu_selection"] = "1. Create Quiz Manually"
            st.rerun()
            
    with col3:
        is_active = (current_selection == "3. View My Quizzes")
        if st.button("📚 My Quizzes", key="tb_my_quizzes", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state["teacher_menu_selection"] = "3. View My Quizzes"
            st.rerun()
            
    with col4:
        is_active = (current_selection == "4. View Student Results")
        if st.button("📊 Results & Stats", key="tb_results", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state["teacher_menu_selection"] = "4. View Student Results"
            st.rerun()
            
    with col5:
        if st.button("Sign Out", key="tb_logout", use_container_width=True):
            import auth
            auth.logout()

    st.markdown("<div style='margin-bottom: 18px;'></div>", unsafe_allow_html=True)


# -------------------------------------------------------------
# 1. Create Quiz Manually
# -------------------------------------------------------------
def render_manual_quiz_creation(user):
    st.markdown(
        """
        <div style="margin-bottom: 18px;">
            <h1 style="margin: 0;">✏️ Manual Quiz Studio</h1>
            <p style="color: #94A3B8; font-size: 14px; margin-top: 4px;">
                Draft bespoke questions, configure options, and curate custom examination papers.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if "manual_quiz_meta" not in st.session_state:
        st.session_state["manual_quiz_meta"] = {
            "title": "",
            "subject": "",
            "difficulty": "Medium"
        }
    if "manual_quiz_questions" not in st.session_state:
        st.session_state["manual_quiz_questions"] = []

    # Metadata inputs
    with st.container(border=True):
        st.markdown("<h3 style='margin-top: 0;'>1. Examination Details</h3>", unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns([1.8, 1, 1, 1])
        with col1:
            st.session_state["manual_quiz_meta"]["title"] = st.text_input(
                "Quiz Title",
                value=st.session_state["manual_quiz_meta"]["title"],
                placeholder="e.g. Relational Calculus & Query Optimization"
            )
        with col2:
            st.session_state["manual_quiz_meta"]["subject"] = st.text_input(
                "Subject",
                value=st.session_state["manual_quiz_meta"]["subject"],
                placeholder="e.g. Database Systems"
            )
        with col3:
            st.session_state["manual_quiz_meta"]["difficulty"] = st.selectbox(
                "Difficulty",
                ["Easy", "Medium", "Hard"],
                index=["Easy", "Medium", "Hard"].index(st.session_state["manual_quiz_meta"]["difficulty"])
            )
        with col4:
            st.session_state["manual_quiz_meta"]["time_limit_minutes"] = st.number_input(
                "Time Limit (Mins)",
                min_value=1,
                max_value=300,
                value=int(st.session_state["manual_quiz_meta"].get("time_limit_minutes", 10)),
                step=1,
                help="Duration for students to finish the quiz."
            )

    st.markdown(f"### 2. Question Bank ({len(st.session_state['manual_quiz_questions'])})")

    # Add Question Form
    with st.expander("➕ Add New Question", expanded=(len(st.session_state["manual_quiz_questions"]) == 0)):
        with st.form("manual_add_question_form", clear_on_submit=True):
            q_text = st.text_area("Question Text", placeholder="Enter the question prompt...")
            col_a, col_b = st.columns(2)
            with col_a:
                opt_a = st.text_input("Option A", placeholder="First candidate answer")
                opt_c = st.text_input("Option C", placeholder="Third candidate answer")
            with col_b:
                opt_b = st.text_input("Option B", placeholder="Second candidate answer")
                opt_d = st.text_input("Option D", placeholder="Fourth candidate answer")

            col_ans, col_topic = st.columns([1, 2])
            with col_ans:
                correct = st.selectbox("Correct Answer", ["A", "B", "C", "D"])
            with col_topic:
                topic = st.text_input("Topic / Section", placeholder="e.g. Functional Dependencies")

            explanation = st.text_area("Detailed Explanation", placeholder="Provide rationale for the correct answer...")

            add_btn = st.form_submit_button("Add Question to Paper", type="primary", use_container_width=True)
            if add_btn:
                if not q_text.strip():
                    st.error("Question prompt is required.")
                elif not (opt_a.strip() and opt_b.strip() and opt_c.strip() and opt_d.strip()):
                    st.error("All 4 options (A, B, C, D) are required.")
                elif not explanation.strip():
                    st.error("Detailed explanation is required.")
                else:
                    new_q = {
                        "question_id": len(st.session_state["manual_quiz_questions"]) + 1,
                        "question": q_text.strip(),
                        "options": {
                            "A": opt_a.strip(),
                            "B": opt_b.strip(),
                            "C": opt_c.strip(),
                            "D": opt_d.strip()
                        },
                        "correct_answer": correct,
                        "explanation": explanation.strip(),
                        "topic": topic.strip() or "General"
                    }
                    st.session_state["manual_quiz_questions"].append(new_q)
                    st.success("Question added successfully!")
                    st.rerun()

    # List added questions
    if st.session_state["manual_quiz_questions"]:
        for i, q in enumerate(st.session_state["manual_quiz_questions"]):
            with st.container(border=True):
                st.markdown(f"**Q{i + 1}: {q['question']}** &nbsp;•&nbsp; <span style='color: #38BDF8; font-weight: 600;'>{q['topic']}</span>", unsafe_allow_html=True)
                cols = st.columns(4)
                for opt_k, col in zip(["A", "B", "C", "D"], cols):
                    is_c = (opt_k == q["correct_answer"])
                    color = "#34D399" if is_c else "#CBD5E1"
                    font_w = "bold" if is_c else "normal"
                    col.markdown(f"<span style='color: {color}; font-weight: {font_w};'>[{opt_k}] {q['options'][opt_k]}</span>", unsafe_allow_html=True)
                st.caption(f"💡 {q['explanation']}")
                if st.button(f"🗑️ Remove Q{i + 1}", key=f"del_manual_q_{i}"):
                    st.session_state["manual_quiz_questions"].pop(i)
                    for idx, item in enumerate(st.session_state["manual_quiz_questions"]):
                        item["question_id"] = idx + 1
                    st.rerun()

        st.markdown("---")
        b1, b2 = st.columns(2)
        with b1:
            if st.button("💾 Save as Draft", use_container_width=True):
                meta = st.session_state["manual_quiz_meta"]
                if not meta["title"].strip():
                    st.error("Please provide a Quiz Title.")
                else:
                    quiz_obj = {
                        "teacher_id": user.get("user_id"),
                        "quiz_title": meta["title"].strip(),
                        "subject": meta["subject"].strip() or "General",
                        "source_pdf": "Manual Studio",
                        "created_at": data_manager.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "difficulty": meta["difficulty"],
                        "time_limit_minutes": int(meta.get("time_limit_minutes", 10)),
                        "status": "Draft",
                        "questions": st.session_state["manual_quiz_questions"]
                    }
                    data_manager.save_or_update_quiz(quiz_obj)
                    st.success("Quiz saved as Draft.")
                    st.session_state["manual_quiz_questions"] = []
                    st.session_state["manual_quiz_meta"] = {"title": "", "subject": "", "difficulty": "Medium", "time_limit_minutes": 10}
        with b2:
            if st.button("🚀 Publish Examination", type="primary", use_container_width=True):
                meta = st.session_state["manual_quiz_meta"]
                if not meta["title"].strip():
                    st.error("Please provide a Quiz Title.")
                else:
                    quiz_obj = {
                        "teacher_id": user.get("user_id"),
                        "quiz_title": meta["title"].strip(),
                        "subject": meta["subject"].strip() or "General",
                        "source_pdf": "Manual Studio",
                        "created_at": data_manager.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "difficulty": meta["difficulty"],
                        "time_limit_minutes": int(meta.get("time_limit_minutes", 10)),
                        "status": "Published",
                        "questions": st.session_state["manual_quiz_questions"]
                    }
                    data_manager.save_or_update_quiz(quiz_obj)
                    st.success("Examination officially published!")
                    st.session_state["manual_quiz_questions"] = []
                    st.session_state["manual_quiz_meta"] = {"title": "", "subject": "", "difficulty": "Medium", "time_limit_minutes": 10}


# -------------------------------------------------------------
# 2. Generate Quiz from PDF
# -------------------------------------------------------------
def render_pdf_quiz_generator(user):
    if "review_quiz" in st.session_state and st.session_state["review_quiz"]:
        render_quiz_review_dashboard(user)
        return

    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="margin: 0;">⚡ AI PDF-to-Quiz Studio</h1>
            <p style="color: #94A3B8; font-size: 14.5px; margin-top: 4px;">
                Upload academic course materials, textbooks, or research papers. Cognita AI will extract foundational concepts and synthesize high-yield MCQs.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.container(border=True):
        st.markdown("<h3 style='margin-top: 0;'>1. Document & Coursework Scope</h3>", unsafe_allow_html=True)
        col_meta1, col_meta2 = st.columns(2)
        with col_meta1:
            quiz_title = st.text_input("Quiz / Examination Title", placeholder="e.g. Distributed Database Architecture")
        with col_meta2:
            subject = st.text_input("Subject / Domain", placeholder="e.g. Computer Science")

        # PDF Upload Dropzone
        st.markdown("<div style='margin-top: 8px;'></div>", unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Source PDF Document",
            type=["pdf"],
            help="Selectable/text-based academic PDF."
        )

        col_q, col_diff, col_time = st.columns(3)
        with col_q:
            num_questions = st.number_input(
                "Number of Questions to Generate",
                min_value=1,
                max_value=None,
                value=5,
                step=1,
                help="No arbitrary ceiling. Generate as many items as needed."
            )
        with col_diff:
            difficulty = st.selectbox("Academic Rigor (Difficulty)", ["Easy", "Medium", "Hard"], index=1)
        with col_time:
            time_limit_mins = st.number_input(
                "Time Limit (Minutes)",
                min_value=1,
                max_value=300,
                value=max(5, int(num_questions * 2)),
                step=1,
                help="Total minutes allocated for candidates to finish."
            )

        if uploaded_file:
            st.markdown(
                f"""
                <div style="display: inline-flex; align-items: center; gap: 8px; background: #F0F9FF; border: 1px solid #BAE6FD; border-radius: 8px; padding: 6px 14px; margin: 10px 0; font-size: 13px; color: #0284C7;">
                    <span>📄</span> <strong>{uploaded_file.name}</strong> 
                    <span style="opacity: 0.7;">({round(uploaded_file.size / 1024, 1)} KB)</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
        
        # Generation Trigger
        if st.button("✨ Synthesize Questions with AI", type="primary", use_container_width=True):
            if not quiz_title.strip():
                st.error("Please specify a Quiz Title.")
                return
            if not subject.strip():
                st.error("Please specify a Subject.")
                return
            if not uploaded_file:
                st.error("Please upload a PDF document.")
                return

            with st.spinner("🔍 Step 1: Ingesting PDF & extracting text layers..."):
                dest_path, safe_filename = pdf_processor.save_uploaded_pdf(uploaded_file)
                success, text_or_err, page_count = pdf_processor.extract_text_from_pdf(dest_path)

            if not success:
                st.error(f"❌ Document Extraction Failed: {text_or_err}")
                return

            st.toast(f"Ingested {page_count} pages successfully.", icon="✅")

            context_text = pdf_processor.prepare_text_context(text_or_err)
            provider = st.session_state.get("ai_provider", "Groq")

            with st.spinner(f"⚡ Step 2: Generating {num_questions} questions via {provider} Engine..."):
                api_key = st.session_state.get(f"{provider.lower()}_api_key") or st.session_state.get("api_key")
                gen_success, questions_or_err = ai_generator.generate_quiz_questions(
                    pdf_text=context_text,
                    num_questions=int(num_questions),
                    difficulty=difficulty,
                    subject=subject,
                    api_key=api_key,
                    provider=provider,
                    model=st.session_state.get("groq_model")
                )

            if not gen_success:
                st.error(f"❌ Generation Failed: {questions_or_err}")
                return

            st.session_state["review_quiz"] = {
                "quiz_id": None,
                "teacher_id": user.get("user_id"),
                "quiz_title": quiz_title.strip(),
                "subject": subject.strip(),
                "source_pdf": safe_filename,
                "created_at": data_manager.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "difficulty": difficulty,
                "time_limit_minutes": int(time_limit_mins),
                "status": "Draft",
                "pdf_context": context_text,
                "questions": questions_or_err
            }
            st.session_state["review_q_idx"] = 0
            st.success(f"Generated {len(questions_or_err)} questions! Directing to Review Studio...")
            st.rerun()


# -------------------------------------------------------------
# 4. Teacher Quiz Review Section
# -------------------------------------------------------------
def render_quiz_review_dashboard(user):
    quiz = st.session_state.get("review_quiz")
    if not quiz or not quiz.get("questions"):
        st.warning("No questions currently staged for review.")
        if st.button("Start Fresh Generation"):
            st.session_state["review_quiz"] = None
            st.rerun()
        return

    questions = quiz["questions"]
    total_q = len(questions)

    curr_idx = st.session_state.get("review_q_idx", 0)
    if curr_idx >= total_q:
        curr_idx = max(0, total_q - 1)
        st.session_state["review_q_idx"] = curr_idx

    current_q = questions[curr_idx]

    # Staging Header Card
    st.markdown(
        f"""
        <div style="background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(56, 189, 248, 0.25); border-radius: 12px; padding: 20px 24px; margin-bottom: 20px; box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <span style="font-size: 11px; font-weight: 700; letter-spacing: 1.2px; color: #38BDF8; text-transform: uppercase;">
                        EXAMINATION REVIEW &amp; CURATION
                    </span>
                    <h2 style="margin: 2px 0 0 0; color: #FFFFFF;">{quiz.get('quiz_title')}</h2>
                    <div style="font-size: 13px; color: #94A3B8; margin-top: 4px;">
                        Subject: <strong style="color: #FFFFFF;">{quiz.get('subject')}</strong> &nbsp;|&nbsp; 
                        Difficulty: <strong style="color: #FFFFFF;">{quiz.get('difficulty')}</strong> &nbsp;|&nbsp; 
                        Source: <code>{quiz.get('source_pdf')}</code>
                    </div>
                </div>
                <div>
                    <span class="badge-draft">Draft Staging</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Question Navigation Pill Bar
    st.markdown("<div style='font-size: 12px; font-weight: 600; color: #94A3B8; margin-bottom: 8px;'>SELECT QUESTION TO INSPECT:</div>", unsafe_allow_html=True)
    pill_cols = st.columns(min(total_q, 10))
    for i in range(total_q):
        col_i = i % min(total_q, 10)
        is_active = (i == curr_idx)
        with pill_cols[col_i]:
            if st.button(f"#{i + 1}", key=f"rev_pill_{i}", type="primary" if is_active else "secondary", use_container_width=True):
                st.session_state["review_q_idx"] = i
                st.rerun()

    st.markdown(f"#### Question {curr_idx + 1} of {total_q}")

    # Question Editor Card
    with st.container(border=True):
        new_q_text = st.text_area(
            "1. Question Prompt",
            value=current_q.get("question", ""),
            height=90
        )

        st.markdown("**2. Multiple Choice Options (A, B, C, D)**")
        opt_cols = st.columns(2)
        options = current_q.get("options", {})
        with opt_cols[0]:
            opt_a = st.text_input("Option A", value=options.get("A", ""))
            opt_c = st.text_input("Option C", value=options.get("C", ""))
        with opt_cols[1]:
            opt_b = st.text_input("Option B", value=options.get("B", ""))
            opt_d = st.text_input("Option D", value=options.get("D", ""))

        row3_col1, row3_col2 = st.columns([1, 2])
        with row3_col1:
            ans_keys = ["A", "B", "C", "D"]
            curr_ans = current_q.get("correct_answer", "A")
            ans_idx = ans_keys.index(curr_ans) if curr_ans in ans_keys else 0
            new_correct_ans = st.selectbox("3. Correct Answer Key", ans_keys, index=ans_idx)
        with row3_col2:
            new_topic = st.text_input("Topic / Competency Tag", value=current_q.get("topic", ""))

        new_explanation = st.text_area(
            "4. Pedagogical Explanation",
            value=current_q.get("explanation", ""),
            height=90
        )

        # In-Card Actions
        btn_col1, btn_col2, btn_col3 = st.columns([2, 1, 1])
        with btn_col1:
            if st.button("💾 Save Changes to Item", use_container_width=True):
                current_q["question"] = new_q_text.strip()
                current_q["options"] = {"A": opt_a.strip(), "B": opt_b.strip(), "C": opt_c.strip(), "D": opt_d.strip()}
                current_q["correct_answer"] = new_correct_ans
                current_q["explanation"] = new_explanation.strip()
                current_q["topic"] = new_topic.strip()
                st.success(f"Changes committed for Question {curr_idx + 1}!")
                st.rerun()

        with btn_col2:
            if st.button("🔄 Regenerate", use_container_width=True, help="Re-synthesize this question via AI"):
                with st.spinner(f"Re-synthesizing Question {curr_idx + 1}..."):
                    pdf_context = quiz.get("pdf_context", "")
                    provider = st.session_state.get("ai_provider", "Groq")
                    api_key = st.session_state.get(f"{provider.lower()}_api_key") or st.session_state.get("api_key")
                    reg_success, new_q = ai_generator.regenerate_single_question(
                        pdf_text=pdf_context,
                        existing_question=current_q,
                        difficulty=quiz.get("difficulty", "Medium"),
                        subject=quiz.get("subject", ""),
                        api_key=api_key,
                        provider=provider,
                        model=st.session_state.get("groq_model")
                    )
                    if reg_success:
                        questions[curr_idx] = new_q
                        st.success(f"Question {curr_idx + 1} regenerated!")
                        st.rerun()
                    else:
                        st.error(new_q)

        with btn_col3:
            if st.button("🗑️ Delete Item", use_container_width=True):
                if total_q <= 1:
                    st.error("Quiz must retain at least one question.")
                else:
                    questions.pop(curr_idx)
                    for idx, q_item in enumerate(questions):
                        q_item["question_id"] = idx + 1
                    st.session_state["review_q_idx"] = max(0, curr_idx - 1)
                    st.rerun()

    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)

    # Bottom Actions Bar
    col_act_hdr1, col_act_hdr2 = st.columns([2.5, 1])
    with col_act_hdr1:
        st.markdown("### Staging Actions & Publishing")
    with col_act_hdr2:
        default_limit = quiz.get("time_limit_minutes") or max(5, total_q * 2)
        quiz["time_limit_minutes"] = st.number_input(
            "⏱️ Exam Time Limit (Mins)",
            min_value=1,
            max_value=300,
            value=int(default_limit),
            step=1,
            key="review_quiz_time_limit"
        )
    b_col1, b_col2, b_col3, b_col4 = st.columns([1, 1.2, 1.2, 1])

    with b_col1:
        if st.button("💾 Save as Draft", use_container_width=True):
            quiz["status"] = "Draft"
            data_manager.save_or_update_quiz(quiz)
            st.success("Examination stored in Drafts.")

    with b_col2:
        if st.button("🔄 Regenerate All", use_container_width=True):
            with st.spinner("Regenerating all questions from source PDF..."):
                pdf_context = quiz.get("pdf_context", "")
                provider = st.session_state.get("ai_provider", "Groq")
                api_key = st.session_state.get(f"{provider.lower()}_api_key") or st.session_state.get("api_key")
                gen_success, new_questions = ai_generator.generate_quiz_questions(
                    pdf_text=pdf_context,
                    num_questions=len(questions),
                    difficulty=quiz.get("difficulty", "Medium"),
                    subject=quiz.get("subject", ""),
                    api_key=api_key,
                    provider=provider,
                    model=st.session_state.get("groq_model")
                )
                if gen_success:
                    quiz["questions"] = new_questions
                    st.session_state["review_q_idx"] = 0
                    st.success("All questions regenerated successfully!")
                    st.rerun()
                else:
                    st.error(new_questions)

    with b_col3:
        if st.button("🚀 Publish Examination", type="primary", use_container_width=True):
            quiz["status"] = "Published"
            data_manager.save_or_update_quiz(quiz)
            st.balloons()
            st.success(f"🎉 Examination '{quiz.get('quiz_title')}' is now officially PUBLISHED and accessible to candidates!")
            st.session_state["review_quiz"] = None

    with b_col4:
        if st.button("Discard Staging", use_container_width=True):
            st.session_state["review_quiz"] = None
            st.rerun()


# -------------------------------------------------------------
# 3. View My Quizzes
# -------------------------------------------------------------
def render_my_quizzes(user):
    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="margin: 0;">📚 Examination Repository</h1>
            <p style="color: #94A3B8; font-size: 14.5px; margin-top: 4px;">
                Manage authored examinations, publish staged drafts, or inspect question sets.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    quizzes = data_manager.get_quizzes_for_teacher(user.get("user_id"))

    if not quizzes:
        st.info("No examinations authored yet. Use 'AI PDF Studio' or 'Manual Studio' to get started.")
        return

    tab_published, tab_drafts = st.tabs([
        f"Published ({len([q for q in quizzes if q.get('status') == 'Published'])})",
        f"Drafts ({len([q for q in quizzes if q.get('status') == 'Draft'])})"
    ])

    with tab_published:
        pub_list = [q for q in quizzes if q.get("status") == "Published"]
        if not pub_list:
            st.info("No published examination papers yet.")
        for q in pub_list:
            with st.container(border=True):
                col_info, col_actions = st.columns([3.5, 1])
                with col_info:
                    st.markdown(f"### {q.get('quiz_title')} &nbsp;<span class='badge-correct'>✓ Published</span>", unsafe_allow_html=True)
                    st.caption(
                        f"**Subject:** {q.get('subject')} | "
                        f"**Difficulty:** {q.get('difficulty')} | "
                        f"**Questions:** {len(q.get('questions', []))} | "
                        f"**Authored:** {q.get('created_at')} | "
                        f"**Source:** {q.get('source_pdf', 'Manual Studio')}"
                    )
                with col_actions:
                    if st.button("🗑️ Delete", key=f"del_pub_{q.get('quiz_id')}", use_container_width=True):
                        data_manager.delete_quiz(q.get("quiz_id"))
                        st.toast("Examination removed.", icon="🗑️")
                        st.rerun()

                with st.expander("👁️ Inspect Question Bank"):
                    for idx, question in enumerate(q.get("questions", [])):
                        st.markdown(f"**Q{idx + 1}: {question.get('question')}** &nbsp;•&nbsp; <span style='color: #38BDF8; font-weight: 600;'>{question.get('topic', 'General')}</span>", unsafe_allow_html=True)
                        for k, v in question.get("options", {}).items():
                            is_correct = (k == question.get("correct_answer"))
                            mark = "✅ " if is_correct else ""
                            color = "#34D399" if is_correct else "#CBD5E1"
                            st.markdown(f"<span style='color: {color};'>- {mark}**{k}:** {v}</span>", unsafe_allow_html=True)
                        st.caption(f"💡 {question.get('explanation')}")

    with tab_drafts:
        draft_list = [q for q in quizzes if q.get("status") == "Draft"]
        if not draft_list:
            st.info("No staged drafts currently saved.")
        for q in draft_list:
            with st.container(border=True):
                col_info, col_actions = st.columns([3, 1.8])
                with col_info:
                    st.markdown(f"### {q.get('quiz_title')} &nbsp;<span class='badge-draft'>Staged Draft</span>", unsafe_allow_html=True)
                    st.caption(
                        f"**Subject:** {q.get('subject')} | "
                        f"**Difficulty:** {q.get('difficulty')} | "
                        f"**Questions:** {len(q.get('questions', []))} | "
                        f"**Created:** {q.get('created_at')}"
                    )
                with col_actions:
                    c1, c2 = st.columns(2)
                    with c1:
                        if st.button("📝 Review & Edit", key=f"edit_draft_{q.get('quiz_id')}", type="primary", use_container_width=True):
                            st.session_state["review_quiz"] = q
                            st.session_state["review_q_idx"] = 0
                            st.session_state["teacher_menu_selection"] = "2. Generate Quiz from PDF"
                            st.rerun()
                    with c2:
                        if st.button("🗑️ Delete", key=f"del_draft_{q.get('quiz_id')}", use_container_width=True):
                            data_manager.delete_quiz(q.get("quiz_id"))
                            st.toast("Draft deleted.", icon="🗑️")
                            st.rerun()


# -------------------------------------------------------------
# 4. View Student Results
# -------------------------------------------------------------
def render_student_results(user):
    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="margin: 0;">📊 Student Results & Analytics</h1>
            <p style="color: #94A3B8; font-size: 14.5px; margin-top: 4px;">
                Performance distributions, attempt counts, and question-level responses across your papers.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    teacher_quizzes = data_manager.get_quizzes_for_teacher(user.get("user_id"))
    teacher_quiz_ids = {q.get("quiz_id") for q in teacher_quizzes}

    all_results = data_manager.load_results()
    relevant_results = [r for r in all_results if r.get("quiz_id") in teacher_quiz_ids]

    if not relevant_results:
        st.info("No candidate attempts recorded for your authored examinations yet.")
        return

    total_attempts = len(relevant_results)
    avg_score = sum(r.get("percentage", 0) for r in relevant_results) / total_attempts if total_attempts else 0
    passed_attempts = sum(1 for r in relevant_results if r.get("percentage", 0) >= 60)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Submissions", total_attempts)
    with col2:
        st.metric("Average Score", f"{avg_score:.1f}%")
    with col3:
        st.metric("Passing Rate (≥60%)", f"{(passed_attempts / total_attempts * 100):.1f}%")

    st.markdown("### Submission Records")
    for res in reversed(relevant_results):
        pct = res.get("percentage", 0)
        score_color = "#34D399" if pct >= 60 else "#F87171"
        with st.container(border=True):
            r_col1, r_col2 = st.columns([3.5, 1.2])
            with r_col1:
                st.markdown(f"**Candidate:** {res.get('student_name')} &nbsp;•&nbsp; **Paper:** `{res.get('quiz_title')}`")
                st.caption(f"📅 Submitted: {res.get('timestamp')} | Domain: {res.get('subject')}")
            with r_col2:
                st.markdown(
                    f"<div style='text-align: right; font-size: 20px; font-weight: 800; color: {score_color};'>{res.get('correct_count')}/{res.get('total_questions')} ({pct:.1f}%)</div>",
                    unsafe_allow_html=True
                )

            with st.expander("🔍 Inspect Full Response Transcript"):
                answers = res.get("answers", [])
                for idx, ans in enumerate(answers):
                    status_badge = "<span class='badge-correct'>✓ Correct</span>" if ans.get("is_correct") else "<span class='badge-incorrect'>✗ Incorrect</span>"
                    st.markdown(f"**Q{idx + 1}: {ans.get('question')}** &nbsp; {status_badge}", unsafe_allow_html=True)
                    st.write(f"- Candidate Choice: `{ans.get('student_answer')}` | Correct Answer: `{ans.get('correct_answer')}`")
                    st.caption(f"💡 {ans.get('explanation')}")
