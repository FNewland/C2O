"""bottom_scan.py — pages where text or images start below the text block (between it and the folio, or over the folio)."""
import pdfplumber, sys, re, collections
pdf = sys.argv[1]; TB = 1.08 * 72
with pdfplumber.open(pdf) as p:
    for i, pg in enumerate(p.pages):
        H = float(pg.height); tb = H - TB
        lines = collections.defaultdict(list)
        for c in pg.chars:
            if c["top"] > tb + 4: lines[round(c["top"])].append(c)
        bad = []
        for top, cs in lines.items():
            t = "".join(c["text"] for c in sorted(cs, key=lambda c: c["x0"])).replace(" ", "")
            if re.fullmatch(r"-?[\divxlc]+-?", t): continue      # the folio
            bad.append(t[:50])
        imgs = [im for im in pg.images if im["bottom"] > tb + 4]
        if bad or imgs: print(i + 1, bad[:2], "IMG" if imgs else "")
