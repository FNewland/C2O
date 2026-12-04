"""Data files shipped with the tool (``data/*.yaml``) with a SHA-256 manifest check.

TOOL_MAP principle 9: every table carries its source; ``data/MANIFEST.yaml`` holds the
SHA-256 of each file so a silent edit is caught (``check_manifest``).
"""
from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parent / "data"
SCHEMA = "c2o.harness.data/1"
FILES = ("derating.yaml", "tests.yaml", "signals.yaml", "parts.yaml", "eosat1_map.yaml")


@lru_cache(maxsize=None)
def load(name: str) -> dict:
    doc = yaml.safe_load((DATA / name).read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        raise ValueError(f"data/{name}: first key must be schema: {SCHEMA}")
    return doc


def sha256(name: str) -> str:
    return hashlib.sha256((DATA / name).read_bytes()).hexdigest()


def manifest() -> dict[str, str]:
    doc = yaml.safe_load((DATA / "MANIFEST.yaml").read_text(encoding="utf-8")) or {}
    return {k: v["sha256"] for k, v in doc.get("files", {}).items()}


def check_manifest() -> list[str]:
    """Names whose SHA-256 differs from MANIFEST.yaml (empty list when all agree)."""
    m = manifest()
    return [n for n in FILES if m.get(n) != sha256(n)]


def write_manifest() -> Path:
    """Developer command: refresh MANIFEST.yaml after a deliberate data edit."""
    out = {"schema": SCHEMA, "note": "SHA-256 of each data file; refresh with "
           "python -c 'from c2o_harness import data; data.write_manifest()'",
           "files": {n: {"sha256": sha256(n)} for n in FILES}}
    p = DATA / "MANIFEST.yaml"
    p.write_text(yaml.safe_dump(out, sort_keys=False), encoding="utf-8")
    return p


def status_of(entry) -> str:
    return str(entry.get("status", "C")) if isinstance(entry, dict) else "C"
