"""Shipped data tables and their SHA-256 check (TOOL_MAP principle 9).

``data/MANIFEST.yaml`` lists each file with its source, licence and SHA-256. A
file whose bytes do not match the manifest is refused. No table is downloaded
at run time; ``c2o-orbenv data refresh`` regenerates a derived table explicitly.
"""
from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parent / "data"


class ChecksumError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@lru_cache(maxsize=None)
def manifest() -> dict:
    doc = yaml.safe_load((DATA / "MANIFEST.yaml").read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.data_manifest/1":
        raise ValueError("MANIFEST.yaml: schema must be c2o.data_manifest/1")
    return dict(doc["tables"])


def entry(name: str) -> dict:
    m = manifest()
    if name not in m:
        raise KeyError(f"no shipped table {name!r}; known: {sorted(m)}")
    return m[name]


def path_of(name: str) -> Path:
    """Path of a shipped table after its SHA-256 check."""
    e = entry(name)
    p = DATA / e["file"]
    got = sha256(p)
    if got != e["sha256"]:
        raise ChecksumError(f"{e['file']}: SHA-256 {got} does not match data/MANIFEST.yaml")
    return p


def verify_all() -> dict[str, bool]:
    out = {}
    for name, e in manifest().items():
        out[name] = sha256(DATA / e["file"]) == e["sha256"]
    return out


def read_yaml(name: str) -> dict:
    return yaml.safe_load(path_of(name).read_text(encoding="utf-8"))
