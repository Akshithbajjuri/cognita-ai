"""
Data manager for Role-Based Quiz Management System.
Handles JSON and CSV data persistence for users, quizzes, and results.
"""

import os
import json
import csv
import uuid
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")

USERS_FILE = os.path.join(DATA_DIR, "users.json")
QUIZZES_FILE = os.path.join(DATA_DIR, "quizzes.json")
RESULTS_FILE = os.path.join(DATA_DIR, "results.json")
RESULTS_CSV_FILE = os.path.join(DATA_DIR, "results.csv")


def ensure_directories_and_files():
    """Ensure data/ and uploads/ directories and initial JSON/CSV files exist."""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(UPLOADS_DIR, exist_ok=True)

    # Initialize users.json if not present
    if not os.path.exists(USERS_FILE):
        default_users = [
            {
                "user_id": "admin_1",
                "username": "admin",
                "password": "admin123",
                "role": "Admin",
                "name": "System Administrator"
            },
            {
                "user_id": "teacher_1",
                "username": "teacher1",
                "password": "teacher123",
                "role": "Teacher",
                "name": "Dr. Sarah Jenkins"
            },
            {
                "user_id": "student_1",
                "username": "student1",
                "password": "student123",
                "role": "Student",
                "name": "Alex Mercer"
            }
        ]
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(default_users, f, indent=2)

    # Initialize quizzes.json if not present
    if not os.path.exists(QUIZZES_FILE):
        default_quizzes = [
            {
                "quiz_id": "quiz_demo_1",
                "teacher_id": "teacher_1",
                "quiz_title": "Database Normalization Essentials",
                "subject": "DBMS",
                "source_pdf": "sample_dbms.pdf",
                "created_at": "2026-11-01 10:00:00",
                "difficulty": "Medium",
                "status": "Published",
                "questions": [
                    {
                        "question_id": 1,
                        "question": "What is normalization in DBMS?",
                        "options": {
                            "A": "Increasing data redundancy",
                            "B": "Reducing data redundancy",
                            "C": "Increasing storage overhead",
                            "D": "Removing primary keys"
                        },
                        "correct_answer": "B",
                        "explanation": "Normalization is the process of organizing database tables to reduce redundancy and improve data integrity.",
                        "topic": "Normalization"
                    },
                    {
                        "question_id": 2,
                        "question": "Which normal form deals with removing partial functional dependencies?",
                        "options": {
                            "A": "First Normal Form (1NF)",
                            "B": "Second Normal Form (2NF)",
                            "C": "Third Normal Form (3NF)",
                            "D": "Boyce-Codd Normal Form (BCNF)"
                        },
                        "correct_answer": "B",
                        "explanation": "2NF requires the table to be in 1NF and all non-key attributes to be fully functionally dependent on the primary key, eliminating partial dependency.",
                        "topic": "Normal Forms"
                    }
                ]
            }
        ]
        with open(QUIZZES_FILE, "w", encoding="utf-8") as f:
            json.dump(default_quizzes, f, indent=2)

    # Initialize results.json if not present
    if not os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2)

    # Initialize results.csv if not present
    if not os.path.exists(RESULTS_CSV_FILE):
        with open(RESULTS_CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "result_id",
                "timestamp",
                "student_id",
                "student_name",
                "quiz_id",
                "quiz_title",
                "subject",
                "total_questions",
                "correct_count",
                "incorrect_count",
                "total_marks",
                "percentage"
            ])


# --- Users Management ---

def load_users():
    """Load users list from JSON."""
    ensure_directories_and_files()
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_users(users):
    """Save users list to JSON."""
    ensure_directories_and_files()
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)


def authenticate_user(username, password):
    """Check credentials and return user dict if valid, else None."""
    users = load_users()
    for user in users:
        if user.get("username") == username.strip() and user.get("password") == password:
            return user
    return None


def add_user(username, password, role, name, assigned_teacher_id=None):
    """Add a new user if username doesn't already exist."""
    users = load_users()
    username_clean = username.strip().lower()
    for u in users:
        if u.get("username", "").lower() == username_clean:
            return False, "Username already exists."
    
    new_user = {
        "user_id": f"u_{int(datetime.now().timestamp() * 1000)}_{uuid.uuid4().hex[:6]}",
        "username": username.strip(),
        "password": password,
        "role": role,
        "name": name.strip()
    }
    if role == "Student" and assigned_teacher_id:
        new_user["assigned_teacher_id"] = assigned_teacher_id

    users.append(new_user)
    save_users(users)
    return True, new_user


