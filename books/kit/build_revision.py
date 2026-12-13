#!/usr/bin/env python3
"""E-book PDFs of a revision under review of a published volume (the `revision:` block of a volume in
books/series.yaml), for the reviewers' drafts library. The published edition is never touched.

Reuses the volume's own WeasyPrint build (today only O1: ../O1-spacecraft-mission-operations/build_ops.py)
on the current sources, with these differences:

* the output goes to books/<folder>/pdf/<revision pdf name>.pdf, never to design/docs/pdf and never under
  a published name (checked before the build, and the published PDFs' SHA-256 are compared after it);
* the front cover carries a band with the revision label, its date and the edition it revises;
* the title page and the credits page give the revision and the base edition, with a note that this copy
  is for review and that the published edition is unchanged;
* left-hand running heads read "<title> · Revision 1 for review", and every page but the covers carries
  the revision and its date at the foot, in the outer corner.

    python3 books/kit/build_revision.py O1               # English and French e-books
    python3 books/kit/build_revision.py O1 --lang fr     # one language
    python3 books/kit/build_revision.py O1 --print       # print interiors (…_REVISION1_print.pdf), if wanted

Then pack it with the drafts: python3 books/kit/publish_drafts.py
"""
from __future__ import annotations

import argparse
import hashlib
import html
import importlib.util
import pathlib
import re
import sys
import time

KIT = pathlib.Path(__file__).resolve().parent
BOOKS = KIT.parent
sys.path.insert(0, str(KIT))
import paths as SP  # noqa: E402
import series as SER  # noqa: E402

ENGINES = {"O1": "build_ops.py"}          # volumes whose own build can make a revision

REV_CSS = """
@page :left  { @top-center { content: string(running-title) " · REVSHORT"; }
               @bottom-left { content: "REVFOOT"; font-family: 'Montserrat'; font-size: 6.6pt; color: #6b6b6b;
                              vertical-align: top; padding-top: 17pt; } }
@page :right { @bottom-right { content: "REVFOOT"; font-family: 'Montserrat'; font-size: 6.6pt; color: #6b6b6b;
                               vertical-align: top; padding-top: 17pt; text-align: right; } }
@page cover  { @bottom-left { content: none } @bottom-right { content: none } }
@page back   { @bottom-left { content: none } @bottom-right { content: none } }
.cover .revband { position: absolute; top: 0; left: 0; right: 0; height: 0.62in; background: ACCENT;
  color: #fff; font-family: 'Montserrat'; padding: 0.1in 0.55in 0 0.55in; }
.cover .revband p { margin: 0; color: #fff; text-align: left; }
.cover .revband p.l1 { font-weight: 700; font-size: 10.5pt; letter-spacing: 1.2pt; text-transform: uppercase; }
.cover .revband p.l2 { font-weight: 400; font-size: 7.6pt; margin-top: 3pt; }
.credits p.revnote { font-style: normal; color: #1a1a1a; border-left: 2.5pt solid ACCENT; padding-left: 7pt; }
.titlepage p.revision { margin-top: 10pt; font-family: 'Montserrat'; font-weight: 600; font-size: 9.5pt;
  color: ACCENT; text-align: center; }
"""

WORDS = {
    "en": dict(revises="Revises the published edition ({base}).",
               copy="This copy is a revision for the author’s review, built from the current sources. "
                    "It is not the published edition and should not be redistributed. The published edition, "
                    "with the ISBNs below, is unchanged until the revision is accepted.",
               foot="{short} · {date}"),
    "fr": dict(revises="Révise l’édition publiée ({base}).",
               copy="Cet exemplaire est une révision soumise à la relecture de l’auteur, produite à partir des sources "
                    "actuelles. Ce n’est pas l’édition publiée ; merci de ne pas le diffuser. L’édition publiée, "
                    "avec les ISBN ci-dessous, reste inchangée tant que la révision n’est pas acceptée.",
               foot="{short} · {date}"),
}


