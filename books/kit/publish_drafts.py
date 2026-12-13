#!/usr/bin/env python3
"""Pack the draft volumes for the review section of the welcome page (c2o.live/drafts).

    python3 books/kit/publish_drafts.py                 # -> sim/workspace/drafts
    python3 books/kit/publish_drafts.py --out DIR
    c2o drafts push                                     # then ship it to the ground VM

For every volume with status: draft in books/series.yaml it copies the e-book PDF (pdf/<name>.pdf),
the front cover (cover/series_front_en.png, scaled down to a thumbnail) and the review log
(REVIEW.md), and writes catalog.json, the list sim/tools/draft_library.py serves. Nothing else goes
in: the server refuses any file the catalogue does not name. Build the PDFs first
(books/kit/editions.sh or build_draft.py).

A published volume with a `revision:` block (a revision under review, e.g. O1 revision 1) is packed
too, under the id <volume>R<n> (O1R1): its e-book PDFs in every language (pdf/<revision name>.pdf,
built by build_revision.py), a cover thumbnail with a revision band, and its review notes (the file
named by `revision.review`, shipped as REVIEW.md). Its entry has kind "revision", the base volume,
and the revision's label, date, base edition and note in English and French. The published PDFs in
design/docs/pdf are never read or copied here.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

KIT = Path(__file__).resolve().parent
BOOKS = KIT.parent
REPO = BOOKS.parent
sys.path.insert(0, str(KIT))
import series as SER  # noqa: E402


def pages(pdf: Path) -> int:
    from pypdf import PdfReader
    return len(PdfReader(str(pdf)).pages)


FONTS = REPO / "design" / "docs" / "assets" / "fonts"
REVISES = {"en": "Revises the published edition ({base}).", "fr": "Révise l’édition publiée ({base})."}


def thumbnail(cover: Path, dest: Path, band: tuple[str, str] | None = None, accent: str = "#1b7f6b") -> None:
    """The front cover scaled to a 440 x 660 thumbnail; a revision gets a band across the top."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(cover).convert("RGB")
    im.thumbnail((440, 660))
    if band:
        d = ImageDraw.Draw(im)
        h = int(im.height * 0.11)
        d.rectangle([0, 0, im.width, h], fill=accent)
        try:
            f1 = ImageFont.truetype(str(FONTS / "Montserrat-Bold.ttf"), max(12, im.width // 19))
            f2 = ImageFont.truetype(str(FONTS / "Montserrat-Regular.ttf"), max(10, im.width // 30))
        except OSError:
            f1 = f2 = ImageFont.load_default()
        d.text((int(im.width * 0.06), int(h * 0.16)), band[0].upper(), font=f1, fill="white")
        d.text((int(im.width * 0.06), int(h * 0.60)), band[1], font=f2, fill="white")
    im.save(dest, quality=85)


def revision_entry(v: dict, tmp: Path, missing: list[str]) -> dict | None:
    """Pack the revision under review of a published volume; None if a language's PDF is not built."""
    r = v["revision"]
    rid = SER.revision_id(v["id"])
    src = BOOKS / v["folder"]
    pdfs = {lg: src / "pdf" / f"{stem}.pdf" for lg, stem in r["pdf"].items()}
    published = SER.published_pdf_stems()
    for lg, pdf in pdfs.items():
        if pdf.stem in published or "REVISION" not in pdf.stem:      # never pack a published edition
            raise SystemExit(f"{rid}: {pdf.name} is not a revision file name")
    absent = [p for p in pdfs.values() if not p.is_file()]
    if absent:
        missing += [f"{rid}: {p.relative_to(REPO)}" for p in absent]
        return None
    d = tmp / rid
    d.mkdir()
    files = {}
    for lg, pdf in pdfs.items():
        shutil.copy2(pdf, d / pdf.name)
        files[lg] = {"file": pdf.name, "pages": pages(pdf), "bytes": pdf.stat().st_size}
    langs = list(files)
    loc = lambda key: {lg: SER.t(r[key], lg) for lg in langs}          # noqa: E731
    vloc = lambda key: {lg: SER.t(v[key], lg) for lg in langs}         # noqa: E731
    en = files.get("en") or files[langs[0]]
    entry = {"id": rid, "kind": "revision", "base_id": v["id"], "number": int(r["number"]),
             "title": SER.t(v["title"], "en"), "subtitle": SER.t(v["subtitle"], "en"),
             "about": SER.t(v["about"], "en"), "titles": vloc("title"), "subtitles": vloc("subtitle"),
             "pdf": en["file"], "pages": en["pages"], "bytes": en["bytes"], "pdfs": files,
             "revision": {**{k: loc(k) for k in ("label", "short", "date", "base", "note")},
                          "revises": {lg: REVISES[lg].format(base=SER.t(r["base"], lg)) for lg in langs}},
             "cover": None, "review": None}
    cover = src / "cover" / "series_front_en.png"
    if cover.is_file():
        thumbnail(cover, d / "cover.jpg", (SER.t(r["short"], "en"), SER.t(r["date"], "en")),
                  v.get("mark", v["accent"]))
        entry["cover"] = "cover.jpg"
    if r.get("review") and (src / r["review"]).is_file():
        shutil.copy2(src / r["review"], d / "REVIEW.md")
        entry["review"] = "REVIEW.md"
    return entry


def _order(e: dict) -> tuple:
    order = "DSPVOL"
    m = re.match(r"([A-Z])(\d+)(?:R(\d+))?$", e["id"])
    return (order.index(m.group(1)), int(m.group(2)), int(m.group(3) or 0))


def publish(out: Path) -> dict:
    tmp = out.with_name(out.name + ".new")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    vols, missing = [], []
    for v in SER.revisions():
        e = revision_entry(v, tmp, missing)
        if e:
            vols.append(e)
    for v in SER.register()["volumes"]:
        if v.get("status") != "draft":
            continue
        src = BOOKS / v["folder"]
        pdf = src / "pdf" / f"{v['pdf']['en']}.pdf"
        cover = src / "cover" / "series_front_en.png"
        if not pdf.is_file():
            missing.append(f"{v['id']}: {pdf.relative_to(REPO)}")
            continue
        d = tmp / v["id"]
        d.mkdir()
        shutil.copy2(pdf, d / pdf.name)
        entry = {"id": v["id"], "kind": "draft", "title": SER.t(v["title"], "en"), "subtitle": SER.t(v["subtitle"], "en"),
                 "about": SER.t(v["about"], "en"), "pdf": pdf.name, "pages": pages(pdf),
                 "bytes": pdf.stat().st_size, "cover": None, "review": None}
        if cover.is_file():
            thumbnail(cover, d / "cover.jpg")
            entry["cover"] = "cover.jpg"
        if (src / "REVIEW.md").is_file():
            shutil.copy2(src / "REVIEW.md", d / "REVIEW.md")
            entry["review"] = "REVIEW.md"
        vols.append(entry)
    vols.sort(key=_order)
    cat = {"schema": "c2o.drafts/1", "built": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "volumes": vols}
    (tmp / "catalog.json").write_text(json.dumps(cat, indent=1, ensure_ascii=False), encoding="utf-8")
    shutil.rmtree(out, ignore_errors=True)
    tmp.rename(out)
    for m in missing:
        print(f"  no PDF, skipped: {m}")
    return cat


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=REPO / "sim" / "workspace" / "drafts")
    a = ap.parse_args()
    cat = publish(a.out.resolve())
    size = sum(f.stat().st_size for f in a.out.rglob("*") if f.is_file())
    nrev = sum(1 for e in cat["volumes"] if e.get("kind") == "revision")
    print(f"{len(cat['volumes']) - nrev} draft volumes, {nrev} revision(s), {size / 1e6:.0f} MB -> {a.out}")


if __name__ == "__main__":
    main()
