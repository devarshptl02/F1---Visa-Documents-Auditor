"""Offline PDF text extraction using PyMuPDF with automatic RapidOCR fallback."""

from pathlib import Path
import pymupdf

_ocr_engine = None


def _get_rapidocr_engine():
    """Lazily initialize the local RapidOCR ONNX Runtime engine."""
    global _ocr_engine
    if _ocr_engine is None:
        from rapidocr_onnxruntime import RapidOCR

        _ocr_engine = RapidOCR()
    return _ocr_engine


def _ocr_page_image(page: pymupdf.Page) -> str:
    """Render a PDF page to an image and extract text locally with RapidOCR."""
    pixmap = page.get_pixmap(dpi=200)
    png_bytes = pixmap.tobytes("png")
    engine = _get_rapidocr_engine()
    result, _ = engine(png_bytes)
    if not result:
        return ""
    # RapidOCR returns items of [bbox, text, confidence]
    return "\n".join(line[1] for line in result if len(line) >= 2 and line[1])


def extract_text_from_pdf(pdf_path: str | Path, min_native_chars: int = 20) -> str:
    """Extract text from a local PDF using PyMuPDF, falling back to RapidOCR for scanned pages.

    Args:
        pdf_path: Path to the local PDF file.
        min_native_chars: Minimum character count required to trust PyMuPDF's native text layer
            for a page before triggering local RapidOCR fallback.

    Returns:
        Combined extracted text across all pages of the PDF.
    """
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF not found: {path}")

    pages_text: list[str] = []
    with pymupdf.open(str(path)) as doc:
        for page_index, page in enumerate(doc, start=1):
            native_text = page.get_text("text").strip()
            if len(native_text) >= min_native_chars:
                pages_text.append(native_text)
            else:
                ocr_text = _ocr_page_image(page).strip()
                if ocr_text:
                    pages_text.append(ocr_text)
                elif native_text:
                    pages_text.append(native_text)
                else:
                    pages_text.append(f"[Page {page_index}: no extractable text]")

    return "\n\n".join(pages_text)
