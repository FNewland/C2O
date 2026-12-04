#!/usr/bin/env python3
"""
Build D1, *Concurrent Spacecraft Design*, from chapters/*.md (books/D1-concurrent-spacecraft-design).

    python3 build_oer.py                # e-book: covers inside, no bleed -> design/docs/pdf/Concurrent_Spacecraft_Design_OER.pdf
    python3 build_oer.py --print        # print interior: 0.125 in bleed, white page, no covers, multiple of 4 pages
                                        #   -> design/docs/pdf/Concurrent_Spacecraft_Design_OER_print.pdf
    python3 build_oer.py --lang fr      # French edition from fr/chapters/ (-> ..._FR.pdf; with --print ..._FR_print.pdf)
    python3 build_oer.py --html out.html   # also keep the intermediate HTML
The print cover wrap is made by books/kit/cover/make_series_cover.py. ISBNs and the "In this series"
page come from books/series.yaml.

French edition: book chrome (cover, contents, running heads, "Page N sur M")
is French, <html lang="fr"> with hyphens:auto, and every heading id is taken
positionally from the ENGLISH book, so anchors keep their English slugs
(headings are 1:1 between the editions; the build refuses on a count mismatch).

Pipeline: concatenate chapters in numeric order -> render $…$ / $$…$$ math to
SVG with design/docs/_render_math.py (matplotlib mathtext) -> Python-Markdown -> inline
SVG blocks spliced back -> WeasyPrint with a neutral, licence-bearing cover.
No institutional branding. Requires: markdown, weasyprint, matplotlib.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import html
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent          # books/D1-concurrent-spacecraft-design
sys.path.insert(0, str(HERE.parent / "kit"))
import paths as SP                                      # noqa: E402  shared series locations
import series as SER                                    # noqa: E402  books/series.yaml
DOCS = SP.DOCS                                          # design/docs (shared assets, _render_math, pdf/)
BOOK_ID = "D1"
CHAPTERS = HERE / "chapters"
OUT_PDF = DOCS / "pdf" / "Concurrent_Spacecraft_Design_OER.pdf"

TITLE = "Concurrent Spacecraft Design"
SUBTITLE = "An Open Textbook on Mission Design and Concurrent Engineering"
AUTHORS = "Franz Newland"
EDITION = "Open Educational Resource edition 1.0"
LICENCE = "Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0)"

# French edition (--lang fr). English values above are untouched.
FR = {
    "chapters": HERE / "fr" / "chapters",
    "out_pdf": DOCS / "pdf" / "Concurrent_Spacecraft_Design_OER_FR.pdf",
    "combined": HERE / "book.fr.md",
    "title": "Conception concourante d\u2019engins spatiaux",
    "subtitle": "Un manuel ouvert sur la conception de missions et l\u2019ing\u00e9nierie concourante",
    "authors": "Franz Newland",
    "edition": "\u00c9dition REL 1.0 (ressource \u00e9ducative libre)",
    "licence": "Sous licence Creative Commons Attribution 4.0 International (CC BY 4.0)",
    "licence_body": "Vous \u00eates libre de partager et d\u2019adapter cette \u0153uvre \u00e0 toutes fins, y compris "
                    "commerciales, \u00e0 condition d\u2019en cr\u00e9diter l\u2019origine de mani\u00e8re appropri\u00e9e. "
                    "Texte int\u00e9gral de la licence\u202f: https://creativecommons.org/licenses/by/4.0/deed.fr",
    "series": "Manuel ouvert \u00b7 Ing\u00e9nierie des syst\u00e8mes spatiaux",
    "contents": "Table des mati\u00e8res",
    "part_re": r"^# (Partie [IVX]+ \u2014 .*)$",
}
LANG = "en"
PRINT = False          # --print: print interior: 0.125 in bleed, no marks, white page, no covers, multiple of 4 pages
INTERIOR = False       # set with PRINT (kept for the shared CSS/cover switches)
FONT_DIR = SP.FONTS
COVER_DIR = SP.COVER                    # books/kit/cover: cover_en.png / cover_fr.png, AIA logo, barcodes
# ISBN Canada assignments (Nov 2026); barcodes from ../assets/cover/make_barcodes.py
ISBN = {(lg, fmt): SER.isbn(BOOK_ID, lg, fmt) for lg in ("en", "fr") for fmt in ("print", "ebook")}   # from books/series.yaml
PUBDATE = {"en": "January 2027", "fr": "janvier 2027"}
PUBLISHER = {"en": "Published by Franz Newland", "fr": "Publié par Franz Newland"}

CSS = r"""
/* House style shared with "Because we need you" (2025): 6.14 x 9.21 in trim, cream stock,
   Crimson Text body, Montserrat headings, centred running heads, "- n -" folios.
   Fonts are the SIL OFL files bundled in ../assets/fonts (no system fonts needed). */
