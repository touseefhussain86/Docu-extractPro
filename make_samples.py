"""Generate sample documents for demo/testing (no real client data).

Creates:
  samples/sample_invoice.png   - a clean invoice image (table-like)
  samples/sample_scan_noisy.png - same style doc with noise + shadow (hard case)
  samples/sample_report.pdf    - a PDF with a real text layer
"""
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

os.makedirs("samples", exist_ok=True)


def get_font(size):
    for path in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def make_invoice(path, noisy=False):
    img = Image.new("RGB", (1200, 850), "white")
    d = ImageDraw.Draw(img)
    title = get_font(42)
    body = get_font(26)
    d.text((60, 40), "AL-MADINA TRADERS", font=title, fill=(20, 40, 80))
    d.text((60, 100), "Invoice No: 1042        Date: 2026-12-01", font=body, fill=(0, 0, 0))
    d.text((60, 140), "Customer: Ahmed Raza, Multan", font=body, fill=(0, 0, 0))
    d.line([(60, 200), (1140, 200)], fill=(20, 40, 80), width=3)
    rows = [
        ("Item", "Qty", "Price", "Total"),
        ("Rice 10kg", "2", "2500", "5000"),
        ("Sugar 5kg", "3", "800", "2400"),
        ("Cooking Oil 5L", "1", "3200", "3200"),
        ("Tea 1kg", "4", "650", "2600"),
    ]
    y = 230
    for r in rows:
        d.text((60, y), r[0], font=body, fill=(0, 0, 0))
        d.text((560, y), r[1], font=body, fill=(0, 0, 0))
        d.text((700, y), r[2], font=body, fill=(0, 0, 0))
        d.text((880, y), r[3], font=body, fill=(0, 0, 0))
        y += 55
    d.line([(60, y + 5), (1140, y + 5)], fill=(20, 40, 80), width=3)
    d.text((700, y + 25), "Grand Total: 13200", font=body, fill=(0, 0, 0))
    d.text((60, y + 90), "Thank you for your business.", font=body, fill=(80, 80, 80))
    img.save(path)
    if noisy:
        arr = cv2.imread(path)
        # shadow gradient (darker on the right side, like a phone photo)
        h, w = arr.shape[:2]
        gradient = np.tile(np.linspace(1.0, 0.55, w), (h, 1))
        arr = (arr * gradient[:, :, None]).astype(np.uint8)
        # salt & pepper noise + slight blur
        noise = np.random.default_rng(7).normal(0, 9, arr.shape)
        arr = np.clip(arr.astype(float) + noise, 0, 255).astype(np.uint8)
        arr = cv2.GaussianBlur(arr, (3, 3), 0)
        cv2.imwrite(path, arr)
    print("wrote", path)


def make_pdf(path):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(path, pagesize=A4)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(60, 790, "Monthly Sales Report - November 2026")
    c.setFont("Helvetica", 12)
    lines = [
        "Branch: Multan Main",
        "Total Orders: 1,248",
        "Total Revenue: PKR 4,850,000",
        "Top Product: Rice 10kg",
        "New Customers: 312",
        "Returns: 18",
        "",
        "Notes: Sales grew 12 percent compared to October.",
        "Prepared by: Sales Department",
    ]
    y = 750
    for line in lines:
        c.drawString(60, y, line)
        y -= 24
    c.save()
    print("wrote", path)


if __name__ == "__main__":
    make_invoice("samples/sample_invoice.png", noisy=False)
    make_invoice("samples/sample_scan_noisy.png", noisy=True)
    make_pdf("samples/sample_report.pdf")
