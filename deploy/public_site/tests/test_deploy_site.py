"""deploy/gcp for the public site: setup.sh, teardown.sh and `c2o site` against a stub gcloud.

Nothing reaches Google: a stub ``gcloud`` first on PATH logs every call and answers "not there
yet" to every describe, so setup.sh takes its create path. Checked: the bucket (REGION, uniform
access, no versioning, no soft delete, website pages, no usage logs, allUsers read), the backend
bucket with the headers of headers.txt and no CDN, the URL map (apex and www to the bucket or a
redirect, /drafts to app.<domain>, app.<domain> to the IAP-protected welcome page), the app
certificate, IAP's access-denied page; with PUBLIC_SITE=no the apex keeps the welcome page; a
refused allUsers binding is a warning with the fix, not a crash; teardown removes the bucket;
`c2o site push` refuses a build that failed its audit and copies a good one in three passes;
`c2o site down` removes the public binding.
"""
from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[3]
GCP = REPO / "deploy" / "gcp"
SITE = REPO / "deploy" / "public_site"

pytestmark = pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")

STUB = r'''#!/usr/bin/env python3
import json, os, shutil, sys
d = os.environ["STUB_DIR"]
argv = sys.argv[1:]
with open(os.path.join(d, "gcloud.log"), "a") as fh:
    fh.write(json.dumps(argv) + "\n")
pos = [a for a in argv if not a.startswith("-")]
fmt = next((a.split("=", 1)[1] for a in argv if a.startswith("--format=")), "")
def opt(n):
    return next((a.split("=", 1)[1] for a in argv if a.startswith(n + "=")), None)
def out(s="", rc=0):
    if s: print(s)
    sys.exit(rc)
fail = set(os.environ.get("STUB_FAIL", "").split(","))
if pos[:3] == ["config", "get-value", "account"]: out("admin@c2o.live")
if pos[:3] == ["billing", "projects", "describe"]: out("True")
if pos[:2] == ["projects", "describe"]:
    if "parent.type" in fmt: out("organization")
    if "projectNumber" in fmt: out("123456789012")
    out(pos[2])
if pos[:3] == ["compute", "addresses", "describe"] and "address" in fmt: out("203.0.113.7")
if pos[:3] == ["compute", "backend-services", "describe"] and "value(id)" in fmt: out("4242")
if pos[:3] == ["compute", "url-maps", "import"]:
    shutil.copy(opt("--source"), os.path.join(d, pos[3] + ".yaml")); out()
if pos[:3] == ["iap", "settings", "set"]:
    shutil.copy(pos[3], os.path.join(d, "iap.yaml")); out()
if pos[:3] == ["storage", "buckets", "add-iam-policy-binding"] and "iam" in fail and opt("--member") == "allUsers":
    sys.stderr.write("ERROR: One or more users named in the policy do not belong to a permitted customer.\n"); out("", 1)
if pos[:3] == ["storage", "buckets", "get-iam-policy"]:
    out(json.dumps({"bindings": [{"role": "roles/storage.objectViewer", "members": ["allUsers"]}]}))
if pos[:3] == ["storage", "buckets", "describe"] and "bucket" in os.environ.get("STUB_HAVE", ""): out("b")
if pos[:2] == ["functions", "describe"] and "uri" in fmt: out("https://c2o-controller-test.a.run.app")  # timetable controller
if "describe" in pos or "list-instances" in pos or pos[-1:] == ["list"]: out("", 1)
if pos[:3] == ["secrets", "versions", "add"]: sys.stdin.read()
out()
'''


@pytest.fixture()
def env(tmp_path):
    stub_dir = tmp_path / "stub"
    stub_dir.mkdir()
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    g = bin_dir / "gcloud"
    g.write_text(STUB)
    g.chmod(g.stat().st_mode | stat.S_IEXEC)
    cenv = tmp_path / "c2o.env"
    cenv.write_text((GCP / "c2o.env.example").read_text().replace("PROJECT=c2o-live-prod", "PROJECT=c2o-test"))
    e = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}", STUB_DIR=str(stub_dir), C2O_ENV=str(cenv),
             TMPDIR=str(tmp_path))
    return e, stub_dir, cenv


