"""
PDF Processing module using pypdf.
Handles PDF uploading, text extraction, error checking, and chunking.
"""

import os
import io
import re
from pypdf import PdfReader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")


def save_uploaded_pdf(uploaded_file):
    """
    Saves an uploaded Streamlit file into the uploads/ directory.
    Returns the saved absolute path and relative filename.
    """
    os.makedirs(UPLOADS_DIR, exist_ok=True)
    filename = uploaded_file.name
    # Avoid filename collision by prefixing or sanitizing if necessary
    safe_filename = re.sub(r'[^a-zA-Z0-9_.-]', '_', filename)
    dest_path = os.path.join(UPLOADS_DIR, safe_filename)
    
    with open(dest_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
        
    return dest_path, safe_filename


def extract_text_from_pdf(file_input):
    """
    Extracts text from a PDF file path or file-like object.
    
    Returns:
        (success: bool, text_or_error: str, page_count: int)
    """
    try:
        if isinstance(file_input, str):
            if not os.path.exists(file_input):
                return False, f"File not found: {file_input}", 0
            reader = PdfReader(file_input)
        elif hasattr(file_input, "read"):
            reader = PdfReader(file_input)
        elif isinstance(file_input, bytes):
            reader = PdfReader(io.BytesIO(file_input))
        else:
            return False, "Unsupported file input type.", 0

        page_count = len(reader.pages)
        if page_count == 0:
            return False, "The uploaded PDF has 0 pages (empty file).", 0

        extracted_pages = []
        total_text_length = 0

        for i, page in enumerate(reader.pages):
            try:
                page_text = page.extract_text() or ""
                # Clean up whitespace
                clean_page = page_text.strip()
                if clean_page:
                    extracted_pages.append(f"--- Page {i + 1} ---\n{clean_page}")
                    total_text_length += len(clean_page)
            except Exception as e:
                extracted_pages.append(f"--- Page {i + 1} (Text extraction partial error) ---")

        combined_text = "\n\n".join(extracted_pages).strip()

        # Check for scanned or empty PDFs
        if not combined_text or total_text_length < 40:
            return (
                False,
                "No extractable text found in this PDF. It appears to be a scanned document or image-only PDF. "
                "Please upload a PDF containing searchable/selectable text.",
                page_count
            )

        return True, combined_text, page_count

    except Exception as e:
        return False, f"Invalid or corrupted PDF file: {str(e)}", 0


def prepare_text_context(full_text, max_chars=12000):
    """
    Prepares and optionally chunks/summarizes PDF text for the LLM prompt.
    Keeps the most informative content within the token budget.
    """
    if len(full_text) <= max_chars:
        return full_text

    # If the text is very long, take a representative selection
    # (beginning, middle, and end chunks to provide comprehensive context)
    half = max_chars // 2
    part1 = full_text[:half]
    part2 = full_text[-half:]
    return f"{part1}\n\n[... content truncated for optimal context ...]\n\n{part2}"