@font-face { font-family: 'Crimson Text'; src: url(FONTDIR/CrimsonText-Regular.ttf); font-weight: 400; font-style: normal; }
@font-face { font-family: 'Crimson Text'; src: url(FONTDIR/CrimsonText-Italic.ttf); font-weight: 400; font-style: italic; }
@font-face { font-family: 'Crimson Text'; src: url(FONTDIR/CrimsonText-SemiBold.ttf); font-weight: 600; font-style: normal; }
@font-face { font-family: 'Crimson Text'; src: url(FONTDIR/CrimsonText-SemiBoldItalic.ttf); font-weight: 600; font-style: italic; }
@font-face { font-family: 'Crimson Text'; src: url(FONTDIR/CrimsonText-Bold.ttf); font-weight: 700; font-style: normal; }
@font-face { font-family: 'Crimson Text'; src: url(FONTDIR/CrimsonText-BoldItalic.ttf); font-weight: 700; font-style: italic; }
@font-face { font-family: 'DejaVu Sans Mono'; src: url(FONTDIR/DejaVuSansMono.ttf); font-weight: 400; font-style: normal; }
@font-face { font-family: 'DejaVu Sans Mono'; src: url(FONTDIR/DejaVuSansMono-Bold.ttf); font-weight: 700; font-style: normal; }
@font-face { font-family: 'DejaVu Sans Mono'; src: url(FONTDIR/DejaVuSansMono-Oblique.ttf); font-weight: 400; font-style: italic; }
@font-face { font-family: 'DejaVu Serif'; src: url(FONTDIR/DejaVuSerif.ttf); font-weight: 400; font-style: normal; }
@font-face { font-family: 'DejaVu Serif'; src: url(FONTDIR/DejaVuSerif-Bold.ttf); font-weight: 700; font-style: normal; }
@font-face { font-family: 'DejaVu Serif'; src: url(FONTDIR/DejaVuSerif-Italic.ttf); font-weight: 400; font-style: italic; }
@font-face { font-family: 'Montserrat'; src: url(FONTDIR/Montserrat-Regular.ttf); font-weight: 400; font-style: normal; }
@font-face { font-family: 'Montserrat'; src: url(FONTDIR/Montserrat-Italic.ttf); font-weight: 400; font-style: italic; }
@font-face { font-family: 'Montserrat'; src: url(FONTDIR/Montserrat-Medium.ttf); font-weight: 500; font-style: normal; }
@font-face { font-family: 'Montserrat'; src: url(FONTDIR/Montserrat-SemiBold.ttf); font-weight: 600; font-style: normal; }
@font-face { font-family: 'Montserrat'; src: url(FONTDIR/Montserrat-Bold.ttf); font-weight: 700; font-style: normal; }
@font-face { font-family: 'Montserrat'; src: url(FONTDIR/Montserrat-ExtraBold.ttf); font-weight: 800; font-style: normal; }

