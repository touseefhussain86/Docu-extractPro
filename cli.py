"""DocuExtract Pro — command-line batch converter.

Usage:
    python cli.py input.pdf
    python cli.py scan.jpg --format excel
    python cli.py folder_of_scans/ --format word --out converted/

Formats: excel (.xlsx), word (.docx), txt, csv. Default: excel.
"""
import argparse
import os
import sys

from extractor import convert, rows_to_excel_bytes, rows_to_csv_text, text_to_docx_bytes

SUPPORTED = (".pdf", ".jpg", ".jpeg", ".png", ".bmp", ".tiff")


def convert_one(path, fmt, out_dir):
    with open(path, "rb") as f:
        data = f.read()
    result = convert(data, os.path.basename(path))
    base = os.path.splitext(os.path.basename(path))[0]
    os.makedirs(out_dir, exist_ok=True)
    if fmt == "excel":
        out_path = os.path.join(out_dir, base + ".xlsx")
        with open(out_path, "wb") as f:
            f.write(rows_to_excel_bytes(result["rows"]))
    elif fmt == "word":
        out_path = os.path.join(out_dir, base + ".docx")
        with open(out_path, "wb") as f:
            f.write(text_to_docx_bytes(result["text"], title=base))
    elif fmt == "csv":
        out_path = os.path.join(out_dir, base + ".csv")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(rows_to_csv_text(result["rows"]))
    else:  # txt
        out_path = os.path.join(out_dir, base + ".txt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(result["text"])
    print(f"OK  {path} -> {out_path}  ({len(result['rows'])} rows)")
    return out_path


def main():
    parser = argparse.ArgumentParser(description="DocuExtract Pro batch converter")
    parser.add_argument("input", help="File or folder to convert")
    parser.add_argument("--format", choices=["excel", "word", "txt", "csv"], default="excel")
    parser.add_argument("--out", default="output", help="Output folder (default: output/)")
    args = parser.parse_args()

    if os.path.isdir(args.input):
        files = [os.path.join(args.input, f) for f in sorted(os.listdir(args.input))
                 if f.lower().endswith(SUPPORTED)]
        if not files:
            print("No supported files found in folder.")
            sys.exit(1)
    else:
        files = [args.input]

    for path in files:
        convert_one(path, args.format, args.out)


if __name__ == "__main__":
    main()
