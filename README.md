# DocuExtract Pro — PDF & Image to Excel/Word Converter

A small, sellable demo gig project: convert PDFs and scanned images into
**editable Excel, Word, TXT and CSV** files, with automatic image cleanup
before OCR so even shadowy phone photos convert well.

Built as a Fiverr demo gig project by **Touseef** (BS Computer Science,
Muhammad Nawaz Sharif University of Agriculture, Multan) together with
Muse. It reuses the same ideas as the Group 03 CertiGuard AI / DocuRestore
AI university projects (OpenCV restoration + Tesseract OCR), packaged as a
client-ready service.

## What it does

| Input | How it is processed | Output |
|---|---|---|
| PDF with text layer | Text read directly (exact, instant) | Excel / Word / TXT / CSV |
| Scanned image / photo (JPG, PNG...) | Grayscale → denoise → CLAHE contrast → adaptive binarization → OCR | Excel / Word / TXT / CSV |

Tables (invoices, mark sheets, price lists) are split into spreadsheet
cells automatically: each line becomes a row, wide gaps become columns.

## Run it (web interface)

**Windows:** double-click `run_app.bat` (first run installs everything).
**Linux/macOS:** `bash run_app.sh`

Then open http://localhost:8501, upload a file, download the result.

> OCR needs Tesseract installed once on the machine:
> Windows: https://github.com/UB-Mannheim/tesseract/wiki ·
> Ubuntu/Debian: `sudo apt install tesseract-ocr`

## Run it (command line, batch)

```bash
python cli.py samples/sample_report.pdf                 # -> output/sample_report.xlsx
python cli.py samples/sample_invoice.png --format word  # -> output/sample_invoice.docx
python cli.py samples/ --format csv --out converted/    # whole folder
```

## Files

- `app.py` — Streamlit web interface
- `extractor.py` — the engine (enhancement, OCR, PDF reading, Excel/Word writers)
- `cli.py` — batch command-line converter
- `make_samples.py` — generates the demo files in `samples/`
- `samples/` — demo invoice (clean), demo scan (noisy/shadowy), demo PDF report
- `output/` — converted results (proof of work)
- `GIG_DRAFT.md` — ready-to-paste Fiverr gig (title, packages, FAQ, tags)
- `LEARN_THIS.md` — plain-English guide so Touseef can explain & extend the code

## Honest limits

- OCR accuracy depends on scan quality; very blurry or handwritten text will have errors (that's true for every OCR tool).
- Complex multi-column layouts may need manual cleanup in Excel after conversion.
- English text works best out of the box; other languages need the matching Tesseract language pack.
