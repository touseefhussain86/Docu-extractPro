"""DocuExtract Pro — Streamlit web interface.

Upload a PDF or scanned image -> get editable Excel / Word / TXT / CSV.
Run:  streamlit run app.py   (or double-click run_app.bat on Windows)
"""
import streamlit as st
from PIL import Image
import io

from extractor import (
    convert,
    rows_to_excel_bytes,
    rows_to_csv_text,
    text_to_docx_bytes,
)

st.set_page_config(page_title="DocuExtract Pro", page_icon="📄", layout="wide")

st.title("📄 DocuExtract Pro")
st.caption("PDF & scanned-image to Excel / Word / TXT converter — with OCR and image cleanup. "
           "Built by Touseef (BS CS, MNSUAM) — Fiverr demo gig project.")

with st.sidebar:
    st.header("⚙️ Options")
    enhance = st.checkbox("Enhance image before OCR (recommended for scans/photos)", value=True)
    st.markdown("---")
    st.markdown("**Supported inputs:** PDF, JPG, PNG, BMP, TIFF")
    st.markdown("**Outputs:** Excel (.xlsx), Word (.docx), TXT, CSV")
    st.markdown("---")
    st.info("Tip: PDFs with a text layer convert instantly and exactly. "
            "Scanned images go through cleanup + OCR.")

uploaded = st.file_uploader(
    "Upload a PDF or scanned image",
    type=["pdf", "jpg", "jpeg", "png", "bmp", "tiff"],
)

if uploaded is not None:
    file_bytes = uploaded.read()
    base_name = uploaded.name.rsplit(".", 1)[0]

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📥 Original")
        if uploaded.name.lower().endswith(".pdf"):
            st.success(f"PDF received: {uploaded.name} ({len(file_bytes)/1024:.0f} KB)")
        else:
            st.image(Image.open(io.BytesIO(file_bytes)), use_container_width=True)

    with st.spinner("Extracting text..."):
        result = convert(file_bytes, uploaded.name, enhance=enhance)

    with col2:
        st.subheader("📤 Extracted Text")
        st.text_area("Text", result["text"], height=320, label_visibility="collapsed")

    st.subheader("📊 Structured Preview (how it will look in Excel)")
    if result["rows"]:
        st.dataframe(result["rows"], use_container_width=True)
    else:
        st.warning("No text rows detected. Try a clearer scan.")

    st.subheader("⬇️ Download")
    d1, d2, d3, d4 = st.columns(4)
    with d1:
        st.download_button(
            "Excel (.xlsx)",
            rows_to_excel_bytes(result["rows"]),
            file_name=f"{base_name}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    with d2:
        st.download_button(
            "Word (.docx)",
            text_to_docx_bytes(result["text"], title=base_name),
            file_name=f"{base_name}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    with d3:
        st.download_button("Text (.txt)", result["text"], file_name=f"{base_name}.txt")
    with d4:
        st.download_button("CSV (.csv)", rows_to_csv_text(result["rows"]), file_name=f"{base_name}.csv")
else:
    st.markdown("### How it works")
    st.markdown(
        "1. **Upload** a PDF or a photo/scan of a document\n"
        "2. **Cleanup + OCR** reads the text (shadows and noise are reduced first)\n"
        "3. **Download** as Excel, Word, TXT or CSV — fully editable\n\n"
        "Try it with the sample files in the `samples/` folder."
    )
