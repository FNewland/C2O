"""Data shipped with c2o_fpga_flow, checked against ``MANIFEST.yaml`` (TOOL_MAP principle 9)."""
from __future__ import annotations

import hashlib
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parent
MANIFEST = DATA_DIR / "MANIFEST.yaml"


class ChecksumError(RuntimeError):
    pass


def sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def manifest() -> dict:
    doc = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.data_manifest/1":
        raise ValueError("MANIFEST.yaml must start with schema: c2o.data_manifest/1")
    return doc.get("tables") or {}


def load_yaml(file: str) -> dict:
    """Load a shipped YAML file after checking its SHA-256 against the manifest."""
    entry = next((e for e in manifest().values() if e["file"] == file), None)
    if entry is None:
        raise KeyError(f"{file} is not listed in data/MANIFEST.yaml")
    path = DATA_DIR / file
    got = sha256_file(path)
    if got != entry["sha256"]:
        raise ChecksumError(f"{file}: SHA-256 {got} does not match the manifest")
    return yaml.safe_load(path.read_text(encoding="utf-8"))