def _css_str(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def outputs(vid: str, lang: str, print_: bool = False) -> pathlib.Path:
    """Where a revision PDF is written: books/<folder>/pdf/<revision stem>[_print].pdf."""
    v = SER.volume(vid)
    r = v.get("revision") or {}
    stem = (r.get("pdf") or {}).get(lang)
    if not stem:
        raise SystemExit(f"{vid} has no revision in {lang} in books/series.yaml")
    return BOOKS / v["folder"] / "pdf" / (f"{stem}_print.pdf" if print_ else f"{stem}.pdf")


def published_files(vid: str) -> list[pathlib.Path]:
    """Every released file of the volume in design/docs/pdf (e-books, print interiors, case wraps)."""
    v = SER.volume(vid)
    out = []
    for stem in (v.get("pdf") or {}).values():
        out += sorted(SP.PDF.glob(f"{stem}.pdf")) + sorted(SP.PDF.glob(f"{stem}_print.pdf"))
        out += sorted(SP.PDF.glob(f"{stem}_cover_*.pdf"))
    return sorted(set(out))


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def guard(out: pathlib.Path) -> None:
    """Refuse an output path that could overwrite a published edition."""
    out = out.resolve()
    if out.parent == SP.PDF.resolve() or SP.PDF.resolve() in out.parents:
        raise SystemExit(f"refusing to write a revision into {SP.PDF}: {out}")
    if out.stem in SER.published_pdf_stems():
        raise SystemExit(f"refusing to write a revision under a published name: {out.name}")
    if "REVISION" not in out.stem:
        raise SystemExit(f"a revision file name must contain REVISION: {out.name}")


def load_engine(vid: str):
    v = SER.volume(vid)
    if vid not in ENGINES:
        raise SystemExit(f"no revision build for {vid} (known: {', '.join(ENGINES)})")
    path = BOOKS / v["folder"] / ENGINES[vid]
    spec = importlib.util.spec_from_file_location(f"build_rev_{vid}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def configure(B, vid: str, lang: str) -> None:
    v = SER.volume(vid)
    r = v["revision"]
    w = WORDS[lang]
    label, short, date, base = (SER.t(r[k], lang) for k in ("label", "short", "date", "base"))
    note = SER.t(r["note"], lang)
    accent = v.get("mark", v["accent"])
    esc = html.escape
    revises = w["revises"].format(base=base)

    orig_front = B.front_pages

    def front_pages(lg):
        h = orig_front(lg)
        band = (f'<div class="revband"><p class="l1">{esc(short)} · {esc(date)}</p>'
                f'<p class="l2">{esc(revises)}</p></div>')
        h, n = re.subn(r'(<div class="cover(?: type)?">)([\s\S]*?)(</div>)',
                       lambda m: m.group(1) + m.group(2) + band + m.group(3), h, count=1)
        if not B.INTERIOR and not n:
            raise SystemExit("revision build: no cover found to mark")
        h, n = re.subn(r'(<p class="edition">[\s\S]*?</p>)',
                       lambda m: m.group(1) + f'<p class="revision">{esc(label)} · {esc(date)}<br>{esc(revises)}</p>',
                       h, count=1)
        if not n:
            raise SystemExit("revision build: no title-page edition line found")
        h, n = re.subn(r'(<div class="credits">)',
                       lambda m: m.group(1) + f'<p class="revnote">{esc(label)}, {esc(date)}. {esc(note)} '
                                              f'{esc(w["copy"])}</p>', h, count=1)
        if not n:
            raise SystemExit("revision build: no credits page found")
        return h
    B.front_pages = front_pages

    orig_css = B.css

    def css():
        return orig_css() + (REV_CSS.replace("ACCENT", accent)
                             .replace("REVSHORT", _css_str(short))
                             .replace("REVFOOT", _css_str(w["foot"].format(short=short, date=date))))
    B.css = css


def build(vid: str, lang: str, print_: bool = False, html_out=None) -> pathlib.Path:
    out = outputs(vid, lang, print_)
    guard(out)
    before = {p: sha256(p) for p in published_files(vid)}
    B = load_engine(vid)
    configure(B, vid, lang)
    B.LANG, B.PRINT, B.INTERIOR, B.ONLY, B.EXTRA = lang, print_, print_, None, []
    B.check_fonts()
    md = B.concatenate(lang)
    t0 = time.time()
    pdf = B.render(md, out, html_out)
    if print_:
        print(f"  interior padded to {B.pad_to_four(pdf)} pages (multiple of 4)")
    import fix_fonts
    fix_fonts.fix_pdfs([str(pdf)])
    changed = [p.name for p, h in before.items() if not p.is_file() or sha256(p) != h]
    if changed:
        raise SystemExit(f"published files changed during the revision build: {changed}")
    print(f"-> {pdf} ({pdf.stat().st_size / 1e6:.1f} MB, {time.time() - t0:.0f} s); "
          f"{len(before)} published files unchanged")
    return pdf


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vid", help="volume id with a revision in books/series.yaml (e.g. O1)")
    ap.add_argument("--lang", choices=("en", "fr"), action="append",
                    help="language (repeatable; default: every language of the volume)")
    ap.add_argument("--print", dest="print_", action="store_true", help="print interior (…_print.pdf)")
    ap.add_argument("--html", type=pathlib.Path, help="also keep the intermediate HTML (one language)")
    a = ap.parse_args()
    if not SER.revision(a.vid):
        raise SystemExit(f"{a.vid} has no revision: block in books/series.yaml")
    for lang in a.lang or SER.volume(a.vid)["languages"]:
        print(f"== {a.vid} revision {SER.revision(a.vid)['number']} ({lang})")
        build(a.vid, lang, a.print_, a.html)


if __name__ == "__main__":
    main()
