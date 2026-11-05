"""
AI Question Generator using Groq API (with Gemini support).
Handles structured prompt construction, response validation, error recovery,
and individual question regeneration.
"""

import os
import json
import re
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))
if not os.environ.get("GROQ_API_KEY"):
    load_dotenv(os.path.join(BASE_DIR, ".env.example"))

# Check for Groq library
try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False

# Check for Gemini library
try:
    from google import genai
    from google.genai import types
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False


def detect_provider(api_key=None):
    """
    Detect whether Groq or Gemini should be used based on available keys.
    Defaults to Groq as requested.
    """
    if api_key and api_key.strip():
        k = api_key.strip()
        if k.startswith("gsk_"):
            return "Groq"
        elif k.startswith("AIzaSy"):
            return "Gemini"
        # If unknown prefix, prefer Groq if installed
        return "Groq" if HAS_GROQ else "Gemini"

    if os.environ.get("GROQ_API_KEY", "").strip():
        return "Groq"
    if os.environ.get("GEMINI_API_KEY", "").strip():
        return "Gemini"
    
    return "Groq"


def get_api_key(custom_key=None, provider="Groq"):
    """Retrieve API key for the chosen provider."""
    if custom_key and custom_key.strip():
        return custom_key.strip()
    if provider == "Groq":
        return os.environ.get("GROQ_API_KEY", "").strip()
    return os.environ.get("GEMINI_API_KEY", "").strip()


def extract_json_from_response(text):
    """
    Safely extract JSON array or dictionary from LLM response text,
    stripping markdown formatting or extra dialogue if present.
    """
    text = text.strip()

    # If already a valid JSON object or array
    try:
        data = json.loads(text)
        if isinstance(data, dict) and "questions" in data:
            return data["questions"]
        return data
    except json.JSONDecodeError:
        pass

    # Try finding markdown code block: ```json ... ```
    match = re.search(r'```(?:json)?\s*(\{.*?\}|\[.*?\])\s*```', text, re.DOTALL)
    if match:
        raw_json = match.group(1)
        try:
            data = json.loads(raw_json)
            if isinstance(data, dict) and "questions" in data:
                return data["questions"]
            return data
        except json.JSONDecodeError:
            pass

    # Try finding any JSON array in the text
    array_match = re.search(r'(\[.*\])', text, re.DOTALL)
    if array_match:
        try:
            return json.loads(array_match.group(1))
        except json.JSONDecodeError:
            pass

    # Try finding any JSON object with "questions" key
    obj_match = re.search(r'(\{"questions"\s*:.*?\})', text, re.DOTALL)
    if obj_match:
        try:
            data = json.loads(obj_match.group(1))
            if isinstance(data, dict) and "questions" in data:
                return data["questions"]
        except json.JSONDecodeError:
            pass

    # General object search
    obj_match2 = re.search(r'(\{.*\})', text, re.DOTALL)
    if obj_match2:
        try:
            data = json.loads(obj_match2.group(1))
            if isinstance(data, dict) and "questions" in data:
                return data["questions"]
            return [data] if isinstance(data, dict) else data
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Could not parse valid JSON from LLM response: {text[:200]}...")


