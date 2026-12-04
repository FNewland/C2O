#!/usr/bin/env python3
"""
Build O1, *Spacecraft Mission Operations*, from chapters/*.md (books/O1-spacecraft-mission-operations).
Fork of ../D1-concurrent-spacecraft-design/build_oer.py: same trim, fonts, running heads, folios,
front matter, credits, AIA statement, back cover, --print and --lang fr, plus an operations-card renderer.

    python3 build_ops.py                                  # e-book -> design/docs/pdf/Spacecraft_Mission_Operations.pdf
    python3 build_ops.py --html out.html                  # also keep the intermediate HTML
    python3 build_ops.py --lang fr                        # French edition from fr/chapters/
    python3 build_ops.py --print                          # print interior: 0.125 in bleed, white page, no covers,
                                                          #   multiple of 4 pages (-> ..._print.pdf)
    python3 build_ops.py --only 00,20 --extra review/T1_scratch/50_card_test.md --out review/T1_test.pdf
                                                          # partial build (test pages)

Cards. A line `{{card LEOP-001}}` (or `{{card CTG-012 quick}}`, formats spread |
page | quick) in a chapter is replaced by the card cards/<ID>.yaml rendered in the
layout of prototype/card_proto.html (schema: cards/SCHEMA.md). A spread opens on
a verso; quick cards are half a page, two to a page, never split. `{{card-key}}`
prints the family key table; Appendix A's card catalogue is generated from
cards/*.yaml and appended to the Appendix A chapter (or placed at
`{{card-catalogue}}`). After rendering, the build checks every card's pages and
prints a card report (spread start page, overflow, quick-card fit). A spread that does not fit is
fitted by rule, never by cutting text (ruling 27): first its console-notes lines go, then the tight style is used
(see render()). `next_card: {id: RETURN}` prints "RETURN → interrupted card" (ruling 26).

Part pages are inserted by the build before chapters 1, 4, 12, 17 and Appendix A
(table PARTS), so chapter files never carry part headings.
"""
from __future__ import annotations

import argparse
import html
import pathlib
import re
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent          # books/O1-spacecraft-mission-operations
sys.path.insert(0, str(HERE.parent / "kit"))
import paths as SP                                      # noqa: E402  shared series locations
import series as SER                                    # noqa: E402  books/series.yaml
DOCS = SP.DOCS                                          # design/docs (fonts, _render_math, pdf/)
BOOK_ID = "O1"
CHAPTERS = HERE / "chapters"
CARDS = HERE / "cards"
OUT_PDF = DOCS / "pdf" / "Spacecraft_Mission_Operations.pdf"

TITLE = "Spacecraft Mission Operations"
SUBTITLE = "An Open Textbook on Flying a Small Satellite"
AUTHORS = "Franz Newland"
EDITION = "Open Educational Resource edition 1.0"
LICENCE = "Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0)"

FR = {
    "chapters": HERE / "fr" / "chapters",
    "out_pdf": DOCS / "pdf" / "Spacecraft_Mission_Operations_FR.pdf",
    "combined": HERE / "book.fr.md",
    "title": "Exploitation des missions spatiales",
    "subtitle": "Un manuel ouvert sur la conduite d’un petit satellite",
    "authors": "Franz Newland",
    "edition": "Édition REL 1.0 (ressource éducative libre)",
    "licence": "Sous licence Creative Commons Attribution 4.0 International (CC BY 4.0)",
    "licence_body": "Vous êtes libre de partager et d’adapter cette œuvre à toutes fins, y compris "
                    "commerciales, à condition d’en créditer l’origine de manière appropriée, de fournir un lien vers la "
                    "licence et d’indiquer si des modifications ont été apportées. "
                    "Texte intégral de la licence : https://creativecommons.org/licenses/by/4.0/deed.fr",
    "contents": "Table des matières",
    "part_re": r"^# (Partie [IVX]+ — .*)$",
}
LANG = "en"
PRINT = False      # --print: print interior: 0.125 in bleed, no marks, white page, no covers, multiple of 4 pages
INTERIOR = False   # set with PRINT
FONT_DIR = SP.FONTS
COVER_DIR = HERE / "assets" / "cover"           # Book 2 cover art (cover_en.png …) when it exists
SHARED_COVER_DIR = SP.COVER                     # books/kit/cover: AIA logo, barcodes
# ISBNs not yet assigned (Nov 2026). Replace the None values with the numbers from ISBN Canada and add
# barcodes (../assets/cover/make_barcodes.py) to COVER_DIR as isbn_<13 digits>.svg.
ISBN = {(lg, fmt): SER.isbn(BOOK_ID, lg, fmt) for lg in ("en", "fr") for fmt in ("print", "ebook")}   # books/series.yaml (pending)
ISBN_TBA = {"en": "ISBN to be assigned", "fr": "ISBN à attribuer"}
PUBDATE = {"en": "January 2027", "fr": "janvier 2027"}
PUBLISHER = {"en": "Published by Franz Newland", "fr": "Publié par Franz Newland"}

# The "In this series" page comes from books/series.yaml (books/kit/series.py).

# Part pages, inserted before the chapter file whose number is the key
PARTS = {
    "en": {1: "Part I — Foundations",
           4: "Part II — The mission operations centre and its tools",
           12: "Part III — Operations phases and their cards",
           17: "Part IV — Anomalies, contingencies and emergencies",
           20: "Part V — Reference"},
    "fr": {1: "Partie I — Fondements",
           4: "Partie II — Le centre de contrôle des opérations et ses outils",
           12: "Partie III — Les phases d’exploitation et leurs fiches",
           17: "Partie IV — Anomalies, contingences et urgences",
           20: "Partie V — Référence"},
}
APPENDIX_A = 20     # chapter number of Appendix A (card catalogue)

CSS = r"""
/* House style shared with Book 1 (Concurrent Spacecraft Design): 6.14 x 9.21 in trim, cream stock,
   Crimson Text body, Montserrat headings, centred running heads, "- n -" folios. */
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
@page :blank { @top-center { content: "Notes"; font-family: 'Montserrat'; font-weight: 600; font-size: 7.4pt; letter-spacing: 0.6pt; text-transform: uppercase; color: #434343; }
  background: #fffce9 url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22442.08%22%20height%3D%22663.12%22%20viewBox%3D%220%200%20442.08%20663.12%22%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22100.8%22%20x2%3D%22380.2%22%20y2%3D%22100.8%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22123.8%22%20x2%3D%22380.2%22%20y2%3D%22123.8%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22146.9%22%20x2%3D%22380.2%22%20y2%3D%22146.9%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22169.9%22%20x2%3D%22380.2%22%20y2%3D%22169.9%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22193.0%22%20x2%3D%22380.2%22%20y2%3D%22193.0%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22216.0%22%20x2%3D%22380.2%22%20y2%3D%22216.0%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22239.0%22%20x2%3D%22380.2%22%20y2%3D%22239.0%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22262.1%22%20x2%3D%22380.2%22%20y2%3D%22262.1%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22285.1%22%20x2%3D%22380.2%22%20y2%3D%22285.1%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22308.2%22%20x2%3D%22380.2%22%20y2%3D%22308.2%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22331.2%22%20x2%3D%22380.2%22%20y2%3D%22331.2%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22354.2%22%20x2%3D%22380.2%22%20y2%3D%22354.2%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22377.3%22%20x2%3D%22380.2%22%20y2%3D%22377.3%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22400.3%22%20x2%3D%22380.2%22%20y2%3D%22400.3%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22423.4%22%20x2%3D%22380.2%22%20y2%3D%22423.4%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22446.4%22%20x2%3D%22380.2%22%20y2%3D%22446.4%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22469.4%22%20x2%3D%22380.2%22%20y2%3D%22469.4%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22492.5%22%20x2%3D%22380.2%22%20y2%3D%22492.5%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22515.5%22%20x2%3D%22380.2%22%20y2%3D%22515.5%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22538.6%22%20x2%3D%22380.2%22%20y2%3D%22538.6%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22561.6%22%20x2%3D%22380.2%22%20y2%3D%22561.6%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22584.6%22%20x2%3D%22380.2%22%20y2%3D%22584.6%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3C/svg%3E") no-repeat center / 6.14in 9.21in; }
@page cover  { margin: 0; @top-center { content: none } @bottom-center { content: none } }
@page front  { @top-center { content: none } @bottom-center { content: none } }
@page part   { @top-center { content: none } }
@page :first { @top-center { content: none } }
html { string-set: running-title attr(data-title); }
body { font-size: 10.6pt; line-height: 1.72; color: #1a1a1a; text-align: left; }
h1 { string-set: running-chapter content(); }

.cover { page: cover; height: 9.21in; position: relative; page-break-after: always; overflow: hidden; }
.cover img.art { position: absolute; top: 0; left: 0; width: 6.14in; height: 9.21in; margin: 0; max-width: none; }
/* covers fill the page: cancel the body's default 8px margin, which otherwise shows as a white strip */
.cover { margin: -8px -8px 0 -8px; } .backcover { margin-left: -8px; margin-right: -8px; }
COVERBLEED
.cover.type { background: #fffce9; }
.cover.type .t { position: absolute; top: 2.3in; left: 0.7in; right: 0.7in; text-align: center; }

.titlepage, .credits, .series { page: front; page-break-after: always; }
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
/* series page */
.series { padding-top: 0.55in; }
.series h1 { font-family: 'Montserrat'; font-weight: 600; font-size: 13pt; margin: 0 0 8pt 0; page-break-before: avoid;
             string-set: none; }
.series p.intro { font-size: 9.6pt; line-height: 1.55; color: #434343; margin: 0 0 16pt 0; }
.series .vol { border-top: 0.5pt solid #b9b29a; padding: 7pt 0 7pt 0; }
.series .vol .n { font-family: 'Montserrat'; font-weight: 600; font-size: 7pt; letter-spacing: 0.8pt; color: #434343;
                  text-transform: uppercase; }
.series .vol .t { font-family: 'Montserrat'; font-weight: 600; font-size: 11pt; line-height: 1.25; margin-top: 1pt; }
.series .vol .s { font-size: 9.6pt; font-style: italic; color: #434343; }
.series .vol.this .t { color: #1f4e79; }
@page back { margin: 0; @top-center { content: none } @bottom-center { content: none } }
.backcover { page: back; page-break-before: left; height: 9.21in; position: relative; }
.backcover .inner { position: absolute; top: 0.95in; left: 0.86in; right: 0.86in; }
.backcover .tag { font-family: 'Montserrat'; font-weight: 600; font-size: 7.5pt; letter-spacing: 0.8pt;
                  color: #1b7f6b; margin: 0 0 6pt 0; }
.backcover h1 { font-family: 'Montserrat'; font-weight: 700; font-size: 15pt; margin: 0 0 14pt 0;
                page-break-before: avoid; string-set: none; }
.backcover .inner p { font-size: 10.4pt; line-height: 1.6; margin: 0 0 9pt 0; }
.backcover .foot { position: absolute; left: 0.86in; right: 0.86in; bottom: 0.7in; }
.backcover .foot p { font-family: 'Montserrat'; font-size: 8.5pt; line-height: 1.5; color: #434343; margin: 0;
                     position: absolute; left: 0; bottom: 0.05in; }
.backcover img.ean { position: absolute; right: 0; bottom: 0; width: 1.48in; height: auto; margin: 0;
                     background: #ffffff; padding: 0.06in; }
.backcover .isbntba { position: absolute; right: 0; bottom: 0.05in; font-family: 'Montserrat'; font-size: 8.5pt;
                      color: #434343; border: 0.6pt dashed #b9b29a; padding: 0.25in 0.12in; }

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
blockquote { margin: 10pt 0 12pt 10pt; padding: 2pt 0 2pt 12pt; border-left: 1.2pt solid #b9b29a;
             line-height: 1.55; }
blockquote p { margin: 0 0 6pt 0; }
ul { list-style: disc; } ol, ul { margin: 0 0 8.5pt 0; padding-left: 20pt; }
li { margin: 2pt 0; }
li::marker { color: #1a1a1a; }

table { border-collapse: collapse; width: 100%; margin: 8pt 0 13pt 0; font-size: 8.7pt; line-height: 1.3;
        page-break-inside: auto; border-top: 0.9pt solid #1a1a1a; border-bottom: 0.9pt solid #1a1a1a; }
th, td { border: none; border-bottom: 0.35pt solid #cfc8ad; padding: 2.6pt 4pt; vertical-align: top; text-align: left; }
th { font-family: 'Montserrat'; font-weight: 600; font-size: 7.4pt; letter-spacing: 0.15pt;
     border-bottom: 0.6pt solid #1a1a1a; background: transparent; }
td, th { overflow-wrap: anywhere; hyphens: auto; }
th, td:last-child { overflow-wrap: break-word; }
th { hyphens: manual; }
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

img { max-width: 100%; height: auto; display: block; margin: 12pt auto 5pt auto; page-break-inside: avoid;
      page-break-after: avoid; }
.figblock { break-inside: avoid; page-break-inside: avoid; }
.tblblock.keep { break-inside: avoid; page-break-inside: avoid; }
.tblblock > p.figcap { break-after: avoid; page-break-after: avoid; margin-bottom: 0; }
.tblblock > table { margin-top: 4pt; }
p.srcline { break-before: avoid; page-break-before: avoid; }
p.figcap { font-size: 9.2pt; line-height: 1.5; color: #434343; margin: 0 0 13pt 0; }
p.figcap strong { font-family: 'Montserrat'; font-weight: 600; font-size: 8pt; color: #1a1a1a; }
img.math-display { margin: 6pt auto; page-break-after: auto; }
img.math-inline { display: inline; vertical-align: middle; margin: 0 1pt; }
.inline-svg { text-align: center; margin: 12pt 0 5pt 0; page-break-inside: avoid; page-break-after: avoid; }
.inline-svg svg { max-width: 100%; height: auto; }
.inline-svg svg text { font-family: 'Montserrat', sans-serif; }
hr { border: none; border-top: 0.5pt solid #b9b29a; width: 30%; margin: 16pt auto; }
/* identifiers in running text (parameter names, mnemonics) */
span.idf { font-family: 'Montserrat'; font-size: 0.8em; font-weight: 500; }
/* Appendix A catalogue */
table.catalogue { font-size: 7.6pt; } table.catalogue th { font-size: 6.6pt; }
table.catalogue td.id { font-family: 'Montserrat'; font-weight: 700; font-size: 6.8pt; white-space: nowrap; width: 0.55in; }
table.catalogue th, table.catalogue td { hyphens: manual; overflow-wrap: normal; }
table.catalogue td.nw, table.catalogue th.nw { white-space: nowrap; }
table.catalogue td.fmt { width: 0.42in; }
span.nbid { white-space: nowrap; }
table.catalogue td.pg, table.catalogue th.pg { text-align: right; white-space: nowrap; }
table.catalogue td.pg a::after { content: target-counter(attr(href), page); }
table.catalogue td.src { font-family: 'Montserrat'; font-size: 5.9pt; color: #434343; overflow-wrap: anywhere; width: 1.35in; }
table.catalogue tr.retired td { color: #777; }
h2.catfam { font-family: 'Montserrat'; font-weight: 600; font-size: 9pt; letter-spacing: 0.6pt; text-transform: uppercase;
            margin: 14pt 0 2pt 0; }
"""

