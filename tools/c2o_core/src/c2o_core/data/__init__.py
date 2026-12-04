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


def load_yaml(name: str):
    """Load a shipped YAML table after checking its SHA-256 against the manifest."""
    p = path_of(name)
    got = sha256_file(p)
    if got != entry(name)["sha256"]:
        raise ChecksumError(f"{name}: sha256 {got} does not match MANIFEST.yaml")
    return yaml.safe_load(p.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# any tool's own data/ folder (added 2026-12-04)
# ---------------------------------------------------------------------------
class Manifest:
    """``MANIFEST.yaml`` of any data folder (a tool's own ``data/``).

    The manifest has ``schema: c2o.data_manifest/1`` and its entries under
    ``tables:`` (the core's convention) or ``files:`` (a mapping, or a list
    whose entries are then named by their file); each entry has at least
    ``file`` and ``sha256``. Entries are found by their manifest name or by
    their file name. Every read checks the SHA-256 first.

        m = Manifest(Path(__file__).parent / "data")
        m.verify_all(); doc = m.load_yaml("materials"); arr = m.table("psd")
    """

    def __init__(self, data_dir: str | Path, manifest_name: str = "MANIFEST.yaml"):
        self.dir = Path(data_dir).resolve()
        self.path = self.dir / manifest_name
        doc = yaml.safe_load(self.path.read_text(encoding="utf-8")) or {}
        if doc.get("schema") != "c2o.data_manifest/1":
            raise ValueError(f"{self.path}: must start with schema: c2o.data_manifest/1")
        ent = dict(doc.get("tables") or {})
        files = doc.get("files") or {}
        if isinstance(files, list):          # list form: entries named by their file
            files = {str(e.get("file")): e for e in files if isinstance(e, dict)}
        for k, v in files.items():
            if k in ent:
                raise ValueError(f"{self.path}: {k!r} listed under both tables and files")
            ent[k] = v
        for k, v in ent.items():
            if not isinstance(v, dict) or "file" not in v or "sha256" not in v:
                raise ValueError(f"{self.path}: entry {k!r} needs file and sha256")
        self.entries: dict[str, dict] = ent

    def names(self) -> list[str]:
        return sorted(self.entries)

    def entry(self, name: str) -> dict:
        if name in self.entries:
            return self.entries[name]
        by_file = [e for e in self.entries.values() if e["file"] == name]
        if len(by_file) == 1:
            return by_file[0]
        raise KeyError(f"{name!r} is not listed in {self.path}; known: {self.names()}")

    def path_of(self, name: str) -> Path:
        return self.dir / self.entry(name)["file"]

    def verify(self, name: str) -> Path:
        """Check one entry; return its path or raise :class:`ChecksumError`."""
        p = self.path_of(name)
        if not p.is_file():
            raise ChecksumError(f"{p}: listed in the manifest but missing")
        got = sha256_file(p)
        if got != self.entry(name)["sha256"]:
            raise ChecksumError(f"{p.name}: sha256 {got} does not match {self.path}")
        return p

    def verify_all(self) -> dict[str, bool]:
        out = {}
        for n in self.entries:
            try:
                self.verify(n)
                out[n] = True
            except ChecksumError:
                out[n] = False
        return out

    def unlisted(self) -> list[str]:
        """Files in the folder that the manifest does not list (MANIFEST and caches excluded)."""
        listed = {e["file"] for e in self.entries.values()} | {self.path.name}
        return sorted(str(p.relative_to(self.dir)).replace("\\", "/")
                      for p in self.dir.rglob("*") if p.is_file()
                      and "__pycache__" not in p.parts and p.suffix != ".py"
                      and str(p.relative_to(self.dir)).replace("\\", "/") not in listed)

    def read_bytes(self, name: str) -> bytes:
        return self.verify(name).read_bytes()

    def read_text(self, name: str) -> str:
        return self.read_bytes(name).decode("utf-8")

    def load_yaml(self, name: str, schema: str | None = None):
        doc = yaml.safe_load(self.read_text(name))
        if schema is not None and (not isinstance(doc, dict) or doc.get("schema") != schema):
            raise ValueError(f"{name}: schema must be {schema}")
        return doc

    def table(self, name: str) -> np.ndarray:
        return np.loadtxt(self.verify(name), delimiter=",", comments="#", ndmin=2)


def verify_manifest(data_dir: str | Path, name: str | None = None) -> dict[str, bool]:
    """Check SHA-256 of ``name`` (or of every entry) in ``data_dir/MANIFEST.yaml``.

    Returns ``{entry: ok}``; never raises for a mismatch (use
    ``Manifest(data_dir).verify(name)`` for that). An unknown ``name`` raises KeyError.
    """
    m = Manifest(data_dir)
    if name is None:
        return m.verify_all()
    key = name if name in m.entries else next(
        (k for k, e in m.entries.items() if e["file"] == name), None)
    if key is None:
        raise KeyError(f"{name!r} is not listed in {m.path}")
    try:
        m.verify(key)
        return {key: True}
    except ChecksumError:
        return {key: False}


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
