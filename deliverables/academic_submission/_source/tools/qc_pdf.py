"""Quality checks on exported PDFs.

For each PDF: page count, blank or near-blank pages, footer page labels (roman for the
preliminary pages, arabic from the body), unresolved field placeholders, images that
run past the margins, and text that runs past the right margin (cut-off tables).
Optionally writes contact sheets of page thumbnails for visual inspection.

Usage: python qc_pdf.py [--sheets DIR] file.pdf [...]
"""
import re
import sys
from pathlib import Path

import pymupdf as fitz

ROMAN = re.compile(r"^(?=[ivxlc]+$)c{0,3}(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})$")


def check(pdf: Path, sheets: Path | None):
    doc = fitz.open(pdf)
    issues = []
    labels = []
    W, H = doc[0].rect.width, doc[0].rect.height
    margin = 72
    for i, page in enumerate(doc):
        W, H = page.rect.width, page.rect.height
        text = page.get_text("text")
        words = page.get_text("words")
        imgs = page.get_images()
        body_words = [w for w in words if w[3] < H - 50]
        if len(body_words) < 8 and not imgs and i > 0:
            issues.append(f"p{i+1}: nearly blank ({len(body_words)} words)")
        foot = [w[4] for w in words if w[1] > H - 60]
        labels.append(foot[-1] if foot else "")
        for w in words:
            if w[2] > W - margin + 6:
                issues.append(f"p{i+1}: text beyond right margin ('{w[4][:20]}' x={w[2]:.0f})")
                break
        for b in page.get_image_info():
            x0, y0, x1, y1 = b["bbox"]
            if x1 > W - margin + 4 or x0 < margin - 4 or y1 > H - margin + 4:
                issues.append(f"p{i+1}: image outside margins {tuple(round(v) for v in b['bbox'])}")
        for bad in ("Error! ", "Right-click and choose Update Field", "No table of figures entries found",
                    "Error! Bookmark not defined"):
            if bad in text:
                issues.append(f"p{i+1}: field text '{bad.strip()}'")
    # numbering pattern
    seq = labels[1:]
    roman = [l for l in seq if ROMAN.match(l or "")]
    arabic_start = next((k for k, l in enumerate(seq) if l.isdigit()), None)
    if arabic_start is None:
        issues.append("no arabic page numbers found")
    else:
        nums = [l for l in seq[arabic_start:]]
        exp = [str(k + 1) for k in range(len(nums))]
        if nums != exp:
            bad = [(k + 1, a) for k, (a, b) in enumerate(zip(nums, exp)) if a != b][:3]
            issues.append(f"arabic numbering irregular near {bad}")
    print(f"{pdf.name}: {len(doc)} pages; prelim labels {roman[:1]}..{roman[-1:] if roman else ''}; "
          f"body starts at PDF page {arabic_start + 2 if arabic_start is not None else '-'}; "
          f"{'OK' if not issues else str(len(issues)) + ' issue(s)'}")
    for s in issues[:25]:
        print("   ", s)
    if sheets:
        W, H = doc[0].rect.width, doc[0].rect.height
        sheets.mkdir(parents=True, exist_ok=True)
        per = 12
        for start in range(0, len(doc), per):
            pages = list(range(start, min(len(doc), start + per)))
            cols, scale = 6, 0.42
            tw, th = int(W * scale), int(H * scale)
            sheet = fitz.open()
            sp = sheet.new_page(width=cols * tw + 10, height=((len(pages) + cols - 1) // cols) * th + 10)
            for k, pn in enumerate(pages):
                pix = doc[pn].get_pixmap(matrix=fitz.Matrix(scale, scale))
                r = fitz.Rect((k % cols) * tw + 5, (k // cols) * th + 5, (k % cols + 1) * tw + 5, (k // cols + 1) * th + 5)
                sp.insert_image(r, pixmap=pix)
                sp.draw_rect(r, color=(0.6, 0.6, 0.6), width=0.5)
            sheet[0].get_pixmap(matrix=fitz.Matrix(1.6, 1.6)).save(str(sheets / f"{pdf.stem}_{start // per + 1:02d}.png"))
    return issues


if __name__ == "__main__":
    args = sys.argv[1:]
    sheets = None
    if args and args[0] == "--sheets":
        sheets = Path(args[1])
        args = args[2:]
    total = 0
    for a in args:
        total += len(check(Path(a), sheets))
    sys.exit(0)
