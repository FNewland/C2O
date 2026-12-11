"""The public site generator (deploy/public_site/build.py).

Builds the real site once into a temporary folder and checks: the audit passes; every hard
exclusion is enforced (each rule is also tried on a planted violation); the worked example is
verified against its manifest (a changed file stops the build); both languages have the same
pages and no missing strings; every internal link and fragment resolves; no external URL other
than the contact mailto and the app/tools hosts; HTML basics; the local server behaves like the
bucket (index pages, redirects, 404, headers). Run alone (about a minute on a 7 GB machine):

    python3 -m pytest deploy/public_site/tests -q
"""
from __future__ import annotations

import html.parser
import json
import re
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import build  # noqa: E402
import serve  # noqa: E402
import strings  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("pdftotext") is None, reason="needs pdftotext (poppler-utils)")


@pytest.fixture(scope="session")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("pub") / "out"
    rep = build.build(out, domain="c2o.live")
    return out, rep


def html_files(out: Path):
    """The site's pages (not the worked example's own files under data/, which are downloads)."""
    return sorted(p for p in out.rglob("*.html") if p.relative_to(out).parts[0] != "data")


# ── the audit and the exclusions ────────────────────────────────────────────
def test_build_passes_its_audit(site):
    out, rep = site
    assert rep["problems"] == []
    assert rep["pages"]["en"] == rep["pages"]["fr"] > 60
    assert rep["example"]["steps"] == 31 and rep["example"]["files_verified"] > 400


def test_withheld_and_excluded_files_are_absent(site):
    out, rep = site
    import hashlib
    names = {p.name for p in out.rglob("*")}
    shas = {hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob("*.pdf")}
    m = build.load_downloads()
    for d in m["documents"]:
        if d["audience"] != "student":
            assert f"{d['id']}.pdf" not in names, d["id"]
            assert hashlib.sha256((build.REPO / d["source"]).read_bytes()).hexdigest() not in shas, d["id"]
    for x in m["excluded"]:
        src = build.REPO / x["source"]
        if x.get("copy_of"):   # the source of a listed student document, byte-identical to it (downloads.yaml)
            continue
        if src.is_file():
            assert hashlib.sha256(src.read_bytes()).hexdigest() not in shas, x["source"]
    # no documentation page: only the four published e-books are files on the open site (owner, 11 Dec 2026)
    assert set(rep["docs_published"]) == {"oer-textbook-en", "oer-textbook-fr", "ops-textbook-en", "ops-textbook-fr"}
    assert not (out / "docs").exists() and not (out / "fr" / "docs").exists()
    assert sorted(p.name for p in (out / "files" / "docs").iterdir()) == sorted(f"{i}.pdf" for i in rep["docs_published"])
    # D1 and O1 are released and downloadable; O2 and O3 e-books stay excluded (downloads.yaml)
    assert rep["ebooks"]["D1"] and rep["ebooks"]["O1"] and not rep["ebooks"]["O2"] and not rep["ebooks"]["O3"]
    assert rep["books_shown"] == ["D1", "O1", "O2", "O3"]
    assert not any(p.match("*DRAFT*") for p in out.rglob("*"))
    for r in build.INTERNAL_REPORTS:
        assert r not in names


def test_no_draft_volume_on_the_books_page(site):
    out, _ = site
    import yaml
    series = yaml.safe_load(build.SERIES.read_text(encoding="utf-8"))
    page = (out / "books" / "index.html").read_text(encoding="utf-8")
    for v in series["volumes"]:
        if v.get("status") == "draft":
            assert v["title"]["en"] not in page


@pytest.mark.parametrize("txt,frag", [
    ("Course GNG 1103 week 2", "GNG1103"), ("see gng-1103", "GNG1103"),
    ("mail someone@uottawa.ca", "e-mail"), ("key sk-ant-api03-abcdefghijkl", "secret"),
    ("token ya29.a0AfH6SMBxxxxxxxxxxxx", "secret"), ("from /home/franz/C2O/x", "absolute path"),
    ("C:\\Users\\franz\\x", "absolute path"), ("NOFORN", "MK-04"), ("CONFIDENTIAL\nrest", "MK-03"),
])
def test_content_rules_catch(txt, frag):
    probs = build.text_problems(txt, "x.md")
    assert probs and frag in " ".join(probs)


def test_content_rules_allow_the_contact_address_and_ordinary_text():
    assert build.text_problems(f"write to {strings.CONTACT}; python@3.11 is fine", "x.html") == []


