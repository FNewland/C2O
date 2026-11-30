#!/usr/bin/env python3
"""Build the LaTeX volumes of the series (O2 Signals from Orbit, O3 SSA Analysis).

    python3 books/kit/build_latex.py O3            # e-book and print interior
    python3 books/kit/build_latex.py O2 --only ebook
    python3 books/kit/build_latex.py O2 --no-covers   # keep the existing cover panels

Steps:
  1. series_generated.tex from books/series.yaml (ISBNs with "this copy" marked, "In this series").
  2. E-book cover panels (cover/series_front_en.png, series_back_en.png) from make_series_cover.py.
  3. E-book: XeLaTeX on main.tex, trim size, cream page, covers inside
     -> design/docs/pdf/<stem>.pdf
  4. Print interior: XeLaTeX in a folder of links to the book (build/print-src), with the book's print
     switches (0.125 in bleed, white page, no covers) and any print-only folders swapped in (O2 uses its
     untinted plot masters, fig_src, in place of the cream-tinted fig), padded to a multiple of 4 pages
     -> design/docs/pdf/<stem>_print.pdf
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths as SP  # noqa: E402
import series as SER  # noqa: E402
import fix_fonts  # noqa: E402

BOOKS = {
    # print_defs: TeX defined before \documentclass in the print build; swap: print-only folder links
    "O2": dict(print_defs=r"\def\sfobleedopt{}\def\sfowhite{}", swap={"fig": "fig_src"}),
    "O3": dict(print_defs="", swap={}),        # preamble.tex switches on \jobname = main-print
}
SKIP = {"build", ".git", "__pycache__"}


def run(cmd: list[str], cwd: Path, log: Path) -> None:
    with open(log, "w") as f:
        r = subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        tail = log.read_text(errors="replace").splitlines()[-30:]
        raise SystemExit(f"{' '.join(cmd)} failed in {cwd} (log {log}):\n" + "\n".join(tail))


def latexmk(src: Path, tex: str, jobname: str, outdir: Path, log: Path) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    run(["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error",
         f"-jobname={jobname}", f"-outdir={outdir}", tex], src, log)
    return outdir / f"{jobname}.pdf"


def pad_to_four(pdf: Path) -> int:
    from pypdf import PdfReader, PdfWriter
    r = PdfReader(str(pdf))
    n = len(r.pages)
    add = (-n) % 4
    if add:
        w = PdfWriter(clone_from=r)
        last = r.pages[-1]
        for _ in range(add):
            pg = w.add_blank_page(width=float(last.mediabox.width), height=float(last.mediabox.height))
            pg.mediabox, pg.cropbox, pg.bleedbox, pg.trimbox = last.mediabox, last.cropbox, last.bleedbox, last.trimbox
        with open(pdf, "wb") as f:
            w.write(f)
    return n + add


def set_print_boxes(pdf: Path, bleed_in: float = 0.125) -> None:
    """TrimBox = page less the bleed on every side; BleedBox = CropBox = MediaBox."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import RectangleObject
    r = PdfReader(str(pdf))
    w = PdfWriter(clone_from=r)
    b = bleed_in * 72
    for pg in w.pages:
        mb = pg.mediabox
        x0, y0, x1, y1 = (float(v) for v in (mb.left, mb.bottom, mb.right, mb.top))
        full = RectangleObject([x0, y0, x1, y1])
        pg.cropbox = full
        pg.bleedbox = full
        pg.trimbox = RectangleObject([x0 + b, y0 + b, x1 - b, y1 - b])
    with open(pdf, "wb") as f:
        w.write(f)


def link_farm(book: Path, dest: Path, swap: dict[str, str]) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for item in book.iterdir():
        if item.name in SKIP or item.name in swap.values():
            continue
        target = book / swap.get(item.name, item.name)
        os.symlink(target, dest / item.name)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("book", choices=sorted(BOOKS))
    ap.add_argument("--only", choices=["ebook", "print"])
    ap.add_argument("--no-covers", action="store_true", help="keep the existing e-book cover panels")
    a = ap.parse_args()
    cfg = BOOKS[a.book]
    v = SER.volume(a.book)
    book = SP.book(a.book)
    stem = v["pdf"]["en"]
    logs = book / "build" / "logs"
    logs.mkdir(parents=True, exist_ok=True)

    (book / "series_generated.tex").write_text(SER.latex_bundle(a.book), encoding="utf-8")
    print(f"{a.book}: series_generated.tex written")
    if not a.no_covers and a.only != "print":
        subprocess.run([sys.executable, str(SP.COVER / "make_series_cover.py"), a.book, "en", "--panels"],
                       check=True, stdout=subprocess.DEVNULL)
        print(f"{a.book}: e-book cover panels written")

    if a.only in (None, "ebook"):
        pdf = latexmk(book, "main.tex", "main", book / "build" / "ebook", logs / "ebook.log")
        out = SP.PDF / f"{stem}.pdf"
        shutil.copyfile(pdf, out)
        fix_fonts.fix_pdfs([str(out)])
        print(f"{a.book}: e-book -> {out}")
    if a.only in (None, "print"):
        src = book / "build" / "print-src"
        link_farm(book, src, cfg["swap"])
        (src / "main-print.tex").write_text(cfg["print_defs"] + "\\input{main}\n", encoding="utf-8")
        pdf = latexmk(src, "main-print.tex", "main-print", book / "build" / "print", logs / "print.log")
        out = SP.PDF / f"{stem}_print.pdf"
        shutil.copyfile(pdf, out)
        n = pad_to_four(out)
        set_print_boxes(out)
        fix_fonts.fix_pdfs([str(out)])
        print(f"{a.book}: print -> {out} ({n} pages, multiple of 4)")


if __name__ == "__main__":
    main()
