"""A revision under review of a published volume (books/series.yaml `revision:`), O1 revision 1.

Pins:
  - the published O1 files in design/docs/pdf are byte-identical to the edition sent to eCampusOntario
    (SHA-256 below; change them only when an accepted revision is re-sent);
  - the register: O1 keeps its published `pdf` names, its revision has EN and FR text and its own file
    names, and the series check passes;
  - build_revision.py writes only to books/<folder>/pdf/ under REVISION names and refuses design/docs/pdf
    and every published name;
  - publish_drafts.py packs the revision beside the drafts (id O1R1, kind revision, both languages, a
    cover band, REVIEW.md) and never a published file.

    python3 -m pytest books/kit/tests -q
"""
from __future__ import annotations

import hashlib
import importlib
import json
import sys
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[1]
sys.path.insert(0, str(KIT))

import paths as SP  # noqa: E402
import series as SER  # noqa: E402

#: The O1 edition sent to eCampusOntario (built 30 November 2026, commit 77a9368 and ad80413).
PUBLISHED_O1 = {
    "Spacecraft_Mission_Operations.pdf": "bf22c81bda797281137a86ed0473a1bfae1e5bb6b78663beccce57566b9f64a1",
    "Spacecraft_Mission_Operations_FR.pdf": "153fd431d277b4163ada8de24c624a8d75cd401579a4ddb296b51f5dd88d755a",
    "Spacecraft_Mission_Operations_print.pdf": "32e4b26c76cc24d1859ca23f5aef3c23881059482a83977b63c5ae40b4185cf5",
    "Spacecraft_Mission_Operations_FR_print.pdf": "d43891c7645bc3e3af1a66fbcc188846b4ee27a76ec3213672bfabcc5933d505",
    "Spacecraft_Mission_Operations_cover_mixam_hardcover_14.61x9.21_wrap0.8.pdf":
        "ff199e2f34788c6df87bf5df4a45aa0ece2cf0b16b868b15f3d35428def7f73b",
    "Spacecraft_Mission_Operations_FR_cover_mixam_hardcover_14.80x9.21_wrap0.8.pdf":
        "dce0fbcddec2be4e7bf6109599206ed3f3ba76d17e75b92bac48e46a2fb5b161",
}


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_published_o1_files_are_unchanged():
    for name, digest in PUBLISHED_O1.items():
        assert _sha(SP.PDF / name) == digest, f"{name} changed: the published edition must not be rebuilt"


def test_register_keeps_the_published_edition_and_describes_the_revision():
    o1 = SER.volume("O1")
    assert o1["status"] == "forthcoming"
    assert o1["pdf"] == {"en": "Spacecraft_Mission_Operations", "fr": "Spacecraft_Mission_Operations_FR"}
    r = SER.revision("O1")
    assert r["number"] == 1 and SER.revision_id("O1") == "O1R1"
    for key in ("label", "short", "date", "base", "note", "pdf"):
        assert set(r[key]) == {"en", "fr"}, key
    assert set(r["pdf"].values()).isdisjoint(SER.published_pdf_stems())
    assert all("REVISION" in s for s in r["pdf"].values())
    assert [v["id"] for v in SER.revisions()] == ["O1"]
    assert SER.check() == 0
    # published builds still list no draft and the series page names O1 as this book
    assert "First draft" not in SER.series_html("O1", "en")


def test_build_revision_writes_only_revision_files():
    import build_revision as BR
    for lang in ("en", "fr"):
        out = BR.outputs("O1", lang)
        assert out.parent == SP.book("O1") / "pdf" and "REVISION1" in out.name
        BR.guard(out)                                           # accepted
        assert "REVISION1" in BR.outputs("O1", lang, print_=True).name
    for bad in (SP.PDF / "Spacecraft_Mission_Operations_REVISION1.pdf",          # inside design/docs/pdf
                SP.book("O1") / "pdf" / "Spacecraft_Mission_Operations.pdf",     # a published name
                SP.book("O1") / "pdf" / "Spacecraft_Mission_Operations_FR_print.pdf",
                SP.book("O1") / "pdf" / "Spacecraft_Mission_Operations_v2.pdf"):  # no REVISION in the name
        with pytest.raises(SystemExit):
            BR.guard(bad)
    assert {p.name for p in BR.published_files("O1")} == set(PUBLISHED_O1)


