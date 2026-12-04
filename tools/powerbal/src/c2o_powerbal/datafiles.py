"""Shipped data tables and their SHA-256 check (TOOL_MAP principle 9).

``data/MANIFEST.yaml`` lists each file with its source, licence and SHA-256. A
table whose bytes do not match the manifest is refused. No table is ever
downloaded at run time.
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
    return hashlib.sha256(path.read_bytes()).hexdigest()


@lru_cache(maxsize=None)
def manifest() -> dict:
    doc = yaml.safe_load((DATA / "MANIFEST.yaml").read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.data_manifest/1":
        raise ValueError("MANIFEST.yaml: schema must be c2o.data_manifest/1")
    return {v["file"]: v for v in doc["tables"].values()}


def verify(file: str) -> bool:
    entry = manifest().get(file)
    if entry is None:
        raise ChecksumError(f"{file} is not listed in data/MANIFEST.yaml")
    got = sha256(DATA / file)
    if got != entry["sha256"]:
        raise ChecksumError(f"{file}: SHA-256 {got} does not match the manifest")
    return True


def verify_all() -> dict[str, bool]:
    return {f: verify(f) for f in manifest()}