# =====================================================================================================
# Operations-card CSS: prototype/card_proto.html (approved look), adapted to sit inside the book CSS.
# Card pages keep Book 1's running-head and folio positions (0.756 in from the top edge and
# 8.43 in from the top edge respectively) with a larger text block (4.74 x 7.47 in).
# =====================================================================================================
CARD_CSS = r"""
:root { --rule-l: #cfc8ad; --leop: #1f4e79; --com: #6a1b9a; --nom: #2e7d32; --ctg: #c55a11; --emg: #9b1c1c; --eol: #5f5f5f; }
@page card {
  margin: 0.88in 0.70in 0.86in 0.70in;
  @top-center    { content: string(cardhead); font-family: 'Crimson Text'; font-size: 8.6pt; color: #1a1a1a;
                   vertical-align: bottom; padding-bottom: 8.9pt; }
  @bottom-center { content: "- " counter(page) " -"; font-family: 'Crimson Text'; font-size: 8.6pt; color: #1a1a1a;
                   vertical-align: top; padding-top: 5.9pt; }
}
@page card:blank { @top-center { content: "Notes"; font-family: 'Montserrat'; font-weight: 600; font-size: 7.4pt; letter-spacing: 0.6pt; text-transform: uppercase; color: #434343; }
  background: #fffce9 url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22442.08%22%20height%3D%22663.12%22%20viewBox%3D%220%200%20442.08%20663.12%22%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22100.8%22%20x2%3D%22380.2%22%20y2%3D%22100.8%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22123.8%22%20x2%3D%22380.2%22%20y2%3D%22123.8%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22146.9%22%20x2%3D%22380.2%22%20y2%3D%22146.9%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22169.9%22%20x2%3D%22380.2%22%20y2%3D%22169.9%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22193.0%22%20x2%3D%22380.2%22%20y2%3D%22193.0%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22216.0%22%20x2%3D%22380.2%22%20y2%3D%22216.0%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22239.0%22%20x2%3D%22380.2%22%20y2%3D%22239.0%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22262.1%22%20x2%3D%22380.2%22%20y2%3D%22262.1%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22285.1%22%20x2%3D%22380.2%22%20y2%3D%22285.1%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22308.2%22%20x2%3D%22380.2%22%20y2%3D%22308.2%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22331.2%22%20x2%3D%22380.2%22%20y2%3D%22331.2%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22354.2%22%20x2%3D%22380.2%22%20y2%3D%22354.2%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22377.3%22%20x2%3D%22380.2%22%20y2%3D%22377.3%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22400.3%22%20x2%3D%22380.2%22%20y2%3D%22400.3%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22423.4%22%20x2%3D%22380.2%22%20y2%3D%22423.4%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22446.4%22%20x2%3D%22380.2%22%20y2%3D%22446.4%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22469.4%22%20x2%3D%22380.2%22%20y2%3D%22469.4%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22492.5%22%20x2%3D%22380.2%22%20y2%3D%22492.5%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22515.5%22%20x2%3D%22380.2%22%20y2%3D%22515.5%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22538.6%22%20x2%3D%22380.2%22%20y2%3D%22538.6%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22561.6%22%20x2%3D%22380.2%22%20y2%3D%22561.6%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3Cline%20x1%3D%2261.9%22%20y1%3D%22584.6%22%20x2%3D%22380.2%22%20y2%3D%22584.6%22%20stroke%3D%22%23c9c2a6%22%20stroke-width%3D%220.45%22/%3E%3C/svg%3E") no-repeat center / 6.14in 9.21in; }
.card, .quickpage { page: card; }
.cardhead { string-set: cardhead attr(data-head); height: 0; overflow: hidden; margin: 0; }
.card { break-before: page; font-size: 8.6pt; line-height: 1.32; }
.card.spread { break-before: left; }
.card table, .quick table { margin: 0; page-break-inside: auto; }
.card td, .card th, .quick td, .quick th { hyphens: manual; overflow-wrap: break-word; }
.card p, .quick p { margin: 0; }
.m { font-family: 'Montserrat', sans-serif; }
.idf { font-family: 'Montserrat'; font-size: 0.82em; font-weight: 500; }

/* header band */
.band { border-top: 3.2pt solid var(--c); background: var(--tint); padding: 5pt 7pt 5pt 7pt; break-inside: avoid; }
.band .row1 { display: flex; align-items: center; justify-content: space-between; }
.band .id { font-family: 'Montserrat'; font-weight: 800; font-size: 17pt; letter-spacing: 0.4pt; color: var(--c);
            line-height: 1; display: flex; align-items: center; }
.band .id svg { width: 15pt; height: 15pt; margin-right: 5pt; }
.band .tag { font-family: 'Montserrat'; font-weight: 700; font-size: 6.6pt; letter-spacing: 1pt; color: #fff;
             background: var(--c); padding: 2.2pt 5pt 1.8pt 5pt; text-transform: uppercase; white-space: nowrap; }
.band .rev { font-family: 'Montserrat'; font-size: 6.4pt; color: var(--grey); text-align: right; line-height: 1.35; }
.band h2 { font-family: 'Montserrat'; font-weight: 600; font-size: 11.2pt; line-height: 1.25; margin: 3pt 0 3pt 0;
           color: var(--ink); page-break-after: auto; string-set: none; }
table.meta { width: 100%; border-collapse: collapse; border: none; border-top: 0.5pt solid var(--rule); }
table.meta td { padding: 2.4pt 4pt 1.6pt 0; vertical-align: top; font-size: 8.3pt; line-height: 1.25; border: none; }
table.meta .k { display: block; font-family: 'Montserrat'; font-weight: 600; font-size: 5.9pt; letter-spacing: 0.6pt;
                text-transform: uppercase; color: var(--grey); }
.leop { --c: var(--leop); } .com { --c: var(--com); } .nom { --c: var(--nom); } .eol { --c: var(--eol); }
.ctg { --c: var(--ctg); }
.ctg .band { border-left: 7pt solid var(--c);
             background-image: repeating-linear-gradient(135deg, rgba(197,90,17,0.07) 0, rgba(197,90,17,0.07) 2.5pt, transparent 2.5pt, transparent 6pt);
             background-color: #fbeedd; }
.emg { --c: var(--emg); }
.emg .band { background: #2a1a1a; border-top-color: #000; color: #fff; }
.emg .band .id, .emg .band h2 { color: #fff; }
.emg .band .tag { background: #fff; color: var(--emg); }
.emg .band .rev, .emg table.meta .k { color: #ddd; }
.emg table.meta td { color: #fff; }

.sec { margin-top: 5pt; break-inside: avoid; }
.lab { font-family: 'Montserrat'; font-weight: 700; font-size: 6.6pt; letter-spacing: 0.9pt; text-transform: uppercase;
       color: var(--c); margin: 0 0 1.5pt 0; border-bottom: 0.5pt solid var(--rule); padding-bottom: 1pt; }
.obj { font-size: 9.2pt; line-height: 1.35; font-style: italic; }
.small { font-size: 7.9pt; line-height: 1.28; }
.box { display: inline-block; width: 6.6pt; height: 6.6pt; border: 0.7pt solid var(--ink); background: #fff; vertical-align: -0.6pt; }
ul.go { list-style: none; margin: 0; padding: 0; columns: 2; column-gap: 10pt; }
ul.go li { padding-left: 11pt; text-indent: -11pt; margin: 0 0 1.6pt 0; break-inside: avoid; }
ul.go li .box { margin-right: 4pt; text-indent: 0; }
ul.go.one { columns: 1; }
.trigger { border: 0.9pt solid var(--c); background: #fff; padding: 3pt 6pt 3pt 6pt; }
.trigger .lab { border-bottom: none; margin-bottom: 0.5pt; }
.trigger p + p { margin-top: 1.5pt; }

table.tlm, table.steps { width: 100%; border-collapse: collapse; border-top: 0.9pt solid var(--ink); border-bottom: 0.9pt solid var(--ink); }
table.tlm th, table.steps thead tr.h th { font-family: 'Montserrat'; font-weight: 600; font-size: 6.3pt; letter-spacing: 0.2pt;
       text-align: left; border-bottom: 0.6pt solid var(--ink); padding: 2pt 3pt; }
table.tlm td { border-bottom: 0.35pt solid var(--rule-l); padding: 1.3pt 3pt; font-size: 8.1pt; vertical-align: top; line-height: 1.2; }
table.tlm td.v { font-family: 'Montserrat'; font-size: 6.8pt; font-weight: 500; padding-top: 1.9pt; }
table.tlm td .pn { display: block; font-family: 'Montserrat'; font-size: 6.1pt; color: var(--grey); }

.abort { margin-top: 6pt; break-inside: avoid; border: 1.3pt solid var(--ink); background: #fff; display: flex; }
.abort .stripe { flex: 0 0 15pt; background-color: #fff;
                 background-image: repeating-linear-gradient(135deg, #1a1a1a 0, #1a1a1a 2.6pt, #ffffff 2.6pt, #ffffff 5.2pt); }
.abort .body { padding: 3pt 6pt 3pt 6pt; flex: 1; }
.abort .lab { color: var(--ink); border-bottom: none; font-size: 7pt; display: flex; align-items: center; }
.abort .lab svg { width: 9pt; height: 9pt; margin-right: 4pt; }
.abort ul { margin: 0; padding: 0; list-style: none; }
.abort li { margin: 0 0 1.4pt 0; }
.abort b.k { font-family: 'Montserrat'; font-weight: 700; font-size: 6.6pt; letter-spacing: 0.6pt; }
.go-to { font-family: 'Montserrat'; font-weight: 700; font-size: 7pt; white-space: nowrap; border: 0.7pt solid var(--ink);
         padding: 0.2pt 2.5pt; background: var(--tint); }
.offnom ul { margin: 0; padding-left: 9pt; }
.offnom li { margin: 0 0 1.2pt 0; }

table.steps { table-layout: fixed; }
table.steps thead { display: table-header-group; }
table.steps tr { break-inside: avoid; page-break-inside: avoid; }
table.steps td { border-bottom: 0.35pt solid var(--rule-l); padding: 2pt 3pt; vertical-align: top; font-size: 8.3pt; line-height: 1.22; }
table.steps td.n { font-family: 'Montserrat'; font-weight: 700; font-size: 8pt; text-align: center; }
table.steps td.who { font-family: 'Montserrat'; font-weight: 600; font-size: 6.2pt; letter-spacing: 0.2pt; padding-top: 3.6pt; }
table.steps td.act { }
table.steps td.ck { text-align: center; padding-top: 3.6pt; }
table.steps td.act .st { font-weight: 600; }
table.steps td.act .ac { display: block; margin-top: 1pt; }
table.steps td.ver .vl { display: block; }
table.steps td.ver .vl + .vl { margin-top: 1pt; }
.tc { display: block; overflow-wrap: anywhere; margin-top: 1.4pt; font-family: 'Montserrat'; font-size: 6.9pt; font-weight: 500; color: var(--ink); line-height: 1.3; }
.tc b { font-weight: 700; background: var(--tint); border: 0.5pt solid var(--rule); padding: 0 2pt; margin-right: 2pt; }
.tc .crit { font-weight: 800; font-size: 6pt; letter-spacing: 0.4pt; margin-left: 2pt; }
.tc .d { font-family: 'Crimson Text'; font-size: 7.9pt; font-weight: 400; color: var(--grey); }
.fail { display: block; margin-top: 1.2pt; color: var(--grey); font-style: italic; }
.fail b, .gol b, .caut b { font-family: 'Montserrat'; font-style: normal; font-weight: 700; font-size: 6.2pt; letter-spacing: 0.4pt; color: var(--ink); }
.gol { display: block; margin-top: 1.4pt; }
.caut { display: block; margin-top: 1.4pt; padding-left: 3pt; border-left: 1.5pt solid var(--ink); }
tr.gopt td { background: var(--tint); border-top: 0.6pt solid var(--ink); border-bottom: 0.6pt solid var(--ink);
             font-family: 'Montserrat'; font-size: 7pt; font-weight: 600; padding: 2.4pt 4pt; }
tr.gopt td .pill { font-weight: 800; color: #fff; background: var(--ink); padding: 0.5pt 4pt; margin-right: 4pt; letter-spacing: 0.6pt; }
tr.branch td { padding: 2pt 4pt 2pt 18pt; font-size: 8.1pt; border-bottom: 0.35pt solid var(--rule-l); background: #fff; }
tr.branch td .if { font-family: 'Montserrat'; font-weight: 700; font-size: 6.4pt; letter-spacing: 0.5pt; margin-right: 3pt; }
tr.secrow td { font-family: 'Montserrat'; font-weight: 700; font-size: 6.6pt; letter-spacing: 0.8pt; text-transform: uppercase;
               color: var(--c); padding: 4pt 3pt 1.5pt 3pt; border-bottom: 0.6pt solid var(--ink); }
tr.noterow td { font-size: 7.8pt; color: var(--grey); padding: 2pt 4pt; }
/* continuation band: first row of the step table's header, so it repeats on every page of the steps */
tr.cbandrow th { padding: 0 0 4pt 0; border: none; }
.cband { border-top: 3.2pt solid var(--c); background: var(--tint); padding: 3pt 7pt; display: flex; justify-content: space-between;
         align-items: center; }
.ctg .cband { border-left: 7pt solid var(--c); background-color: #fbeedd; }
.emg .cband { background: #2a1a1a; border-top-color: #000; }
.emg .cband .cid, .emg .cband .ct { color: #fff; } .emg .cband .cs { color: #ddd; }
.cband .cid { font-family: 'Montserrat'; font-weight: 800; font-size: 11pt; color: var(--c); }
.cband .ct { font-family: 'Montserrat'; font-weight: 600; font-size: 8pt; flex: 1; margin-left: 7pt; text-align: left;
             letter-spacing: 0; text-transform: none; color: var(--ink); }
.cband .cs { font-family: 'Montserrat'; font-weight: 400; font-size: 6.4pt; color: var(--grey); letter-spacing: 0.4pt; text-transform: uppercase; }

.close { margin-top: 4pt; break-inside: avoid; display: flex; border-top: 0.9pt solid var(--ink); border-bottom: 0.9pt solid var(--ink); }
.close .end { flex: 1; padding: 3pt 6pt 3pt 0; }
.close .end ul { margin: 0; padding-left: 9pt; } .close .end li { margin: 0 0 1pt 0; }
.close .next { flex: 0 0 1.12in; border-left: 0.5pt solid var(--rule); padding: 3pt 0 3pt 6pt; }
.close .next .nid { font-family: 'Montserrat'; font-weight: 800; font-size: 13pt; line-height: 1.1; white-space: nowrap; }
.close .next .nid .arr { font-weight: 600; color: var(--c); }
.close .next .nt { font-size: 7.6pt; line-height: 1.2; color: var(--grey); }
.closeblk { break-inside: avoid; }
.sign { margin-top: 4pt; display: flex; justify-content: space-between; break-inside: avoid; }
.sign div { font-family: 'Montserrat'; font-size: 5.9pt; letter-spacing: 0.5pt; text-transform: uppercase; color: var(--grey);
            border-top: 0.6pt solid var(--ink); padding-top: 1.5pt; width: 23%; }
.foot { margin-top: 4pt; font-family: 'Montserrat'; font-size: 5.8pt; color: var(--grey); display: flex; justify-content: space-between; }
.doside { break-before: right; }
.card.page .doside { break-before: auto; margin-top: 6pt; }
.sidenote { font-family: 'Montserrat'; font-size: 6.2pt; letter-spacing: 0.4pt; text-transform: uppercase; color: var(--grey);
            text-align: right; margin-top: 3pt; }
.notes { margin-top: 7pt; break-inside: avoid; }
.notes .lab { color: var(--grey); }
.notes .lines { height: 0.78in; background-image: repeating-linear-gradient(to bottom, transparent 0, transparent 15.5pt, #cfc8ad 15.5pt, #cfc8ad 16pt); }
.marker { height: 0; margin: 0; padding: 0; }

/* tight style: applied by the build, card by card, only when a spread does not fit (ruling 27: never cut the text) */
.card.tight-brief > .sec .small, .card.tight-brief > .abort li { font-size: 7.4pt; line-height: 1.2; }
.card.tight-brief > .sec .obj { font-size: 8.6pt; line-height: 1.25; }
.card.tight-brief table.tlm td { padding: 0.9pt 3pt; } .card.tight-brief table.tlm td:not(.v) { font-size: 7.6pt; }
.card.tight-brief table.meta td { font-size: 7.8pt; }
.card.tight-brief > .sec, .card.tight-brief > .abort { margin-top: 3.5pt; }
.card.tight-brief ul.go li { margin-bottom: 0.8pt; }
.card.tight-do table.steps td { font-size: 7.7pt; line-height: 1.15; padding: 1.4pt 2.6pt; }
.card.tight-do .tc { font-size: 6.5pt; line-height: 1.22; } .card.tight-do .tc .d { font-size: 7.3pt; }
.card.tight-do .close .small { font-size: 7.4pt; line-height: 1.2; }
.card.tight-do .close, .card.tight-do .sign, .card.tight-do .foot { margin-top: 3pt; }
/* quick (half-page) cards */
.quickpage { break-before: page; }
.quick { height: 3.62in; box-sizing: border-box; break-inside: avoid; page-break-inside: avoid; font-size: 8.5pt;
         line-height: 1.28; position: relative; overflow: hidden; }
.quick + .quick { border-top: 0.6pt dashed var(--rule); padding-top: 9pt; margin-top: 0.06in; height: 3.75in; }
.quick .band { padding: 4pt 7pt; }
.quick .band .id { font-size: 13pt; } .quick .band .id svg { width: 12pt; height: 12pt; }
.quick .band h2 { font-size: 9.8pt; margin: 2pt 0 2pt 0; }
table.qk { width: 100%; border-collapse: collapse; margin-top: 4pt; border-top: 0.9pt solid var(--ink); border-bottom: 0.9pt solid var(--ink); }
table.qk th { font-family: 'Montserrat'; font-weight: 700; font-size: 6.4pt; letter-spacing: 0.7pt; text-transform: uppercase;
              color: var(--c); text-align: left; vertical-align: top; width: 0.82in; padding: 2.6pt 4pt 2.6pt 0;
              border-bottom: 0.35pt solid var(--rule-l); }
table.qk td { padding: 2.2pt 0 2.2pt 4pt; border-bottom: 0.35pt solid var(--rule-l); vertical-align: top; }
.emg table.qk th { color: var(--emg); }
/* family key (front matter) */
table.key { font-size: 8.7pt; line-height: 1.3; margin: 4pt 0 10pt 0; }
table.key td { vertical-align: middle; padding: 2.4pt 4pt; }
table.key td.sw { width: 0.55in; }
table.key th:nth-child(2), table.key td.fam { width: 0.5in; white-space: nowrap; }
table.key th:nth-child(4) { width: 1.25in; }
table.key td.fam { font-family: 'Montserrat'; font-weight: 700; font-size: 7.6pt; }
"""