def validate_and_clean_questions(raw_questions):
    """
    Validates generated questions list to ensure:
    - 4 MCQ options (A, B, C, D)
    - Valid correct_answer in ['A', 'B', 'C', 'D']
    - Detailed explanation and topic present
    - No duplicate questions
    """
    if isinstance(raw_questions, dict):
        if "questions" in raw_questions:
            raw_questions = raw_questions["questions"]
        else:
            raw_questions = [raw_questions]

    if not isinstance(raw_questions, list):
        return []

    valid_questions = []
    seen_texts = set()

    for idx, item in enumerate(raw_questions):
        if not isinstance(item, dict):
            continue

        q_text = str(item.get("question", "")).strip()
        if not q_text or len(q_text) < 5:
            continue

        # Check duplicate
        normalized_q = q_text.lower()
        if normalized_q in seen_texts:
            continue
        seen_texts.add(normalized_q)

        # Options processing
        raw_options = item.get("options")
        clean_options = {}

        if isinstance(raw_options, dict):
            for opt_key in ["A", "B", "C", "D"]:
                val = str(raw_options.get(opt_key, "")).strip()
                val = re.sub(r'^[A-Da-d][\.\)]\s*', '', val).strip()
                if val:
                    clean_options[opt_key] = val
        elif isinstance(raw_options, list) and len(raw_options) >= 4:
            labels = ["A", "B", "C", "D"]
            for i, opt_val in enumerate(raw_options[:4]):
                val = str(opt_val).strip()
                val = re.sub(r'^[A-Da-d][\.\)]\s*', '', val).strip()
                clean_options[labels[i]] = val

        # Must have all 4 options
        if len(clean_options) != 4 or not all(clean_options.get(k) for k in ["A", "B", "C", "D"]):
            continue

        # Correct answer processing
        correct_raw = str(item.get("correct_answer", "")).strip().upper()
        ans_match = re.search(r'[A-D]', correct_raw)
        if not ans_match:
            continue
        correct_answer = ans_match.group(0)

        # Explanation & Topic
        explanation = str(item.get("explanation", "")).strip()
        if not explanation:
            explanation = f"Option {correct_answer} is the correct answer according to the provided material."

        topic = str(item.get("topic", "")).strip()
        if not topic:
            topic = "General Subject Matter"

        valid_questions.append({
            "question_id": len(valid_questions) + 1,
            "question": q_text,
            "options": clean_options,
            "correct_answer": correct_answer,
            "explanation": explanation,
            "topic": topic
        })

    return valid_questions


# Priority order of preferred models for academic MCQ generation on Groq
PREFERRED_GROQ_MODELS = [
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant"
]


def get_candidate_models(client, preferred_model=None):
    """
    Returns an ordered list of valid text models available on the Groq account.
    """
    candidates = []
    if preferred_model and preferred_model != "Auto-Detect":
        candidates.append(preferred_model)

    try:
        remote_models = client.models.list()
        # Filter out audio/vision/moderation-only models
        available_ids = {
            m.id for m in remote_models.data 
            if not any(x in m.id for x in ["whisper", "guard", "audio", "safeguard"])
        }
        for p in PREFERRED_GROQ_MODELS:
            if p in available_ids and p not in candidates:
                candidates.append(p)
        for m in sorted(available_ids):
            if m not in candidates:
                candidates.append(m)
    except Exception:
        for p in PREFERRED_GROQ_MODELS:
            if p not in candidates:
                candidates.append(p)

    return candidates or PREFERRED_GROQ_MODELS