@pytest.mark.parametrize("snippet,frag", [
    ('<a href="https://example.com/">x</a>', "external URL"),
    ('<img src="//cdn.example.com/a.png">', "protocol-relative"),
    ('<a href="mailto:someone@else.org">x</a>', "external URL"),
    ("<script>alert(1)</script>", "inline script"),
    ('<p style="color:red">x</p>', "inline style"),
    ('<a href="x/y/">x</a>', "relative URL"),
    ('<button onclick="x()">x</button>', "event handler"),
])
def test_url_and_csp_rules_catch(snippet, frag):
    assert frag in " ".join(build.html_url_problems(snippet, "p.html", "c2o.live"))


def test_url_rules_allow_the_sign_in_and_tools_hosts():
    ok = ('<a href="https://app.c2o.live/">a</a><a href="https://tools.c2o.live/thermnet">t</a>'
          f'<a href="mailto:{strings.CONTACT}">m</a><a href="/fr/tools/">r</a><a href="#x">f</a>')
    assert build.html_url_problems(ok, "p.html", "c2o.live") == []


def test_audit_refuses_planted_sources(tmp_path):
    import yaml
    out = tmp_path / "o"
    out.mkdir()
    site = build.Site(out=out, domain="c2o.live")
    m = build.load_downloads()
    excl = m["excluded"][0]["source"]
    instr = next(d["source"] for d in m["documents"] if d["audience"] == "instructor")
    for src in (excl, instr, "deploy/gcp/common.sh", "books/D2-space-systems-engineering/x.md",
                "sim/workspace/drafts/catalog.json", "not/tracked/file.txt"):
        site.sources.append(build.Source("files/x", src, "doc"))
    (out / ".env").write_text("A=1")
    series = yaml.safe_load(build.SERIES.read_text(encoding="utf-8"))
    probs, _ = build.audit(site, series, m, allow_videos=False)
    joined = "\n".join(probs)
    for frag in ("excluded in downloads.yaml", "instructor document", "comes from deploy/",
                 "draft volume", "workspace, draft or logbook", "not tracked by git", "forbidden file name"):
        assert frag in joined, frag


def test_audit_refuses_a_revision_under_review(tmp_path):
    """O1's revision for review (books/series.yaml revision:) goes to the drafts library only: its PDFs,
    its review notes, any *_REVISION* file and its label on the books page all stop the build."""
    import yaml
    series = yaml.safe_load(build.SERIES.read_text(encoding="utf-8"))
    o1 = next(v for v in series["volumes"] if v["id"] == "O1")
    r = o1["revision"]
    out = tmp_path / "o"
    (out / "books").mkdir(parents=True)
    site = build.Site(out=out, domain="c2o.live")
    planted = [f"books/{o1['folder']}/pdf/{r['pdf']['en']}.pdf", f"books/{o1['folder']}/pdf/{r['pdf']['fr']}.pdf",
               f"books/{o1['folder']}/{r['review']}", "design/docs/pdf/Some_Book_REVISION2.pdf"]
    for src in planted:
        site.sources.append(build.Source("files/x.pdf", src, "doc"))
    (out / "books" / "index.html").write_text(f"<p>{r['label']['en']}</p><a href=\"/drafts/O1R1\">x</a>")
    (out / f"{r['pdf']['fr']}.pdf").write_bytes(b"%PDF")
    probs, _ = build.audit(site, series, build.load_downloads(), allow_videos=False)
    joined = "\n".join(probs)
    for src in planted:
        assert f"{src} is a revision under review" in joined or f"{src} is from a workspace" in joined, src
    assert "lists the revision under review" in joined
    assert "a revision under review is never published" in joined
    assert "links to a draft volume or the draft library" in joined


def test_books_page_offers_the_published_o1_only(site):
    out, rep = site
    import yaml
    series = yaml.safe_load(build.SERIES.read_text(encoding="utf-8"))
    r = next(v for v in series["volumes"] if v["id"] == "O1")["revision"]
    page = (out / "books" / "index.html").read_text(encoding="utf-8")
    for t in r["label"].values():
        assert t not in page
    assert not any("REVISION" in p.name.upper() for p in out.rglob("*"))
    assert set(rep["ebooks"]["O1"]) == {"ops-textbook-en", "ops-textbook-fr"}      # the published e-books


def test_approvals_name_roles_never_people(site):
    out, _ = site
    ex = build.Example(build.MISSIONS / build.MISSION_ID)
    for st in ex.m.thread:
        for d in (st.approval or {}).get("decided_by") or []:
            assert not d.get("person"), st.id      # the page prints seat and role only