# ----------------------------------------------------------------------------------- card vocabulary
FAMILY = {
    "LEOP": ("leop", "#1f4e79", "tri_up", {"en": "LEOP", "fr": "LEOP"}),
    "COM": ("com", "#6a1b9a", "diamond", {"en": "Commissioning", "fr": "Mise en service"}),
    "NOM": ("nom", "#2e7d32", "circle", {"en": "Nominal", "fr": "Nominal"}),
    "CTG": ("ctg", "#c55a11", "warn", {"en": "Contingency", "fr": "Contingence"}),
    "EMG": ("emg", "#9b1c1c", "octagon", {"en": "Emergency", "fr": "Urgence"}),
    "EOL": ("eol", "#5f5f5f", "tri_down", {"en": "End of life", "fr": "Fin de vie"}),
}
# console call-signs: Chapter 4 Table 4.2a (ruling 17)
POSITIONS = {
    "flight_director": ({"en": "FD", "fr": "DV"}, {"en": "Flight Director", "fr": "Direction de vol"}),
    "eps_tcs": ({"en": "EPS/TCS", "fr": "EPS/TCS"}, {"en": "Power & Thermal", "fr": "Puissance et thermique"}),
    "aocs": ({"en": "FDYN", "fr": "DYN"}, {"en": "Flight Dynamics", "fr": "Dynamique du vol"}),
    "ttc": ({"en": "TT&C", "fr": "TT&C"}, {"en": "TT&C", "fr": "TT&C"}),
    "payload_ops": ({"en": "PAY", "fr": "CU"}, {"en": "Payload Operations", "fr": "Opérations charge utile"}),
    "fdir_systems": ({"en": "SYS", "fr": "SYS"}, {"en": "FDIR / Systems", "fr": "FDIR / Systèmes"}),
    "propulsion": ({"en": "PROP", "fr": "PROP"}, {"en": "Propulsion", "fr": "Propulsion"}),
    "fd_direct": ({"en": "FD direct", "fr": "DV en direct"}, {"en": "FD direct", "fr": "DV en direct"}),
}
L = {
    "en": dict(lead="Lead", support="Support", go="GO", control="Control", phase="Phase", when="When", duration="Duration",
               objective="Objective", entry="Entry state", trigger="Trigger — any one of", pre="GO preconditions",
               tlm="Required telemetry", param="Parameter", expect="GO limit / watch for", red="Red line",
               background="Background", abort="Abort — applies at every step", offnom="Other off-nominal cases",
               notes="Console notes", overleaf="Steps on the facing page →", steps="Steps", who="Who",
               action="Action / telecommand", verify="Expected verification", end="End state", next="Next card",
               signlead="Lead", fd="Flight Director", passst="Pass / station", anomaly="Anomaly no.",
               aoslos="AOS – LOS (UTC)", startend="Start – end (UTC)", set="EOSAT-1 operations reference cards",
               ifnot="IF NOT", ifw="IF", elsew="ELSE", step="step", endcard="end of card", gocrit="GO",
               nogo="NO-GO", caution="CAUTION", hold="HOLD", quick="Quick card", retired="Retired",
               q_trigger="Trigger", q_safe="Make safe", q_diag="Diagnose", q_hand="Hand over", q_rec="Recover",
               q_end="End state", rev="Rev", illus="Illustrative limits", cont="steps", timeout="timeout",
               endofcard="end of card", none="—", nextnone="(to be named)", sev={"yellow": "Yellow", "orange": "Orange", "red": "Red"},
               source="source", any="Any"),
    "fr": dict(lead="Responsable", support="Appui", go="GO", control="Conduite", phase="Phase", when="Quand", duration="Durée",
               objective="Objectif", entry="État d’entrée", trigger="Déclencheur — l’un des suivants", pre="Préconditions GO",
               tlm="Télémesure requise", param="Paramètre", expect="Limite GO / à surveiller", red="Ligne rouge",
               background="Contexte", abort="Abandon — s’applique à chaque étape", offnom="Autres cas hors nominal",
               notes="Notes de console", overleaf="Étapes en regard →", steps="Étapes", who="Qui",
               action="Action / télécommande", verify="Vérification attendue", end="État final", next="Fiche suivante",
               signlead="Responsable", fd="Directeur de vol", passst="Passage / station", anomaly="N° d’anomalie",
               aoslos="AOS – LOS (UTC)", startend="Début – fin (UTC)", set="Fiches de référence d’exploitation EOSAT-1",
               ifnot="SI NON", ifw="SI", elsew="SINON", step="étape", endcard="fin de fiche", gocrit="GO",
               nogo="NO-GO", caution="ATTENTION", hold="ATTENTE", quick="Fiche rapide", retired="Retirée",
               q_trigger="Déclencheur", q_safe="Mise en sécurité", q_diag="Diagnostic", q_hand="Passation", q_rec="Reprise",
               q_end="État final", rev="Rév.", illus="Limites illustratives", cont="étapes", timeout="délai",
               endofcard="fin de fiche", none="—", nextnone="(à désigner)", sev={"yellow": "Jaune", "orange": "Orange", "red": "Rouge"},
               source="source", any="Toute phase"),
}


