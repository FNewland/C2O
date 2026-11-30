#!/usr/bin/env python3
"""An accessibility check modelled on Adobe Acrobat's Accessibility Checker (Full Check).

    python3 a11y_check.py BOOK.pdf [...]          # one line per rule, PASS / FAIL / MANUAL

It covers the machine-checkable rules of Acrobat's report: Document (accessibility permission,
image-only PDF, tagged PDF, primary language, title, bookmarks), Page content (tagged content,
tab order, character encoding, embedded fonts), Alternate text (figures), Tables (header
cells), Lists and Headings (nesting). Reading order and colour contrast need a person, as they
do in Acrobat, and are reported as MANUAL. A PDF/UA validator (veraPDF) goes further.
"""
from __future__ import annotations

import sys
from collections import Counter

from pypdf import PdfReader
from pypdf.generic import ArrayObject, DictionaryObject, IndirectObject


def _resolve(o):
    return o.get_object() if isinstance(o, IndirectObject) else o


def walk_struct(node, out: Counter, issues: dict, depth=0, headings=None):
    """Count structure element types; note figures without /Alt and heading level jumps."""
    node = _resolve(node)
    if headings is None:
        headings = []
    if isinstance(node, ArrayObject):
        for k in node:
            walk_struct(k, out, issues, depth, headings)
        return
    if not isinstance(node, DictionaryObject):
        return
    s = node.get("/S")
    if s is not None:
        s = str(s)
        out[s] += 1
        if s == "/Figure" and "/Alt" not in node and "/ActualText" not in node:
            issues["figure_no_alt"] += 1
        if s in ("/H1", "/H2", "/H3", "/H4", "/H5", "/H6"):
            lvl = int(s[2])
            if headings and lvl > headings[-1] + 1:
                issues["heading_jump"] += 1
            headings.append(lvl)
    if "/K" in node:
        walk_struct(node["/K"], out, issues, depth + 1, headings)


def check(path: str) -> list[tuple[str, str, str]]:
    r = PdfReader(path)
    root = r.trailer["/Root"].get_object()
    res = []
    add = lambda rule, ok, note="": res.append((rule, ok, note))  # noqa: E731

    # Document
    enc = r.is_encrypted
    add("Accessibility permission flag", "PASS" if not enc else "MANUAL", "not encrypted" if not enc else "encrypted: check P bit 10")
    pages = r.pages
    sample = [pages[i] for i in range(0, len(pages), max(1, len(pages) // 25))]
    text_pages = sum(1 for p in sample if (p.extract_text() or "").strip())
    add("Image-only PDF", "PASS" if text_pages else "FAIL", f"{text_pages}/{len(sample)} sampled pages have text")
    mark = _resolve(root.get("/MarkInfo", {})) or {}
    tagged = bool(mark.get("/Marked")) and "/StructTreeRoot" in root
    add("Tagged PDF", "PASS" if tagged else "FAIL", "StructTreeRoot and MarkInfo/Marked" if tagged else "no structure tree: screen readers get no headings, lists, tables or figure text")
    add("Logical reading order", "MANUAL", "needs a person (as in Acrobat)")
    lang = root.get("/Lang")
    add("Primary language", "PASS" if lang else "FAIL", str(lang) if lang else "no /Lang in the catalogue")
    title = (r.metadata or {}).get("/Title")
    vp = _resolve(root.get("/ViewerPreferences", {})) or {}
    disp = bool(vp.get("/DisplayDocTitle"))
    add("Title", "PASS" if title and disp else "FAIL",
        f"title {'set' if title else 'missing'}; DisplayDocTitle {'on' if disp else 'off'}")
    outl = root.get("/Outlines")
    has_bm = bool(outl and _resolve(outl).get("/First"))
    add("Bookmarks", "PASS" if has_bm else "FAIL", "outline present" if has_bm else "no bookmarks")
    add("Color contrast", "MANUAL", "needs a person (as in Acrobat)")

    # Page content
    tabs = Counter(str(p.get("/Tabs")) for p in pages)
    add("Tab order", "PASS" if tabs.get("/S", 0) == len(pages) else "FAIL",
        "all pages /Tabs /S" if tabs.get("/S", 0) == len(pages) else f"/Tabs /S on {tabs.get('/S', 0)} of {len(pages)} pages")
    fonts_total = fonts_noembed = fonts_nouni = 0
    seen = set()
    for p in pages:
        resd = _resolve(p.get("/Resources", {})) or {}
        fd = _resolve(resd.get("/Font", {})) or {}
        for _, fref in fd.items():
            key = fref.idnum if isinstance(fref, IndirectObject) else id(fref)
            if key in seen:
                continue
            seen.add(key)
            f = _resolve(fref)
            fonts_total += 1
            if "/ToUnicode" not in f and str(f.get("/Subtype")) != "/Type3":
                fonts_nouni += 1
            desc = None
            if str(f.get("/Subtype")) == "/Type0":
                desc = _resolve(_resolve(f["/DescendantFonts"])[0]).get("/FontDescriptor")
            else:
                desc = f.get("/FontDescriptor")
            desc = _resolve(desc) if desc else None
            if str(f.get("/Subtype")) != "/Type3" and not (desc and any(k in desc for k in ("/FontFile", "/FontFile2", "/FontFile3"))):
                fonts_noembed += 1
    add("Character encoding (ToUnicode)", "PASS" if fonts_nouni == 0 else "FAIL", f"{fonts_total - fonts_nouni}/{fonts_total} fonts map to Unicode")
    add("Fonts embedded", "PASS" if fonts_noembed == 0 else "FAIL", f"{fonts_total - fonts_noembed}/{fonts_total} embedded")

    # Structure-based rules
    counts, issues = Counter(), Counter()
    if tagged:
        walk_struct(_resolve(root["/StructTreeRoot"]).get("/K"), counts, issues)
    if tagged:
        add("Tagged content", "PASS" if counts else "FAIL", f"{sum(counts.values())} structure elements")
        figs = counts.get("/Figure", 0)
        add("Figures alternate text", "PASS" if issues["figure_no_alt"] == 0 else "FAIL",
            f"{figs - issues['figure_no_alt']}/{figs} figures have /Alt")
        th = counts.get("/TH", 0)
        add("Tables: header cells", "PASS" if counts.get("/Table", 0) == 0 or th else "FAIL",
            f"{counts.get('/Table', 0)} tables, {th} header cells")
        add("Lists", "PASS" if counts.get("/L", 0) == 0 or counts.get("/LI", 0) else "FAIL",
            f"{counts.get('/L', 0)} lists, {counts.get('/LI', 0)} items")
        add("Headings: appropriate nesting", "PASS" if issues["heading_jump"] == 0 else "FAIL",
            f"{issues['heading_jump']} skipped levels")
    else:
        for rule in ("Tagged content", "Figures alternate text", "Tables: header cells", "Lists", "Headings: appropriate nesting"):
            add(rule, "FAIL", "needs a tagged PDF")
    return res


if __name__ == "__main__":
    for path in sys.argv[1:]:
        rows = check(path)
        fails = sum(1 for _, ok, _ in rows if ok == "FAIL")
        print(f"\n== {path}: {fails} failed, {sum(1 for _, ok, _ in rows if ok == 'PASS')} passed, "
              f"{sum(1 for _, ok, _ in rows if ok == 'MANUAL')} manual")
        for rule, ok, note in rows:
            print(f"  {ok:6s} {rule:32s} {note}")
