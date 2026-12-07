"""Prepare contact sheets and text diagnostics for visual PDF review.

Run with the bundled Python runtime containing pypdf and Pillow. Poppler renders
the current PDF into a SHA-specific directory. Inspection of the resulting
images remains a separate human/model step.
"""

from pathlib import Path
import json
import hashlib
import subprocess
from PIL import Image, ImageDraw
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
pdf = ROOT / "output" / "pdf" / "the-theory-of-insurance.pdf"
reader = PdfReader(pdf)
fingerprint = hashlib.sha256(pdf.read_bytes()).hexdigest()[:12]
render_dir = ROOT / "tmp" / "pdfs" / fingerprint
render_dir.mkdir(parents=True, exist_ok=True)
images = sorted(render_dir.glob("page-*.png"))
if len(images) != len(reader.pages):
    subprocess.run(["pdftoppm", "-scale-to", "500", "-png", str(pdf), str(render_dir / "page")], check=True, capture_output=True)
    images = sorted(render_dir.glob("page-*.png"))
if len(images) != len(reader.pages):
    raise SystemExit("Page-image count differs from current PDF. Render every current page first.")
sheets = []
for start in range(0, len(images), 12):
    sheet = Image.new("RGB", (1110, 2120), "#d8dce0")
    draw = ImageDraw.Draw(sheet)
    for offset, path in enumerate(images[start:start+12]):
        img = Image.open(path).convert("RGB")
        img.thumbnail((350, 495))
        x = (offset % 3) * 370 + 10
        y = (offset // 3) * 530 + 24
        sheet.paste(img, (x, y))
        draw.text((x, y-18), f"PDF page {start+offset+1}", fill="black")
    output = render_dir / f"contact-{start//12+1}.png"
    sheet.save(output)
    sheets.append(str(output))
report = {
    "pages": len(reader.pages),
    "pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
    "contact_sheets": sheets,
    "empty_pages": [i+1 for i,p in enumerate(reader.pages) if not (p.extract_text() or "").strip()],
    "scope": "Preparation for visual review only, not a finished-book certificate.",
}
(ROOT / "Research" / "pdf-review-preparation.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