def calls(stub_dir: Path) -> list[list[str]]:
    f = stub_dir / "gcloud.log"
    return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []


def run(cmd, e, **kw):
    return subprocess.run(cmd, env=e, capture_output=True, text=True, timeout=300, **kw)


def test_setup_creates_the_public_site(env):
    e, stub, _ = env
    r = run(["bash", str(GCP / "setup.sh")], e)
    assert r.returncode == 0, r.stderr[-2000:]
    cs = calls(stub)
    create = next(c for c in cs if c[:3] == ["storage", "buckets", "create"])
    assert create[3] == "gs://c2o-test-site" and "--location=northamerica-northeast2" in create
    assert "--uniform-bucket-level-access" in create and "--soft-delete-duration=0" in create
    upd = next(c for c in cs if c[:3] == ["storage", "buckets", "update"])
    for f in ("--no-versioning", "--web-main-page-suffix=index.html", "--web-error-page=404.html",
              "--clear-log-bucket", "--no-public-access-prevention"):
        assert f in upd
    iam = next(c for c in cs if c[:3] == ["storage", "buckets", "add-iam-policy-binding"])
    assert "--member=allUsers" in iam and "--role=roles/storage.objectViewer" in iam
    bb = next(c for c in cs if c[:3] == ["compute", "backend-buckets", "create"])
    assert "--no-enable-cdn" in bb and "--gcs-bucket-name=c2o-test-site" in bb
    hdrs = [a.split("=", 1)[1] for a in bb if a.startswith("--custom-response-header=")]
    assert any(h.startswith("Content-Security-Policy: default-src 'none'") for h in hdrs)
    assert "X-Content-Type-Options: nosniff" in hdrs and any(h.startswith("Strict-Transport-Security") for h in hdrs)
    assert all("," not in h for h in hdrs)
    # the app certificate, on the proxy with the others
    assert ["compute", "ssl-certificates", "create", "c2o-cert-app", "--global", "--domains=app.c2o.live"] in cs
    px = next(c for c in cs if c[:3] == ["compute", "target-https-proxies", "create"])
    assert any(a.startswith("--ssl-certificates=") and a.endswith(",c2o-cert-app") for a in px)
    # URL map
    um = yaml.safe_load((stub / "c2o-urlmap.yaml").read_text())
    hosts = {h["hosts"][0]: h["pathMatcher"] for h in um["hostRules"]}
    assert hosts["c2o.live"] == "site" and hosts["app.c2o.live"] == "portal" and "www.c2o.live" not in hosts
    pm = {m["name"]: m for m in um["pathMatchers"]}
    assert pm["site"]["defaultService"].endswith("/global/backendBuckets/c2o-be-site")
    red = pm["site"]["pathRules"][0]
    assert "/drafts" in red["paths"] and red["urlRedirect"]["hostRedirect"] == "app.c2o.live"
    assert pm["portal"]["defaultService"].endswith("/backendServices/c2o-be-portal")
    assert um["defaultUrlRedirect"]["hostRedirect"] == "c2o.live"
    # IAP still guards the welcome page; its refusal page is the public accounts page
    assert any(c[:3] == ["compute", "backend-services", "update"] and c[3] == "c2o-be-portal" and "--iap=enabled" in c for c in cs)
    iap = yaml.safe_load((stub / "iap.yaml").read_text())
    assert iap["applicationSettings"]["accessDeniedPageSettings"]["accessDeniedPageUri"] == "https://c2o.live/access/"
    assert "app            A" in r.stdout or "app" in r.stdout


def test_www_and_cdn_options(env):
    e, stub, cenv = env
    cenv.write_text(cenv.read_text().replace("SITE_WWW=no", "SITE_WWW=yes").replace("SITE_CDN=no", "SITE_CDN=yes"))
    r = run(["bash", str(GCP / "setup.sh")], e)
    assert r.returncode == 0, r.stderr[-2000:]
    um = yaml.safe_load((stub / "c2o-urlmap.yaml").read_text())
    pm = {m["name"]: m for m in um["pathMatchers"]}
    assert pm["www"]["defaultUrlRedirect"]["hostRedirect"] == "c2o.live"
    cs = calls(stub)
    assert ["compute", "ssl-certificates", "create", "c2o-cert-www", "--global", "--domains=www.c2o.live"] in cs
    assert "--enable-cdn" in next(c for c in cs if c[:3] == ["compute", "backend-buckets", "create"])


