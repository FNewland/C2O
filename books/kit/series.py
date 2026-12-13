#!/usr/bin/env python3
"""The series register (books/series.yaml) as Python, HTML and LaTeX.

    python3 series.py tex O2 > ../O2-signals-from-orbit/series_generated.tex
    python3 series.py check

Used by the WeasyPrint builds (Books D1, O1) for the "In this series" page and the
credits-page ISBN lines, by the LaTeX builds (O2, O3) through generated .tex files,
and by make_series_cover.py for spine numbers, accents and barcodes.
"""
from __future__ import annotations

import html
import sys
from functools import lru_cache

import yaml

sys.path.insert(0, __import__("os").path.dirname(__file__))
from paths import SERIES  # noqa: E402

L10N = {
    "en": dict(heading="In this series", this_book="This book", pending="ISBN to be assigned",
               print="print", ebook="electronic", this_copy="this copy",
               status={"forthcoming": "", "in-production": "In production", "planned": "Planned", "draft": "First draft"},
               edition_of="edition", other_lang={"fr": "French edition", "en": "English edition"},
               intro="{title} is one volume of a series of open space textbooks, each free to read, share and adapt "
                     "under the Creative Commons Attribution 4.0 licence, and all set in the same style. Each can be "
                     "read on its own; where they meet, they refer to each other by title. Volumes are numbered by "
                     "strand: D design and systems, S spacecraft subsystems, P payloads, V verification and launch, "
                     "O operations, L law and sustainability."),
    "fr": dict(heading="Dans la même collection", this_book="Ce livre", pending="ISBN à attribuer",
               print="imprimé", ebook="électronique", this_copy="cet exemplaire",
               status={"forthcoming": "", "in-production": "En production", "planned": "Prévu", "draft": "Première ébauche"},
               edition_of="édition", other_lang={"fr": "édition française", "en": "édition anglaise"},
               intro="{title} est un volume d’une collection de manuels spatiaux libres, que chacun peut lire, "
                     "partager et adapter sous la licence Creative Commons Attribution 4.0, tous composés dans le "
                     "même style. Chacun se lit seul ; lorsqu’ils se recoupent, ils se citent par leur titre. Les "
                     "volumes sont numérotés par filière : D conception et systèmes, S sous-systèmes, P charges "
                     "utiles, V vérification et lancement, O exploitation, L droit et durabilité."),
}


@lru_cache
def register() -> dict:
    return yaml.safe_load(SERIES.read_text(encoding="utf-8"))


def volume(vid: str) -> dict:
    for v in register()["volumes"]:
        if v["id"] == vid:
            return v
    raise KeyError(vid)


def t(d: dict, lang: str) -> str:
    """A localised field, falling back to English (O2 and O3 are English-only)."""
    return d.get(lang) or d["en"]


def revision(vid: str) -> dict | None:
    """The revision under review of a published volume (its `revision:` block), or None."""
    return volume(vid).get("revision")


def revisions() -> list[dict]:
    """Published volumes that carry a revision under review, in register order."""
    return [v for v in register()["volumes"] if v.get("revision") and v.get("status") != "draft"]


def revision_id(vid: str) -> str:
    """The drafts-library id of a volume's revision: O1 revision 1 -> O1R1."""
    return f"{vid}R{int(revision(vid)['number'])}"


def published_pdf_stems() -> set[str]:
    """The file stems of every published edition (the `pdf` names). A revision never writes these."""
    out = set()
    for v in register()["volumes"]:
        if v.get("status") == "draft":
            continue
        for stem in (v.get("pdf") or {}).values():
            out |= {stem, f"{stem}_print"}
    return out


def isbn(vid: str, lang: str, fmt: str) -> str | None:
    return volume(vid)["isbn"].get(lang, {}).get(fmt)


def isbn_rows(vid: str, lang: str, this_lang: str, this_fmt: str) -> list[tuple[str, list[str]]]:
    """[(title line, ["ISBN … (print — this copy)", …]), …] for every language edition of a volume,
    this copy's language first."""
    v = volume(vid)
    w = L10N[lang]
    langs = [this_lang] + [x for x in v["languages"] if x != this_lang]
    rows = []
    for lg in langs:
        ttl = t(v["title"], lg)
        if lg != this_lang:
            ttl += f" ({w['other_lang'][lg]})"
        parts = []
        for fmt in ("print", "ebook"):
            num = v["isbn"].get(lg, {}).get(fmt)
            mark = f" — {w['this_copy']}" if (lg, fmt) == (this_lang, this_fmt) else ""
            parts.append(f"ISBN {num} ({w[fmt]}{mark})" if num else f"{w['pending']} ({w[fmt]}{mark})")
        rows.append((ttl, parts))
    return rows


def series_html(vid: str, lang: str) -> str:
    """The "In this series" page for a WeasyPrint build."""
    w = L10N[lang]
    reg = register()
    this = volume(vid)
    out = [f'<div class="seriespage"><h2 class="nonum">{w["heading"]}</h2>',
           f'<p class="intro">{html.escape(w["intro"].format(title=t(this["title"], lang)))}</p>']
    vols = reg["volumes"]
    if this.get("status") == "draft":       # draft builds list every volume, in strand order
        order = "DSPVOL"
        vols = sorted(vols, key=lambda v: (order.index(v["id"][0]), int(v["id"][1:])))
    else:                                   # published builds leave first drafts out
        vols = [v for v in vols if v.get("status") != "draft"]
    for v in vols:
        note = w["this_book"] if v["id"] == vid else w["status"].get(v["status"], "")
        out.append(f'<div class="vol"><span class="num" style="background:{v.get("mark", v["accent"])}">{v["id"]}</span>'
                   f'<div class="txt"><p class="vt">{html.escape(t(v["title"], lang))}'
                   + (f' <span class="note">· {html.escape(note)}</span>' if note else "")
                   + f'</p><p class="va">{html.escape(t(v["about"], lang))}</p></div></div>')
    out.append("</div>")
    return "".join(out)