# ── the worked example and its manifest ─────────────────────────────────────
def test_a_changed_package_file_stops_the_build(tmp_path):
    src = build.MISSIONS / build.MISSION_ID
    dst = tmp_path / build.MISSION_ID
    shutil.copytree(src, dst)
    case = next(p for p in (dst / "cases").rglob("*.yaml"))
    case.write_text(case.read_text(encoding="utf-8") + "\n# changed\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        ex = build.Example(dst)              # c2o_core.mission.check refuses the package
        ex.read(case.relative_to(dst).as_posix())


def test_every_published_example_file_matches_the_manifest(site):
    out, _ = site
    import hashlib
    import yaml
    man = yaml.safe_load((build.MISSIONS / build.MISSION_ID / "mission.yaml").read_text(encoding="utf-8"))["manifest"]
    files = list((out / "data" / build.MISSION_ID).rglob("*"))
    assert files
    for f in files:
        if f.is_file():
            rel = f.relative_to(out / "data" / build.MISSION_ID).as_posix()
            assert hashlib.sha256(f.read_bytes()).hexdigest() == man[rel], rel


def test_every_step_has_a_page_with_its_approval(site):
    out, _ = site
    ex = build.Example(build.MISSIONS / build.MISSION_ID)
    for st in ex.m.thread:
        for lang in ("", "fr/"):
            t = (out / lang / "example" / st.id / "index.html").read_text(encoding="utf-8")
            assert st.approval["id"] in t
            for c in st.cases:
                assert Path(c).name in t


def test_charts_use_the_tools_hosts_library_unchanged(site):
    out, _ = site
    viz = next((out / "assets").glob("viz.*.js")).read_bytes()
    assert viz == (build.C2O_WEB_STATIC / "viz" / "viz.js").read_bytes()
    t = (out / "example" / "thermnet-cases" / "index.html").read_text(encoding="utf-8")
    assert "data-viz-run=" in t and "data-viz-i18n=" in t


# ── languages ───────────────────────────────────────────────────────────────
def test_every_site_string_has_both_languages():
    for k, v in strings.S.items():
        assert set(v) == {"en", "fr"} and all(x.strip() for x in v.values()), k
        assert set(re.findall(r"\{(\w+)\}", v["en"])) == set(re.findall(r"\{(\w+)\}", v["fr"])), k


def test_both_languages_have_the_same_pages(site):
    out, _ = site
    en = {p.relative_to(out).as_posix() for p in out.rglob("index.html") if not p.relative_to(out).as_posix().startswith("fr/")}
    fr = {p.relative_to(out / "fr").as_posix() for p in (out / "fr").rglob("index.html")}
    assert en == fr and len(en) > 60
    for p in (out / "fr").rglob("index.html"):
        assert '<html lang="fr"' in p.read_text(encoding="utf-8")


def test_contact_line_on_every_page(site):
    out, _ = site
    for p in html_files(out):
        t = p.read_text(encoding="utf-8")
        assert f'href="mailto:{strings.CONTACT}"' in t, p
        assert 'href="https://app.c2o.live/"' in t, p
    home = (out / "index.html").read_text(encoding="utf-8")
    assert "To use the tools, the design tool or the simulator, contact Franz Newland at" in home


# ── links and HTML ──────────────────────────────────────────────────────────
class _P(html.parser.HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.ids, self.links, self.h1 = [], [], [], [], 0
        self.svg = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        for k in ("href", "src", "poster"):
            if a.get(k):
                self.links.append(a[k])
        if tag == "h1":
            self.h1 += 1
        if tag == "img" and "alt" not in a:
            self.errors.append("img without alt")
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        for k in ("href", "src"):
            if a.get(k):
                self.links.append(a[k])

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"unbalanced </{tag}> (open: {self.stack[-3:]})")
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
            return
        self.stack.pop()


def _parse(p: Path) -> _P:
    ps = _P()
    ps.feed(p.read_text(encoding="utf-8"))
    return ps


def test_html_basics(site):
    out, _ = site
    for p in html_files(out):
        t = p.read_text(encoding="utf-8")
        ps = _parse(p)
        assert not ps.errors, (p, ps.errors[:3])
        assert not ps.stack, (p, ps.stack)
        assert ps.h1 == 1, (p, ps.h1)
        assert len(ps.ids) == len(set(ps.ids)), (p, [i for i in ps.ids if ps.ids.count(i) > 1][:5])
        assert t.startswith("<!DOCTYPE html>") and re.search(r'<html lang="(en|fr)"', t) and "<title>" in t


def _resolve(out: Path, url: str) -> Path | None:
    path = url.split("#")[0].split("?")[0]
    p = out / path.lstrip("/")
    if path.endswith("/"):
        p = p / "index.html"
    return p if p.is_file() else None


def test_every_internal_link_and_fragment_resolves(site):
    out, _ = site
    ids_cache: dict[Path, set] = {}
    bad = []
    for p in html_files(out):
        ps = _parse(p)
        ids_cache[p] = set(ps.ids)
    for p in html_files(out):
        for u in _parse(p).links:
            if not u.startswith(("/", "#")):
                continue
            target = p if u.startswith("#") else _resolve(out, u)
            if target is None:
                bad.append((p.relative_to(out).as_posix(), u))
                continue
            if "#" in u and target.suffix == ".html":
                frag = u.split("#", 1)[1]
                if frag and frag not in ids_cache.get(target, set()):
                    bad.append((p.relative_to(out).as_posix(), u))
    assert not bad, bad[:10]


def test_css_urls_resolve_and_are_local(site):
    out, _ = site
    css = next((out / "assets").glob("site.*.css"))
    for u in re.findall(r"url\(\s*['\"]?([^'\")]+)", css.read_text(encoding="utf-8")):
        assert not re.match(r"^[a-z]+:|^//", u), u
        if not u.startswith("#"):                     # url(#pattern) points into the page's SVG
            assert (css.parent / u).is_file(), u


def test_no_cookies_or_tracking(site):
    out, _ = site
    for p in list(out.rglob("*.js")) + html_files(out):
        t = p.read_text(encoding="utf-8")
        assert "document.cookie" not in t and "googletagmanager" not in t and "analytics" not in t.lower(), p


# ── the local server = the bucket's behaviour ───────────────────────────────
def test_server_behaves_like_the_bucket(site):
    out, _ = site
    srv, _ = serve.serve(out, 0)
    base = f"http://127.0.0.1:{srv.server_address[1]}"

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    op = urllib.request.build_opener(NoRedirect)
    try:
        r = op.open(base + "/")
        assert r.status == 200 and "Content-Security-Policy" in r.headers and r.headers["X-Content-Type-Options"] == "nosniff"
        assert "Set-Cookie" not in r.headers
        with pytest.raises(urllib.error.HTTPError) as ei:
            op.open(base + "/tools")
        assert ei.value.code == 301 and ei.value.headers["Location"] == "/tools/"
        with pytest.raises(urllib.error.HTTPError) as ei:
            op.open(base + "/no/such/page/")
        assert ei.value.code == 404 and b"Page not found" in ei.value.read()
        with pytest.raises(urllib.error.HTTPError) as ei:
            op.open(base + "/../../etc/passwd")
        assert ei.value.code == 404
    finally:
        srv.shutdown()


# ── videos (only with --videos; instructor videos never) ────────────────────
def test_videos_only_for_everyone_and_only_their_files(tmp_path):
    vd = tmp_path / "videos"
    for slug in ("v-pub-01", "v-ins-01"):
        (vd / slug / "review").mkdir(parents=True)
        for f in (f"{slug}.en.mp4", f"{slug}.en.vtt", f"{slug}.en.poster.jpg", f"{slug}.en.transcript.md"):
            (vd / slug / f).write_bytes(b"WEBVTT\n" if f.endswith(".vtt") else b"x")
        (vd / slug / "review" / "review.json").write_text("{}")
    cat = {"videos": [
        {"id": "V-PUB-01", "slug": "v-pub-01", "week": 1, "audience": "all", "title": {"en": "Public", "fr": "Public"},
         "summary": {"en": "S", "fr": "S"}, "langs": {"en": {"mp4": "v-pub-01.en.mp4", "vtt": "v-pub-01.en.vtt",
         "poster": "v-pub-01.en.poster.jpg", "transcript": "v-pub-01.en.transcript.md", "duration": 120,
         "chapter_list": [{"start": 0, "title": "Start"}]}}},
        {"id": "V-INS-01", "slug": "v-ins-01", "audience": "instructors", "title": {"en": "I"}, "langs": {}}]}
    (vd / "catalog.json").write_text(json.dumps(cat))
    out = tmp_path / "out"
    rep = build.build(out, domain="c2o.live", videos=vd)
    assert rep["videos"] == ["v-pub-01"]
    assert (out / "videos" / "v-pub-01" / "index.html").is_file() and (out / "fr" / "videos" / "v-pub-01" / "index.html").is_file()
    assert not (out / "files" / "videos" / "v-ins-01").exists()
    assert not list(out.rglob("review.json"))
    assert rep["problems"] == []