# -------------------------------------------------------------
# Groq API Question Generation
# -------------------------------------------------------------
def _generate_with_groq(pdf_text, num_questions, difficulty, subject, api_key, model=None):
    """Generates MCQs using Groq API with automatic model fallback."""
    if not HAS_GROQ:
        return False, "The 'groq' Python package is not installed. Run: pip install groq"

    prompt_system = (
        "You are an expert academic educator and examiner. Your task is to analyze document text "
        "and generate high-quality Multiple Choice Questions (MCQs). "
        "You must respond ONLY with a JSON object in this exact structure:\n"
        "{\n"
        '  "questions": [\n'
        "    {\n"
        '      "question": "What is normalization in DBMS?",\n'
        '      "options": {\n'
        '        "A": "Increasing data redundancy",\n'
        '        "B": "Reducing data redundancy",\n'
        '        "C": "Increasing storage",\n'
        '        "D": "Removing primary keys"\n'
        "      },\n"
        '      "correct_answer": "B",\n'
        '      "explanation": "Normalization is the process of organizing database tables to reduce redundancy and improve data integrity.",\n'
        '      "topic": "Normalization"\n'
        "    }\n"
        "  ]\n"
        "}"
    )

    prompt_user = f"""
Subject: {subject or 'Academic Coursework'}
Difficulty Level: {difficulty}
Number of Questions to Generate: {num_questions}

Requirements:
1. Every question MUST be strictly grounded in the document below. Do not generate questions outside the document.
2. Provide exactly four options labeled 'A', 'B', 'C', and 'D'.
3. Specify the single correct answer ('A', 'B', 'C', or 'D').
4. Provide a detailed explanation justifying the correct answer.
5. Provide a specific topic or chapter name.
6. The difficulty must accurately reflect '{difficulty}' level.
7. Return exactly {num_questions} questions in valid JSON.

DOCUMENT CONTENT:
\"\"\"
{pdf_text}
\"\"\"
"""

    try:
        client = Groq(api_key=api_key)
        candidates = get_candidate_models(client, preferred_model=model)
        
        last_error = None
        for candidate_model in candidates:
            try:
                chat_completion = client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": prompt_system},
                        {"role": "user", "content": prompt_user}
                    ],
                    model=candidate_model,
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )

                response_text = chat_completion.choices[0].message.content or ""
                parsed_data = extract_json_from_response(response_text)
                validated = validate_and_clean_questions(parsed_data)

                if validated:
                    return True, validated
            except Exception as model_err:
                err_str = str(model_err)
                last_error = err_str
                # If model not found (404), try next candidate model
                if "model_not_found" in err_str or "404" in err_str or "does not exist" in err_str:
                    continue
                else:
                    return False, f"Groq API error: {err_str}"

        return False, f"Failed to generate questions. Last error: {last_error}"

    except Exception as e:
        err_msg = str(e)
        if "invalid_api_key" in err_msg.lower() or "authentication" in err_msg.lower() or "401" in err_msg:
            return False, "Invalid Groq API Key. Please verify your Groq API key in the sidebar."
        elif "rate_limit_exceeded" in err_msg.lower() or "429" in err_msg:
            return False, "Groq API rate limit reached. Please wait a few seconds and try again."
        return False, f"Groq API error: {err_msg}"


# -------------------------------------------------------------
# Gemini API Fallback
# -------------------------------------------------------------
def _generate_with_gemini(pdf_text, num_questions, difficulty, subject, api_key):
    """Generates MCQs using Gemini API."""
    if not HAS_GENAI:
        return False, "The 'google-genai' library is not installed."

    prompt = f"""
You are an expert academic educator.
Analyze the following course material from a PDF and generate exactly {num_questions} Multiple Choice Questions (MCQs).

Subject: {subject or 'Academic Coursework'}
Difficulty: {difficulty}

Strict Requirements:
1. Every question MUST be strictly grounded in the document content.
2. Provide exactly four options labeled 'A', 'B', 'C', and 'D'.
3. Specify the single correct answer ('A', 'B', 'C', or 'D').
4. Provide a detailed explanation.
5. Provide a specific topic or chapter name.
6. Return ONLY a valid JSON array of objects.

JSON Schema format:
[
  {{
    "question": "What is normalization in DBMS?",
    "options": {{
      "A": "Increasing data redundancy",
      "B": "Reducing data redundancy",
      "C": "Increasing storage",
      "D": "Removing primary keys"
    }},
    "correct_answer": "B",
    "explanation": "Normalization is the process of organizing database tables to reduce redundancy and improve data integrity.",
    "topic": "Normalization"
  }}
]

DOCUMENT CONTENT:
\"\"\"
{pdf_text}
\"\"\"
"""

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.3,
                response_mime_type="application/json"
            )
        )
        response_text = response.text or ""
        parsed_data = extract_json_from_response(response_text)
        validated = validate_and_clean_questions(parsed_data)

        if not validated:
            return False, "Failed to parse questions from Gemini AI output."

        return True, validated
    except Exception as e:
        return False, f"Gemini API error: {str(e)}"


