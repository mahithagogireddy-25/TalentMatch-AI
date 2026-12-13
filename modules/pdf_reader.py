"""PDF validation and text extraction utilities using pypdf."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from pypdf.errors import PdfReadError


MIN_READABLE_ALNUM_CHARS = 25


def validate_pdf_file(uploaded_file: Any) -> tuple[bool, str]:
    """Validate that an uploaded Streamlit file is a non-empty, valid PDF.

    Args:
        uploaded_file: A Streamlit UploadedFile or file-like object.

    Returns:
        A tuple of (is_valid, message).
    """
    if uploaded_file is None:
        return False, "Please upload a PDF resume file."

    filename = getattr(uploaded_file, "name", "")
    if not filename.lower().endswith(".pdf"):
        return False, "Invalid file type. Please upload a file with a .pdf extension."

    raw_bytes = uploaded_file.getvalue() if hasattr(uploaded_file, "getvalue") else uploaded_file.read()
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)

    if not raw_bytes or len(raw_bytes) == 0:
        return False, "The uploaded PDF file is empty (0 bytes)."

    if b"%PDF" not in raw_bytes[:1024]:
        return False, "The uploaded file does not appear to be a valid PDF document."

    return True, "PDF file validated successfully."


def extract_text_from_pdf(file_source: Any, filename: str | None = None) -> dict[str, Any]:
    """Extract readable text from a PDF file path or file-like object.

    Handles encrypted, corrupted, empty, and scanned (image-only) PDFs gracefully.

    Args:
        file_source: Path to a PDF file (str/Path) or a file-like object / bytes.
        filename: Optional display filename when passing raw bytes or streams.

    Returns:
        Dictionary containing extraction status, metadata, extracted text, and errors.
    """
    display_name = filename or getattr(file_source, "name", "uploaded_resume.pdf")

    try:
        if isinstance(file_source, (str, Path)):
            path = Path(file_source)
            display_name = path.name
            if not path.exists():
                return _error_result(display_name, f"File not found: {path.name}")
            raw_bytes = path.read_bytes()
        elif isinstance(file_source, bytes):
            raw_bytes = file_source
        elif hasattr(file_source, "getvalue"):
            raw_bytes = file_source.getvalue()
        else:
            raw_bytes = file_source.read()
            if hasattr(file_source, "seek"):
                file_source.seek(0)

        if not raw_bytes:
            return _error_result(display_name, "The PDF file is empty.")

        reader = PdfReader(io.BytesIO(raw_bytes))

        if reader.is_encrypted:
            try:
                decrypt_result = reader.decrypt("")
                if decrypt_result == 0:
                    return _error_result(
                        display_name,
                        "This PDF is password-protected. Please upload an unlocked, readable PDF.",
                    )
            except Exception:
                return _error_result(
                    display_name,
                    "This PDF is encrypted and cannot be read. Please remove the password and try again.",
                )

        page_count = len(reader.pages)
        if page_count == 0:
            return _error_result(display_name, "This PDF contains 0 pages.")

        extracted_pages: list[str] = []
        for page in reader.pages:
            page_text = page.extract_text() or ""
            cleaned_page = page_text.strip()
            if cleaned_page:
                extracted_pages.append(cleaned_page)

        full_text = "\n\n".join(extracted_pages).strip()
        alnum_count = sum(1 for ch in full_text if ch.isalnum())

        if not full_text or alnum_count < MIN_READABLE_ALNUM_CHARS:
            return {
                "success": False,
                "filename": display_name,
                "page_count": page_count,
                "text": "",
                "char_count": 0,
                "word_count": 0,
                "error": (
                    "No readable text could be extracted from this PDF. "
                    "It appears to be a scanned image PDF or contains no selectable text. "
                    "Text extraction requires a machine-readable (text-based) PDF."
                ),
            }

        words = full_text.split()
        return {
            "success": True,
            "filename": display_name,
            "page_count": page_count,
            "text": full_text,
            "char_count": len(full_text),
            "word_count": len(words),
            "error": None,
        }

    except PdfReadError:
        return _error_result(
            display_name,
            "Unable to parse this PDF. The file may be corrupted or use an unsupported format.",
        )
    except Exception as exc:
        return _error_result(
            display_name,
            f"An unexpected error occurred while reading the PDF: {exc}",
        )


def _error_result(filename: str, message: str) -> dict[str, Any]:
    """Build a consistent error response dictionary for PDF extraction."""
    return {
        "success": False,
        "filename": filename,
        "page_count": 0,
        "text": "",
        "char_count": 0,
        "word_count": 0,
        "error": message,
    }
