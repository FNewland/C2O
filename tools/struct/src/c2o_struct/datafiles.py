"""Shipped data files of this tool with a SHA-256 check (TOOL_MAP principle 9).

``data/MANIFEST.yaml`` lists every file with its source, licence and SHA-256.
:func:`load_yaml` refuses a shipped file whose checksum does not match.
``c2o_core.data`` checks only the core's own manifest, so this module is a
local helper with the same rules (see README, "What c2o_core should gain").
A user file given by path is read as is (it is the user's data, not shipped).
"""
from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parent / "data"
MANIFEST = DATA_DIR / "MANIFEST.yaml"


class ChecksumError(RuntimeError):
    pass


def sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@lru_cache(maxsize=1)
def manifest() -> dict:
    doc = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.data_manifest/1":
        raise ValueError("MANIFEST.yaml must start with schema: c2o.data_manifest/1")
    return doc.get("files") or {}


def verify_all() -> dict[str, bool]:
    return {name: sha256_file(DATA_DIR / e["file"]) == e["sha256"] for name, e in manifest().items()}


@lru_cache(maxsize=None)
def _shipped(name: str) -> dict:
    m = manifest()
    if name not in m:
        raise KeyError(f"no shipped data file {name!r}; known: {sorted(m)}")
    path = DATA_DIR / m[name]["file"]
    got = sha256_file(path)
    if got != m[name]["sha256"]:
        raise ChecksumError(f"{path.name}: sha256 {got} does not match data/MANIFEST.yaml")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_yaml(name_or_path: str | Path, schema: str) -> dict:
    """A shipped file by manifest name (checksum checked) or a user file by path."""
    p = Path(str(name_or_path))
    if str(name_or_path) in manifest():
        doc = _shipped(str(name_or_path))
    elif p.suffix in (".yaml", ".yml") and p.is_file():
        doc = yaml.safe_load(p.read_text(encoding="utf-8"))
    else:
        raise KeyError(f"{name_or_path!r} is neither a shipped data file {sorted(manifest())} "
                       "nor a YAML file")
    if not isinstance(doc, dict) or doc.get("schema") != schema:
        raise ValueError(f"{name_or_path}: schema must be {schema}")
    return doc
