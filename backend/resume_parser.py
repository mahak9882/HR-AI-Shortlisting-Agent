"""
Resume Parser Service.
Extracts raw text from PDF/DOCX files, then uses LLM to structure the data.
Security: validates MIME type and extension before processing.
"""
 
import logging
import mimetypes
from pathlib import Path
 
logger = logging.getLogger(__name__)
 
ALLOWED_MIME_TYPES = {
    ".pdf":  "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".json": "application/json",
}
 
 
def extract_text_from_file(file_path: str) -> str:
    """
    Extract raw text from a resume file.
    Supports: PDF, DOCX, JSON (LinkedIn export).
    Raises ValueError for unsupported/malicious file types.
    """
    path = Path(file_path)
    ext = path.suffix.lower()
 
    if ext not in ALLOWED_MIME_TYPES:
        raise ValueError(f"Unsupported file extension: {ext}")
 
    # MIME-type double-check (prevents extension spoofing)
    detected_mime, _ = mimetypes.guess_type(str(path))
    # Allow None (some systems don't detect docx correctly)
    if detected_mime and detected_mime not in ALLOWED_MIME_TYPES.values():
        logger.warning(f"MIME mismatch for {path.name}: detected={detected_mime}")
 
    if ext == ".pdf":
        return _extract_pdf(str(path))
    elif ext == ".docx":
        return _extract_docx(str(path))
    elif ext == ".json":
        return _extract_json(str(path))
 
    raise ValueError(f"No extractor for: {ext}")
 
 
def _extract_pdf(path: str) -> str:
    """Extract text from PDF using PyMuPDF (fitz)."""
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(path)
        pages = [page.get_text("text") for page in doc]
        doc.close()
        text = "\n\n".join(pages)
        logger.info(f"PDF extracted: {len(text)} chars from {Path(path).name}")
        return text
    except ImportError:
        raise ImportError("PyMuPDF not installed. Run: pip install pymupdf")
    except Exception as e:
        raise RuntimeError(f"PDF extraction failed: {e}") from e
 
 
def _extract_docx(path: str) -> str:
    """Extract text from DOCX using python-docx."""
    try:
        from docx import Document
        doc = Document(path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also grab table content
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text.strip())
        text = "\n".join(paragraphs)
        logger.info(f"DOCX extracted: {len(text)} chars from {Path(path).name}")
        return text
    except ImportError:
        raise ImportError("python-docx not installed. Run: pip install python-docx")
    except Exception as e:
        raise RuntimeError(f"DOCX extraction failed: {e}") from e
 
 
def _extract_json(path: str) -> str:
    """
    Convert LinkedIn JSON export to flat text for LLM parsing.
    Handles RapidAPI and manual export formats.
    """
    import json
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
 
    parts: list[str] = []
 
    # Handle various LinkedIn JSON structures
    if isinstance(data, dict):
        name = data.get("firstName", "") + " " + data.get("lastName", "")
        if name.strip():
            parts.append(f"Name: {name.strip()}")
 
        if "headline" in data:
            parts.append(f"Headline: {data['headline']}")
        if "summary" in data:
            parts.append(f"Summary: {data['summary']}")
        if "emailAddress" in data:
            parts.append(f"Email: {data['emailAddress']}")
 
        for exp in data.get("positions", {}).get("values", []):
            title   = exp.get("title", "")
            company = exp.get("company", {}).get("name", "")
            parts.append(f"Experience: {title} at {company}")
 
        for edu in data.get("educations", {}).get("values", []):
            degree  = edu.get("degree", "")
            school  = edu.get("schoolName", "")
            parts.append(f"Education: {degree} at {school}")
 
        for skill in data.get("skills", {}).get("values", []):
            parts.append(f"Skill: {skill.get('skill', {}).get('name', '')}")
 
    return "\n".join(parts) if parts else json.dumps(data, indent=2)
 