# -------------------------------------------------------------
# Main Generation Function
# -------------------------------------------------------------
def generate_quiz_questions(pdf_text, num_questions=5, difficulty="Medium", subject="", api_key=None, provider=None, model=None):
    """
    Calls the configured LLM API (Groq by default) to generate multiple-choice questions.
    """
    if not provider:
        provider = detect_provider(api_key)

    active_key = get_api_key(api_key, provider=provider)
    if not active_key:
        return (
            False,
            f"{provider} API key is not configured. Please enter your {provider} API key in the sidebar "
            f"or set the {provider.upper()}_API_KEY environment variable."
        )

    if provider == "Groq":
        return _generate_with_groq(pdf_text, num_questions, difficulty, subject, active_key, model=model)
    else:
        return _generate_with_gemini(pdf_text, num_questions, difficulty, subject, active_key)


# -------------------------------------------------------------
# Single Question Regeneration
# -------------------------------------------------------------
def regenerate_single_question(pdf_text, existing_question, difficulty="Medium", subject="", api_key=None, provider=None, model=None):
    """
    Regenerates a single replacement question using Groq API (or Gemini).
    """
    if not provider:
        provider = detect_provider(api_key)

    active_key = get_api_key(api_key, provider=provider)
    if not active_key:
        return False, f"{provider} API key is missing."

    prompt_system = (
        "You are an expert academic educator. Replace the user's question with a NEW, distinct multiple-choice question "
        "from the provided document. Respond ONLY with a JSON object in this format:\n"
        "{\n"
        '  "question": "Question text here?",\n'
        '  "options": {\n'
        '    "A": "Option 1",\n'
        '    "B": "Option 2",\n'
        '    "C": "Option 3",\n'
        '    "D": "Option 4"\n'
        "  },\n"
        '  "correct_answer": "A",\n'
        '  "explanation": "Detailed explanation here.",\n'
        '  "topic": "Topic name"\n'
        "}"
    )

    prompt_user = f"""
Difficulty: {difficulty}
Subject: {subject}
Previous question to avoid repeating:
\"{existing_question.get('question', '')}\"
Topic: \"{existing_question.get('topic', '')}\"

DOCUMENT CONTENT:
\"\"\"
{pdf_text}
\"\"\"
"""

    try:
        if provider == "Groq" and HAS_GROQ:
            client = Groq(api_key=active_key)
            candidates = get_candidate_models(client, preferred_model=model)
            
            last_err = None
            response_text = ""
            for candidate_model in candidates:
                try:
                    chat_completion = client.chat.completions.create(
                        messages=[
                            {"role": "system", "content": prompt_system},
                            {"role": "user", "content": prompt_user}
                        ],
                        model=candidate_model,
                        temperature=0.4,
                        response_format={"type": "json_object"}
                    )
                    response_text = chat_completion.choices[0].message.content or ""
                    if response_text:
                        break
                except Exception as m_err:
                    err_str = str(m_err)
                    last_err = err_str
                    if "model_not_found" in err_str or "404" in err_str or "does not exist" in err_str:
                        continue
                    else:
                        return False, f"Failed to regenerate question: {err_str}"

            if not response_text:
                return False, f"Could not regenerate with available models. Last error: {last_err}"

        elif HAS_GENAI:
            client = genai.Client(api_key=active_key)
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"{prompt_system}\n\n{prompt_user}",
                config=types.GenerateContentConfig(
                    temperature=0.4,
                    response_mime_type="application/json"
                )
            )
            response_text = response.text or ""
        else:
            return False, "No supported AI client library is available."

        parsed_data = extract_json_from_response(response_text)
        cleaned_list = validate_and_clean_questions(parsed_data)

        if cleaned_list:
            new_q = cleaned_list[0]
            new_q["question_id"] = existing_question.get("question_id", 1)
            return True, new_q
        else:
            return False, "Could not generate a valid replacement question. Please try again."

    except Exception as e:
        return False, f"Failed to regenerate question: {str(e)}"
