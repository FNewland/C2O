"""Accessibility fixes applied to the finished HTML before WeasyPrint lays it out (D1, O1).

WeasyPrint's tagged output takes a figure's alternate text from an <img alt> or, for inline
SVG, from its <title>. alt="" or an SVG without <title> leaves the figure with no text, which
Acrobat's checker reports. This fills both: covers get the book title, inline SVG figures get
their caption.
"""
from __future__ import annotations

import html
import re

_TAG = re.compile(r"<[^>]+>")


def _plain(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(_TAG.sub("", s))).strip()


def fill(doc: str, title: str, lang: str = "en") -> str:
    front = "Couverture" if lang == "fr" else "Front cover"
    back = "Quatrième de couverture" if lang == "fr" else "Back cover"
    doc = re.sub(r'(<div class="cover"><img class="art" [^>]*?)alt=""',
                 lambda m: f'{m.group(1)}alt="{html.escape(front + " : " if lang == "fr" else front + ": ")}{html.escape(title)}"', doc)
    doc = re.sub(r'(<div class="backcover"><img class="art" [^>]*?)alt=""',
                 lambda m: f'{m.group(1)}alt="{html.escape(back + " : " if lang == "fr" else back + ": ")}{html.escape(title)}"', doc)

    # inline SVG with no <title>: use the caption that follows it
    out, pos = [], 0
    for m in re.finditer(r"<svg\b[^>]*>", doc):
        start = m.start()
        end = doc.find("</svg>", start)
        if end < 0:
            continue
        block = doc[start:end]
        if "<title" in block or start < pos:
            continue
        cap = re.search(r'<p class="figcap">([\s\S]*?)</p>', doc[end:end + 4000])
        text = _plain(cap.group(1)) if cap else ""
        if not text:
            continue
        out.append(doc[pos:m.end()])
        out.append(f"<title>{html.escape(text[:400])}</title>")
        pos = m.end()
    out.append(doc[pos:])
    return "".join(out)