ICON_NAMES = {"en": {"tri_up": "Triangle (LEOP card)", "tri_down": "Inverted triangle (end-of-life card)",
                      "diamond": "Diamond (commissioning card)", "circle": "Circle (nominal card)",
                      "warn": "Warning triangle (contingency card)", "octagon": "Octagon (emergency or abort)"},
              "fr": {"tri_up": "Triangle (fiche LEOP)", "tri_down": "Triangle inversé (fiche de fin de vie)",
                      "diamond": "Losange (fiche de mise en service)", "circle": "Cercle (fiche nominale)",
                      "warn": "Triangle d’avertissement (fiche de contingence)", "octagon": "Octogone (urgence ou abandon)"}}


def icon(kind: str, colour: str, emg_stroke: bool = False) -> str:
    """Card family symbol. The <title> becomes its alternate text in the tagged PDF."""
    svg = _icon(kind, colour, emg_stroke)
    name = ICON_NAMES.get(globals().get("LANG", "en"), ICON_NAMES["en"]).get(kind)
    return svg.replace('<svg viewBox="0 0 20 20">', f'<svg viewBox="0 0 20 20"><title>{name}</title>', 1) if svg and name else svg


def _icon(kind: str, colour: str, emg_stroke: bool = False) -> str:
    if kind == "tri_up":
        return f'<svg viewBox="0 0 20 20"><polygon points="10,2 19,18 1,18" fill="{colour}"/></svg>'
    if kind == "tri_down":
        return f'<svg viewBox="0 0 20 20"><polygon points="1,2 19,2 10,18" fill="{colour}"/></svg>'
    if kind == "diamond":
        return f'<svg viewBox="0 0 20 20"><polygon points="10,1 19,10 10,19 1,10" fill="{colour}"/></svg>'
    if kind == "circle":
        return f'<svg viewBox="0 0 20 20"><circle cx="10" cy="10" r="8.5" fill="{colour}"/></svg>'
    if kind == "warn":
        return (f'<svg viewBox="0 0 20 20"><polygon points="10,1.5 19.5,18.5 0.5,18.5" fill="{colour}"/>'
                '<rect x="9" y="7" width="2" height="6.5" fill="#fff"/><rect x="9" y="15" width="2" height="2" fill="#fff"/></svg>')
    if kind == "octagon":
        st = ' stroke="#fff" stroke-width="1.2"' if emg_stroke else ""
        return (f'<svg viewBox="0 0 20 20"><polygon points="6,1 14,1 19,6 19,14 14,19 6,19 1,14 1,6" fill="{colour}"{st}/>'
                '<rect x="9" y="5" width="2" height="7" fill="#fff"/><rect x="9" y="13.5" width="2" height="2" fill="#fff"/></svg>')
    return ""


ABORT_ICON = icon("octagon", "#1a1a1a")   # import-time copy (English title); cards call icon() so the title follows LANG
CARD_ID_RE = re.compile(r"\b(?:LEOP|COM|NOM|CTG|EMG|EOL)-\d{3}\b")


class CardError(Exception):
    pass


def tx(v, lang: str | None = None) -> str:
    """Pick the language from a {en, fr} mapping (falls back to English, which the FR build reports)."""
    lang = lang or LANG
    if v is None:
        return ""
    if isinstance(v, dict):
        if v.get(lang):
            return v[lang]
        if lang != "en" and v.get("en"):
            FR_FALLBACK.add(CURRENT_CARD[0])
        return v.get("en") or ""
    return str(v)


FR_FALLBACK: set = set()
CURRENT_CARD = [""]


def inline(s: str) -> str:
    """Escape, then the card's inline markup: `identifier`, **bold**, *italic*, card IDs as go-to chips."""
    s = html.escape(s or "", quote=False)
    parts = re.split(r"(`[^`]+`)", s)
    out = []
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append(f'<span class="idf">{p[1:-1]}</span>')
            continue
        p = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", p)
        p = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<i>\1</i>", p)
        p = CARD_ID_RE.sub(lambda m: f'<span class="go-to">{m.group(0)}</span>', p)
        out.append(p)
    return "".join(out)


def pos_short(key):
    return POSITIONS.get(key, ({"en": key or "", "fr": key or ""},))[0][LANG] if key else ""


def pos_long(key):
    return POSITIONS.get(key, (None, {"en": key or "", "fr": key or ""}))[1][LANG] if key else ""


CARD_DIRS: list = []     # --cards: extra directories searched before cards/


def load_card(cid: str) -> dict:
    p = next((d / f"{cid}.yaml" for d in CARD_DIRS + [CARDS] if (d / f"{cid}.yaml").is_file()), CARDS / f"{cid}.yaml")
    if not p.is_file():
        raise CardError(f"card {cid}: {p} not found")
    c = yaml.safe_load(p.read_text(encoding="utf-8"))
    for k in ("id", "family", "title"):
        if k not in c:
            raise CardError(f"card {cid}: missing field '{k}'")
    if c["family"] not in FAMILY:
        raise CardError(f"card {cid}: unknown family {c['family']}")
    return c


def band(c: dict, quick: bool = False) -> str:
    t = L[LANG]
    cls, col, ic, famname = FAMILY[c["family"]]
    sev = c.get("severity")
    tag = tx(famname)
    if c.get("status") == "retired":
        tag += f" · {t['retired']}"
    elif quick:
        tag += f" · {t['quick']}" if not sev else f" · {t['sev'].get(sev, sev)}"
    elif sev:
        tag += f" · {t['sev'].get(sev, sev)}"
    elif c["family"] in ("LEOP", "COM", "NOM", "EOL") and c["family"] != "NOM":
        tag += " · " + ("Nominal" if LANG == "en" else "Nominal")
    rev = c.get("revision") or {}
    revline = f"{t['rev']} {html.escape(str(rev.get('id') or '—'))}" + (f" · {html.escape(str(rev['date']))}" if rev.get("date") else "")
    lead = pos_short(c.get("lead"))
    support = ", ".join(pos_short(p) for p in c.get("support") or []) or t["none"]
    goa = c.get("go_authority") or "flight_director"
    golbl, goval = (t["control"], pos_short("fd_direct")) if goa == "fd_direct" else (t["go"], pos_short(goa))
    phase_lbl = t["when"] if c["family"] == "LEOP" else t["phase"]
    cells = [(t["lead"], lead, 16), (t["support"], support, 30), (golbl, goval, 15), (phase_lbl, tx(c.get("phase")), 18)]
    if c.get("duration") and tx(c["duration"]):
        cells.append((t["duration"], tx(c["duration"]), 21))
    if quick:
        cells = cells[:2] + cells[2:4]
    meta = "".join(f'<td style="width:{w}%"><span class="k">{html.escape(k)}</span>{inline(v)}</td>' for k, v, w in cells)
    return (f'<div class="band"><div class="row1"><div class="id">{icon(ic, "#ffffff" if False else col, c["family"] == "EMG")}'
            f'{html.escape(c["id"])}</div><div class="tag">{html.escape(tag)}</div>'
            f'<div class="rev">{revline}<br>{html.escape(c.get("spacecraft", "EOSAT-1"))}</div></div>'
            f'<h2>{inline(tx(c["title"]))}</h2><table class="meta"><tr>{meta}</tr></table></div>')


def target_txt(tg) -> str:
    t = L[LANG]
    if not isinstance(tg, dict):
        return html.escape(str(tg))
    if tg.get("end"):
        return t["endcard"]
    if tg.get("card"):
        return f'<span class="go-to">{tg["card"]}</span>'
    if tg.get("step"):
        return f'{t["step"]} {html.escape(str(tg["step"]))}'
    return html.escape(str(tg.get("label", "?")))


def step_rows(c: dict) -> str:
    t = L[LANG]
    out = []
    for r in c.get("steps") or []:
        kind = r.get("row")
        if kind == "hold":
            out.append(f'<tr class="gopt"><td colspan="5"><span class="pill">{t["hold"]}</span>{inline(tx(r.get("text")))}</td></tr>')
        elif kind == "branch":
            if r.get("from_go"):
                body = f'<span class="if">{t["gocrit"]}</span>→ {target_txt(r.get("then"))} · <span class="if">{t["nogo"]}</span>→ {target_txt(r.get("else"))}'
            else:
                body = (f'<span class="if">{t["ifw"]}</span>{inline(tx(r.get("if")))} → {target_txt(r.get("then"))}'
                        + (f' · <span class="if">{t["elsew"]}</span>→ {target_txt(r.get("else"))}' if r.get("else") else ""))
            out.append(f'<tr class="branch"><td colspan="5">{body}</td></tr>')
        elif kind == "section":
            out.append(f'<tr class="secrow"><td colspan="5">{inline(tx(r.get("text")))}</td></tr>')
        elif kind == "note":
            out.append(f'<tr class="noterow"><td colspan="5">{inline(tx(r.get("text")))}</td></tr>')
        else:
            act = []
            if r.get("title"):
                act.append(f'<span class="st">{inline(tx(r["title"]))}</span>')
            for a in r.get("action") or []:
                act.append(f'<span class="ac">{inline(tx(a))}</span>')
            for cau in r.get("caution") or []:
                act.append(f'<span class="caut"><b>{t["caution"]}</b> {inline(tx(cau))}</span>')
            for tc in r.get("tc") or []:
                crit = f'<span class="crit">!</span>' if tc.get("criticality") in ("critical", "hazardous") else ""
                args = (tc.get("args_fr") if LANG == "fr" and tc.get("args_fr") else tc.get("args")) or ""
                mn = html.escape(tc.get("name", "")) + (f"({html.escape(args)})" if args else "")
                mn = re.sub(r"([_(=,])", r"\1<wbr>", mn)   # break opportunities in long mnemonics
                d = tx(tc.get("text"))
                act.append(f'<span class="tc"><b>{html.escape(tc.get("pus") or "TC[?]")}</b>{mn}{crit}'
                           + (f' <span class="d">— {inline(d)}</span>' if d else "") + "</span>")
            ver = [f'<span class="vl">{inline(tx(v))}</span>' for v in r.get("expected") or []]
            if r.get("go"):
                ver.append(f'<span class="gol"><b>{t["gocrit"]}</b> {inline(tx(r["go"]))}</span>')
            if r.get("if_not"):
                ver.append(f'<span class="fail"><b>{t["ifnot"]}</b> {inline(tx(r["if_not"]))}</span>')
            out.append(f'<tr><td class="n">{html.escape(str(r.get("n", "")))}</td><td class="who">{html.escape(pos_short(r.get("who")))}</td>'
                       f'<td class="act">{"".join(act)}</td><td class="ver">{"".join(ver)}</td><td class="ck"><span class="box"></span></td></tr>')
    return "".join(out)


