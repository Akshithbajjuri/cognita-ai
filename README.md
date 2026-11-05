# ✦ Cognita AI: Intelligent Assessment Studio & PDF-to-Quiz Engine

A next-generation, role-based Examination & Quiz Studio powered by **Groq API** (`openai/gpt-oss-120b`, `qwen/qwen3.8-27b`, `openai/gpt-oss-20b`, with auto-fallback) and a bespoke modern UI/UX design system with an interactive Top Task Bar. Faculty can upload academic PDFs, automatically synthesize high-yield MCQs, curate questions with item-by-item editing, stage drafts, and publish examinations for candidates.

---

## 🌟 Key Features

### 👨‍🏫 Teacher Dashboard
1. **Create Quiz Manually**: Traditional question-by-question builder with 4 options (A-D), correct answer, and explanation.
2. **Generate Quiz from PDF (AI-Powered)**:
   - Upload textbook chapters, lecture notes, or syllabus PDFs.
   - Text extracted cleanly using `pypdf`.
   - Specify quiz title, subject, number of questions, and difficulty (*Easy*, *Medium*, *Hard*).
   - Powered by ultra-fast **Groq API** with automatic model discovery (`openai/gpt-oss-120b`, `qwen/qwen3.8-27b`, etc.) with native JSON mode.
3. **Question Review Dashboard**:
   - **Never auto-publishes**: Teachers inspect questions before students can see them.
   - Question-by-question navigation (Previous / Next / Quick Jump).
   - Edit question text, edit 4 options, change correct answer, update explanation, delete question, or regenerate individual questions with AI.
4. **Drafts & Publishing**:
   - Save quizzes as **Draft** (hidden from students).
   - Publish quizzes explicitly with one click.
   - Manage and edit saved drafts from **View My Quizzes**.
5. **View Student Results**:
   - Live breakdown of student submissions, pass rates, average marks, and full question-by-question response cards.

### 🧑‍🎓 Student Dashboard
- **Browse Published Quizzes**: Only approved, published quizzes are visible.
- **Interactive Quiz Interface**: Clean, distraction-free MCQ interface.
- **Immediate Detailed Scorecard**:
  - Total questions, correct count, incorrect count, marks, and percentage.
  - Question-by-question review showing the student's chosen answer, the correct answer, and an in-depth pedagogical explanation.
- **Attempt History**: Review past scores and performance over time.

### 🛡️ Admin Dashboard
- **System Overview**: High-level counts of users, drafts, published quizzes, and attempts.
- **User Management**: Add new students, teachers, or administrators; delete accounts.
- **All Quizzes Oversight**: View and manage all quizzes system-wide.
- **Export**: One-click download of `results.csv`.

---

## 🔑 Demo Accounts

Use these pre-configured accounts to explore all three roles:

| Role | Username | Password | Purpose |
|---|---|---|---|
| **Teacher** | `teacher1` | `teacher123` | PDF-to-Quiz AI generation, review, draft & publish |
| **Student** | `student1` | `student123` | Attempt quizzes, view instant score & explanations |
| **Admin** | `admin` | `admin123` | User management, system oversight, CSV export |

---

## 🚀 Quick Start Guide

### 1. Clone & Enter the Directory
```bash
cd /Users/sandeep/Documents/quiz
```

### 2. Activate the Virtual Environment
```bash
source .venv/bin/activate
```
*(Or create one with `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`)*

### 3. Configure Your Groq API Key
You can set your Groq API key in one of two ways:

**Option A: Environment Variable (Recommended)**
```bash
export GROQ_API_KEY="gsk_your_groq_api_key_here"
```
Or create a `.env` file from the template:
```bash
cp .env.example .env
# Edit .env and paste your key:
# GROQ_API_KEY=gsk_your_groq_api_key_here
```

**Option B: Directly in the UI**
You can also paste your Groq API Key directly in the **Streamlit Sidebar** under *AI Engine* after logging in as a Teacher!

> 💡 *Need a Groq API Key?* Get a free key in seconds at [console.groq.com/keys](https://console.groq.com/keys).

### 4. Run the Application
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🧪 Automated Test Suite

Run the comprehensive unit test suite covering PDF extraction, AI validation, draft/publish lifecycle, and scoring:
```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

---

## 📁 Project Architecture

```
quiz/
├── app.py                  # Main Streamlit application and role-based router
├── auth.py                 # User authentication and session management
├── data_manager.py         # JSON and CSV persistence functions
├── pdf_processor.py        # PDF text extraction and error validation
├── ai_generator.py         # Groq API integration (with JSON mode) and validation
├── views/
│   ├── __init__.py
│   ├── teacher_view.py     # Teacher: PDF upload, AI generation, review, drafts
│   ├── student_view.py     # Student: Quiz attempt, instant score & explanations
│   └── admin_view.py       # Admin: User management and results export
├── data/
│   ├── users.json          # User accounts storage
│   ├── quizzes.json        # Quizzes with questions, status, and metadata
│   ├── results.json        # Student attempt records
│   └── results.csv         # Tabular export for spreadsheets
├── samples/
│   ├── sample_dbms_lecture.pdf # Sample PDF for testing extraction & generation
│   ├── empty_lecture.pdf       # Test asset for empty PDF handling
│   └── corrupted.pdf           # Test asset for corrupted file handling
├── tests/
│   └── test_quiz_system.py # Automated test suite (14 passing tests)
├── uploads/                # Uploaded PDF document storage
├── requirements.txt        # Python dependencies
└── README.md               # Documentation
```

---

## 🛡️ Error Handling Handled

- **Scanned/Image-Only PDFs**: Detected and flagged with a clear notification requesting selectable text.
- **Empty or Corrupted PDFs**: Safely caught with actionable error messages without application crashes.
- **Missing API Key**: Informative warning prompting the teacher to supply their key in the sidebar or `.env`.
- **Malformed AI Responses**: Rigorous regex/JSON parsing with structural validation ensuring exactly 4 options (A-D) and valid correct answers.
- **Draft Protection**: Draft quizzes are strictly excluded from student views until explicitly approved and published by the teacher.
# -cognita-ai-quiz-portal
