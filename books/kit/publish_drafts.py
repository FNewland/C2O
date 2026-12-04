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
"""
from __future__ import annotations

import argparse
import json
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


def publish(out: Path) -> dict:
    tmp = out.with_name(out.name + ".new")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    vols, missing = [], []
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
        entry = {"id": v["id"], "title": SER.t(v["title"], "en"), "subtitle": SER.t(v["subtitle"], "en"),
                 "about": SER.t(v["about"], "en"), "pdf": pdf.name, "pages": pages(pdf),
                 "bytes": pdf.stat().st_size, "cover": None, "review": None}
        if cover.is_file():
            from PIL import Image
            im = Image.open(cover).convert("RGB")
            im.thumbnail((440, 660))
            im.save(d / "cover.jpg", quality=85)
            entry["cover"] = "cover.jpg"
        if (src / "REVIEW.md").is_file():
            shutil.copy2(src / "REVIEW.md", d / "REVIEW.md")
            entry["review"] = "REVIEW.md"
        vols.append(entry)
    order = "DSPVOL"
    vols.sort(key=lambda e: (order.index(e["id"][0]), int(e["id"][1:])))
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
    print(f"{len(cat['volumes'])} volumes, {size / 1e6:.0f} MB -> {a.out}")


if __name__ == "__main__":
    main()