def test_without_the_public_site_the_apex_keeps_the_welcome_page(env):
    e, stub, cenv = env
    cenv.write_text(cenv.read_text().replace("PUBLIC_SITE=yes", "PUBLIC_SITE=no"))
    r = run(["bash", str(GCP / "setup.sh")], e)
    assert r.returncode == 0, r.stderr[-2000:]
    um = yaml.safe_load((stub / "c2o-urlmap.yaml").read_text())
    hosts = {h["hosts"][0]: h["pathMatcher"] for h in um["hostRules"]}
    assert hosts["c2o.live"] == "portal" and hosts["app.c2o.live"] == "portal"
    # no public-site bucket (the timetable controller's private bucket is another matter)
    assert not any(c[:2] == ["storage", "buckets"] and "c2o-test-site" in " ".join(c) for c in calls(stub))


def test_a_refused_public_binding_is_explained(env):
    e, stub, _ = env
    e["STUB_FAIL"] = "iam"
    r = run(["bash", str(GCP / "setup.sh")], e)
    assert r.returncode == 0, r.stderr[-2000:]
    assert "iam.allowedPolicyMemberDomains" in r.stderr and "NOT PUBLIC YET" in r.stdout


def test_teardown_removes_the_site(env):
    e, stub, _ = env
    e["STUB_HAVE"] = "bucket"
    r = run(["bash", str(GCP / "teardown.sh")], e, input="c2o-test\n")
    assert r.returncode == 0, r.stderr[-2000:]
    cs = calls(stub)
    assert any(c[:3] == ["storage", "rm", "--recursive"] and c[3] == "gs://c2o-test-site" for c in cs)


def test_site_push_refuses_a_failed_build_and_copies_a_good_one(env, tmp_path):
    e, stub, _ = env
    e["STUB_HAVE"] = "bucket"
    out = tmp_path / "site"
    (out / "assets").mkdir(parents=True)
    (out / "index.html").write_text("<!DOCTYPE html>")
    rep = tmp_path / "site.report.json"
    rep.write_text(json.dumps({"problems": ["x"], "domain": "c2o.live"}))
    r = run(["bash", str(GCP / "c2o"), "site", "push", "--out", str(out)], e)
    assert r.returncode != 0 and "audit" in r.stderr
    rep.write_text(json.dumps({"problems": [], "domain": "c2o.live"}))
    r = run(["bash", str(GCP / "c2o"), "site", "push", "--out", str(out)], e)
    assert r.returncode == 0, r.stderr[-2000:]
    rs = [c for c in calls(stub) if c[:2] == ["storage", "rsync"]]
    assets = next(c for c in rs if c[3].endswith("/assets"))
    assert "--cache-control=public, max-age=31536000, immutable" in assets
    pages = next(c for c in rs if c[3] == "gs://c2o-test-site")
    assert "--delete-unmatched-destination-objects" in pages and "--cache-control=public, max-age=300" in pages
    assert any(a.startswith("--exclude=") for a in pages)


def test_site_down_removes_public_read(env):
    e, stub, _ = env
    r = run(["bash", str(GCP / "c2o"), "site", "down"], e)
    assert r.returncode == 0, r.stderr[-2000:]
    c = next(c for c in calls(stub) if c[:3] == ["storage", "buckets", "remove-iam-policy-binding"])
    assert "--member=allUsers" in c and c[3] == "gs://c2o-test-site"


def test_headers_file_has_no_commas_and_a_strict_policy():
    lines = [ln for ln in (SITE / "headers.txt").read_text().splitlines() if ln and not ln.startswith("#")]
    assert all("," not in ln for ln in lines)
    csp = next(ln for ln in lines if ln.startswith("Content-Security-Policy:"))
    assert "script-src 'self'" in csp and "unsafe-inline" not in csp and "default-src 'none'" in csp
