"""PDF text extraction and conservative section selection."""
from pathlib import Path

def extract_text(path: str | Path) -> str:
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz  # compatibility with older PyMuPDF releases
    except ImportError as exc:
        raise RuntimeError("PyMuPDF is required to read PDFs. Install requirements.txt.") from exc
    try:
        with fitz.open(path) as document:
            return "\n".join(page.get_text("text") for page in document)
    except Exception as exc:
        raise ValueError(f"Unable to read PDF {path}: {exc}") from exc

def extract_abstract(text: str) -> str:
    """Return a labeled abstract only when a plausible explicit heading exists."""
    import re
    lines = text.splitlines()
    heading = next((i for i, line in enumerate(lines) if re.match(r"^\s*abstract\s*[:.]?\s*$", line, re.I)), None)
    if heading is not None:
        start = heading + 1
    else:
        # Some papers, including the supplied Chinchilla paper, omit an Abstract
        # label and put the abstract after an explicit equal-contribution note.
        marker = next((i for i, line in enumerate(lines) if re.search(r"equal contributions?", line, re.I)), None)
        if marker is None:
            return ""
        start = marker + 1
    end = len(lines)
    for i in range(start, len(lines)):
        line = lines[i].strip()
        if re.search(r"equal contributions?", line, re.I) or re.match(
            r"^(?:\d+(?:\.\d+)*\.?\s+)?(?:introduction|keywords|index terms|contributions?)\b", line, re.I
        ):
            end = i
            break
        # PDF text extraction may put a section number or page number on its own line.
        if line.isdigit() and i + 1 < len(lines) and re.match(
            r"^\s*(?:introduction|keywords|index terms|contributions?)\b", lines[i + 1], re.I
        ):
            end = i
            break
    content = "\n".join(lines[start:end]).strip()
    # Discard publication metadata or empty lines, but preserve all abstract prose.
    content = re.sub(r"\n{2,}", "\n", content)
    content = re.sub(r"\n\s*\d+\s*$", "", content)
    if heading is None and len(content) < 120:
        return ""
    return content

def extract_relevant_sections(text: str, limit: int = 12000) -> str:
    abstract = extract_abstract(text)
    parts = [f"ABSTRACT\n{abstract}"] if abstract else []
    import re
    for heading in ("introduction", "discussion", "conclusion", "conclusions"):
        m = re.search(rf"(?im)^\s*(?:\d+(?:\.\d+)*\s+)?{heading}\s*$", text)
        if m:
            tail = text[m.end():]
            next_heading = re.search(r"(?im)^\s*\d+(?:\.\d+)*\s+[A-Z][^\n]{2,100}$", tail)
            section = tail[:next_heading.start()] if next_heading else tail[:4000]
            parts.append(f"{heading.upper()}\n{section.strip()}")
    return "\n\n".join(parts)[:limit]
