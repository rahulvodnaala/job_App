"""
ai_engine/pdf_parser.py — Extract text from an uploaded PDF resume.
Uses pdfplumber (primary). Falls back to PyPDF2 if needed.
"""
import re

def extract_text(pdf_file) -> str:
    """
    Extract and lightly clean raw text from a PDF file object.

    Args:
        pdf_file: file-like object (from st.file_uploader)

    Returns:
        Cleaned plain-text string.
    """
    text = ""

    # ── Try pdfplumber first (handles complex layouts best) ──
    try:
        import pdfplumber
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + " "
    except Exception:
        pass

    # ── Fallback: PyPDF2 ─────────────────────────────────────
    if not text.strip():
        try:
            import PyPDF2
            pdf_file.seek(0)
            reader = PyPDF2.PdfReader(pdf_file)
            for page in reader.pages:
                text += (page.extract_text() or "") + " "
        except Exception:
            pass

    # ── Basic cleanup ─────────────────────────────────────────
    text = re.sub(r'\s+', ' ', text)   # collapse whitespace
    text = text.strip()
    return text