def update_student_teacher(student_id, teacher_id):
    """Assign or reassign a student to a specific teacher."""
    users = load_users()
    updated = False
    for u in users:
        if u.get("user_id") == student_id and u.get("role") == "Student":
            u["assigned_teacher_id"] = teacher_id
            updated = True
            break
    if updated:
        save_users(users)
        return True
    return False


def get_teachers():
    """Get all users registered with the Teacher role."""
    return [u for u in load_users() if u.get("role") == "Teacher"]


def get_students():
    """Get all users registered with the Student role."""
    return [u for u in load_users() if u.get("role") == "Student"]


def get_user_by_id(user_id):
    """Retrieve user dictionary by user_id."""
    for u in load_users():
        if u.get("user_id") == user_id:
            return u
    return None


def delete_user(user_id):
    """Delete a user by user_id."""
    users = load_users()
    updated = [u for u in users if u.get("user_id") != user_id]
    if len(updated) < len(users):
        save_users(updated)
        return True
    return False


# --- Quizzes Management ---

def load_quizzes():
    """Load all quizzes from JSON."""
    ensure_directories_and_files()
    try:
        with open(QUIZZES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_quizzes(quizzes):
    """Save quizzes list to JSON."""
    ensure_directories_and_files()
    with open(QUIZZES_FILE, "w", encoding="utf-8") as f:
        json.dump(quizzes, f, indent=2)


def get_quiz_by_id(quiz_id):
    """Retrieve single quiz by quiz_id."""
    quizzes = load_quizzes()
    for q in quizzes:
        if q.get("quiz_id") == quiz_id:
            return q
    return None


def get_quizzes_for_teacher(teacher_id):
    """Get all quizzes created by a specific teacher."""
    quizzes = load_quizzes()
    return [q for q in quizzes if q.get("teacher_id") == teacher_id]


def get_published_quizzes():
    """Get only quizzes with status == 'Published'."""
    quizzes = load_quizzes()
    return [q for q in quizzes if q.get("status") == "Published"]


def get_published_quizzes_for_student(student_id):
    """
    Get published examinations authored exclusively by the student's assigned teacher.
    Ensures that if a teacher hosts an exam, only their mapped students can access it.
    """
    student = get_user_by_id(student_id)
    if not student:
        return []

    assigned_teacher_id = student.get("assigned_teacher_id")
    if not assigned_teacher_id:
        return []

    published = get_published_quizzes()
    return [q for q in published if q.get("teacher_id") == assigned_teacher_id]


def save_or_update_quiz(quiz_data):
    """Save new quiz or update existing one in quizzes.json."""
    quizzes = load_quizzes()
    quiz_id = quiz_data.get("quiz_id")
    
    if not quiz_id:
        quiz_id = f"quiz_{int(datetime.now().timestamp() * 1000)}"
        quiz_data["quiz_id"] = quiz_id

    # If updating
    found = False
    for idx, q in enumerate(quizzes):
        if q.get("quiz_id") == quiz_id:
            quizzes[idx] = quiz_data
            found = True
            break
    
    if not found:
        quizzes.append(quiz_data)
        
    save_quizzes(quizzes)
    return quiz_id


def delete_quiz(quiz_id):
    """Delete quiz by quiz_id."""
    quizzes = load_quizzes()
    updated = [q for q in quizzes if q.get("quiz_id") != quiz_id]
    if len(updated) < len(quizzes):
        save_quizzes(updated)
        return True
    return False


# --- Results Management ---

def load_results():
    """Load results from results.json."""
    ensure_directories_and_files()
    try:
        with open(RESULTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_result(result_data):
    """
    Save attempt result to results.json and append to results.csv.
    """
    ensure_directories_and_files()
    results = load_results()
    
    if not result_data.get("result_id"):
        result_data["result_id"] = f"res_{int(datetime.now().timestamp() * 1000)}"
    if not result_data.get("timestamp"):
        result_data["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    results.append(result_data)
    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    # Append to CSV
    try:
        with open(RESULTS_CSV_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                result_data.get("result_id"),
                result_data.get("timestamp"),
                result_data.get("student_id"),
                result_data.get("student_name"),
                result_data.get("quiz_id"),
                result_data.get("quiz_title"),
                result_data.get("subject"),
                result_data.get("total_questions"),
                result_data.get("correct_count"),
                result_data.get("incorrect_count"),
                result_data.get("total_marks"),
                result_data.get("percentage")
            ])
    except Exception as e:
        print(f"Warning: Failed to append to results.csv: {e}")

    return result_data["result_id"]


def get_results_for_student(student_id):
    """Return all results completed by student_id."""
    results = load_results()
    return [r for r in results if r.get("student_id") == student_id]


def get_results_for_quiz(quiz_id):
    """Return all attempts for a specific quiz."""
    results = load_results()
    return [r for r in results if r.get("quiz_id") == quiz_id]
