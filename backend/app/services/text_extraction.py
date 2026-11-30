"""Extract text from uploaded PDFs and images.

* PDFs: embedded text via pypdf (works for digitally generated reports).
* Images: OCR via Tesseract (installed in the Docker image with English,
  Kannada and Hindi language packs). Handwriting is usually NOT readable by
  Tesseract — the UI and the analysers flag that honestly.
"""
from __future__ import annotations

import io
import logging

log = logging.getLogger(__name__)

ALLOWED_TYPES = {
    "application/pdf": "pdf",
    "image/jpeg": "image",
    "image/png": "image",
    "image/webp": "image",
    "text/plain": "text",
}


def extract_text(data: bytes, content_type: str) -> tuple[str, str]:
    """Returns (text, method). method is one of pdf-text, ocr, plain-text, none."""
    kind = ALLOWED_TYPES.get(content_type)
    if kind == "text":
        return data.decode("utf-8", errors="replace"), "plain-text"
    if kind == "pdf":
        return _pdf_text(data), "pdf-text"
    if kind == "image":
        return _ocr(data)
    return "", "none"


def _pdf_text(data: bytes) -> str:
    try:
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        pages = [(p.extract_text() or "") for p in reader.pages[:20]]
        return "\n".join(pages).strip()
    except Exception as exc:  # corrupted / encrypted PDFs
        log.warning("PDF extraction failed: %s", exc)
        return ""


def _ocr(data: bytes) -> tuple[str, str]:
    try:
        import pytesseract
        from PIL import Image, ImageOps
    except ImportError:
        return "", "none"
    try:
        img = Image.open(io.BytesIO(data))
        img = ImageOps.exif_transpose(img).convert("L")
        if max(img.size) < 1500:  # upscale small phone photos for better OCR
            scale = 1500 / max(img.size)
            img = img.resize((int(img.width * scale), int(img.height * scale)))
        try:
            langs = set(pytesseract.get_languages(config=""))
        except Exception:
            langs = {"eng"}
        lang = "+".join(l for l in ("eng", "kan", "hin") if l in langs) or "eng"
        text = pytesseract.image_to_string(img, lang=lang)
        return text.strip(), "ocr"
    except Exception as exc:  # tesseract binary missing, bad image, ...
        log.warning("OCR failed: %s", exc)
        return "", "none"