def test_fix_fonts_titles_a_revision_as_such():
    import fix_fonts
    t, lang = fix_fonts._book_for("x/Spacecraft_Mission_Operations_REVISION1_FR.pdf")
    assert lang == "fr" and t.startswith("Exploitation des missions spatiales (Révision 1")
    assert fix_fonts._book_for("x/Spacecraft_Mission_Operations.pdf") == ("Spacecraft Mission Operations", "en")


def _pdf(path: Path, n: int) -> None:
    from pypdf import PdfWriter
    w = PdfWriter()
    for _ in range(n):
        w.add_blank_page(width=442, height=663)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        w.write(f)


def test_publish_drafts_packs_the_revision_beside_the_drafts(tmp_path, monkeypatch):
    from PIL import Image
    import publish_drafts as PD
    importlib.reload(PD)
    books = tmp_path / "books"
    o1 = SER.volume("O1")
    s3 = SER.volume("S3")
    for v in (o1, s3):
        (books / v["folder"] / "cover").mkdir(parents=True)
        Image.new("RGB", (614, 921), "#05060f").save(books / v["folder"] / "cover" / "series_front_en.png")
    r = o1["revision"]
    _pdf(books / o1["folder"] / "pdf" / f"{r['pdf']['en']}.pdf", 3)
    _pdf(books / o1["folder"] / "pdf" / f"{r['pdf']['fr']}.pdf", 4)
    _pdf(books / o1["folder"] / "pdf" / f"{o1['pdf']['en']}.pdf", 2)      # a stray published copy: never packed
    (books / o1["folder"] / r["review"]).write_text("# O1 revision 1\n", encoding="utf-8")
    _pdf(books / s3["folder"] / "pdf" / f"{s3['pdf']['en']}.pdf", 2)
    monkeypatch.setattr(PD, "BOOKS", books)
    monkeypatch.setattr(PD, "REPO", tmp_path)
    out = tmp_path / "drafts"
    cat = PD.publish(out)
    assert cat["schema"] == "c2o.drafts/1"
    ids = [e["id"] for e in cat["volumes"]]
    assert ids.index("S3") < ids.index("O1R1") and "O1" not in ids
    e = next(x for x in cat["volumes"] if x["id"] == "O1R1")
    assert e["kind"] == "revision" and e["base_id"] == "O1" and e["number"] == 1
    assert e["pdfs"]["en"] == {"file": f"{r['pdf']['en']}.pdf", "pages": 3,
                               "bytes": (out / "O1R1" / f"{r['pdf']['en']}.pdf").stat().st_size}
    assert e["pdfs"]["fr"]["pages"] == 4 and e["pdf"] == e["pdfs"]["en"]["file"]
    assert e["revision"]["label"]["fr"] == r["label"]["fr"] and e["revision"]["revises"]["fr"].startswith("Révise l’édition publiée") and e["titles"]["fr"] == o1["title"]["fr"]
    assert e["review"] == "REVIEW.md" and e["cover"] == "cover.jpg"
    assert sorted(p.name for p in (out / "O1R1").iterdir()) == sorted(
        ["REVIEW.md", "cover.jpg", f"{r['pdf']['en']}.pdf", f"{r['pdf']['fr']}.pdf"])
    s3e = next(x for x in cat["volumes"] if x["id"] == "S3")
    assert s3e["kind"] == "draft" and "pdfs" not in s3e
    # the cover thumbnail carries the band (accent colour at the top, the dark cover below)
    im = Image.open(out / "O1R1" / "cover.jpg").convert("RGB")
    top, low = im.getpixel((5, 5)), im.getpixel((5, im.height // 2))
    assert top[1] > 100 and low[1] < 40
    json.loads((out / "catalog.json").read_text(encoding="utf-8"))


def test_publish_drafts_skips_a_revision_not_built(tmp_path, monkeypatch):
    import publish_drafts as PD
    importlib.reload(PD)
    monkeypatch.setattr(PD, "BOOKS", tmp_path / "books")
    monkeypatch.setattr(PD, "REPO", tmp_path)
    (tmp_path / "books").mkdir()
    cat = PD.publish(tmp_path / "drafts")
    assert cat["volumes"] == []
