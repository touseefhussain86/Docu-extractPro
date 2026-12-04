"""DocuExtract Pro — core extraction engine.

Converts PDFs and scanned images into editable Excel / Word / TXT / CSV.
Pipeline for images: grayscale -> denoise -> CLAHE contrast -> adaptive
binarization -> Tesseract OCR. For PDFs with a text layer, text is read
directly (fast and exact); scanned PDFs fall back to OCR per page image
when page images are supplied.
"""
import io
import re

import cv2
import numpy as np
import pytesseract
from PIL import Image
from pypdf import PdfReader


# ---------------- image enhancement ----------------

def _to_gray(bgr: np.ndarray) -> np.ndarray:
    """Grayscale with auto-inversion for dark images (white text on black,
    e.g. presentation slides / dark-mode screenshots). OCR expects dark
    text on a light background, so flip dark images first."""
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    if float(np.mean(gray)) < 127:
        gray = 255 - gray
    return gray


def enhance_for_ocr(bgr: np.ndarray) -> np.ndarray:
    """Clean a scanned/photo document image so OCR works better."""
    gray = _to_gray(bgr)
    # gentle denoise
    denoised = cv2.fastNlMeansDenoising(gray, None, h=10)
    # contrast boost (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    contrast = clahe.apply(denoised)
    # adaptive binarization: text black on white, handles uneven light
    binary = cv2.adaptiveThreshold(
        contrast, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 31, 12,
    )
    return binary


def ocr_image(bgr: np.ndarray, enhance: bool = True) -> str:
    """Run OCR on an OpenCV BGR image and return plain text."""
    if enhance:
        img = enhance_for_ocr(bgr)
    else:
        img = _to_gray(bgr)
    text = pytesseract.image_to_string(Image.fromarray(img), config="--psm 6")
    return text.strip()


def ocr_pil_image(pil_img: Image.Image, enhance: bool = True) -> str:
    bgr = cv2.cvtColor(np.array(pil_img.convert("RGB")), cv2.COLOR_RGB2BGR)
    return ocr_image(bgr, enhance=enhance)


def ocr_rows_from_image(bgr: np.ndarray, enhance: bool = True, col_gap_px: int = 70):
    """OCR with word positions, grouped into table rows/columns.

    Words on the same line become one row; a large horizontal gap
    between words starts a new column. This turns invoices and
    mark sheets into real spreadsheet cells instead of one long line.
    Returns (text, rows).
    """
    if enhance:
        img = enhance_for_ocr(bgr)
    else:
        img = _to_gray(bgr)
    data = pytesseract.image_to_data(
        Image.fromarray(img), config="--psm 6", output_type=pytesseract.Output.DICT
    )
    lines = {}
    order = []
    for i, word in enumerate(data["text"]):
        word = word.strip()
        if not word or int(data["conf"][i]) < 30:
            continue
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        if key not in lines:
            lines[key] = []
            order.append(key)
        lines[key].append((data["left"][i], data["left"][i] + data["width"][i], word))

    rows = []
    text_lines = []
    for key in order:
        words = sorted(lines[key])
        cells = []
        current = [words[0][2]]
        prev_right = words[0][1]
        for left, right, word in words[1:]:
            if left - prev_right > col_gap_px:
                cells.append(" ".join(current))
                current = [word]
            else:
                current.append(word)
            prev_right = right
        cells.append(" ".join(current))
        rows.append(cells)
        text_lines.append("  ".join(cells))
    return "\n".join(text_lines), rows


# ---------------- PDF handling ----------------

def extract_pdf_text(pdf_bytes: bytes) -> str:
    """Extract the embedded text layer of a PDF (exact, no OCR needed)."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        txt = page.extract_text() or ""
        pages.append(f"--- Page {i} ---\n{txt.strip()}")
    return "\n\n".join(pages).strip()


# ---------------- structuring ----------------

def text_to_rows(text: str):
    """Split OCR text into rows/columns for Excel/CSV.

    Lines become rows; runs of 2+ spaces or tabs become column breaks.
    This turns simple tables (invoices, mark sheets, price lists)
    into usable spreadsheet cells.
    """
    rows = []
    for line in text.splitlines():
        line = line.rstrip()
        if not line.strip():
            continue
        cells = [c.strip() for c in re.split(r"\t| {2,}", line) if c.strip() != ""]
        rows.append(cells if cells else [line.strip()])
    return rows


def rows_to_excel_bytes(rows) -> bytes:
    """Build an .xlsx file in memory from rows of cells."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "Extracted Data"
    header_fill = PatternFill("solid", fgColor="1B3A5C")
    for r_idx, row in enumerate(rows, start=1):
        for c_idx, cell in enumerate(row, start=1):
            c = ws.cell(row=r_idx, column=c_idx, value=cell)
            if r_idx == 1:
                c.font = Font(bold=True, color="FFFFFF")
                c.fill = header_fill
    # auto-ish column widths
    max_cols = max((len(r) for r in rows), default=1)
    for c_idx in range(1, max_cols + 1):
        width = max((len(str(r[c_idx - 1])) for r in rows if len(r) >= c_idx), default=10)
        ws.column_dimensions[chr(64 + c_idx) if c_idx <= 26 else "A"].width = min(max(width + 2, 12), 50)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def text_to_docx_bytes(text: str, title: str = "Extracted Document") -> bytes:
    """Build a .docx file in memory from extracted text."""
    from docx import Document

    doc = Document()
    doc.add_heading(title, level=1)
    for line in text.splitlines():
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def rows_to_csv_text(rows) -> str:
    import csv

    out = io.StringIO()
    writer = csv.writer(out)
    for row in rows:
        writer.writerow(row)
    return out.getvalue()


# ---------------- one-call API ----------------

def convert(file_bytes: bytes, filename: str, enhance: bool = True) -> dict:
    """Convert an uploaded PDF/image into text + structured rows.

    Returns dict with keys: text, rows, kind ('pdf' or 'image'), and
    cleaned_image (PIL image after cleanup, image uploads only).
    """
    name = filename.lower()
    if name.endswith(".pdf"):
        text = extract_pdf_text(file_bytes)
        return {"text": text, "rows": text_to_rows(text), "kind": "pdf",
                "cleaned_image": None}
    # image path: OCR with positions so tables become real cells
    pil = Image.open(io.BytesIO(file_bytes))
    bgr = cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)
    text, rows = ocr_rows_from_image(bgr, enhance=enhance)
    if not rows:  # fallback to plain OCR text
        text = ocr_image(bgr, enhance=enhance)
        rows = text_to_rows(text)
    cleaned = Image.fromarray(enhance_for_ocr(bgr)) if enhance else pil.convert("RGB")
    return {"text": text, "rows": rows, "kind": "image", "cleaned_image": cleaned}
