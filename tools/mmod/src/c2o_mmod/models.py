"""Model data files shipped in ``data/`` (TOOL_MAP principle 9).

Every coefficient the code uses is read from a YAML file listed in
``data/MANIFEST.yaml`` with its source and SHA-256; :func:`load` checks the
checksum so an edited table fails loudly.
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


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@lru_cache(maxsize=None)
def manifest() -> dict:
    doc = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.data_manifest/1":
        raise ValueError(f"{MANIFEST}: schema must be c2o.data_manifest/1")
    return doc["tables"]


@lru_cache(maxsize=None)
def load(name: str) -> dict:
    """Model table ``name`` (a key of MANIFEST.yaml), checksum verified."""
    entry = manifest().get(name)
    if entry is None:
        raise KeyError(f"no model table {name!r} in {MANIFEST.name}")
    path = DATA_DIR / entry["file"]
    got = sha256_file(path)
    if got != entry["sha256"]:
        raise ChecksumError(f"{path.name}: SHA-256 {got} does not match MANIFEST.yaml {entry['sha256']}")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def verify_all() -> dict[str, bool]:
    return {k: sha256_file(DATA_DIR / v["file"]) == v["sha256"] for k, v in manifest().items()}


def refresh_manifest() -> dict[str, str]:  # pragma: no cover - developer command
    """Rewrite the sha256 lines of MANIFEST.yaml after a deliberate edit of a table.

    Never called by the tool itself; run it by hand (``c2o-mmod data refresh``)."""
    text = MANIFEST.read_text(encoding="utf-8").splitlines()
    cur, out, new = None, [], {}
    for line in text:
        s = line.strip()
        if s.startswith("file:"):
            cur = s.split(":", 1)[1].strip()
        if s.startswith("sha256:") and cur:
            sha = sha256_file(DATA_DIR / cur)
            new[cur] = sha
            line = line[: line.index("sha256:")] + f"sha256: {sha}"
        out.append(line)
    MANIFEST.write_text("\n".join(out) + "\n", encoding="utf-8")
    manifest.cache_clear()
    load.cache_clear()
    return new
