"""margin_scan.py — list pages where text sticks out of the text block by more than 3 pt (body text only; ignores images)."""
import pdfplumber, sys, collections
pdf = sys.argv[1]
IN = 0.85 * 72
res = []
with pdfplumber.open(pdf) as p:
    for i, pg in enumerate(p.pages):
        W = float(pg.width); x_lo, x_hi = IN - 3, W - IN + 3
        bad = [c for c in pg.chars if (c["x1"] > x_hi or c["x0"] < x_lo) and c["top"] > 60 and c["bottom"] < pg.height - 50]
        if bad:
            lines = collections.OrderedDict()
            for c in bad: lines.setdefault(round(c["top"]), []).append(c)
            for top, cs in lines.items():
                txt = "".join(c["text"] for c in sorted(pg.chars, key=lambda c: c["x0"]) if abs(c["top"] - top) < 2)
                res.append((i + 1, round(max(c["x1"] for c in cs) - x_hi + 3, 1), txt[:90]))
for r in res: print(*r)
print(len(res), "lines")
