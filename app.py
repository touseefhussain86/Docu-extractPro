"""DocuExtract Pro — Streamlit web interface.

Upload a PDF or scanned image -> choose your output format (cleaned
picture, Excel, Word, Text or CSV) -> preview it -> download it.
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
    st.markdown("**Outputs:** Picture (PNG), Excel (.xlsx), Word (.docx), Text (.txt), CSV (.csv)")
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

    # ---------- output format selection ----------
    st.subheader("🎯 Choose your output format")
    fmt = st.radio(
        "Preview & download as:",
        ["🖼️ Picture (cleaned image)", "📊 Excel", "📝 Word", "📄 Text", "🧾 CSV", "📦 All formats"],
        horizontal=True,
        label_visibility="collapsed",
    )

    def picture_download():
        if result["cleaned_image"] is None:
            st.info("Picture preview is available for image uploads (JPG/PNG/BMP/TIFF). "
                    "For PDFs, choose Excel, Word, Text or CSV.")
            return
        buf = io.BytesIO()
        result["cleaned_image"].save(buf, format="PNG")
        st.download_button(
            "⬇️ Download cleaned picture (.png)",
            buf.getvalue(),
            file_name=f"{base_name}_cleaned.png",
            mime="image/png",
        )

    def excel_download():
        st.download_button(
            "⬇️ Download Excel (.xlsx)",
            rows_to_excel_bytes(result["rows"]),
            file_name=f"{base_name}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    def word_download():
        st.download_button(
            "⬇️ Download Word (.docx)",
            text_to_docx_bytes(result["text"], title=base_name),
            file_name=f"{base_name}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    def text_download():
        st.download_button("⬇️ Download Text (.txt)", result["text"], file_name=f"{base_name}.txt")

    def csv_download():
        st.download_button("⬇️ Download CSV (.csv)", rows_to_csv_text(result["rows"]), file_name=f"{base_name}.csv")

    # ---------- preview for the chosen format ----------
    st.subheader("👀 Preview")
    if fmt.startswith("🖼️"):
        if result["cleaned_image"] is not None:
            st.image(result["cleaned_image"], caption="Cleaned picture (ready to download)", use_container_width=True)
        picture_download()
    elif fmt.startswith("📊") or fmt.startswith("🧾"):
        if result["rows"]:
            st.dataframe(result["rows"], use_container_width=True)
        else:
            st.warning("No text rows detected. Try a clearer scan.")
        excel_download() if fmt.startswith("📊") else csv_download()
    elif fmt.startswith("📝") or fmt.startswith("📄"):
        st.text_area("Preview", result["text"], height=320, label_visibility="collapsed")
        word_download() if fmt.startswith("📝") else text_download()
    else:  # All formats
        if result["cleaned_image"] is not None:
            st.image(result["cleaned_image"], caption="Cleaned picture", use_container_width=True)
        if result["rows"]:
            st.dataframe(result["rows"], use_container_width=True)
        d1, d2, d3, d4, d5 = st.columns(5)
        with d1:
            picture_download()
        with d2:
            excel_download()
        with d3:
            word_download()
        with d4:
            text_download()
        with d5:
            csv_download()
else:
    st.markdown("### How it works")
    st.markdown(
        "1. **Upload** a PDF or a photo/scan of a document\n"
        "2. **Cleanup + OCR** reads the text (shadows and noise are reduced first)\n"
        "3. **Choose your format** — cleaned picture, Excel, Word, Text or CSV\n"
        "4. **Preview & download** — fully editable output\n\n"
        "No file handy? Any phone photo of a printed document works — "
        "upload it and watch the text come out."
    )
