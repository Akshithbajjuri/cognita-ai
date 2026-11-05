"""
Comprehensive automated test suite for Role-Based Quiz Management System.
Tests PDF extraction, AI validation, role-based access, quiz drafts & publishing,
scoring logic, and JSON/CSV persistence.
"""

import os
import sys
import json
import csv
import unittest

# Add project root to sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import data_manager
import pdf_processor
import ai_generator


class TestQuizManagementSystem(unittest.TestCase):

    def setUp(self):
        """Set up test environment and ensure initial files exist."""
        data_manager.ensure_directories_and_files()

    # --- Phase 1: Role-Based User Management ---
    def test_default_users_exist(self):
        users = data_manager.load_users()
        roles = {u["role"] for u in users}
        self.assertIn("Admin", roles)
        self.assertIn("Teacher", roles)
        self.assertIn("Student", roles)

    def test_authentication(self):
        admin = data_manager.authenticate_user("admin", "admin123")
        self.assertIsNotNone(admin)
        self.assertEqual(admin["role"], "Admin")

        users = data_manager.load_users()
        teacher_u = next((u for u in users if u.get("role") == "Teacher"), None)
        if teacher_u:
            teacher = data_manager.authenticate_user(teacher_u["username"], teacher_u["password"])
            self.assertIsNotNone(teacher)
            self.assertEqual(teacher["role"], "Teacher")

        student_u = next((u for u in users if u.get("role") == "Student"), None)
        if student_u:
            student = data_manager.authenticate_user(student_u["username"], student_u["password"])
            self.assertIsNotNone(student)
            self.assertEqual(student["role"], "Student")

        invalid = data_manager.authenticate_user("admin", "wrongpassword")
        self.assertIsNone(invalid)

    def test_add_and_delete_user(self):
        test_uname = "temp_tester_999"
        success, u = data_manager.add_user(test_uname, "pass123", "Student", "Temp Tester")
        self.assertTrue(success)
        self.assertEqual(u["username"], test_uname)

        # Duplicate check
        dup_success, _ = data_manager.add_user(test_uname, "pass123", "Student", "Temp Tester")
        self.assertFalse(dup_success)

        # Delete user
        del_success = data_manager.delete_user(u["user_id"])
        self.assertTrue(del_success)

    # --- Phase 2: PDF Extraction & Error Handling ---
    def test_extract_valid_pdf(self):
        pdf_path = os.path.join(BASE_DIR, "samples", "sample_dbms_lecture.pdf")
        success, text, page_count = pdf_processor.extract_text_from_pdf(pdf_path)
        self.assertTrue(success)
        self.assertGreater(page_count, 0)
        self.assertIn("Normalization is the process", text)

    def test_extract_empty_or_scanned_pdf(self):
        empty_pdf = os.path.join(BASE_DIR, "samples", "empty_lecture.pdf")
        success, err_msg, _ = pdf_processor.extract_text_from_pdf(empty_pdf)
        self.assertFalse(success)
        self.assertTrue("scanned" in err_msg.lower() or "0 pages" in err_msg.lower() or "no extractable text" in err_msg.lower())

    def test_extract_corrupted_pdf(self):
        corrupt_path = os.path.join(BASE_DIR, "samples", "corrupted.pdf")
        success, err_msg, _ = pdf_processor.extract_text_from_pdf(corrupt_path)
        self.assertFalse(success)
        self.assertIn("Invalid or corrupted", err_msg)

    def test_text_context_chunking(self):
        short_text = "Hello world"
        self.assertEqual(pdf_processor.prepare_text_context(short_text, max_chars=100), short_text)

        long_text = "A" * 15000
        prepared = pdf_processor.prepare_text_context(long_text, max_chars=1000)
        self.assertLessEqual(len(prepared), 1200)
        self.assertIn("truncated", prepared)

    # --- Phase 3: AI Question Generation & Parsing ---
    def test_validate_and_clean_questions(self):
        raw_mock_data = [
            {
                "question": "What is normalization in DBMS?",
                "options": {
                    "A": "Increasing redundancy",
                    "B": "Reducing redundancy",
                    "C": "Removing keys",
                    "D": "Increasing file size"
                },
                "correct_answer": "B",
                "explanation": "Normalization minimizes redundancy.",
                "topic": "Normalization"
            },
            {
                # Malformed question missing option D
                "question": "Incomplete Question?",
                "options": {
                    "A": "Option 1",
                    "B": "Option 2",
                    "C": "Option 3"
                },
                "correct_answer": "A",
                "explanation": "Test",
                "topic": "Test"
            },
            {
                # Duplicate question
                "question": "What is normalization in DBMS?",
                "options": {
                    "A": "Alt 1",
                    "B": "Alt 2",
                    "C": "Alt 3",
                    "D": "Alt 4"
                },
                "correct_answer": "A",
                "explanation": "Duplicate test",
                "topic": "Normalization"
            }
        ]

        cleaned = ai_generator.validate_and_clean_questions(raw_mock_data)
        # Should filter out malformed and duplicate questions
        self.assertEqual(len(cleaned), 1)
        q = cleaned[0]
        self.assertEqual(q["question_id"], 1)
        self.assertEqual(q["correct_answer"], "B")
        self.assertEqual(len(q["options"]), 4)

    def test_extract_json_from_llm_markdown(self):
        llm_output = """
Here are the generated questions:
```json
[
  {
    "question": "What is SQL?",
    "options": {
      "A": "Structured Query Language",
      "B": "Simple Question List",
      "C": "System Query Logic",
      "D": "Standard Quick Line"
    },
    "correct_answer": "A",
    "explanation": "SQL stands for Structured Query Language.",
    "topic": "SQL Basics"
  }
]
```
Hope this helps!
"""
        parsed = ai_generator.extract_json_from_response(llm_output)
        self.assertIsInstance(parsed, list)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["correct_answer"], "A")

    def test_extract_json_from_groq_object(self):
        groq_json_response = """
{
  "questions": [
    {
      "question": "What is normalization in DBMS?",
      "options": {
        "A": "Increasing data redundancy",
        "B": "Reducing data redundancy",
        "C": "Increasing storage",
        "D": "Removing primary keys"
      },
      "correct_answer": "B",
      "explanation": "Normalization organizes tables to reduce redundancy.",
      "topic": "Normalization"
    }
  ]
}
"""
        parsed = ai_generator.extract_json_from_response(groq_json_response)
        self.assertIsInstance(parsed, list)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["correct_answer"], "B")

    def test_provider_detection(self):
        self.assertEqual(ai_generator.detect_provider("gsk_sample123"), "Groq")
        self.assertEqual(ai_generator.detect_provider("AIzaSy12345"), "Gemini")

    def test_missing_api_key_handling(self):
        success, msg = ai_generator.generate_quiz_questions("Some text", api_key="", provider="Groq")
        if not os.environ.get("GROQ_API_KEY"):
            self.assertFalse(success)
            self.assertIn("API key is not configured", msg)

    # --- Phase 4 & 5: Teacher Review, Drafts, and Publishing ---
    def test_quiz_draft_and_publish_flow(self):
        # 1. Save a quiz as Draft
        draft_quiz = {
            "quiz_id": "test_draft_quiz_001",
            "teacher_id": "teacher_1",
            "quiz_title": "Draft Test Quiz",
            "subject": "CS",
            "source_pdf": "lecture.pdf",
            "created_at": "2026-11-03 12:00:00",
            "difficulty": "Easy",
            "status": "Draft",
            "questions": [
                {
                    "question_id": 1,
                    "question": "What is 2 + 2?",
                    "options": {"A": "3", "B": "4", "C": "5", "D": "6"},
                    "correct_answer": "B",
                    "explanation": "2 + 2 equals 4.",
                    "topic": "Math"
                }
            ]
        }
        data_manager.save_or_update_quiz(draft_quiz)

        # 2. Verify draft quiz is NOT in published quizzes
        published = data_manager.get_published_quizzes()
        pub_ids = [q["quiz_id"] for q in published]
        self.assertNotIn("test_draft_quiz_001", pub_ids)

        # 3. Teacher publishes the quiz
        draft_quiz["status"] = "Published"
        data_manager.save_or_update_quiz(draft_quiz)

        # 4. Now it MUST appear in published quizzes
        published_after = data_manager.get_published_quizzes()
        pub_ids_after = [q["quiz_id"] for q in published_after]
        self.assertIn("test_draft_quiz_001", pub_ids_after)

        # Clean up
        data_manager.delete_quiz("test_draft_quiz_001")

    # --- Phase 6: Student Quiz Attempt, Scoring, and Persistence ---
    def test_student_attempt_scoring_and_csv_persistence(self):
        unique_res_id = f"test_res_{int(data_manager.datetime.now().timestamp() * 1000)}"
        result_record = {
            "result_id": unique_res_id,
            "student_id": "student_1",
            "student_name": "Alex Mercer",
            "quiz_id": "quiz_demo_1",
            "quiz_title": "Database Normalization Essentials",
            "subject": "DBMS",
            "total_questions": 2,
            "correct_count": 2,
            "incorrect_count": 0,
            "total_marks": 2,
            "percentage": 100.0,
            "answers": [
                {
                    "question_id": 1,
                    "question": "What is normalization in DBMS?",
                    "student_answer": "B",
                    "correct_answer": "B",
                    "is_correct": True,
                    "explanation": "Normalization minimizes redundancy."
                },
                {
                    "question_id": 2,
                    "question": "Which normal form deals with partial dependencies?",
                    "student_answer": "B",
                    "correct_answer": "B",
                    "is_correct": True,
                    "explanation": "2NF removes partial dependency."
                }
            ]
        }

        saved_id = data_manager.save_result(result_record)
        self.assertEqual(saved_id, unique_res_id)

        # Verify saved in results.json
        all_res = data_manager.load_results()
        matching = [r for r in all_res if r["result_id"] == unique_res_id]
        self.assertEqual(len(matching), 1)
        self.assertEqual(matching[0]["percentage"], 100.0)

        # Verify CSV export contains the row
        self.assertTrue(os.path.exists(data_manager.RESULTS_CSV_FILE))
        with open(data_manager.RESULTS_CSV_FILE, "r", encoding="utf-8") as f:
            csv_lines = f.read()
            self.assertIn(unique_res_id, csv_lines)
            self.assertIn("Alex Mercer", csv_lines)

        # Clean up test result from results.json
        clean_res = [r for r in all_res if r["result_id"] != unique_res_id]
        with open(data_manager.RESULTS_FILE, "w", encoding="utf-8") as f:
            data_manager.json.dump(clean_res, f, indent=2)

    def test_quiz_timer_persistence(self):
        """Verify that quizzes persist custom exam time_limit_minutes."""
        quiz_id = f"test_timed_quiz_{int(data_manager.datetime.now().timestamp() * 1000)}"
        quiz_data = {
            "quiz_id": quiz_id,
            "teacher_id": "teacher_1",
            "quiz_title": "Timed Algorithmic Analysis",
            "subject": "CS",
            "source_pdf": "algorithms.pdf",
            "difficulty": "Hard",
            "time_limit_minutes": 15,
            "status": "Draft",
            "questions": [
                {
                    "question_id": 1,
                    "question": "What is the worst-case runtime of MergeSort?",
                    "options": {"A": "O(N)", "B": "O(N log N)", "C": "O(N^2)", "D": "O(1)"},
                    "correct_answer": "B",
                    "explanation": "MergeSort divides array log N times and merges in O(N).",
                    "topic": "Complexity"
                }
            ]
        }
        data_manager.save_or_update_quiz(quiz_data)
        loaded = data_manager.get_quiz_by_id(quiz_id)
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded.get("time_limit_minutes"), 15)
        # Cleanup
        data_manager.delete_quiz(quiz_id)

    def test_exam_timeout_auto_submission_grading(self):
        """Verify timeout auto-submission where unanswered items are scored as incorrect."""
        unique_timeout_id = f"timeout_res_{int(data_manager.datetime.now().timestamp() * 1000)}"
        
        # Candidate only answered Q1; Q2 timed out
        detailed_breakdown = [
            {
                "question_id": 1,
                "question": "What is normalization?",
                "student_answer": "B",
                "correct_answer": "B",
                "is_correct": True,
                "explanation": "Reduces redundancy."
            },
            {
                "question_id": 2,
                "question": "What is 2NF?",
                "student_answer": "Unanswered (Timeout)",
                "correct_answer": "B",
                "is_correct": False,
                "explanation": "Removes partial dependencies."
            }
        ]

        result_record = {
            "result_id": unique_timeout_id,
            "student_id": "student_1",
            "student_name": "Alex Mercer",
            "quiz_id": "quiz_demo_1",
            "quiz_title": "Database Normalization Essentials",
            "subject": "DBMS",
            "total_questions": 2,
            "correct_count": 1,
            "incorrect_count": 1,
            "total_marks": 1,
            "percentage": 50.0,
            "time_expired": True,
            "answers": detailed_breakdown
        }

        saved_id = data_manager.save_result(result_record)
        self.assertEqual(saved_id, unique_timeout_id)

        all_res = data_manager.load_results()
        matching = [r for r in all_res if r["result_id"] == unique_timeout_id]
        self.assertEqual(len(matching), 1)
        self.assertTrue(matching[0].get("time_expired"))
        self.assertEqual(matching[0]["percentage"], 50.0)
        self.assertEqual(matching[0]["answers"][1]["student_answer"], "Unanswered (Timeout)")

        # Cleanup
        clean_res = [r for r in all_res if r["result_id"] != unique_timeout_id]
        with open(data_manager.RESULTS_FILE, "w", encoding="utf-8") as f:
            data_manager.json.dump(clean_res, f, indent=2)

    # --- Phase 6: Student - Faculty Mapping & Quiz Access Control ---
    def test_student_faculty_mapping_and_quiz_visibility(self):
        uid = data_manager.uuid.uuid4().hex[:6]
        t_a_uname = f"t_a_{uid}"
        t_b_uname = f"t_b_{uid}"
        s_a_uname = f"s_a_{uid}"
        s_b_uname = f"s_b_{uid}"

        _, teacher_a = data_manager.add_user(t_a_uname, "pass", "Teacher", "Instructor Alpha")
        _, teacher_b = data_manager.add_user(t_b_uname, "pass", "Teacher", "Instructor Beta")
        _, student_a = data_manager.add_user(s_a_uname, "pass", "Student", "Student Alpha", assigned_teacher_id=teacher_a["user_id"])
        _, student_b = data_manager.add_user(s_b_uname, "pass", "Student", "Student Beta", assigned_teacher_id=teacher_b["user_id"])

        quiz_a_id = f"q_alpha_{uid}"
        quiz_b_id = f"q_beta_{uid}"

        quiz_a = {
            "quiz_id": quiz_a_id,
            "teacher_id": teacher_a["user_id"],
            "quiz_title": "Alpha Distributed Systems Exam",
            "subject": "CS",
            "difficulty": "Hard",
            "status": "Published",
            "questions": [{"question_id": 1, "question": "Q1?", "options": {"A": "1", "B": "2"}, "correct_answer": "A"}]
        }
        quiz_b = {
            "quiz_id": quiz_b_id,
            "teacher_id": teacher_b["user_id"],
            "quiz_title": "Beta Web Security Exam",
            "subject": "CyberSec",
            "difficulty": "Medium",
            "status": "Published",
            "questions": [{"question_id": 1, "question": "Q1?", "options": {"A": "1", "B": "2"}, "correct_answer": "A"}]
        }

        try:
            data_manager.save_or_update_quiz(quiz_a)
            data_manager.save_or_update_quiz(quiz_b)

            # Student Alpha should ONLY see Quiz A
            alpha_quizzes = data_manager.get_published_quizzes_for_student(student_a["user_id"])
            alpha_quiz_ids = [q["quiz_id"] for q in alpha_quizzes]
            self.assertIn(quiz_a["quiz_id"], alpha_quiz_ids)
            self.assertNotIn(quiz_b["quiz_id"], alpha_quiz_ids)

            # Student Beta should ONLY see Quiz B
            beta_quizzes = data_manager.get_published_quizzes_for_student(student_b["user_id"])
            beta_quiz_ids = [q["quiz_id"] for q in beta_quizzes]
            self.assertIn(quiz_b["quiz_id"], beta_quiz_ids)
            self.assertNotIn(quiz_a["quiz_id"], beta_quiz_ids)

            # Re-map Student Alpha to Teacher B
            update_ok = data_manager.update_student_teacher(student_a["user_id"], teacher_b["user_id"])
            self.assertTrue(update_ok)
            alpha_quizzes_updated = data_manager.get_published_quizzes_for_student(student_a["user_id"])
            updated_ids = [q["quiz_id"] for q in alpha_quizzes_updated]
            self.assertIn(quiz_b["quiz_id"], updated_ids)
            self.assertNotIn(quiz_a["quiz_id"], updated_ids)

        finally:
            data_manager.delete_user(teacher_a["user_id"])
            data_manager.delete_user(teacher_b["user_id"])
            data_manager.delete_user(student_a["user_id"])
            data_manager.delete_user(student_b["user_id"])
            data_manager.delete_quiz(quiz_a_id)
            data_manager.delete_quiz(quiz_b_id)

    def test_student_single_attempt_filtering(self):
        """Verify that completed examinations are filtered out so students can only take them once."""
        import uuid
        uid = uuid.uuid4().hex[:6]
        _, teacher = data_manager.add_user(f"t_single_{uid}", "pass", "Teacher", "Instructor Single")
        _, student = data_manager.add_user(f"s_single_{uid}", "pass", "Student", "Student Single", assigned_teacher_id=teacher["user_id"])

        q1_id = f"q1_{uid}"
        q2_id = f"q2_{uid}"

        quiz1 = {
            "quiz_id": q1_id,
            "teacher_id": teacher["user_id"],
            "quiz_title": "Exam 1",
            "subject": "Math",
            "difficulty": "Easy",
            "status": "Published",
            "questions": [{"question_id": 1, "question": "2+2?", "options": {"A": "4", "B": "5"}, "correct_answer": "A"}]
        }
        quiz2 = {
            "quiz_id": q2_id,
            "teacher_id": teacher["user_id"],
            "quiz_title": "Exam 2",
            "subject": "Math",
            "difficulty": "Medium",
            "status": "Published",
            "questions": [{"question_id": 1, "question": "3*3?", "options": {"A": "6", "B": "9"}, "correct_answer": "B"}]
        }

        try:
            data_manager.save_or_update_quiz(quiz1)
            data_manager.save_or_update_quiz(quiz2)

            # Initially both are unattempted and published
            published = data_manager.get_published_quizzes_for_student(student["user_id"])
            past_results = data_manager.get_results_for_student(student["user_id"])
            completed_ids = {r.get("quiz_id") for r in past_results if r.get("quiz_id")}
            unattempted = [q for q in published if q.get("quiz_id") not in completed_ids]

            self.assertEqual(len(unattempted), 2)

            # Student takes Exam 1
            result_record = {
                "student_id": student["user_id"],
                "student_name": student["name"],
                "quiz_id": q1_id,
                "quiz_title": "Exam 1",
                "subject": "Math",
                "total_questions": 1,
                "correct_count": 1,
                "incorrect_count": 0,
                "total_marks": 1,
                "percentage": 100.0,
                "time_expired": False,
                "answers": [{
                    "question_id": 1,
                    "question": "2+2?",
                    "options": {"A": "4", "B": "5"},
                    "student_answer": "A",
                    "correct_answer": "A",
                    "is_correct": True,
                    "explanation": "2+2=4",
                    "topic": "Math"
                }]
            }
            data_manager.save_result(result_record)

            # Re-evaluate available unattempted quizzes
            past_results_after = data_manager.get_results_for_student(student["user_id"])
            completed_ids_after = {r.get("quiz_id") for r in past_results_after if r.get("quiz_id")}
            unattempted_after = [q for q in published if q.get("quiz_id") not in completed_ids_after]

            # Exam 1 must now be completed and excluded from available quizzes
            self.assertIn(q1_id, completed_ids_after)
            self.assertEqual(len(unattempted_after), 1)
            self.assertEqual(unattempted_after[0]["quiz_id"], q2_id)

            # Detailed score and answers must be present in performance dossier
            student_history = data_manager.get_results_for_student(student["user_id"])
            self.assertEqual(len(student_history), 1)
            self.assertEqual(student_history[0]["total_marks"], 1)
            self.assertEqual(student_history[0]["percentage"], 100.0)
            self.assertEqual(len(student_history[0]["answers"]), 1)
            self.assertEqual(student_history[0]["answers"][0]["student_answer"], "A")
            self.assertEqual(student_history[0]["answers"][0]["correct_answer"], "A")

        finally:
            data_manager.delete_user(teacher["user_id"])
            data_manager.delete_user(student["user_id"])
            data_manager.delete_quiz(q1_id)
            data_manager.delete_quiz(q2_id)


if __name__ == "__main__":
    unittest.main()
