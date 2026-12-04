#!/usr/bin/env python3
"""Draft e-book PDFs of the series volumes that are still first drafts (status: draft in books/series.yaml).

Reuses O1's WeasyPrint build (../O1-spacecraft-mission-operations/build_ops.py): same trim, fonts, running
heads, equations, figure and table blocks, contents, credits and series page. What differs for a draft:
a type-set cover marked FIRST DRAFT, no ISBNs, no part pages, no operations cards, and the title block that
some drafts carry at the top of 00_front_matter.md is dropped (the build makes the title page).

    python3 build_draft.py S3                 # -> books/S3-…/pdf/Spacecraft_Power_Systems_DRAFT.pdf
    python3 build_draft.py all                # every draft volume
    python3 build_draft.py S3 --html s3.html  # also keep the intermediate HTML
    python3 build_draft.py S3 --print         # hardback interior (bleed, no covers) -> …_DRAFT_print.pdf
"""
from __future__ import annotations

import argparse
import html
import importlib.util
import pathlib
import re
import sys
import time

KIT = pathlib.Path(__file__).resolve().parent
BOOKS = KIT.parent
sys.path.insert(0, str(KIT))
import series as SER  # noqa: E402

DRAFT_CSS = """
.cover.type { background: #fffce9; }
.cover.type .band { position: absolute; top: 0; left: 0; right: 0; height: 1.55in; background: ACCENT; }
.cover.type .band p { position: absolute; left: 0.7in; top: 0.55in; margin: 0; color: #fff;
  font-family: 'Montserrat'; font-weight: 700; font-size: 30pt; letter-spacing: 1pt; }
.cover.type .draftmark { position: absolute; bottom: 1.1in; left: 0.7in; right: 0.7in; text-align: center;
  font-family: 'Montserrat'; font-weight: 600; font-size: 11pt; letter-spacing: 3pt; color: ACCENT; }
.cover.type .draftmark span { display: block; font-weight: 400; letter-spacing: 0; font-size: 9.5pt; color: #444; margin-top: 6pt; }
"""


def load_engine():
    path = BOOKS / "O1-spacecraft-mission-operations" / "build_ops.py"
    spec = importlib.util.spec_from_file_location("build_ops_engine", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def configure(B, vid: str):
    v = SER.volume(vid)
    here = BOOKS / v["folder"]
    title, subtitle = SER.t(v["title"], "en"), SER.t(v["subtitle"], "en")
    B.HERE = here
    B.CHAPTERS = here / "chapters"
    B.BOOK_ID = vid
    B.TITLE, B.SUBTITLE = title, subtitle
    B.EDITION = "First draft for the author’s review"
    B.PUBDATE = {"en": "December 2026", "fr": "décembre 2026"}
    B.PARTS = {"en": {}, "fr": {}}
    B.APPENDIX_A = -1
    B.COVER_DIR = here / "assets" / "cover"
    B.ISBN = {(lg, f): None for lg in ("en", "fr") for f in ("print", "ebook")}
    B.BACK["en"] = [html.escape(SER.t(v["about"], "en")),
                    f"Volume {vid} of the open space book series. This copy is a first draft for the author’s review: "
                    "its numbers come from scripts published with the sources, and its design-review findings about "
                    "EOSAT-1 are open."]
    out = here / "pdf" / f"{v['pdf']['en']}.pdf"

    orig_front = B.front_pages.__wrapped__ if hasattr(B.front_pages, "__wrapped__") else B.front_pages
    accent = v.get("mark", v["accent"])

    def front_pages(lang):
        h = orig_front(lang)
        h = re.sub(r"<p>The operations procedures printed as cards[\s\S]*?</p>", "", h)
        h = h.replace("and every card is regenerated", "is regenerated").replace("Every plotted figure and every card", "Every plotted figure")
        h = h.replace('<div class="cover type">',
                      f'<div class="cover type"><div class="band"><p>{vid}</p></div>', 1)
        h = h.replace('</p></div></div>',
                      '</p></div><div class="draftmark">FIRST DRAFT<span>For the author’s review · December 2026'
                      '</span></div></div>', 1)
        return h
    front_pages.__wrapped__ = orig_front
    B.front_pages = front_pages

    orig_css = B.css.__wrapped__ if hasattr(B.css, "__wrapped__") else B.css

    def css():
        return orig_css() + DRAFT_CSS.replace("ACCENT", accent)
    css.__wrapped__ = orig_css
    B.css = css

    orig_concat = B.concatenate.__wrapped__ if hasattr(B.concatenate, "__wrapped__") else B.concatenate

    def concatenate(lang=None, only=None, extra=None):
        md = orig_concat(lang, only, extra)
        # drop a title block at the head of the front matter: "# <Title>" up to the next H1
        m = re.match(r"\s*# ([^\n]+)\n", md)
        if m and m.group(1).strip().split(":")[0].lower() in title.lower():
            nxt = md.find("\n# ", m.end())
            if nxt > 0:
                md = md[nxt + 1:]
        return md
    concatenate.__wrapped__ = orig_concat
    B.concatenate = concatenate
    return out


def build(vid: str, html_out=None, print_=False) -> pathlib.Path:
    B = load_engine()
    out = configure(B, vid)
    if print_:
        out = out.with_name(out.stem + "_print.pdf")
    B.LANG, B.PRINT, B.INTERIOR, B.ONLY, B.EXTRA = "en", print_, print_, None, []
    B.check_fonts()
    md = B.concatenate("en")
    (B.HERE / "book.md").write_text(md, encoding="utf-8")
    t0 = time.time()
    pdf = B.render(md, out, html_out)
    if print_:
        print(f"  interior padded to {B.pad_to_four(pdf)} pages (multiple of 4)")
    import fix_fonts
    fix_fonts.fix_pdfs([str(pdf)])
    print(f"-> {pdf} ({pdf.stat().st_size / 1e6:.1f} MB, {time.time() - t0:.0f} s)")
    return pdf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vid", help="volume id (e.g. S3) or 'all'")
    ap.add_argument("--html", type=pathlib.Path)
    ap.add_argument("--print", dest="print_", action="store_true", help="hardback interior: 0.125 in bleed, white page, no covers, multiple of 4 pages (-> *_print.pdf)")
    a = ap.parse_args()
    ids = [v["id"] for v in SER.register()["volumes"] if v.get("status") == "draft"] if a.vid == "all" else [a.vid]
    for vid in ids:
        print(f"== {vid}")
        build(vid, a.html, a.print_)


if __name__ == "__main__":
    main()
