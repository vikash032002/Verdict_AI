from __future__ import annotations

from pathlib import Path


def ensure_uploads_dir(path: str) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def _extract_with_pdfplumber(pdf_path: str) -> str:
    import pdfplumber

    parts: list[str] = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            parts.append(f"\n\n--- PAGE {i} ---\n{text}")
    return "".join(parts).strip()


def _extract_with_ocr(pdf_path: str) -> str:
    from pdf2image import convert_from_path
    import pytesseract

    images = convert_from_path(pdf_path, dpi=250)
    parts: list[str] = []
    for i, img in enumerate(images, start=1):
        text = pytesseract.image_to_string(img)
        parts.append(f"\n\n--- PAGE {i} (OCR) ---\n{text}")
    return "".join(parts).strip()


def extract_pdf_text(pdf_path: str) -> str:
    """
    Returns best-effort text for downstream LLM analysis.

    Strategy:
    - Try `pdfplumber` first (fast for digital PDFs)
    - If the extracted text is too small, fallback to OCR (pdf2image+pytesseract)
    """
    text = _extract_with_pdfplumber(pdf_path)
    if len(text) >= 800:
        return text
    # Fallback: likely scanned or extraction failed
    return _extract_with_ocr(pdf_path)

