#!/usr/bin/env python3
"""Check a cover wrap PDF made by make_series_cover.py.

    python3 check_cover.py COVER.pdf --spine 1.65 --hinge 0.2 --bleed 0.8 [--outer 0.635] [--png out.png]

Reports the PDF boxes (in inches, to 0.001), then checks every text span against:
  - the outer safe margin from the trim (top, bottom, fore-edges);
  - the hinge clearance (text at least --clear in from each spine fold, outside the spine);
  - spine text at least --spine-in from each spine fold and --spine-end from the top and bottom;
  - nothing crossing a spine fold.
Writes a preview with the trim (red), spine folds (blue), hinge lines (cyan) and safe zones (green).
"""
import argparse
import sys

import fitz  # PyMuPDF
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("pdf")
ap.add_argument("--spine", type=float, required=True)
ap.add_argument("--hinge", type=float, default=0.0)
ap.add_argument("--bleed", type=float, required=True)
ap.add_argument("--outer", type=float, default=0.635)
ap.add_argument("--clear", type=float, default=0.4)
ap.add_argument("--spine-in", type=float, default=0.0625)
ap.add_argument("--spine-end", type=float, default=0.635)
ap.add_argument("--png")
a = ap.parse_args()

PANEL, H = 6.14, 9.21
doc = fitz.open(a.pdf)
pg = doc[0]
from pypdf import PdfReader  # noqa: E402
p = PdfReader(a.pdf).pages[0]
boxes = {k: [round(float(v) / 72, 3) for v in getattr(p, k)] for k in ("mediabox", "cropbox", "bleedbox", "trimbox")}
tw = 2 * PANEL + 2 * a.hinge + a.spine
print("pages:", len(doc))
for k, v in boxes.items():
    print(f"  {k:9s} [{v[0]:.3f}, {v[1]:.3f}, {v[2]:.3f}, {v[3]:.3f}]  size {v[2] - v[0]:.3f} x {v[3] - v[1]:.3f} in")
exp_full = (round(tw + 2 * a.bleed, 3), round(H + 2 * a.bleed, 3))
exp_trim = (round(tw, 3), round(H, 3))
ok = True
for k in ("mediabox", "cropbox", "bleedbox"):
    v = boxes[k]
    if abs((v[2] - v[0]) - exp_full[0]) > 0.0015 or abs((v[3] - v[1]) - exp_full[1]) > 0.0015:
        print(f"FAIL {k} size, expected {exp_full}"); ok = False
v = boxes["trimbox"]
if abs((v[2] - v[0]) - exp_trim[0]) > 0.0015 or abs((v[3] - v[1]) - exp_trim[1]) > 0.0015 \
        or abs(v[0] - a.bleed) > 0.0015 or abs(v[1] - a.bleed) > 0.0015:
    print(f"FAIL trimbox, expected {exp_trim} offset {a.bleed}"); ok = False

# geometry in trim coordinates (x from the back cover's outer trim edge, y down from the top trim)
s0 = PANEL + a.hinge
s1 = s0 + a.spine
fold = (s0, s1)


def zone(x0, x1):
    if x1 <= s0:
        return "back"
    if x0 >= s1:
        return "front"
    if x0 >= s0 and x1 <= s1:
        return "spine"
    return "CROSSES FOLD"


fails = []
d = pg.get_text("dict")
spans = []
for b in d["blocks"]:
    for l in b.get("lines", []):
        for sp in l["spans"]:
            if not sp["text"].strip():
                continue
            x0, y0, x1, y1 = (c / 72 for c in sp["bbox"])
            x0, x1, y0, y1 = x0 - a.bleed, x1 - a.bleed, y0 - a.bleed, y1 - a.bleed
            spans.append((sp["text"], x0, y0, x1, y1))
for t, x0, y0, x1, y1 in spans:
    z = zone(x0, x1)
    m = []
    if z == "CROSSES FOLD":
        m.append("crosses a spine fold")
    elif z == "spine":
        if x0 - s0 < a.spine_in - 1e-3 or s1 - x1 < a.spine_in - 1e-3:
            m.append(f"within {a.spine_in} in of a spine fold")
        if y0 < a.spine_end - 1e-3 or H - y1 < a.spine_end - 1e-3:
            m.append(f"within {a.spine_end} in of top/bottom")
    else:
        if y0 < a.outer - 1e-3 or H - y1 < a.outer - 1e-3:
            m.append(f"within {a.outer} in of top/bottom trim (top {y0:.3f}, bottom {H - y1:.3f})")
        if z == "back" and x0 < a.outer - 1e-3:
            m.append(f"within {a.outer} in of the back fore-edge ({x0:.3f})")
        if z == "front" and tw - x1 < a.outer - 1e-3:
            m.append(f"within {a.outer} in of the front fore-edge ({tw - x1:.3f})")
        if z == "back" and s0 - x1 < a.clear - a.hinge - 1e-3 + a.hinge:   # distance to the spine fold
            if s0 - x1 < a.clear - 1e-3:
                m.append(f"within {a.clear} in of the spine fold ({s0 - x1:.3f})")
        if z == "front" and x0 - s1 < a.clear - 1e-3:
            m.append(f"within {a.clear} in of the spine fold ({x0 - s1:.3f})")
    if m:
        fails.append((t, z, m))

# nearest distances, for the report
def near(zname):
    zs = [s for s in spans if zone(s[1], s[3]) == zname]
    if not zs:
        return None
    r = dict(top=min(s[2] for s in zs), bottom=min(H - s[4] for s in zs))
    if zname == "back":
        r.update(fore=min(s[1] for s in zs), fold=min(s0 - s[3] for s in zs))
    if zname == "front":
        r.update(fore=min(tw - s[3] for s in zs), fold=min(s[1] - s1 for s in zs))
    if zname == "spine":
        r.update(fold_back=min(s[1] - s0 for s in zs), fold_front=min(s1 - s[3] for s in zs))
    return {k: round(v, 3) for k, v in r.items()}


for zname in ("back", "spine", "front"):
    print(f"  nearest text, {zname}:", near(zname))
print("  spine text:", " / ".join(s[0] for s in spans if zone(s[1], s[3]) == "spine"))
if fails:
    ok = False
    for t, z, m in fails:
        print(f"FAIL [{z}] {t!r}: {'; '.join(m)}")
print("RESULT:", "PASS" if ok else "FAIL")

if a.png:
    dpi = 60
    pix = pg.get_pixmap(dpi=dpi)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    dr = ImageDraw.Draw(im)
    P = lambda x, y: ((x + a.bleed) * dpi, (y + a.bleed) * dpi)  # noqa: E731
    dr.rectangle([P(0, 0), P(tw, H)], outline=(220, 0, 0), width=2)
    for x in fold:
        dr.line([P(x, -a.bleed), P(x, H + a.bleed)], fill=(0, 60, 220), width=2)
    for x in (PANEL, s1 + a.hinge):
        dr.line([P(x, -a.bleed), P(x, H + a.bleed)], fill=(0, 180, 200), width=1)
    g = (0, 150, 60)
    dr.rectangle([P(a.outer, a.outer), P(s0 - a.clear, H - a.outer)], outline=g, width=1)
    dr.rectangle([P(s1 + a.clear, a.outer), P(tw - a.outer, H - a.outer)], outline=g, width=1)
    dr.rectangle([P(s0 + a.spine_in, a.spine_end), P(s1 - a.spine_in, H - a.spine_end)], outline=g, width=1)
    im.save(a.png)
    print("preview:", a.png)
sys.exit(0 if ok else 1)