:root { --ink: #1a1a1a; --grey: #434343; --rule: #b9b29a; --tint: #f4eed2; --paper: #fffce9; }
html, body { font-family: 'Crimson Text', 'DejaVu Serif', serif; }
code, pre, code * { font-family: 'DejaVu Sans Mono', monospace; }

@page {
    size: 6.14in 9.21in;
    margin: 0.95in 0.86in 1.0in 0.86in;
    background: #fffce9;
    BLEED
    @top-center    { content: string(running-chapter); font-family: 'Crimson Text'; font-size: 8.6pt;
                     color: #1a1a1a; vertical-align: bottom; padding-bottom: 14pt; }
    @bottom-center { content: "- " counter(page) " -"; font-family: 'Crimson Text'; font-size: 8.6pt;
                     color: #1a1a1a; vertical-align: top; padding-top: 16pt; }
}
@page :left  { @top-center { content: string(running-title); } }
@page :blank { @top-center { content: none; } }
@page cover  { margin: 0; @top-center { content: none } @bottom-center { content: none } }
@page front  { @top-center { content: none } @bottom-center { content: none } }
@page part   { @top-center { content: none } }
@page :first { @top-center { content: none } }
html { string-set: running-title attr(data-title); }
body { font-size: 10.6pt; line-height: 1.72; color: #1a1a1a; text-align: left; }
h1 { string-set: running-chapter content(); }

/* cover (image when one is supplied, otherwise typographic) */
.cover { page: cover; height: 9.21in; position: relative; page-break-after: always; overflow: hidden; }
.cover img.art { position: absolute; top: 0; left: 0; width: 6.14in; height: 9.21in; margin: 0; max-width: none; }
/* covers fill the page: cancel the body's default 8px margin, which otherwise shows as a white strip */
.cover { margin: -8px -8px 0 -8px; } .backcover { margin-left: -8px; margin-right: -8px; }
COVERBLEED
.cover.type { background: #fffce9; }
.cover.type .t { position: absolute; top: 2.3in; left: 0.7in; right: 0.7in; text-align: center; }

/* title page and credits page, after the reference book */
.titlepage, .credits { page: front; page-break-after: always; }
.titlepage { text-align: center; padding-top: 0.55in; }
.titlepage h1, .cover .t h1 { font-family: 'Montserrat'; font-weight: 700; font-size: 25pt; line-height: 1.12;
       text-transform: uppercase; letter-spacing: 0.3pt; color: #1a1a1a; margin: 0 0 12pt 0; border: none;
       page-break-before: avoid; string-set: none; }
.titlepage .subtitle, .cover .t .subtitle { font-family: 'Montserrat'; font-weight: 400; font-size: 12.5pt;
       line-height: 1.35; color: #555; margin: 0 0 30pt 0; text-align: center; }
.titlepage .by { margin: 0 0 10pt 0; text-align: center; }
.titlepage .author { font-size: 11.5pt; margin: 0 0 4pt 0; text-align: center; }
.titlepage .edition { margin-top: 40pt; font-size: 9.5pt; color: #434343; text-align: center; }
.credits { padding-top: 0.2in; }
.credits p { font-style: italic; color: #434343; font-size: 9.2pt; line-height: 1.6; margin: 0 0 9pt 0; text-align: left; }
.credits p.lic { font-style: normal; font-weight: 600; color: #1a1a1a; }
.credits .aia { display: flex; align-items: center; gap: 10pt; margin: 4pt 0 10pt 0; }
.credits .aia img { width: 0.55in; height: auto; margin: 0; display: inline-block; flex: none; }
.credits .aia p { margin: 0; font-size: 8.4pt; }
.credits p.isbn { font-style: normal; color: #1a1a1a; font-size: 8.8pt; line-height: 1.45; }
.credits p.isbn .t { font-style: italic; color: #434343; }
@page back { margin: 0; @top-center { content: none } @bottom-center { content: none } }
.backcover { page: back; page-break-before: left; height: 9.21in; position: relative; }
.backcover .inner { position: absolute; top: 0.95in; left: 0.86in; right: 0.86in; }
.backcover .tag { font-family: 'Montserrat'; font-weight: 600; font-size: 7.5pt; letter-spacing: 0.8pt;
                  color: #c55a11; margin: 0 0 6pt 0; }
.backcover h1 { font-family: 'Montserrat'; font-weight: 700; font-size: 15pt; margin: 0 0 14pt 0;
                page-break-before: avoid; string-set: none; }
.backcover .inner p { font-size: 10.4pt; line-height: 1.6; margin: 0 0 9pt 0; }
.backcover .foot { position: absolute; left: 0.86in; right: 0.86in; bottom: 0.7in; }
.backcover .foot p { font-family: 'Montserrat'; font-size: 8.5pt; line-height: 1.5; color: #434343; margin: 0;
                     position: absolute; left: 0; bottom: 0.05in; }
.backcover img.ean { position: absolute; right: 0; bottom: 0; width: 1.48in; height: auto; margin: 0;
                     background: #ffffff; padding: 0.06in; }

/* contents */
.toc { page: front; page-break-after: always; }
.toc h1 { font-family: 'Montserrat'; font-weight: 600; font-size: 13pt; margin: 0 0 14pt 0;
          page-break-before: avoid; string-set: none; }
.toc ul { list-style: none; padding-left: 0; margin: 0; }
.toc li { margin: 0; line-height: 1.5; font-size: 9.6pt; }
.toc li.l1 { font-weight: 700; margin-top: 4pt; }
.toc li.l1.part { font-family: 'Montserrat'; font-weight: 600; font-size: 8.4pt; text-transform: uppercase;
                  letter-spacing: 0.6pt; margin-top: 12pt; color: #434343; }
.toc li.l2 { padding-left: 14pt; font-weight: 400; }
.toc li { position: relative; padding-right: 26pt; }
.toc a { text-decoration: none; color: inherit; }
.toc a::after { content: target-counter(attr(href), page); position: absolute; right: 0; bottom: 0; }

/* headings */
h1 { font-family: 'Montserrat'; font-weight: 600; font-size: 14.5pt; line-height: 1.3; color: #1a1a1a;
     margin: 0 0 16pt 0; page-break-after: avoid; }
body > h1 { page-break-before: always; }
.toc h1, .cover h1, .titlepage h1 { page-break-before: avoid; }
h1.part { page: part; font-family: 'Montserrat'; font-weight: 700; font-size: 20pt; text-transform: uppercase;
          letter-spacing: 0.4pt; line-height: 1.25; text-align: center; margin-top: 2.6in;
          page-break-before: right; page-break-after: always; }
h2 { font-family: 'Montserrat'; font-weight: 400; font-size: 11.6pt; line-height: 1.35; color: #1a1a1a;
     margin: 20pt 0 6pt 0; page-break-after: avoid; }
h3 { font-family: 'Crimson Text'; font-style: italic; font-weight: 400; font-size: 11.6pt; color: #434343;
     margin: 15pt 0 4pt 0; page-break-after: avoid; }
h4 { font-family: 'Crimson Text'; font-weight: 600; font-size: 10.6pt; color: #1a1a1a; margin: 11pt 0 2pt 0;
     page-break-after: avoid; }

p { margin: 0 0 8.5pt 0; text-align: left; orphans: 3; widows: 3; }
p, li, blockquote, a { overflow-wrap: break-word; }
strong { font-weight: 700; }
em { color: inherit; }
a { color: inherit; text-decoration: none; }
/* boxed material (background, key equations, worked examples): indented, quiet rule */
blockquote { margin: 10pt 0 12pt 10pt; padding: 2pt 0 2pt 12pt; border-left: 1.2pt solid #b9b29a;
             line-height: 1.55; }
blockquote p { margin: 0 0 6pt 0; }
ul { list-style: disc; } ol, ul { margin: 0 0 8.5pt 0; padding-left: 20pt; }
li { margin: 2pt 0; }
li::marker { color: #1a1a1a; }

/* tables: book-style rules, no vertical lines */
table { border-collapse: collapse; width: 100%; margin: 8pt 0 13pt 0; font-size: 8.7pt; line-height: 1.3;
        page-break-inside: auto; border-top: 0.9pt solid #1a1a1a; border-bottom: 0.9pt solid #1a1a1a; }
th, td { border: none; border-bottom: 0.35pt solid #cfc8ad; padding: 2.6pt 4pt; vertical-align: top; text-align: left; }
th { font-family: 'Montserrat'; font-weight: 600; font-size: 7.4pt; letter-spacing: 0.15pt;
     border-bottom: 0.6pt solid #1a1a1a; background: transparent; }
td, th { overflow-wrap: anywhere; hyphens: auto; }
td:first-child, th:first-child { overflow-wrap: break-word; hyphens: manual; }
table.wide { font-size: 7.8pt; } table.wide th { font-size: 6.9pt; }
table.wide th, table.wide td { padding: 2.2pt 2.6pt; }
table.xwide { font-size: 7.3pt; } table.xwide th { font-size: 6.6pt; }
table.xwide td { overflow-wrap: anywhere; }
tr { page-break-inside: avoid; }

code { font-size: 8.3pt; background: #f4eed2; padding: 0 2pt; }
pre { font-size: 7.9pt; line-height: 1.4; background: #f4eed2; padding: 7pt 9pt; white-space: pre-wrap;
      page-break-inside: avoid; }
pre code { background: none; padding: 0; }

/* figures and captions */
img { max-width: 100%; height: auto; display: block; margin: 12pt auto 5pt auto; page-break-inside: avoid;
      page-break-after: avoid; }
p.figcap { font-size: 9.2pt; line-height: 1.5; color: #434343; margin: 0 0 13pt 0; }
p.figcap strong { font-family: 'Montserrat'; font-weight: 600; font-size: 8pt; color: #1a1a1a; }
img.math-display { margin: 6pt auto; page-break-after: auto; }
img.math-inline { display: inline; vertical-align: middle; margin: 0 1pt; }
.inline-svg { text-align: center; margin: 12pt 0 5pt 0; page-break-inside: avoid; page-break-after: avoid; }
.inline-svg svg { max-width: 100%; height: auto; }
.inline-svg svg text { font-family: 'Montserrat', sans-serif; }
hr { border: none; border-top: 0.5pt solid #b9b29a; width: 30%; margin: 16pt auto; }
"""


def check_fonts() -> None:
    """Refuse to build unless every bundled font file named in the CSS is present (no system fonts are used)."""
    need = ["CrimsonText-Regular.ttf", "Montserrat-Regular.ttf", "DejaVuSansMono.ttf", "DejaVuSerif.ttf"]
    missing = [f for f in need if not (FONT_DIR / f).is_file()]
    if missing:
        sys.exit(f"bundled fonts missing from {FONT_DIR}: {', '.join(missing)}")


def chapter_files(lang: str | None = None) -> list[pathlib.Path]:
    d = FR["chapters"] if (lang or LANG) == "fr" else CHAPTERS
    return sorted(p for p in d.glob("*.md") if p.name[:2].isdigit())


_LIST_RE = re.compile(r"^(>\s*)?([-*]|\d+\.)\s+\S")
_CODE_FENCE_RE = re.compile(r"^>\s*```")


def _normalise_lists(txt: str) -> str:
    """Python-Markdown needs a blank line before a list that follows a
    paragraph (otherwise the items run on as prose), and it does not parse
    fenced code inside a blockquote. Insert the blank line, and turn
    "> ```" fences into blockquote-indented code blocks."""
    out: list[str] = []
    in_bq_fence = False
    for line in txt.split("\n"):
        if _CODE_FENCE_RE.match(line):
            in_bq_fence = not in_bq_fence
            if in_bq_fence:
                out.append(">")
            continue
        if in_bq_fence:
            content = line[2:] if line.startswith("> ") else line[1:] if line.startswith(">") else line
            out.append(">     " + content)
            continue
        # nested items indented 2-3 spaces are lazy continuations to Python-Markdown; it needs 4
        line = re.sub(r"^(>?) {2,3}(?=([-*]|\d+\.)\s)", r"\1    ", line)
        m = _LIST_RE.match(line)
        if m and out:
            prev = out[-1]
            prev_body = prev[1:].strip() if prev.startswith(">") else prev.strip()
            prev_is_item = bool(_LIST_RE.match(prev)) or prev.startswith(("  ", "\t", ">  "))
            if prev_body and not prev_is_item and not prev.lstrip().startswith("|"):
                out.append(">" if (prev.startswith(">") and m.group(1)) else "")
        out.append(line)
    return "\n".join(out)


def concatenate(lang: str | None = None) -> str:
    parts = []
    for p in chapter_files(lang):
        txt = p.read_text(encoding="utf-8")
        txt = re.sub(r"^---\s*\n.*?\n---\s*\n", "", txt, count=1, flags=re.S)  # strip YAML
        parts.append(_normalise_lists(txt).rstrip() + "\n")
    return "\n\n".join(parts)


def build_toc(md_text: str) -> str:
    items = []
    for line in md_text.splitlines():
        m = re.match(r"^(#{1,2})\s+(.*)$", line)
        if not m:
            continue
        level, text = len(m.group(1)), m.group(2).strip()
        if level == 2 and not re.match(r"^\d+\.\d+ ", text):
            continue  # only numbered sections at level 2
        # use Python-Markdown's own slugify so TOC hrefs hit the ids the toc
        # extension generates ("1.1 What…" -> "11-what", not "1-1-what")
        from markdown.extensions.toc import slugify
        slug = slugify(text, "-")
        items.append((level, text, slug))
    def _cls(lvl, text):
        return f"l{lvl} part" if lvl == 1 and re.match(r"^(Part|Partie) [IVX]+", text) else f"l{lvl}"
    lis = "".join(
        f'<li class="{_cls(lvl, text)}"><a href="#{slug}">{html.escape(text)}</a></li>'
        for lvl, text, slug in items
    )
    return f'<div class="toc"><h1>Table of contents</h1><ul>{lis}</ul></div>'


def md_to_body(md_text: str, part_re: str = r"^# (Part [IVX]+ — .*)$") -> str:
    import markdown

    # 2. stash inline SVG blocks
    svgs: list[str] = []
    def _stash(m):
        svgs.append(m.group(0))
        return f"\n\nSVG_PLACEHOLDER_{len(svgs)-1}\n\n"
    md_text = re.sub(r"<svg[\s\S]*?</svg>", _stash, md_text, flags=re.I)

    # Part headings get a class so they render as part-title pages
    md_text = re.sub(part_re, r"# \1 {: .part }", md_text, flags=re.M)

    body = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "toc", "attr_list", "sane_lists", "md_in_html"],
        extension_configs={"toc": {"anchorlink": False, "toc_depth": "1-3"}},
    )
    for i, svg in enumerate(svgs):
        body = body.replace(f"<p>SVG_PLACEHOLDER_{i}</p>", f'<div class="inline-svg">{svg}</div>')

    # tag tables with many columns so the CSS can shrink them to the page width
    def _tag_wide(m):
        ncols = len(re.findall(r"<th\b", m.group(0).split("</tr>")[0]))
        cls = "wide xwide" if ncols >= 7 else "wide" if ncols >= 5 else None  # 6.14 in page: ~112 mm measure
        return m.group(0).replace("<table>", f'<table class="{cls}">', 1) if cls else m.group(0)
    body = re.sub(r"<table>[\s\S]*?</table>", _tag_wide, body)
    # figure / table captions ("**Figure 9.4** — …", "**Tableau 3.1** — …") get the caption style
    body = re.sub(r'<p><strong>((?:Figure|Table|Tableau)\s+[A-Z]?[\d.]+[a-z]?)</strong>',
                  r'<p class="figcap"><strong>\1</strong>', body)
    return body


def render(md_path: pathlib.Path, html_out: pathlib.Path | None) -> pathlib.Path:
    if LANG == "fr":
        return render_fr(md_path, html_out)
    from weasyprint import HTML

    # 1. math -> SVG via the existing renderer (writes <stem>.math.md)
    prepped = md_path.with_suffix(".math.md")
    subprocess.run([sys.executable, str(DOCS / "_render_math.py"), str(md_path), str(prepped)],
                   check=True)
    md_text = prepped.read_text(encoding="utf-8")
    body = md_to_body(md_text)

    toc = build_toc(prepped.read_text(encoding="utf-8"))
    cover = front_pages("en")
    doc = f"""<!doctype html><html lang="en" data-title="{html.escape(TITLE)}"><head><meta charset="utf-8">
<style>{css()}</style></head><body>{cover}{toc}{body}{back_cover("en")}</body></html>"""
    if html_out:
        html_out.write_text(doc, encoding="utf-8")

    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    import a11y_html
    doc = a11y_html.fill(doc, TITLE, "en")
    HTML(string=doc, base_url=SP.LEGACY_BASE).write_pdf(OUT_PDF, pdf_tags=True)
    try:
        prepped.unlink(missing_ok=True)
    except OSError:
        pass  # intermediate file; harmless if it cannot be removed
    return OUT_PDF


def front_pages(lang: str) -> str:
    """Cover (art if supplied), title page and credits page, after the reference book."""
    fr = lang == "fr"
    title, subtitle = (FR["title"], FR["subtitle"]) if fr else (TITLE, SUBTITLE)
    edition = FR["edition"] if fr else EDITION
    licence = FR["licence"] if fr else LICENCE
    lic_body = FR["licence_body"] if fr else (
        "You are free to share and adapt this work for any purpose, including commercially, provided you "
        "give appropriate credit, provide a link to the licence and indicate if changes were made. "
        "Full licence text: https://creativecommons.org/licenses/by/4.0/")
    art = COVER_DIR / (f"cover_{lang}_bleed.png" if PRINT else f"cover_{lang}.png")
    if PRINT and not art.is_file():
        art = COVER_DIR / f"cover_{lang}.png"
    panel = HERE / "cover" / f"series_front_{lang}.png"   # series e-book panel (make_series_cover.py --panels)
    if not PRINT and panel.is_file():
        art = panel
    if art.is_file():
        cover = f'<div class="cover"><img class="art" src="{art.as_uri()}" alt=""></div>'
    else:
        cover = (f'<div class="cover type"><div class="t"><h1>{html.escape(title)}</h1>'
                 f'<p class="subtitle">{html.escape(subtitle)}</p></div></div>')
    if INTERIOR:
        cover = ''
    by, authors = (("par", ["Franz Newland"]) if fr else ("by", ["Franz Newland"]))
    today = PUBDATE[lang]
    titlepage = (f'<div class="titlepage"><h1>{html.escape(title)}</h1>'
                 f'<p class="subtitle">{html.escape(subtitle)}</p><p class="by">{by}</p>'
                 + "".join(f'<p class="author">{html.escape(a)}</p>' for a in authors)
                 + f'<p class="edition">{html.escape(edition)} · {today}</p></div>')
    if fr:
        notes = ["Ce manuel est une ressource éducative libre. Les normes, manuels et articles cités restent la "
                 "propriété de leurs éditeurs ; les produits nommés dans les exemples sont représentatifs et ne "
                 "constituent pas une recommandation.",
                 "Rédigé par Franz Newland avec l’assistance de l’IA générative (Claude, d’Anthropic), qui est un "
                 "outil et non un auteur ; son rôle est décrit dans la « Déclaration — IA générative » en fin d’ouvrage. Chaque figure tracée est régénérée par un script publié avec les sources.",
                 "Composé en Crimson Text et Montserrat (SIL Open Font License)."]
    else:
        notes = ["This textbook is an open educational resource. Standards, handbooks and papers cited remain the "
                 "property of their publishers; products named in worked examples are representative and are not "
                 "endorsements.",
                 "Written by Franz Newland with the assistance of generative AI (Anthropic’s Claude), which is a tool, "
                 "not an author; what it did is set out in the Acknowledgement of generative AI in the back matter. Every plotted figure is regenerated by a script published with the sources.",
                 "Set in Crimson Text and Montserrat (SIL Open Font License)."]
    logo = COVER_DIR / "aia_logo.png"
    if fr:
        ai_note = ("Logo AIA (IA assistée) : « Logos for transparent use of artificial intelligence » © 2023 "
                   "Martine Peters, sous licence CC BY-NC-SA 4.0 ; le logo est régi par sa propre licence, "
                   "distincte de celle de ce manuel.")
    else:
        ai_note = ("AIA (AI-aided) logo: “Logos for transparent use of artificial intelligence” © 2023 by "
                   "Martine Peters, licensed under CC BY-NC-SA 4.0; the logo is governed by its own licence, "
                   "separate from the licence of this book.")
    logo_html = (f'<div class="aia"><img src="{logo.as_uri()}" alt="AIA"><p>{html.escape(ai_note)}</p></div>'
                 if logo.is_file() else "")
    this = ISBN[(lang, "print" if PRINT else "ebook")]
    thanks = ("L’auteur remercie Roberto Callarotti Gioia, qui a lu une première version de ce manuel "
              "et formulé de précieux commentaires. Il remercie également ses collègues de l’École de conception et "
              "d’innovation pédagogique en génie de l’Université d’Ottawa, un groupe formidable qui soutient ce type de "
              "travail." if fr else
              "The author thanks Roberto Callarotti Gioia, who read an early version of this book and "
              "provided valuable feedback. He also thanks his colleagues in the School of Engineering Design and "
              "Teaching Innovation at the University of Ottawa, for being the amazing group it is and for supporting "
              "this kind of work.")
    isbn_lines = []
    for ttl, parts in SER.isbn_rows(BOOK_ID, lang, lang, "print" if PRINT else "ebook"):
        isbn_lines.append(f'<p class="isbn"><span class="t">{html.escape(ttl)}</span><br>'
                          + "<br>".join(html.escape(x) for x in parts) + "</p>")
    credits = ('<div class="credits">' + f'<p class="lic">{html.escape(licence)}</p><p>{html.escape(lic_body)}</p>'
               + f'<p class="thanks">{html.escape(thanks)}</p>'
               + "".join(f"<p>{html.escape(n)}</p>" for n in notes)
               + logo_html
               + "".join(isbn_lines)
               + f'<p>{html.escape(PUBLISHER[lang])} · {html.escape(edition)} · {today}</p></div>')
    return cover + titlepage + credits + SER.series_html(BOOK_ID, lang)


BACK = {
    "en": [
        "How does a team take a space mission from a one-line need to a design that passes review? "
        "<em>Concurrent Spacecraft Design</em> answers by working the way a concurrent design facility works: orbit, power, "
        "attitude control, communications, structure, operations, cost and regulation are sized together, from a "
        "single shared design, by engineers who each own one position at the table.",
        "Two running examples carry the method through every chapter — a 3U Earth-observation CubeSat and a 1U "
        "technology demonstrator — from mission need and requirements through subsystem sizing, verification, risk, "
        "cost and design review, to the ground segment and a full mission rehearsal, run as a walk-through of the design. Their budgets do "
        "not all close on the first pass; showing what the next iteration must resolve is part of the lesson.",
        "Grounded in ECSS, NASA and CCSDS practice and set in the Canadian regulatory context, the book adds a "
        "briefing for each of sixteen engineering positions and derives every equation from first principles. "
        "Every figure is generated by a published script. Free to read, share and adapt under CC BY 4.0, in "
        "English and French.",
    ],
    "fr": [
        "Comment une équipe fait-elle passer une mission spatiale d’un besoin exprimé en une ligne à une conception "
        "qui réussit sa revue&#8239;? <em>Conception concourante d’engins spatiaux</em> répond en travaillant comme une "
        "installation de conception concourante&#8239;: orbite, énergie, contrôle d’attitude, télécommunications, "
        "structure, opérations, coût et réglementation sont dimensionnés ensemble, à partir d’une même définition "
        "partagée, par des ingénieurs qui occupent chacun un poste autour de la table.",
        "Deux exemples suivis portent la méthode d’un chapitre à l’autre — un CubeSat 3U d’observation de la Terre et "
        "un démonstrateur technologique 1U — du besoin de mission et des exigences au dimensionnement des "
        "sous-systèmes, à la vérification, aux risques, aux coûts et à la revue de conception, puis au segment sol "
        "et à une répétition complète de la mission, menée comme un parcours de la conception. Leurs bilans ne bouclent pas tous du premier "
        "coup&#8239;; montrer ce que l’itération suivante doit résoudre fait partie de la leçon.",
        "Ancré dans les pratiques de l’ECSS, de la NASA et du CCSDS et dans le cadre réglementaire canadien, le manuel "
        "comprend une fiche pour chacun des seize postes d’ingénierie et démontre chaque équation à partir des "
        "premiers principes. Chaque figure est générée par un script publié. Libre de lecture, de partage et "
        "d’adaptation sous licence CC BY 4.0, en français et en anglais.",
    ],
}


def back_cover(lang: str) -> str:
    """Back cover: description, licence line and the EAN-13 barcode of this copy's ISBN."""
    if INTERIOR:
        return ""
    panel = HERE / "cover" / f"series_back_{lang}.png"    # series e-book panel (make_series_cover.py --panels)
    if panel.is_file():
        return f'<div class="backcover"><img class="art" src="{panel.as_uri()}" alt=""></div>'
    fr = lang == "fr"
    title = FR["title"] if fr else TITLE
    num = ISBN[(lang, "print" if PRINT else "ebook")]
    bc = COVER_DIR / f"isbn_{num.replace('-', '')}.svg"
    tag = "MANUEL LIBRE · CC BY 4.0" if fr else "OPEN TEXTBOOK · CC BY 4.0"
    body = "".join(f"<p>{t}</p>" for t in BACK[lang])
    code = f'<img class="ean" src="{bc.as_uri()}" alt="ISBN {num}">' if bc.is_file() else f"<p>ISBN {num}</p>"
    return (f'<div class="backcover"><div class="inner"><p class="tag">{tag}</p>'
            f'<h1>{html.escape(title)}</h1>{body}</div>'
            f'<div class="foot"><p>{html.escape(PUBLISHER[lang])}<br>{html.escape(PUBDATE[lang])}</p>{code}</div></div>')


def css() -> str:
    bleed = ("bleed: 0.125in;" if INTERIOR else "bleed: 0.125in; marks: crop;") if PRINT else ""
    coverbleed = (".cover, .backcover { overflow: visible; }\n"
                  ".cover img.art { top: -0.125in; left: -0.125in; width: 6.39in; height: 9.46in; }") if PRINT else ""
    out = (CSS + SER.SERIES_CSS).replace("FONTDIR", FONT_DIR.as_uri()).replace("COVERBLEED", coverbleed).replace("BLEED", bleed)
    if INTERIOR:                      # white stock: no cream fill on the pages
        out = out.replace("#fffce9", "#ffffff")
    return out


FR_CSS_EXTRA = r"""
p, li, td, blockquote { hyphens: auto; }
h1, h2, h3, h4, th, code, pre, .cover *, .titlepage * { hyphens: manual; }
"""


def _toc_from_html(body: str, title: str) -> str:
    """Contents list built from the rendered headings (French text, English ids)."""
    items = []
    for m in re.finditer(r'<h([12])\b[^>]*\sid="([^"]*)"[^>]*>([\s\S]*?)</h\1>', body):
        lvl, hid, inner = int(m.group(1)), m.group(2), m.group(3)
        inner = re.sub(r'<img[^>]*alt="([^"]*)"[^>]*>', r"\1", inner)
        text = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        if lvl == 2 and not re.match(r"^\d+\.\d+ ", text):
            continue
        cls = f"l{lvl} part" if lvl == 1 and re.match(r"^(Part|Partie) [IVX]+", text) else f"l{lvl}"
        items.append(f'<li class="{cls}"><a href="#{hid}">{html.escape(text)}</a></li>')
    return f'<div class="toc"><h1>{html.escape(title)}</h1><ul>{"".join(items)}</ul></div>'


def _prefer_fr_figures(body: str) -> str:
    """Point every <img src="…/fig_x.png|svg"> at fig_x_fr.png|svg when that French
    figure exists (built by docs/assets/figures/make_all.py); otherwise keep the English."""
    swapped, kept = [], []

    def _swap(m):
        src = m.group(2)
        p = pathlib.Path(src)
        if p.stem.endswith("_fr") or p.suffix.lower() not in (".png", ".svg"):
            return m.group(0)
        fr = p.with_name(f"{p.stem}_fr{p.suffix}")
        if (HERE / fr).is_file():
            swapped.append(p.name)
            return f"{m.group(1)}{fr.as_posix()}{m.group(3)}"
        if p.name.startswith("fig_"):
            kept.append(p.name)
        return m.group(0)

    body = re.sub(r'(<img\b[^>]*\bsrc=")([^"]+)(")', _swap, body)
    print(f"  figures: {len(swapped)} French, {len(kept)} English fallback"
          + (f" ({', '.join(sorted(set(kept)))})" if kept else ""))
    return body


def render_fr(md_path: pathlib.Path, html_out: pathlib.Path | None) -> pathlib.Path:
    from weasyprint import HTML
    sys.path.insert(0, str(DOCS))
    from _render_math import transform
    from _i18n_build import heading_ids, remap_heading_ids, broken_links

    # English heading ids, rendered through the identical pipeline
    en_body = md_to_body(transform(concatenate("en"))[0])
    fr_body = md_to_body(transform(md_path.read_text(encoding="utf-8"))[0], part_re=FR["part_re"])
    fr_body = remap_heading_ids(fr_body, heading_ids(en_body), "OER FR")
    fr_body = _prefer_fr_figures(fr_body)
    toc = _toc_from_html(fr_body, FR["contents"])
    cover = front_pages("fr")
    doc = f"""<!doctype html><html lang="fr" data-title="{html.escape(FR["title"])}"><head><meta charset="utf-8">
<style>{css()}{FR_CSS_EXTRA}</style></head><body>{cover}{toc}{fr_body}{back_cover("fr")}</body></html>"""
    bad = broken_links(doc)
    n_links = len(re.findall(r'href="#', doc))
    print(f"  internal links: {n_links}, unresolved: {len(bad)}"
          + (f" e.g. {bad[:5]}" if bad else ""))
    if html_out:
        html_out.write_text(doc, encoding="utf-8")
    out = FR["out_pdf"]
    out.parent.mkdir(parents=True, exist_ok=True)
    import a11y_html
    doc = a11y_html.fill(doc, SER.t(SER.volume(BOOK_ID)["title"], "fr"), "fr")
    HTML(string=doc, base_url=SP.LEGACY_BASE).write_pdf(out, pdf_tags=True)
    md_path.unlink(missing_ok=True)   # intermediate only; the English book.md stays as before
    return out



def pad_to_four(pdf: pathlib.Path) -> int:
    """Append blank pages (same boxes) so the page count is a multiple of 4, as bound books are printed."""
    from pypdf import PdfReader, PdfWriter
    r = PdfReader(str(pdf))
    n = len(r.pages)
    add = (-n) % 4
    if add:
        w = PdfWriter(clone_from=r)
        last = r.pages[-1]
        for _ in range(add):
            pg = w.add_blank_page(width=float(last.mediabox.width), height=float(last.mediabox.height))
            pg.mediabox = last.mediabox
            pg.cropbox = last.cropbox
            pg.bleedbox = last.bleedbox
            pg.trimbox = last.trimbox
        with open(pdf, "wb") as f:
            w.write(f)
    return n + add

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", type=pathlib.Path, help="also write the intermediate HTML here")
    ap.add_argument("--lang", choices=("en", "fr"), default="en", help="edition to build (default en)")
    ap.add_argument("--print", dest="print_", action="store_true",
                    help="print interior: 0.125 in bleed on every page, no crop marks, white page, no front or "
                         "back cover (the case wrap is separate), padded to a multiple of 4 (-> *_print.pdf)")
    ap.add_argument("--interior", dest="print_", action="store_true", help="same as --print (old name)")
    args = ap.parse_args()
    global LANG, PRINT, INTERIOR, OUT_PDF
    LANG = args.lang
    PRINT = INTERIOR = args.print_
    if PRINT:
        sfx = "_print.pdf"
        OUT_PDF = OUT_PDF.with_name(OUT_PDF.stem + sfx)
        FR["out_pdf"] = FR["out_pdf"].with_name(FR["out_pdf"].stem + sfx)
    check_fonts()
    combined = FR["combined"] if LANG == "fr" else HERE / "book.md"
    combined.write_text(concatenate(), encoding="utf-8")
    out = render(combined, args.html)
    if INTERIOR:
        print(f"  interior padded to {pad_to_four(out)} pages (multiple of 4)")
    import fix_fonts                                   # books/kit: font flags Acrobat rejects; title, language, tab order
    fix_fonts.fix_pdfs([str(out)])
    print(f"-> {out} ({out.stat().st_size/1e6:.1f} MB)")


if __name__ == "__main__":
    main()
