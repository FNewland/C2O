"""svg2pdf.py — the book's SVG->PDF conversion, lifted from html2tex.py so diagram sources can be edited.
Usage: python3 svg2pdf.py in.svg out.pdf
Same colour substitution (CSS classes fig-sig/fig-acc/fig-noise/fig-soft, currentColor -> ink) and
the same output size (1 SVG user unit = 1 pt)."""
import re, sys, cairosvg
from bs4 import BeautifulSoup
OUT = "."
# ------------------------------------------------------------------ SVG -> PDF
# Series palette (C2O assets/figures/oer_style.py, Okabe-Ito based, greyscale-distinct).
# The book's semantic roles map onto it: accent -> series accent (deep blue), signal -> accent_2 (burnt orange).
COL = {"ink": "#1f1f1f", "sig": "#c55a11", "acc": "#1f4e79", "noise": "#6e6e6e", "soft": "#e8eef5", "muted": "#6e6e6e"}
# Hex colours written directly into older SVG sources, mapped to the series palette
HEXMAP = {"#16222c": "#1f1f1f", "#a2275d": "#c55a11", "#0b6e83": "#1f4e79", "#7d8a96": "#6e6e6e",
          "#e6f0f2": "#e8eef5", "#56636e": "#6e6e6e", "#0e6e80": "#1f4e79", "#d08a20": "#b8860b",
          "#a8285e": "#c55a11", "#7a8792": "#6e6e6e", "#1c2833": "#1f1f1f", "#f7e9e4": "#fdf0e6",
          "#eaf0ea": "#e8eef5"}
SERIES_FONT = "Montserrat"
from fontTools.ttLib import TTFont as _TT
import os as _os
_MCMAP = None
def _montserrat_has(ch):
    global _MCMAP
    if _MCMAP is None:
        f = _os.path.expanduser("~/.fonts/Montserrat-Regular.ttf")
        if not _os.path.exists(f):
            f = _os.path.join(_os.path.dirname(__file__), "..", "fonts", "Montserrat-Regular.ttf")
        _MCMAP = set(_TT(f).getBestCmap())
    return ord(ch) in _MCMAP or ch in " \n\t"

CLS = {"fig-sig": COL["sig"], "fig-acc": COL["acc"], "fig-noise": COL["noise"], "fig-soft": COL["soft"]}
svg_count = {}
def svg_to_pdf_legacy(page, svg):
    svg_count[page] = svg_count.get(page, 0) + 1
    name = f"{page}_d{svg_count[page]:02d}"
    raw = str(svg)
    for low, cam in [("viewbox", "viewBox"), ("markerwidth", "markerWidth"), ("markerheight", "markerHeight"),
                     ("refx", "refX"), ("refy", "refY"), ("markerunits", "markerUnits"),
                     ("preserveaspectratio", "preserveAspectRatio"), ("textlength", "textLength"),
                     ("lengthadjust", "lengthAdjust"), ("gradientunits", "gradientUnits"),
                     ("patternunits", "patternUnits"), ("stddeviation", "stdDeviation"),
                     ("<lineargradient", "<linearGradient"), ("</lineargradient", "</linearGradient"),
                     ("<radialgradient", "<radialGradient"), ("</radialgradient", "</radialGradient"),
                     ("<textpath", "<textPath"), ("</textpath", "</textPath"), ("<clippath", "<clipPath"), ("</clippath", "</clipPath")]:
        raw = re.sub(r"(?<![A-Za-z])" + re.escape(low) + r"(?=[=\s>])", cam, raw)
    s = BeautifulSoup(raw, "xml").find("svg")
    s["xmlns"] = "http://www.w3.org/2000/svg"
    if s.get("style"): del s["style"]
    for el in s.find_all(True):
        classes = el.get("class") or []
        if isinstance(classes, str): classes = classes.split()
        for c in classes:
            if c in CLS:
                col = CLS[c]
                if c == "fig-soft":
                    if el.get("fill") != "none": el["fill"] = col
                else:
                    if el.get("fill") != "none" and "fill:none" not in (el.get("style") or ""):
                        el["fill"] = col
                    if el.name not in ("text", "tspan"):
                        el["stroke"] = el.get("stroke", col) if el.get("stroke") not in (None, "currentColor") else col
        for a in ("fill", "stroke", "color"):
            if el.get(a) == "currentColor": el[a] = COL["ink"]
        st = el.get("style")
        if st: el["style"] = st.replace("currentColor", COL["ink"])
        if el.name in ("text", "tspan"):
            ff = (el.get("font-family") or "")
            if el.name == "text" and (not ff or "DejaVu Sans" == ff.strip("'\" ") or ff.lower() in ("sans-serif", "dejavu sans, sans-serif")):
                el["font-family"] = SERIES_FONT
    # series colours for hex values written directly into the source
    for el in s.find_all(True):
        for a in ("fill", "stroke", "stop-color", "color"):
            v = (el.get(a) or "").lower()
            if v in HEXMAP: el[a] = HEXMAP[v]
        st = el.get("style")
        if st:
            for k, v in HEXMAP.items():
                st = re.sub(re.escape(k), v, st, flags=re.I)
            el["style"] = st
    # glyphs Montserrat lacks (Greek, subscript letters, some symbols) fall back to DejaVu Sans, run by run
    from bs4 import NavigableString
    for t in s.find_all(["text", "tspan"]):
        fam = t.get("font-family") or ""
        if "Mono" in fam: continue
        for node in list(t.children):
            if not isinstance(node, NavigableString) or not str(node).strip(): continue
            txt = str(node)
            if all(_montserrat_has(c) for c in txt): continue
            parts = []; cur = ""; curm = None
            for c in txt:
                m = _montserrat_has(c)
                if curm is None or m == curm: cur += c
                else: parts.append((cur, curm)); cur = c
                curm = m
            parts.append((cur, curm))
            new = []
            for seg, ok in parts:
                if ok: new.append(NavigableString(seg))
                else:
                    sp = s.new_tag("tspan"); sp["font-family"] = "DejaVu Sans"; sp.string = seg; new.append(sp)
            node.replace_with(*new)
            anc = t.get("text-anchor") or (t.find_parent("text") or {}).get("text-anchor") if hasattr(t, "find_parent") else None
            if anc in ("middle", "end"):
                print(f"svg2pdf WARNING: centred/right-aligned label with fallback glyphs will be mis-set by cairosvg; "
                      f"anchor it at its left edge: {txt!r}", file=sys.stderr)
    for a in ("fill", "stroke"):
        if s.get(a) == "currentColor": s[a] = COL["ink"]
    if not s.get("fill") : pass
    svgtxt = str(s).replace("currentColor", COL["ink"])
    vb = [float(x) for x in s.get("viewBox", "0 0 640 300").replace(",", " ").split()]
    cairosvg.svg2pdf(bytestring=svgtxt.encode(), write_to=f"{OUT}/svg/{name}.pdf",
                     output_width=vb[2], output_height=vb[3])
    return name, vb[2]


def convert(svg_text, out_pdf):
    import os
    global OUT
    d, base = os.path.split(out_pdf)
    page, num = base[:-4].rsplit("_d", 1)
    svg_count[page] = int(num) - 1
    tmpdir = os.path.join(d or ".", "")
    OUT = "__tmp__"
    os.makedirs("__tmp__/svg", exist_ok=True)
    name, w = svg_to_pdf_legacy(page, svg_text)
    os.replace(f"__tmp__/svg/{name}.pdf", out_pdf)
    return w

if __name__ == "__main__":
    convert(open(sys.argv[1]).read(), sys.argv[2])