SERIES_CSS = """
.backcover img.art { position: absolute; top: 0; left: 0; width: 6.14in; height: 9.21in; margin: 0; max-width: none; }
.seriespage { break-before: page; break-after: page; }
.seriespage h2 { font-family: 'Montserrat'; font-weight: 600; font-size: 14.5pt; margin: 0 0 10pt; }
.seriespage p.intro { font-size: 9.6pt; line-height: 1.55; margin: 0 0 14pt; }
.seriespage .vol { display: flex; gap: 10pt; margin: 0 0 11pt; break-inside: avoid; }
.seriespage .num { flex: 0 0 26pt; height: 26pt; color: #fff; font-family: 'Montserrat'; font-weight: 800;
  font-size: 10pt; display: flex; align-items: center; justify-content: center; }
.seriespage .txt { flex: 1; }
.seriespage p.vt { font-family: 'Montserrat'; font-weight: 600; font-size: 9.4pt; margin: 0 0 2pt; }
.seriespage p.vt .note { font-weight: 400; color: #6b6b6b; }
.seriespage p.va { font-size: 9.2pt; line-height: 1.45; margin: 0; color: #2a2a2a; }
"""


def tex_escape(s: str) -> str:
    rep = {"&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_", "’": "'", "—": "---", "–": "--"}
    return "".join(rep.get(c, c) for c in s)


def series_tex(vid: str) -> str:
    """LaTeX for the O2/O3 builds: \\seriesintro, \\seriesvol entries and the ISBN lines.
    The book's own style defines \\seriesvol{num}{accent hex}{title}{note}{about} and the
    seriespage environment."""
    w = L10N["en"]
    this = volume(vid)
    lines = [f"% Generated by books/kit/series.py from books/series.yaml. Do not edit; rebuild.",
             r"\begin{seriespage}",
             tex_escape(w["intro"].format(title=r"\emph{" + t(this["title"], "en") + "}")) + r"\par\medskip"]
    for v in register()["volumes"]:
        note = w["this_book"] if v["id"] == vid else w["status"].get(v["status"], "")
        lines.append(rf"\seriesvol{{{v['id']}}}{{{v.get('mark', v['accent']).lstrip('#').upper()}}}{{{tex_escape(t(v['title'], 'en'))}}}"
                     rf"{{{tex_escape(note)}}}{{{tex_escape(t(v['about'], 'en'))}}}")
    lines.append(r"\end{seriespage}")
    return "\n".join(lines) + "\n"


def isbn_tex(vid: str, fmt: str) -> str:
    """ISBN lines for the credits page of an English-only LaTeX volume, this copy marked."""
    rows = isbn_rows(vid, "en", "en", fmt)
    return r"\\".join(tex_escape(p) for p in rows[0][1])


def latex_bundle(vid: str) -> str:
    """series_generated.tex for a LaTeX volume: \\seriesisbnprint, \\seriesisbnebook (this copy marked)
    and \\seriespagecontent (the "In this series" page). The book's style defines the seriespage
    environment and \\seriesvol."""
    body = series_tex(vid)
    return ("% Generated by books/kit/series.py from books/series.yaml. Do not edit; run the book's build.py.\n"
            f"\\newcommand\\seriesisbnprint{{{isbn_tex(vid, 'print')}}}\n"
            f"\\newcommand\\seriesisbnebook{{{isbn_tex(vid, 'ebook')}}}\n"
            "\\newcommand\\seriespagecontent{%\n" + body.split("\n", 1)[1] + "}\n")


def check() -> int:
    bad = 0
    seen = set()
    for v in register()["volumes"]:
        for lg, d in v["isbn"].items():
            for fmt, num in d.items():
                if not num:
                    continue
                digits = num.replace("-", "")
                s = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(digits[:12]))
                if (10 - s % 10) % 10 != int(digits[12]):
                    print(f"bad check digit {v['id']} {lg} {fmt} {num}")
                    bad += 1
                if num in seen:
                    print(f"duplicate ISBN {num}")
                    bad += 1
                seen.add(num)
    published = published_pdf_stems()
    for v in revisions():
        r = v["revision"]
        for key in ("label", "date", "base", "note", "pdf"):
            for lg in v["languages"]:
                if not (r.get(key) or {}).get(lg):
                    print(f"{v['id']} revision: no {key} in {lg}")
                    bad += 1
        for lg, stem in (r.get("pdf") or {}).items():
            if stem in published or f"{stem}_print" in published or "REVISION" not in stem:
                print(f"{v['id']} revision: pdf name {stem!r} must differ from every published name and contain REVISION")
                bad += 1
    print(f"{len(seen)} ISBNs, {len(revisions())} revisions under review, {bad} problems")
    return bad


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "check":
        sys.exit(1 if check() else 0)
    elif cmd == "tex":
        sys.stdout.write(series_tex(sys.argv[2]))
    elif cmd == "latex":
        sys.stdout.write(latex_bundle(sys.argv[2]))
    elif cmd == "isbn-tex":
        sys.stdout.write(isbn_tex(sys.argv[2], sys.argv[3]) + "\n")
    else:
        raise SystemExit(__doc__)
