# yourapp/utils/label_pdf.py
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch, mm
from reportlab.lib.utils import ImageReader
import io
import qrcode

# Physical sizes
RIBBON_WIDTH_IN = 4.0              # 4.0 inch ribbon
LABEL_HEIGHT_IN = 0.8              # 0.8 inch label height
COLS = 3
GAP_MM = 4                         # gap between labels in mm

# Convert to ReportLab units (points; 1 inch = 72 points)
RIBBON_WIDTH = RIBBON_WIDTH_IN * inch
LABEL_HEIGHT = LABEL_HEIGHT_IN * inch
GAP = GAP_MM * mm
LABEL_WIDTH = (RIBBON_WIDTH - (COLS - 1) * GAP) / COLS

# QR size (adjust if needed)
QR_SIZE = 0.45 * inch

def _make_qr_image(data):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=2, border=1)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    bio = io.BytesIO()
    img.save(bio, format="PNG")
    bio.seek(0)
    return bio

def generate_labels_pdf(labels):
    """
    labels: list of dicts like:
      { 'sku': 'ABC123', 'uid': 'UNIT-1', 'product': 'Product name', 'price': '1200' }
    Returns: BytesIO ready to stream
    """
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=(RIBBON_WIDTH, LABEL_HEIGHT))

    # compute x origins for 3 columns
    x_positions = [0, LABEL_WIDTH + GAP, (LABEL_WIDTH + GAP) * 2]
    y = 0

    for idx, label in enumerate(labels):
        col = idx % COLS

        # If starting a new row (col == 0) and not first label, create a new page
        if idx > 0 and col == 0:
            c.showPage()
            c.setPageSize((RIBBON_WIDTH, LABEL_HEIGHT))

        x = x_positions[col]

        # --- QR ---
        qr_payload = f"{label.get('sku','')}|{label.get('uid','')}"
        qr_buf = _make_qr_image(qr_payload)
        c.drawImage(ImageReader(qr_buf), x + 4*mm, y + 6*mm, QR_SIZE, QR_SIZE, preserveAspectRatio=True, mask='auto')

        # --- Product name ---
        product_text = (label.get('product') or '')[:24]
        c.setFont("Helvetica-Bold", 8)
        c.drawString(x + QR_SIZE + 8*mm, y + LABEL_HEIGHT - 18, product_text)

        # --- SKU ---
        c.setFont("Helvetica", 7)
        c.drawString(x + QR_SIZE + 8*mm, y + LABEL_HEIGHT - 32, f"SKU: {label.get('sku','')}")

        # --- Price ---
        c.setFont("Helvetica-Bold", 8)
        price_x = x + LABEL_WIDTH - (32 * mm / 3)  # put price near right area; tweak if necessary
        c.drawString(price_x, y + LABEL_HEIGHT - 18, f"₹ {label.get('price','')}")

    c.save()
    buffer.seek(0)
    return buffer