def brief_blocks(c: dict) -> str:
    t = L[LANG]
    b = []
    b.append(f'<div class="sec"><div class="lab">{t["objective"]}</div><div class="obj">{inline(tx(c.get("objective")))}</div></div>')
    if c.get("entry_state"):
        b.append(f'<div class="sec"><div class="lab">{t["entry"]}</div><div class="small">{inline(tx(c["entry_state"]))}</div></div>')
    if c.get("trigger"):
        trig = c["trigger"] if isinstance(c["trigger"], list) else [c["trigger"]]
        b.append(f'<div class="sec trigger"><div class="lab">{t["trigger"]}</div>'
                 + "".join(f"<p>{inline(tx(x))}</p>" for x in trig) + "</div>")
    if c.get("preconditions"):
        n = len(c["preconditions"])
        long_ = sum(len(tx(p)) for p in c["preconditions"]) / max(n, 1) > 70
        b.append(f'<div class="sec"><div class="lab">{t["pre"]}</div><ul class="go{" one" if long_ else ""}">'
                 + "".join(f'<li><span class="box"></span>{inline(tx(p))}</li>' for p in c["preconditions"]) + "</ul></div>")
    if c.get("telemetry"):
        rows = []
        for r in c["telemetry"]:
            lbl = tx(r.get("label"))
            pn = r.get("parameter")
            first = (f"{inline(lbl)}<span class=\"pn\">{html.escape(pn)}</span>" if lbl and pn
                     else f'<span class="idf">{html.escape(pn)}</span>' if pn else inline(lbl))
            exp = tx(r.get("expected")) or tx(r.get("watch_for")) or ""
            rows.append(f'<tr><td>{first}</td><td class="v">{inline(exp) or L[LANG]["none"]}</td>'
                        f'<td class="v">{html.escape(r.get("red_line") or L[LANG]["none"])}</td></tr>')
        b.append(f'<div class="sec"><div class="lab">{t["tlm"]}</div><table class="tlm"><thead><tr><th style="width:40%">{t["param"]}</th>'
                 f'<th style="width:38%">{t["expect"]}</th><th>{t["red"]}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
    if c.get("background"):
        b.append(f'<div class="sec"><div class="lab">{t["background"]}</div><div class="small">{inline(tx(c["background"]))}</div></div>')
    if c.get("abort"):
        items = []
        for a in c["abort"]:
            k = a.get("kind", "ABORT")
            kl = {"ABORT": "ABORT", "HOLD": t["hold"], "IF": t["ifw"]}.get(k, k)
            items.append(f'<li><b class="k">{kl}</b> {inline(tx(a.get("text")))}</li>')
        b.append(f'<div class="abort"><div class="stripe"></div><div class="body"><div class="lab">{icon("octagon", "#1a1a1a")}{t["abort"]}</div>'
                 f'<ul>{"".join(items)}</ul></div></div>')
    if c.get("off_nominal") and BRIEF_OFFNOM:
        b.append(f'<div class="sec offnom"><div class="lab">{t["offnom"]}</div><ul class="small">'
                 + "".join(f"<li>{inline(tx(o))}</li>" for o in c["off_nominal"]) + "</ul></div>")
    return "".join(b)


BRIEF_OFFNOM = False   # plan §8.5: off-nominal text goes to IF rows or the abort box; items with no card stay with the steps


def offnom_do(c: dict) -> str:
    if not c.get("off_nominal") or BRIEF_OFFNOM:
        return ""
    t = L[LANG]
    return (f'<div class="sec offnom"><div class="lab">{t["offnom"]}</div><ul class="small">'
            + "".join(f"<li>{inline(tx(o))}</li>" for o in c["off_nominal"]) + "</ul></div>")


RETURN_ID = "RETURN"          # next_card.id value meaning "go back to the card this one interrupted" (cards/SCHEMA.md)
RETURN_TXT = {"en": ("RETURN", "interrupted card"), "fr": ("RETOUR", "fiche interrompue")}


def close_block(c: dict) -> str:
    t = L[LANG]
    ends = c.get("end_state") or []
    end_html = ("<ul class=\"small\">" + "".join(f"<li>{inline(tx(e))}</li>" for e in ends) + "</ul>") if len(ends) > 1 \
        else f'<div class="small">{inline(tx(ends[0]))}</div>' if ends else ""
    nc = c.get("next_card") or {}
    nid = nc.get("id")
    ntitle = tx(nc.get("title")) if nc.get("title") else ""
    if nid == RETURN_ID:     # ruling 26: "RETURN → interrupted card"
        word, what = RETURN_TXT[LANG]
        note = f'<br>{inline(tx(nc["note"]))}' if nc.get("note") and tx(nc["note"]) else ""
        nxt = (f'<div class="nid">{word} <span class="arr">→</span></div>'
               f'<div class="nt"><b>{html.escape(what)}</b>{note}</div>')
    elif nid:
        nxt = f'<div class="nid"><span class="arr">→</span> {html.escape(nid)}</div><div class="nt">{inline(ntitle)}</div>'
    else:
        nxt = f'<div class="nt">{inline(tx(nc.get("note"))) if nc.get("note") else t["nextnone"]}</div>'
    so = c.get("signoff") or {}
    lead = pos_short(so.get("lead") or c.get("lead"))
    third, fourth = ((t["anomaly"], t["startend"]) if so.get("third") == "anomaly" or c["family"] in ("CTG", "EMG")
                     else (t["passst"], t["aoslos"]))
    rev = c.get("revision") or {}
    foot_l = t["set"] + (f" · {t['illus']}" if c.get("illustrative_limits") else "")
    return (f'<div class="closeblk"><div class="close"><div class="end"><div class="lab">{t["end"]}</div>{end_html}</div>'
            f'<div class="next"><div class="lab">{t["next"]}</div>{nxt}</div></div>'
            f'<div class="sign"><div>{t["signlead"]} ({html.escape(lead)})</div><div>{t["fd"]}</div><div>{third}</div><div>{fourth}</div></div>'
            f'<div class="foot"><span>{html.escape(foot_l)}</span><span>{html.escape(c["id"])} · {t["rev"]} {html.escape(str(rev.get("id") or "—"))}'
            f' · {t["endofcard"]}</span></div></div>')


NO_NOTES: set = set()        # spreads printed without the console-notes lines (filled by render() after a first layout)
TIGHT_BRIEF: set = set()     # spreads whose brief side is set in the tight style (filled by render())
TIGHT_DO: set = set()        # spreads whose do side is set in the tight style (filled by render())
NOTES_PRINTED: set = set()   # spreads whose brief carries the console-notes lines in the current layout


def render_card(cid: str, fmt: str | None = None) -> str:
    c = load_card(cid)
    CURRENT_CARD[0] = cid
    fmt = fmt or c.get("format") or "spread"
    if fmt == "quick" or c.get("status") == "retired":
        return render_quick(c)
    t = L[LANG]
    cls = FAMILY[c["family"]][0]
    head = f'{c["id"]} · {tx(c["title"])}'
    brief = brief_blocks(c)
    bw = len(re.sub(r"<[^>]+>", " ", brief).split())
    notes = (f'<div class="notes"><div class="lab">{t["notes"]}</div><div class="lines"></div></div>'
             if (fmt == "spread" and bw < 230 and cid not in NO_NOTES) else "")
    if notes:
        NOTES_PRINTED.add(cid)
    side = f'<div class="sidenote">{t["overleaf"]}</div>' if fmt == "spread" else ""
    thead = (f'<thead><tr class="cbandrow"><th colspan="5"><div class="cband"><span class="cid">{html.escape(c["id"])}</span>'
             f'<span class="ct">{inline(tx(c["title"]))}</span><span class="cs">{t["cont"]}</span></div></th></tr>'
             f'<tr class="h"><th>#</th><th>{t["who"]}</th><th>{t["action"]}</th><th>{t["verify"]}</th>'
             f'<th style="text-align:center"><span class="box" style="border-color:#434343"></span></th></tr></thead>')
    tight = (" tight-brief" if cid in TIGHT_BRIEF else "") + (" tight-do" if cid in TIGHT_DO else "")
    return (f'<section class="card {cls} {fmt}{tight}" id="card-{c["id"]}"><div class="cardhead" data-head="{html.escape(head)}"></div>'
            f'{band(c)}{brief}{notes}{side}<div class="marker" id="card-{c["id"]}-briefend"></div>'
            f'<div class="doside" id="card-{c["id"]}-do"><table class="steps"><colgroup><col style="width:15pt"><col style="width:34pt">'
            f'<col style="width:47%"><col><col style="width:12pt"></colgroup>{thead}<tbody>{step_rows(c)}</tbody></table>'
            f'{offnom_do(c)}{close_block(c)}<div class="marker" id="card-{c["id"]}-end"></div></div></section>')


def render_quick(c: dict, alone_head: bool = True) -> str:
    t = L[LANG]
    cls = FAMILY[c["family"]][0]
    q = c.get("quick") or {}
    third_lbl = t["q_hand"] if c["id"] == "NOM-012" else t["q_diag"]
    rows = [(t["q_trigger"], q.get("trigger") or (c["trigger"][0] if c.get("trigger") else c.get("objective"))),
            (t["q_safe"], q.get("make_safe")), (third_lbl, q.get("diagnose")), (t["q_rec"], q.get("recover")),
            (t["q_end"], q.get("end_state") or ((c.get("end_state") or [None])[0]))]
    if c.get("status") == "retired":
        rows = [(t["q_trigger"], c.get("objective") or {"en": "Retired card.", "fr": "Fiche retirée."}),
                (t["next"], {"en": f"Use {c['next_card']['id']}." if c.get("next_card") and c["next_card"].get("id") else "—",
                             "fr": f"Utiliser {c['next_card']['id']}." if c.get("next_card") and c["next_card"].get("id") else "—"})]
    body = "".join(f"<tr><th>{html.escape(k)}</th><td>{inline(tx(v)) if v else t['none']}</td></tr>" for k, v in rows)
    so = c.get("signoff") or {}
    lead = pos_short(so.get("lead") or c.get("lead"))
    third, fourth = ((t["anomaly"], t["startend"]) if c["family"] in ("CTG", "EMG") else (t["passst"], t["aoslos"]))
    return (f'<section class="quick {cls}" id="card-{c["id"]}"><div class="qin" id="card-{c["id"]}-in">{band(c, quick=True)}'
            f'<table class="qk">{body}</table>'
            f'<div class="sign" style="margin-top:7pt"><div>{t["signlead"]} ({html.escape(lead)})</div><div>{t["fd"]}</div>'
            f'<div>{third}</div><div>{fourth}</div></div></div></section>')


def card_key_html() -> str:
    """Family key table for the front matter (prototype page 1)."""
    lang = LANG
    used = {"en": {"LEOP": "Launch and early orbit: separation to stable Sun-pointing and orbit determination",
                   "COM": "Commissioning: unit check-out, calibration and first light",
                   "NOM": "Nominal: routine pass, planning and maintenance activities",
                   "CTG": "Contingency: a fault the mission can recover from with the team on console",
                   "EMG": "Emergency: the spacecraft itself is at risk; the Flight Director takes direct control",
                   "EOL": "End of life: passivation and disposal"},
            "fr": {"LEOP": "Lancement et début d’orbite : de la séparation au pointage solaire stable et à la détermination d’orbite",
                   "COM": "Mise en service : vérification des équipements, étalonnage et première image",
                   "NOM": "Nominal : passages, planification et activités de maintenance courants",
                   "CTG": "Contingence : une panne dont la mission se remet avec l’équipe en console",
                   "EMG": "Urgence : le satellite lui-même est menacé ; le directeur de vol prend directement la conduite",
                   "EOL": "Fin de vie : passivation et retrait de service"}}[lang]
    cue = {"en": {"LEOP": "Triangle up", "COM": "Diamond", "NOM": "Circle", "CTG": "Warning triangle; thick left bar; hatched band",
                  "EMG": "Octagon; black band, white text", "EOL": "Triangle down"},
           "fr": {"LEOP": "Triangle pointe en haut", "COM": "Losange", "NOM": "Cercle",
                  "CTG": "Triangle d’avertissement ; barre gauche épaisse ; bandeau hachuré",
                  "EMG": "Octogone ; bandeau noir, texte blanc", "EOL": "Triangle pointe en bas"}}[lang]
    hdr = {"en": ("Band", "Family", "Used for", "Greyscale cue"), "fr": ("Bandeau", "Famille", "Usage", "Repère en niveaux de gris")}[lang]
    sw = {
        "LEOP": '<rect x="0" y="0" width="34" height="3" fill="#1f4e79"/><rect x="0" y="3" width="34" height="11" fill="#f4eed2"/><polygon points="5,12 9,5 13,12" fill="#1f4e79"/>',
        "COM": '<rect x="0" y="0" width="34" height="3" fill="#6a1b9a"/><rect x="0" y="3" width="34" height="11" fill="#f4eed2"/><polygon points="9,4.5 13,8.5 9,12.5 5,8.5" fill="#6a1b9a"/>',
        "NOM": '<rect x="0" y="0" width="34" height="3" fill="#2e7d32"/><rect x="0" y="3" width="34" height="11" fill="#f4eed2"/><circle cx="9" cy="8.5" r="3.8" fill="#2e7d32"/>',
        "CTG": '<rect x="0" y="0" width="34" height="14" fill="#fbeedd"/><rect x="0" y="0" width="5" height="14" fill="#c55a11"/><rect x="0" y="0" width="34" height="3" fill="#c55a11"/><polygon points="14,4.5 18.5,12.5 9.5,12.5" fill="#c55a11"/><rect x="13.5" y="6.8" width="1" height="3" fill="#fff"/><rect x="13.5" y="10.6" width="1" height="1" fill="#fff"/>',
        "EMG": '<rect x="0" y="0" width="34" height="14" fill="#2a1a1a"/><polygon points="7.4,3.5 10.6,3.5 12.8,5.7 12.8,8.9 10.6,11.1 7.4,11.1 5.2,8.9 5.2,5.7" fill="#9b1c1c" stroke="#fff" stroke-width="0.7"/>',
        "EOL": '<rect x="0" y="0" width="34" height="3" fill="#5f5f5f"/><rect x="0" y="3" width="34" height="11" fill="#f4eed2"/><polygon points="5,5 13,5 9,12" fill="#5f5f5f"/>',
    }
    rows = "".join(f'<tr><td class="sw"><svg width="34" height="14" viewBox="0 0 34 14"><title>{f}</title>{sw[f]}</svg></td>'
                   f'<td class="fam">{f}</td><td>{html.escape(used[f])}</td><td>{html.escape(cue[f])}</td></tr>' for f in FAMILY)
    return (f'<table class="key"><thead><tr><th>{hdr[0]}</th><th>{hdr[1]}</th><th>{hdr[2]}</th><th>{hdr[3]}</th></tr></thead>'
            f"<tbody>{rows}</tbody></table>")


def catalogue_html(rendered: set) -> str:
    """Appendix A: one row per card in cards/*.yaml, grouped by family."""
    lang = LANG
    hdr = {"en": ("ID", "Title", "Lead", "Next card", "Format", "Simulator file", "Page"),
           "fr": ("ID", "Titre", "Resp.", "Fiche suivante", "Format", "Fichier du simulateur", "Page")}[lang]
    fmtname = {"en": {"spread": "spread", "page": "page", "quick": "quick"},
               "fr": {"spread": "double page", "page": "page", "quick": "rapide"}}[lang]
    order = {k: i for i, k in enumerate(FAMILY)}
    cards = []
    for p in sorted(CARDS.glob("*.yaml")):
        try:
            c = yaml.safe_load(p.read_text(encoding="utf-8"))
        except Exception as e:  # pragma: no cover
            print(f"  warning: {p.name}: {e}", file=sys.stderr)
            continue
        if isinstance(c, dict) and c.get("id"):
            cards.append(c)
    cards.sort(key=lambda c: (order.get(c["family"], 9), c["id"]))
    out = []
    fam = None
    for c in cards:
        CURRENT_CARD[0] = c["id"]
        if c["family"] != fam:
            if fam is not None:
                out.append("</tbody></table>")
            fam = c["family"]
            out.append(f'<h2 class="catfam">{fam} · {html.escape(tx(FAMILY[fam][3]))}</h2>'
                       f'<table class="catalogue wide"><thead><tr><th>{hdr[0]}</th><th>{hdr[1]}</th><th>{hdr[2]}</th><th>{hdr[3]}</th>'
                       f'<th class="nw">{hdr[4]}</th><th>{hdr[5]}</th><th class="pg">{hdr[6]}</th></tr></thead><tbody>')
        nc = (c.get("next_card") or {}).get("id") or "—"
        if nc == RETURN_ID:
            nc = RETURN_TXT[lang][0]
        src = (c.get("source") or {}).get("en", "").replace("sim/configs/eosat1/procedures/", "")
        pg = f'<a href="#card-{c["id"]}"></a>' if c["id"] in rendered else "—"
        retired = c.get("status") == "retired"
        fmt_txt = fmtname.get(c.get("format"), c.get("format") or "")
        title_html = inline(tx(c["title"]))
        if retired:     # printed as a pointer quick card; the Next card column names the card that replaced it
            fmt_txt = {"en": "pointer", "fr": "renvoi"}[lang]
            nc_id = (c.get("next_card") or {}).get("id")
            if nc_id:
                title_html += " " + ({"en": "— use ", "fr": "— utiliser "}[lang]) + inline(nc_id)
        out.append(f'<tr{" class=retired" if retired else ""}><td class="id">{c["id"]}</td><td>{title_html}</td>'
                   f'<td class="nw">{html.escape(pos_short(c.get("lead")))}</td><td class="nw">{html.escape(nc)}</td>'
                   f'<td class="{"fmt" if lang == "fr" else "nw"}">{fmt_txt}</td><td class="src">{html.escape(src)}</td>'
                   f'<td class="pg">{pg}</td></tr>')
    if fam is not None:
        out.append("</tbody></table>")
    return "".join(out)


# ----------------------------------------------------------------------------------- directives
DIRECTIVE_RE = re.compile(r"^\{\{card\s+((?:LEOP|COM|NOM|CTG|EMG|EOL)-\d{3})(?:\s+(spread|page|quick))?\s*\}\}\s*$", re.M)


def expand_cards(md_text: str) -> tuple[str, list[str], set]:
    """Replace card directives with placeholders. Consecutive quick directives are grouped two to a page."""
    blocks: list[str] = []
    rendered: set = set()
    lines = md_text.split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        m = DIRECTIVE_RE.match(lines[i])
        if not m:
            if lines[i].strip() == "{{card-key}}":
                blocks.append(card_key_html())
                out.append(f"\n\nCARD_PLACEHOLDER_{len(blocks) - 1}\n\n")
            else:
                out.append(lines[i])
            i += 1
            continue
        group = []
        j = i
        while j < len(lines):
            mm = DIRECTIVE_RE.match(lines[j])
            if mm:
                group.append(mm)
                j += 1
            elif not lines[j].strip():
                j += 1
            else:
                break
        k = 0
        while k < len(group):
            cid, fmt = group[k].group(1), group[k].group(2)
            try:
                c = load_card(cid)
            except CardError as e:
                sys.exit(f"error: {e}")
            eff = fmt or c.get("format") or "spread"
            if eff == "quick" or c.get("status") == "retired":
                pair = [c]
                if k + 1 < len(group):
                    c2 = load_card(group[k + 1].group(1))
                    if (group[k + 1].group(2) or c2.get("format")) == "quick" or c2.get("status") == "retired":
                        pair.append(c2)
                CURRENT_CARD[0] = pair[0]["id"]
                ids = ", ".join(x["id"] for x in pair)
                head = ("Quick cards · " if LANG == "en" else "Fiches rapides · ") + ids if len(pair) > 1 else \
                    f'{pair[0]["id"]} · {tx(pair[0]["title"])}'
                html_ = (f'<div class="quickpage"><div class="cardhead" data-head="{html.escape(head)}"></div>'
                         + "".join(render_quick(x) for x in pair) + "</div>")
                for x in pair:
                    rendered.add(x["id"])
                k += len(pair)
            else:
                html_ = render_card(cid, eff)
                rendered.add(cid)
                k += 1
            blocks.append(html_)
            out.append(f"\n\nCARD_PLACEHOLDER_{len(blocks) - 1}\n\n")
        i = j
    return "\n".join(out), blocks, rendered


# ----------------------------------------------------------------------------------- book assembly
def _is_placeholder(p: pathlib.Path) -> bool:
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return len(lines) == 1 and lines[0].startswith("# ")


def chapter_files(lang: str | None = None, only: list[str] | None = None) -> list[pathlib.Path]:
    d = FR["chapters"] if (lang or LANG) == "fr" else CHAPTERS
    fs = sorted(p for p in d.glob("*.md") if p.name[:2].isdigit())
    # A placeholder (a file holding nothing but its H1) gives way to any other file with the same
    # number, so a drafting agent's chapter supersedes it whatever its slug.
    by_num: dict = {}
    for p in fs:
        by_num.setdefault(p.name[:2], []).append(p)
    keep = []
    for num, ps in by_num.items():
        if len(ps) > 1:
            real = [p for p in ps if not _is_placeholder(p)]
            if real:
                dropped = [p.name for p in ps if p not in real]
                if dropped:
                    print(f"  note: placeholder(s) {', '.join(dropped)} superseded by {', '.join(p.name for p in real)}")
                ps = real
            if len(ps) > 1:
                sys.exit(f"error: two chapter files numbered {num}: {', '.join(p.name for p in ps)}")
        keep += ps
    fs = sorted(keep)
    if only:
        fs = [p for p in fs if p.name[:2] in only]
    return fs


_LIST_RE = re.compile(r"^(>\s*)?([-*]|\d+\.)\s+\S")
_CODE_FENCE_RE = re.compile(r"^>\s*```")


def _normalise_lists(txt: str) -> str:
    """As Book 1: blank line before a list that follows a paragraph; fenced code inside blockquotes."""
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


def concatenate(lang: str | None = None, only=None, extra=None) -> str:
    lang = lang or LANG
    parts = []
    files = chapter_files(lang, only) + [pathlib.Path(e) for e in (extra or [])]
    files.sort(key=lambda p: p.name)
    for p in files:
        txt = p.read_text(encoding="utf-8")
        txt = re.sub(r"^---\s*\n.*?\n---\s*\n", "", txt, count=1, flags=re.S)
        num = int(p.name[:2]) if p.name[:2].isdigit() else None
        part = PARTS[lang].get(num)
        if part and not re.match(r"^\s*# (Part|Partie) [IVX]+", txt):
            txt = f"# {part}\n\n" + txt
        if num == APPENDIX_A and "{{card-catalogue}}" not in txt:
            txt = txt.rstrip() + "\n\n{{card-catalogue}}\n"
        parts.append(_normalise_lists(txt).rstrip() + "\n")
    return "\n\n".join(parts)


def build_toc(md_text: str, title: str = "Table of contents") -> str:
    from markdown.extensions.toc import slugify
    items = []
    for line in md_text.splitlines():
        m = re.match(r"^(#{1,2})\s+(.*)$", line)
        if not m:
            continue
        level, text = len(m.group(1)), m.group(2).strip()
        text = re.sub(r"\s*\{:[^}]*\}\s*$", "", text)
        if level == 2 and not re.match(r"^\d+\.\d+ ", text) and not re.match(r"^[A-D]\.\d+ ", text):
            continue
        items.append((level, text, slugify(text, "-")))

    def _cls(lvl, text):
        return f"l{lvl} part" if lvl == 1 and re.match(r"^(Part|Partie) [IVX]+", text) else f"l{lvl}"
    lis = "".join(f'<li class="{_cls(lvl, text)}"><a href="#{slug}">{html.escape(text)}</a></li>' for lvl, text, slug in items)
    return f'<div class="toc"><h1>{html.escape(title)}</h1><ul>{lis}</ul></div>'


def _nobreak_ids(table_html: str) -> str:
    """Card IDs in Markdown tables never break at the hyphen (Tableau 14.1 "LEOP-/001"): wrap them, text only."""
    parts = re.split(r"(<[^>]+>)", table_html)
    out, in_code = [], False
    for p in parts:
        if p.startswith("<"):
            in_code = p.startswith("<code") or (in_code and not p.startswith("</code"))
            out.append(p)
        else:
            out.append(p if in_code else CARD_ID_RE.sub(r'<span class="nbid">\g<0></span>', p))
    return "".join(out)


def md_to_body(md_text: str, part_re: str = r"^# (Part [IVX]+ — .*)$") -> tuple[str, set]:
    import markdown
    md_text, blocks, rendered = expand_cards(md_text)
    svgs: list[str] = []

    def _stash(m):
        svgs.append(m.group(0))
        return f"\n\nSVG_PLACEHOLDER_{len(svgs)-1}\n\n"
    md_text = re.sub(r"<svg[\s\S]*?</svg>", _stash, md_text, flags=re.I)
    md_text = re.sub(part_re, r"# \1 {: .part }", md_text, flags=re.M)
    cat_token = "CATALOGUE_PLACEHOLDER"
    md_text = md_text.replace("{{card-catalogue}}", f"\n\n{cat_token}\n\n")
    body = markdown.markdown(md_text, extensions=["tables", "fenced_code", "toc", "attr_list", "sane_lists", "md_in_html"],
                             extension_configs={"toc": {"anchorlink": False, "toc_depth": "1-3"}})
    for i, svg in enumerate(svgs):
        body = body.replace(f"<p>SVG_PLACEHOLDER_{i}</p>", f'<div class="inline-svg">{svg}</div>')
    for i, b in enumerate(blocks):
        body = body.replace(f"<p>CARD_PLACEHOLDER_{i}</p>", b)
    body = body.replace(f"<p>{cat_token}</p>", catalogue_html(rendered))

    def _tag_wide(m):
        ncols = len(re.findall(r"<th\b", m.group(0).split("</tr>")[0]))
        cls = "wide xwide" if ncols >= 7 else "wide" if ncols >= 5 else None
        t = _nobreak_ids(m.group(0))
        return t.replace("<table>", f'<table class="{cls}">', 1) if cls else t
    body = re.sub(r"<table>[\s\S]*?</table>", _tag_wide, body)
    body = re.sub(r'<p><strong>((?:Figure|Table|Tableau)\s+[A-Z]?[\d.]+[a-z]?)</strong>', r'<p class="figcap"><strong>\1</strong>', body)
    # keep each figure with its caption, a table's caption with the table (or its start), and a
    # source line straight after either with it
    SRC = r'(\s*<p><em>\[Sources?\b(?:(?!</p>)[\s\S])*</p>)?'
    def _src(x):
        return x.replace("<p>", '<p class="srcline">', 1) if x else ""
    body = re.sub(r'(<p>\s*<img\b(?![^>]*class="math)[^>]*>\s*</p>|<div class="inline-svg">(?:(?!<div class="inline-svg">)[\s\S])*?</svg>\s*</div>)\s*(<p class="figcap">(?:(?!</p>)[\s\S])*</p>)' + SRC,
                  lambda m: f'<div class="figblock">{m.group(1)}{m.group(2)}{_src(m.group(3))}</div>', body)
    def _tblock(m):
        rows = m.group(2).count("<tr")
        cls = "tblblock keep" if rows <= 16 else "tblblock"
        return f'<div class="{cls}">{m.group(1)}{m.group(2)}{_src(m.group(3))}</div>'
    body = re.sub(r'(<p class="figcap"><strong>(?:Table|Tableau)[^<]*</strong>(?:(?!</p>)[\s\S])*</p>)\s*(<table\b[\s\S]*?</table>)' + SRC, _tblock, body)
    body = re.sub(r'<p><em>\[(Sources?\b)', r'<p class="srcline"><em>[\1', body)   # any other source line stays with its paragraph
    # identifiers in running text: `eps.bus_voltage` -> book font, not monospace (ruling 24)
    body = re.sub(r"<code>((?:LEOP|COM|NOM|CTG|EMG|EOL)-\d{3})</code>", r'<span class="go-to">\1</span>', body)
    body = re.sub(r"<code>([A-Za-z][A-Za-z0-9_.\[\],()=-]*)</code>", r'<span class="idf">\1</span>', body)
    return body, rendered


def front_pages(lang: str) -> str:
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
        cover = ""
    by = "par" if fr else "by"
    today = PUBDATE[lang]
    titlepage = (f'<div class="titlepage"><h1>{html.escape(title)}</h1>'
                 f'<p class="subtitle">{html.escape(subtitle)}</p><p class="by">{by}</p>'
                 f'<p class="author">{html.escape(AUTHORS)}</p>'
                 f'<p class="edition">{html.escape(edition)} · {today}</p></div>')
    if fr:
        notes = ["Ce manuel est une ressource éducative libre. Les normes, manuels et articles cités restent la propriété de leurs "
                 "éditeurs ; les produits nommés dans les exemples sont représentatifs et ne constituent pas une recommandation.",
                 "Les procédures d’exploitation imprimées sous forme de fiches sont reprises du simulateur ouvert EOSAT-1 de "
                 "l’auteur (publié sous GPL-3.0) ; l’auteur, qui en détient les droits, les publie ici sous CC BY 4.0.",
                 "Rédigé par Franz Newland avec l’assistance de l’IA générative (Claude, d’Anthropic), qui est un outil et non un "
                 "auteur ; son rôle est décrit dans la « Déclaration — IA générative » en fin d’ouvrage. Chaque figure tracée "
                 "et chaque fiche sont régénérées par un script publié avec les sources.",
                 "Composé en Crimson Text et Montserrat (SIL Open Font License)."]
    else:
        notes = ["This textbook is an open educational resource. Standards, handbooks and papers cited remain the property of their "
                 "publishers; products named in worked examples are representative and are not endorsements.",
                 "The operations procedures printed as cards are reused from the author’s open EOSAT-1 simulator (published under "
                 "GPL-3.0); the author, who holds their copyright, publishes them here under CC BY 4.0.",
                 "Written by Franz Newland with the assistance of generative AI (Anthropic’s Claude), which is a tool, not an author; "
                 "what it did is set out in the Acknowledgement of generative AI in the back matter. Every plotted figure and every "
                 "card is regenerated by a script published with the sources.",
                 "Set in Crimson Text and Montserrat (SIL Open Font License)."]
    logo = SHARED_COVER_DIR / "aia_logo.png"
    ai_note = ("Logo AIA (assisté par l’IA) : « Logos for transparent use of artificial intelligence » © 2023 Martine "
               "Peters, sous licence CC BY-NC-SA 4.0 ; le logo est régi par sa propre licence, distincte de celle de ce manuel." if fr else
               "AIA (AI-aided) logo: “Logos for transparent use of artificial intelligence” © 2023 by Martine Peters, licensed "
               "under CC BY-NC-SA 4.0; the logo is governed by its own licence, separate from the licence of this book.")
    logo_html = (f'<div class="aia"><img src="{logo.as_uri()}" alt="AIA"><p>{html.escape(ai_note)}</p></div>' if logo.is_file() else "")
    thanks = ("L’auteur remercie ses collègues de l’École de conception et d’innovation pédagogique en génie de l’Université "
              "d’Ottawa, un groupe formidable qui soutient ce type de travail." if fr else
              "The author thanks his colleagues in the School of Engineering Design and Teaching Innovation at the University of "
              "Ottawa, for being the amazing group it is and for supporting this kind of work.")
    if fr:
        rows = [("Exploitation des missions spatiales", [("fr", "print", "imprimé"), ("fr", "ebook", "électronique")]),
                ("Spacecraft Mission Operations (édition anglaise)", [("en", "print", "imprimé"), ("en", "ebook", "électronique")])]
        this_lbl = "cet exemplaire"
    else:
        rows = [("Spacecraft Mission Operations", [("en", "print", "print"), ("en", "ebook", "electronic")]),
                ("Exploitation des missions spatiales (French edition)", [("fr", "print", "print"), ("fr", "ebook", "electronic")])]
        this_lbl = "this copy"
    isbn_lines = []
    for ttl, parts in SER.isbn_rows(BOOK_ID, lang, lang, "print" if PRINT else "ebook"):
        isbn_lines.append(f'<p class="isbn"><span class="t">{html.escape(ttl)}</span><br>' + "<br>".join(html.escape(x) for x in parts) + "</p>")
    credits = ('<div class="credits">' + f'<p class="lic">{html.escape(licence)}</p><p>{html.escape(lic_body)}</p>'
               + f'<p class="thanks">{html.escape(thanks)}</p>' + "".join(f"<p>{html.escape(n)}</p>" for n in notes)
               + logo_html + "".join(isbn_lines)
               + f'<p>{html.escape(PUBLISHER[lang])} · {html.escape(edition)} · {today}</p></div>')
    return cover + titlepage + credits + SER.series_html(BOOK_ID, lang)


BACK = {
    "en": [
        "What does it take to fly a small satellite once it has left the launcher? <em>Spacecraft Mission Operations</em> "
        "answers from the operations room: the positions and their authority, the voice loop, the mission control system, "
        "procedures, planning, flight dynamics, ground stations and the archive, then the mission itself from first "
        "acquisition of signal to disposal.",
        "One spacecraft carries the book: EOSAT-1, a 6U Earth-observation CubeSat in a Sun-synchronous orbit, flown on an "
        "open simulator and mission control system. Its seventy-three procedures are printed as operations reference cards, read "
        "the way a console operator reads them under time pressure: what must be true first, what to send, what to see, "
        "when to stop and where to go next.",
        "Grounded in ECSS, CCSDS and NASA practice, the book treats every subsystem from the operator’s view: what you "
        "monitor, what you command and what goes wrong. It is volume O1 of the open space book series, which "
        "begins with <em>Concurrent Spacecraft Design</em>. Free to read, share and adapt under CC BY 4.0, in English and French.",
    ],
    "fr": [
        "Que faut-il pour conduire un petit satellite une fois qu’il a quitté son lanceur&#8239;? <em>Exploitation des missions "
        "spatiales</em> répond depuis la salle de contrôle&#8239;: les postes et leur autorité, la boucle vocale, le "
        "système de contrôle de mission, les procédures, la planification, la dynamique du vol, les stations sol et "
        "l’archive, puis la mission elle-même, de la première acquisition du signal jusqu’au retrait de service.",
        "Un seul satellite porte le livre&#8239;: EOSAT-1, un CubeSat 6U d’observation de la Terre en orbite héliosynchrone, "
        "conduit sur un simulateur et un système de contrôle de mission ouverts. Ses soixante-treize procédures sont imprimées "
        "sous forme de fiches de référence d’exploitation, lues comme les lit un opérateur en console sous la pression du temps&#8239;: ce qui doit être "
        "vrai d’abord, ce qu’il faut envoyer, ce qu’il faut voir, quand s’arrêter et où aller ensuite.",
        "Ancré dans les pratiques de l’ECSS, du CCSDS et de la NASA, le manuel traite chaque sous-système du point de vue de "
        "l’opérateur&#8239;: ce que l’on surveille, ce que l’on commande et ce qui tourne mal. C’est le volume O1 de la "
        "collection ouverte de manuels spatiaux, qui commence par <em>Conception concourante d’engins spatiaux</em>. Libre de lecture, de partage et "
        "d’adaptation sous licence CC BY 4.0, en français et en anglais.",
    ],
}


def back_cover(lang: str) -> str:
    if INTERIOR:
        return ""
    panel = HERE / "cover" / f"series_back_{lang}.png"    # series e-book panel (make_series_cover.py --panels)
    if panel.is_file():
        return f'<div class="backcover"><img class="art" src="{panel.as_uri()}" alt=""></div>'
    fr = lang == "fr"
    title = FR["title"] if fr else TITLE
    num = ISBN[(lang, "print" if PRINT else "ebook")]
    tag = "MANUEL LIBRE · CC BY 4.0" if fr else "OPEN TEXTBOOK · CC BY 4.0"
    body = "".join(f"<p>{t}</p>" for t in BACK[lang])
    code = ""
    if num:
        bc = COVER_DIR / f"isbn_{num.replace('-', '')}.svg"
        code = f'<img class="ean" src="{bc.as_uri()}" alt="ISBN {num}">' if bc.is_file() else f'<div class="isbntba">ISBN {num}</div>'
    else:
        code = f'<div class="isbntba">{html.escape(ISBN_TBA[lang])}</div>'
    return (f'<div class="backcover"><div class="inner"><p class="tag">{tag}</p>'
            f'<h1>{html.escape(title)}</h1>{body}</div>'
            f'<div class="foot"><p>{html.escape(PUBLISHER[lang])}<br>{html.escape(PUBDATE[lang])}</p>{code}</div></div>')


def css() -> str:
    bleed = ("bleed: 0.125in;" if INTERIOR else "bleed: 0.125in; marks: crop;") if PRINT else ""
    coverbleed = (".cover, .backcover { overflow: visible; }\n"
                  ".cover img.art { top: -0.125in; left: -0.125in; width: 6.39in; height: 9.46in; }") if PRINT else ""
    out = (CSS + CARD_CSS + SER.SERIES_CSS).replace("FONTDIR", FONT_DIR.as_uri()).replace("COVERBLEED", coverbleed).replace("BLEED", bleed)
    if INTERIOR:                      # white stock: no cream fill on the pages
        out = out.replace("#fffce9", "#ffffff")
    return out


FR_CSS_EXTRA = r"""
p, li, td, blockquote { hyphens: auto; }
h1, h2, h3, h4, th, code, pre, .cover *, .titlepage *, .card td, .quick td { hyphens: manual; }
"""


# ----------------------------------------------------------------------------------- card report
def _boxes_by_id(doc):
    """{element id: [(page_index, top_y, height)]} from WeasyPrint's laid-out boxes."""
    found: dict = {}

    def walk(box, pi):
        el = getattr(box, "element", None)
        if el is not None:
            i = el.get("id")
            if i and i.startswith("card-"):
                found.setdefault(i, []).append((pi, box.position_y, box.margin_height()))
        for ch in getattr(box, "children", []) or []:
            walk(ch, pi)
    for pi, page in enumerate(doc.pages):
        walk(page._page_box, pi)
    return found


def card_report(doc, rendered: set, blocks_order: list[str]) -> list[str]:
    found = _boxes_by_id(doc)
    msgs = []
    for cid in blocks_order:
        start = found.get(f"card-{cid}")
        if not start:
            msgs.append(f"{cid}: not found in layout")
            continue
        p0 = min(x[0] for x in start)
        pages = sorted({x[0] for x in start})
        qin = found.get(f"card-{cid}-in")
        if qin:   # quick card
            outer_h = max(x[2] for x in start if x[0] == p0)
            inner_h = max(x[2] for x in qin)
            ok = inner_h <= outer_h + 0.5 and len(pages) == 1
            msgs.append(f"{cid}: quick card on p.{p0 + 1}; content {inner_h / 96:.2f} in of {outer_h / 96:.2f} in"
                        + ("" if ok else "  ** OVERFLOW: shorten the quick block **"))
            continue
        brief_end = found.get(f"card-{cid}-briefend", [(None,)])[0][0]
        do = found.get(f"card-{cid}-do")
        do_p = min(x[0] for x in do) if do else None
        end_p = found.get(f"card-{cid}-end", [(None,)])[0][0]
        folio = p0 + 1
        verso = folio % 2 == 0
        line = f"{cid}: starts p.{folio} ({'verso' if verso else 'RECTO'})"
        probs = []
        if brief_end is not None and brief_end != p0:
            probs.append(f"brief side runs onto p.{brief_end + 1}")
        if do_p is not None:
            line += f", steps p.{do_p + 1}"
            if end_p is not None and end_p != do_p:
                line += f"–{end_p + 1}"
                probs.append(f"steps overflow the facing page by {end_p - do_p} page(s)")
        if "spread" in cid or True:
            if not verso and do_p is not None and do_p != p0:
                probs.append("spread does not open on a verso")
        msgs.append(line + ("" if not probs else "  ** " + "; ".join(probs) + " **"))
    return msgs


# ----------------------------------------------------------------------------------- render
def _math_src(text: str) -> str:
    """_render_math writes src="../assets/figures/_math/…", relative to design/docs/oer. This book
    lays out from books/O1-…, where that path finds nothing and WeasyPrint prints the alt text
    (the TeX source) in place of the equation. Point the images at the cache itself."""
    cache = (DOCS / "assets" / "figures" / "_math").as_uri()
    return text.replace('src="../assets/figures/_math/', f'src="{cache}/')


def render(md_text: str, out_pdf: pathlib.Path, html_out: pathlib.Path | None, report: pathlib.Path | None = None) -> pathlib.Path:
    from weasyprint import HTML
    sys.path.insert(0, str(DOCS))
    from _render_math import transform
    prepped = _math_src(transform(md_text)[0])
    part_re = FR["part_re"] if LANG == "fr" else r"^# (Part [IVX]+ — .*)$"
    # Fit rules for spreads, applied card by card after a layout, in this order (author ruling 27; the text is never cut):
    #   1. brief runs past the verso and carries the console-notes lines -> drop the console-notes lines;
    #   2. brief still runs past the verso -> set the brief in the tight style (TIGHT_BRIEF);
    #   3. steps run past the recto -> set the do side in the tight style (TIGHT_DO).
    for attempt in (1, 2, 3):
        NOTES_PRINTED.clear()
        doc, body, rendered = _layout(prepped, part_re, html_out, HTML)
        order = re.findall(r'<section class="(?:card|quick) [^"]*" id="card-([A-Z]+-\d{3})"', body)
        msgs = card_report(doc, rendered, order)
        changed = []
        for m in msgs:
            cid = m.split(":")[0]
            if "brief side runs onto" in m:
                if cid in NOTES_PRINTED:
                    NO_NOTES.add(cid)
                    changed.append(f"{cid} console notes dropped")
                elif cid not in TIGHT_BRIEF:
                    TIGHT_BRIEF.add(cid)
                    changed.append(f"{cid} tight brief")
            if "steps overflow" in m and cid not in TIGHT_DO:
                TIGHT_DO.add(cid)
                changed.append(f"{cid} tight steps")
        if not changed or attempt == 3:
            break
        print(f"  fit rules applied: {'; '.join(changed)}; laying out again")
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    doc.write_pdf(out_pdf, pdf_tags=True)

    def _tags(cid):
        t = [x for x, on in (("console notes dropped", cid in NO_NOTES), ("tight brief", cid in TIGHT_BRIEF),
                             ("tight steps", cid in TIGHT_DO)) if on]
        return f"  [{'; '.join(t)}]" if t else ""
    msgs = [m + _tags(m.split(":")[0]) for m in msgs]
    print(f"  pages: {len(doc.pages)}; cards rendered: {len(order)}")
    for m in msgs:
        print("  card " + m)
    if FR_FALLBACK and LANG == "fr":
        print(f"  French text missing (English printed) on cards: {', '.join(sorted(FR_FALLBACK))}")
    if report:
        report.write_text("\n".join(msgs) + "\n", encoding="utf-8")
    return out_pdf



def _prefer_fr_figures(body: str) -> str:
    """As Book 1: point each <img src="…/x.png|svg"> at x_fr.png|svg when that French figure exists."""
    import pathlib as _pl
    swapped, kept = [], []
    def _swap(m):
        src = m.group(2); p = _pl.Path(src)
        if p.stem.endswith("_fr") or p.suffix.lower() not in (".png", ".svg") or p.parent.name == "_math":
            return m.group(0)       # rendered maths (figures/_math/m_*.svg) is language-neutral: not counted
        fr = p.with_name(f"{p.stem}_fr{p.suffix}")
        if (HERE / fr).is_file():
            swapped.append(p.name); return f"{m.group(1)}{fr.as_posix()}{m.group(3)}"
        kept.append(p.name); return m.group(0)
    body = re.sub(r'(<img\b[^>]*\bsrc=")([^"]+)(")', _swap, body)
    print(f"  figures: {len(swapped)} French, {len(kept)} English fallback")
    return body

def _layout(prepped: str, part_re: str, html_out, HTML):
    """Markdown (math already transformed) -> laid-out WeasyPrint document, body HTML and the set of rendered cards."""
    from _render_math import transform
    body, rendered = md_to_body(prepped, part_re=part_re)
    if LANG == "fr":
        from _i18n_build import heading_ids, remap_heading_ids
        en_body, _ = md_to_body(transform(concatenate("en", ONLY, EXTRA))[0])
        body = remap_heading_ids(body, heading_ids(en_body), "OPS FR")
        body = _prefer_fr_figures(body)
        toc = _toc_from_html(body, FR["contents"])
    else:
        toc = build_toc(prepped)
    lang = LANG
    title = FR["title"] if lang == "fr" else TITLE
    doc_html = (f'<!doctype html><html lang="{lang}" data-title="{html.escape(title)}"><head><meta charset="utf-8">'
                f'<style>{css()}{FR_CSS_EXTRA if lang == "fr" else ""}</style></head><body>'
                f'{front_pages(lang)}{toc}{body}{back_cover(lang)}</body></html>')
    if html_out:
        html_out.write_text(doc_html, encoding="utf-8")
    import a11y_html                                    # books/kit: alt text for covers and inline SVG
    doc_html = a11y_html.fill(doc_html, SER.t(SER.volume(BOOK_ID)["title"], LANG), LANG)
    doc = HTML(string=doc_html, base_url=str(HERE) + "/").render()
    return doc, body, rendered


def _toc_from_html(body: str, title: str) -> str:
    items = []
    for m in re.finditer(r'<h([12])\b[^>]*\sid="([^"]*)"[^>]*>([\s\S]*?)</h\1>', body):
        lvl, hid, inner = int(m.group(1)), m.group(2), m.group(3)
        text = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        if lvl == 2 and not re.match(r"^\d+\.\d+ ", text) and not re.match(r"^[A-D]\.\d+ ", text):
            continue
        cls = f"l{lvl} part" if lvl == 1 and re.match(r"^(Part|Partie) [IVX]+", text) else f"l{lvl}"
        items.append(f'<li class="{cls}"><a href="#{hid}">{html.escape(text)}</a></li>')
    return f'<div class="toc"><h1>{html.escape(title)}</h1><ul>{"".join(items)}</ul></div>'


def check_fonts() -> None:
    """Refuse to build unless every bundled font file named in the CSS is present (no system fonts are used)."""
    need = ["CrimsonText-Regular.ttf", "Montserrat-Regular.ttf", "DejaVuSansMono.ttf", "DejaVuSerif.ttf"]
    missing = [f for f in need if not (FONT_DIR / f).is_file()]
    if missing:
        sys.exit(f"bundled fonts missing from {FONT_DIR}: {', '.join(missing)}")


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
    ap.add_argument("--lang", choices=("en", "fr"), default="en")
    ap.add_argument("--print", dest="print_", action="store_true",
                    help="print interior: 0.125 in bleed on every page, no crop marks, white page, no front or "
                         "back cover (the case wrap is separate), padded to a multiple of 4 (-> *_print.pdf)")
    ap.add_argument("--interior", dest="print_", action="store_true", help="same as --print (old name)")
    ap.add_argument("--only", help="comma-separated chapter numbers to include, e.g. 00,20 (partial build)")
    ap.add_argument("--extra", action="append", help="extra Markdown file(s) to include, sorted by file name")
    ap.add_argument("--out", type=pathlib.Path, help="output PDF path")
    ap.add_argument("--report", type=pathlib.Path, help="write the card report here")
    ap.add_argument("--cards", action="append", type=pathlib.Path, help="extra card directory searched before cards/ (tests)")
    args = ap.parse_args()
    global LANG, PRINT, INTERIOR, OUT_PDF, ONLY, EXTRA
    LANG = args.lang
    PRINT = INTERIOR = args.print_
    CARD_DIRS.extend(p.resolve() for p in (args.cards or []))
    ONLY = [x.strip().zfill(2) for x in args.only.split(",")] if args.only else None
    EXTRA = [str(pathlib.Path(e).resolve()) for e in (args.extra or [])]
    out = args.out or (FR["out_pdf"] if LANG == "fr" else OUT_PDF)
    if PRINT and not args.out:
        out = out.with_name(out.stem + "_print.pdf")
    if LANG == "fr" and not chapter_files("fr", ONLY) and not EXTRA:
        sys.exit(f"no French chapters in {FR['chapters']} yet")
    check_fonts()
    md = concatenate(LANG, ONLY, EXTRA)
    combined = FR["combined"] if LANG == "fr" else HERE / "book.md"
    combined.write_text(md, encoding="utf-8")
    pdf = render(md, out, args.html, args.report)
    if INTERIOR:
        print(f"  interior padded to {pad_to_four(pdf)} pages (multiple of 4)")
    import fix_fonts                                   # books/kit: font flags Acrobat rejects; title, language, tab order
    fix_fonts.fix_pdfs([str(pdf)])
    print(f"-> {pdf} ({pdf.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
