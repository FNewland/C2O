"""Shipped data tables with SHA-256 checksums (TOOL_MAP principle 9).

``data/MANIFEST.yaml`` lists each table: file, columns, description, source,
licence, sha256 and, for tables derived by this package, the generator
function. :func:`table` refuses a file whose checksum does not match the
manifest. No tool fetches data at run time; :func:`refresh` regenerates a
*generated* table explicitly (developer command ``c2o-core data refresh``).
"""
from __future__ import annotations

import hashlib
import importlib
from pathlib import Path

import numpy as np
import yaml

DATA_DIR = Path(__file__).resolve().parent
MANIFEST = DATA_DIR / "MANIFEST.yaml"


class ChecksumError(RuntimeError):
    pass


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest(path: Path = MANIFEST) -> dict:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.data_manifest/1":
        raise ValueError("MANIFEST.yaml must start with schema: c2o.data_manifest/1")
    return doc.get("tables") or {}


def entry(name: str) -> dict:
    m = manifest()
    if name not in m:
        raise KeyError(f"no shipped table {name!r}; known: {sorted(m)}")
    return m[name]


def path_of(name: str) -> Path:
    return DATA_DIR / entry(name)["file"]


def verify(name: str) -> bool:
    return sha256_file(path_of(name)) == entry(name)["sha256"]


def verify_all() -> dict[str, bool]:
    return {n: verify(n) for n in manifest()}


def table(name: str) -> np.ndarray:
    """Load a shipped table after checking its SHA-256 against the manifest."""
    p = path_of(name)
    got = sha256_file(p)
    if got != entry(name)["sha256"]:
        raise ChecksumError(f"{name}: sha256 {got} does not match MANIFEST.yaml")
    return np.loadtxt(p, delimiter=",", comments="#", ndmin=2)


def columns(name: str) -> list[str]:
    return list(entry(name).get("columns", []))


def refresh(name: str) -> str:
    """Regenerate a generated table and return its new SHA-256 (manifest not edited)."""
    e = entry(name)
    gen = e.get("generator")
    if not gen:
        raise ValueError(f"{name} is source data, not generated; refresh it by hand from "
                         f"{e.get('source')}")
    mod, _, attr = gen.partition(":")
    getattr(importlib.import_module(mod), attr)(DATA_DIR / e["file"])
    return sha256_file(DATA_DIR / e["file"])


def generate_eclipse_beta0(path: Path) -> None:
    """Cylindrical-shadow eclipse fraction and duration at beta = 0, 300-1000 km."""
    from ..constants import R_EARTH_EQ
    from ..orbit import eclipse_duration, eclipse_fraction
    lines = ["# alt_km,eclipse_fraction,eclipse_min (cylindrical shadow, beta=0, "
             "R=WGS-84 equatorial, MU=WGS-84)\n"]
    for alt_km in range(300, 1001, 50):
        h = alt_km * 1e3
        lines.append(f"{alt_km},{eclipse_fraction(h, 0.0):.6f},"
                     f"{eclipse_duration(h, 0.0) / 60.0:.4f}\n")
    Path(path).write_text("".join(lines), encoding="utf-8", newline="\n")
    _ = R_EARTH_EQ
