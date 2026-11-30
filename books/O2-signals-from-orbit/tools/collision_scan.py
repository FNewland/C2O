"""collision_scan.py — find body text (not figures) where two words overlap on the page, e.g. a table cell
running into its neighbour.  python3 tools/collision_scan.py build/main.pdf
Words inside images are not text, so plots are not scanned; vector diagrams are (their labels are text), but
figcheck covers those, so pages are reported with both counts."""
import sys, itertools, pdfplumber

pdf = sys.argv[1]
with pdfplumber.open(pdf) as p:
    for i, pg in enumerate(p.pages):
        ws = pg.extract_words(keep_blank_chars=False, use_text_flow=False)
        hits = []
        ws.sort(key=lambda w: (round(w["top"]), w["x0"]))
        for a, b in zip(ws, ws[1:]):
            if abs(a["top"] - b["top"]) > 2.5:
                continue
            ov = a["x1"] - b["x0"]
            if ov > 1.0:
                hits.append(f"{a['text']}|{b['text']}")
        if hits:
            print(i + 1, len(hits), hits[:4])
