"""Class lists and registry files never reach Git or the public site."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def _build():
    sp = importlib.util.spec_from_file_location("_site_build_for_registry", ROOT / "deploy/public_site/build.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules[sp.name] = m
    sp.loader.exec_module(m)
    return m


def test_public_site_audit_refuses_registry_files_and_content():
    b = _build()
    for name in ("shared/registry_fixture.json", "docs/roster.csv", "x/class_list.xlsx", "accounts.json",
                 "workspace/registry/classes/a.json"):
        assert b.REGISTRY_NAME_RE.search(name), name
    for name in ("books/O1/book.pdf", "example/thermnet/index.html", "tools/thermnet/"):
        assert not b.REGISTRY_NAME_RE.search(name), name
    assert b.REGISTRY_MARK_RE.search(json.dumps({"c2o_registry": 1, "kind": "class"}))


def test_registry_workspace_and_env_files_are_git_ignored():
    for p in ("sim/workspace/registry/classes/x.json", "sim/workspace/registry/accounts.json", "sim/docker/registry.env"):
        r = subprocess.run(["git", "check-ignore", "-q", p], cwd=ROOT)
        assert r.returncode == 0, p
