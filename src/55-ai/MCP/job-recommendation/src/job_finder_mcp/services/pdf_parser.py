"""Read plain text from a PDF file using PyMuPDF (no AI used here)."""

from pathlib import Path

import pymupdf


def extract_text_from_pdf(pdf_path: str) -> str:
    """Open a PDF file and return its text as one clean string."""
    path = Path(pdf_path).expanduser()

    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {path}")
    if not path.is_file():
        raise ValueError(f"Path is not a file: {path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a .pdf file, got: {path.name}")

    pages = []
    with pymupdf.open(path) as pdf:
        for page in pdf:
            text = page.get_text("text").strip()
            if text:
                pages.append(text)

    full_text = "\n\n".join(pages)
    if not full_text:
        raise ValueError(
            "No readable text was found in the PDF. "
            "If it is a scanned image PDF, run OCR first."
        )

    return full_text
