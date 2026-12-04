# LEARN THIS — DocuExtract Pro explained for Touseef

Sir's strategy: get the order, then learn. This file is your learning map.
You do NOT need to memorize everything — you need to explain the flow and
make small changes confidently. Muse built it with you; this teaches you
what each part does, in simple words.

## The whole flow (memorize this paragraph)

"A client uploads a PDF or a scanned image. If it's a PDF with a text
layer, we read the text directly — exact and instant. If it's an image, we
first clean it with OpenCV: convert to grayscale, remove noise, boost
contrast with CLAHE, and binarize it (pure black text on white). Then
Tesseract OCR reads the text. Finally we split the text into rows and
columns and save it as Excel, Word, TXT or CSV."

That paragraph answers 80% of client questions.

## File by file

### extractor.py — the engine
- `enhance_for_ocr()` — the DIP part you already studied: grayscale →
  `fastNlMeansDenoising` → CLAHE → `adaptiveThreshold`. Same family as
  your CertiGuard restoration pipeline, smaller version.
- `ocr_image()` — sends the cleaned image to Tesseract (`--psm 6` means
  "assume a uniform block of text", good for documents).
- `extract_pdf_text()` — uses `pypdf` to read a PDF's built-in text.
- `text_to_rows()` — splits each line into cells where there are 2+
  spaces. This is how a table becomes spreadsheet columns.
- `rows_to_excel_bytes()` / `text_to_docx_bytes()` — build the output
  files in memory with `openpyxl` / `python-docx`.
- `convert()` — the one function everything else calls.

### app.py — the website (Streamlit)
- `st.file_uploader` gets the file, `convert()` processes it,
  `st.dataframe` previews it, `st.download_button` delivers it.
- Streamlit rule: the whole script re-runs on every click. That's it.

### cli.py — batch mode
- Same engine, no website: `python cli.py folder/ --format excel`
  converts every file in a folder. Use this for big client orders.

## 3-day learning plan (30–45 min/day)

**Day 1 — Run & break it:** run `run_app.bat`, convert all 3 samples.
Change the page title in `app.py`. Add your name to the caption.
**Day 2 — Read the engine:** read `extractor.py` top to bottom. For each
function, write one line: what goes in, what comes out. Try
`enhance=False` in the app and compare OCR quality on the noisy sample.
**Day 3 — Make it yours:** add one small feature with Muse's help
(e.g., a "pages processed" counter, or a second sheet in Excel).
Explain the flow paragraph out loud once, like to a client.

## If a client asks something you don't know
1. "Great question — let me check and confirm within an hour." (Never guess.)
2. Ask Muse, test the answer on a sample, then reply.
3. Always test on the client's actual file type before promising accuracy.

## Honest limits to tell clients (builds trust, avoids bad reviews)
- Handwriting and very blurry scans = some errors, for every OCR tool.
- Complex layouts may need small manual cleanup after conversion.
- English is best; other languages need extra language packs.
