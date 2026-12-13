"""Draft books for review on the welcome page (sim/tools/draft_library.py).

Pins:
  - /drafts, each volume page, the notes API and every file are for instructors and
    SMO_DRAFT_REVIEWERS only: a student gets 403 everywhere and no link on the welcome page;
  - only the files the catalogue names are served; anything else, and traversal, is 404;
  - notes keep page, kind, author and time; only instructors change a note's status or export CSV;
  - the page strings have French entries in the tools catalogue.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest
from aiohttp.test_utils import TestClient, TestServer

SIM = Path(__file__).resolve().parents[2]
TOOLS = SIM / "tools"
CATALOG = SIM / "packages/smo-common/src/smo_common/ui/i18n/tools/fr.json"
IAP = "X-Goog-Authenticated-User-Email"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, file)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
pt = _load("_td_portal", TOOLS / "portal.py")
dl = _load("draft_library", TOOLS / "draft_library.py")


class Prober(pt.Prober):
    async def http(self, host, port, path):
        return ("down", None, None)


@pytest.fixture
def drafts(tmp_path, monkeypatch):
    d = tmp_path / "drafts"
    for vid in ("S3", "D2"):
        (d / vid).mkdir(parents=True)
        (d / vid / f"Book_{vid}_DRAFT.pdf").write_bytes(b"%PDF-1.7\n%test\n")
        (d / vid / "cover.jpg").write_bytes(b"\xff\xd8\xff")
        (d / vid / "REVIEW.md").write_text("# Review\n")
        (d / vid / "secret.txt").write_text("not listed")
    vols = [{"id": vid, "title": f"Title {vid}", "subtitle": "Sub", "about": "A", "pdf": f"Book_{vid}_DRAFT.pdf",
             "pages": 496, "bytes": 15, "cover": "cover.jpg", "review": "REVIEW.md"} for vid in ("D2", "S3")]
    (d / "catalog.json").write_text(json.dumps({"schema": "c2o.drafts/1", "volumes": vols}))
    monkeypatch.setenv("SMO_DRAFTS_DIR", str(d))
    monkeypatch.setenv("SMO_DRAFT_REVIEW_DIR", str(tmp_path / "review"))
    monkeypatch.setenv("SMO_INSTRUCTORS", "prof@c2o.live")
    monkeypatch.setenv("SMO_DRAFT_REVIEWERS", "coauthor@c2o.live Relectrice@c2o.live")   # vm-bootstrap form
    return d


async def _client(domain="c2o.live"):
    cfg = pt.Config.from_env({"SMO_PORTAL_DOMAIN": domain} if domain else {})
    c = TestClient(TestServer(pt.create_app(cfg, Prober(cfg))))
    await c.start_server()
    return c


def _who(email):
    return {IAP: f"accounts.google.com:{email}"}


def _boot(page: str) -> dict:
    m = re.search(r'<script id="vl-boot" type="application/json">(.*?)</script>', page, re.S)
    return json.loads(m.group(1))


async def test_students_see_nothing(drafts):
    c = await _client()
    try:
        stu = _who("student@c2o.live")
        assert 'href="/drafts"' not in await (await c.get("/", headers=stu)).text()
        for path in ("/drafts", "/drafts/S3", "/api/drafts/S3/notes", "/media/drafts/S3/Book_S3_DRAFT.pdf",
                     "/media/drafts/S3/cover.jpg", "/api/drafts/notes.csv"):
            assert (await c.get(path, headers=stu)).status == 403, path
        assert (await c.post("/api/drafts/S3/notes", json={"text": "x"}, headers=stu)).status == 403
    finally:
        await c.close()


async def test_reviewers_and_instructors_read(drafts):
    c = await _client()
    try:
        for who in ("prof@c2o.live", "relectrice@c2o.live", "coauthor@c2o.live"):
            h = _who(who)
            assert 'href="/drafts"' in await (await c.get("/", headers=h)).text()
            r = await c.get("/drafts?lang=fr", headers=h)
            t = await r.text()
            assert r.status == 200 and '<html lang="fr">' in t and "noindex" in t
            assert r.headers["Cache-Control"] == "no-store"
            assert [v["id"] for v in _boot(t)["volumes"]] == ["D2", "S3"]
            t = await (await c.get("/drafts/S3", headers=h)).text()
            assert "/media/drafts/S3/Book_S3_DRAFT.pdf" in t and _boot(t)["id"] == "S3"
            r = await c.get("/media/drafts/S3/Book_S3_DRAFT.pdf", headers=h)
            assert r.status == 200 and (await r.read()).startswith(b"%PDF")
        assert _boot(await (await c.get("/drafts", headers=_who("prof@c2o.live"))).text())["instructor"] is True
        assert _boot(await (await c.get("/drafts", headers=_who("coauthor@c2o.live"))).text())["instructor"] is False
    finally:
        await c.close()


async def test_only_catalogued_files(drafts):
    c = await _client()
    try:
        h = _who("relectrice@c2o.live")
        assert (await c.get("/media/drafts/S3/secret.txt", headers=h)).status == 404
        assert (await c.get("/media/drafts/S3/..%2Fcatalog.json", headers=h)).status == 404
        assert (await c.get("/media/drafts/S3/catalog.json", headers=h)).status == 404
        assert (await c.get("/media/drafts/S3/Book_D2_DRAFT.pdf", headers=h)).status == 404
        assert (await c.get("/drafts/s3x", headers=h)).status == 404
        assert (await c.get("/drafts/s3x", headers=h)).status == 404
    finally:
        await c.close()


async def test_notes_status_and_export(drafts):
    c = await _client()
    try:
        rev, prof = _who("relectrice@c2o.live"), _who("prof@c2o.live")
        r = await c.post("/api/drafts/S3/notes", headers=rev,
                         json={"page": "84", "kind": "correction", "text": "Voc should be 2.700 V"})
        d = await r.json()
        n = d["notes"][-1]
        assert r.status == 200 and n["by"] == "relectrice@c2o.live" and n["page"] == "84"
        assert n["kind"] == "correction" and n["status"] == "open"
        assert (await c.post("/api/drafts/S3/notes", headers=rev, json={"text": " "})).status == 400
        d = await (await c.post("/api/drafts/S3/notes", headers=rev,
                                json={"page": "<b>9</b>", "kind": "nonsense", "text": "t"})).json()
        assert d["notes"][-1]["page"] == "b9b" and d["notes"][-1]["kind"] == "other"
        # status: instructors only
        assert (await c.post("/api/drafts/S3/notes/0", headers=rev, json={"status": "done"})).status == 403
        d = await (await c.post("/api/drafts/S3/notes/0", headers=prof, json={"status": "done"})).json()
        assert d["notes"][0]["status"] == "done"
        assert (await c.post("/api/drafts/S3/notes/7", headers=prof, json={"status": "done"})).status == 400
        assert (await c.post("/api/drafts/S3/notes/0", headers=prof, json={"status": "maybe"})).status == 400
        # library counts open notes; CSV for instructors only
        b = _boot(await (await c.get("/drafts", headers=rev)).text())
        assert b["counts"] == {"D2": 0, "S3": 1}
        assert (await c.get("/api/drafts/notes.csv", headers=rev)).status == 403
        csvt = await (await c.get("/api/drafts/notes.csv", headers=prof)).text()
        assert csvt.splitlines()[0] == "volume,page,kind,status,by,date,note" and "Voc should be 2.700 V" in csvt
        # the notes survive a new catalogue (a fresh push replaces only the drafts folder)
        assert json.loads((Path(dl.review_dir()) / "S3.json").read_text())["notes"][0]["status"] == "done"
    finally:
        await c.close()


async def test_empty_and_local(tmp_path, monkeypatch):
    monkeypatch.setenv("SMO_DRAFTS_DIR", str(tmp_path / "none"))
    c = await _client(domain="")
    try:
        # no IAP (laptop): the local user is an instructor, as for the other tools
        r = await c.get("/drafts")
        assert r.status == 200 and _boot(await r.text())["volumes"] == []
    finally:
        await c.close()


def test_french_catalogue():
    fr = json.loads(CATALOG.read_text(encoding="utf-8"))
    src = (TOOLS / "draft_library.py").read_text(encoding="utf-8")
    keys = set(re.findall(r'T\("([^"]+)"', src))
    keys |= {"Drafts for review", "Read and comment", "Add a note", "Save note", "Needs a ruling", "Will not change"}
    missing = sorted(k for k in keys if k not in fr)
    assert not missing, missing


# ── a revision under review of a published volume (books/series.yaml revision:, publish_drafts.py) ──
REV_EN, REV_FR = "Spacecraft_Mission_Operations_REVISION1.pdf", "Spacecraft_Mission_Operations_REVISION1_FR.pdf"


@pytest.fixture
def with_revision(drafts):
    d = drafts / "O1R1"
    d.mkdir()
    for name in (REV_EN, REV_FR):
        (d / name).write_bytes(b"%PDF-1.7\n%" + name.encode() + b"\n")
    (d / "cover.jpg").write_bytes(b"\xff\xd8\xff")
    (d / "REVIEW.md").write_text("# O1 revision 1\n")
    (d / "Spacecraft_Mission_Operations.pdf").write_bytes(b"%PDF published copy, not catalogued")
    cat = json.loads((drafts / "catalog.json").read_text())
    cat["volumes"].append({
        "id": "O1R1", "kind": "revision", "base_id": "O1", "number": 1,
        "title": "Spacecraft Mission Operations", "subtitle": "Sub", "about": "A",
        "titles": {"en": "Spacecraft Mission Operations", "fr": "Exploitation des missions spatiales"},
        "subtitles": {"en": "Sub", "fr": "Sous-titre"},
        "pdf": REV_EN, "pages": 850, "bytes": 30, "cover": "cover.jpg", "review": "REVIEW.md",
        "pdfs": {"en": {"file": REV_EN, "pages": 850, "bytes": 30}, "fr": {"file": REV_FR, "pages": 930, "bytes": 30}},
        "revision": {"label": {"en": "Revision 1 (iodine thruster), for review", "fr": "Révision 1 (propulseur à iode), à relire"},
                     "short": {"en": "Revision 1 for review", "fr": "Révision 1 à relire"},
                     "date": {"en": "11 December 2026", "fr": "11 décembre 2026"},
                     "base": {"en": "Edition 1.0", "fr": "Édition 1.0"},
                     "revises": {"en": "Revises the published edition (Edition 1.0).",
                                 "fr": "Révise l’édition publiée (Édition 1.0)."},
                     "note": {"en": "Iodine thruster.", "fr": "Propulseur à iode."}}})
    (drafts / "catalog.json").write_text(json.dumps(cat))
    return drafts


async def test_revision_listed_beside_the_drafts_for_reviewers_only(with_revision):
    c = await _client()
    try:
        stu = _who("student@c2o.live")
        for path in ("/drafts/O1R1", "/api/drafts/O1R1/notes", f"/media/drafts/O1R1/{REV_EN}",
                     f"/media/drafts/O1R1/{REV_FR}", "/media/drafts/O1R1/REVIEW.md"):
            assert (await c.get(path, headers=stu)).status == 403, path
        h = _who("relectrice@c2o.live")
        t = await (await c.get("/drafts", headers=h)).text()
        vols = _boot(t)["volumes"]
        assert [v["id"] for v in vols] == ["D2", "S3", "O1R1"]
        rev = vols[-1]
        assert rev["kind"] == "revision" and rev["base_id"] == "O1"
        assert rev["revision"]["label"]["fr"].startswith("Révision 1")
        assert 'id="dl-revs"' in t and "is-revision" in t      # the card and the intro line are marked
        # both language editions are served; files the catalogue does not name are not
        for name in (REV_EN, REV_FR, "REVIEW.md", "cover.jpg"):
            assert (await c.get(f"/media/drafts/O1R1/{name}", headers=h)).status == 200, name
        assert (await c.get("/media/drafts/O1R1/Spacecraft_Mission_Operations.pdf", headers=h)).status == 404
        for bad in ("/drafts/O1R", "/drafts/O1RX", "/drafts/O1R123", "/drafts/O1"):
            assert (await c.get(bad, headers=h)).status == 404, bad
    finally:
        await c.close()


async def test_revision_page_shows_the_readers_language_and_its_label(with_revision):
    c = await _client()
    try:
        h = _who("relectrice@c2o.live")
        en = await (await c.get("/drafts/O1R1", headers=h)).text()
        assert f'src="/media/drafts/O1R1/{REV_EN}#view=FitH"' in en
        assert "O1 · Spacecraft Mission Operations" in en and "Revision 1 (iodine thruster), for review" in en
        assert REV_FR in en                                    # both PDFs offered for download
        fr = await (await c.get("/drafts/O1R1?lang=fr", headers=h)).text()
        assert f'src="/media/drafts/O1R1/{REV_FR}#view=FitH"' in fr
        assert "O1 · Exploitation des missions spatiales" in fr and "Révision 1 (propulseur à iode), à relire" in fr
        assert "Révise l’édition publiée (Édition 1.0)." in fr
        b = _boot(fr)
        assert b["id"] == "O1R1" and set(b["pdfs"]) == {"en", "fr"} and b["revision"]["date"]["fr"] == "11 décembre 2026"
    finally:
        await c.close()


async def test_revision_notes_work_as_for_drafts(with_revision):
    c = await _client()
    try:
        rev, prof = _who("relectrice@c2o.live"), _who("prof@c2o.live")
        d = await (await c.post("/api/drafts/O1R1/notes", headers=rev,
                                json={"page": "FR 230", "kind": "question", "text": "Poussée 0,80 mN ?"})).json()
        assert d["notes"][-1]["page"] == "FR 230"
        assert (await (await c.post("/api/drafts/O1R1/notes/0", headers=prof, json={"status": "done"})).json()
                )["notes"][0]["status"] == "done"
        assert (Path(dl.review_dir()) / "O1R1.json").is_file() and not (Path(dl.review_dir()) / "O1.json").exists()
        csvt = await (await c.get("/api/drafts/notes.csv", headers=prof)).text()
        assert "O1R1,FR 230,question,done" in csvt
    finally:
        await c.close()

