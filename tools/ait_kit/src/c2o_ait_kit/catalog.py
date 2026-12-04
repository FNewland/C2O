"""The EOSAT-1 TC and TM catalogues, read as data through ``c2o_core.eosat1``.

``commands/tc_catalog.yaml`` (mnemonic -> service, subtype, func_id, fields) and
``telemetry/parameters.yaml`` (name <-> id, units, description). Each carries
its provenance (file and git blob SHA) so a generated procedure records which
database it was built against.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from ._core import eosat1


@dataclass
class Catalogue:
    commands: dict[str, dict] = field(default_factory=dict)
    params_by_name: dict[str, dict] = field(default_factory=dict)
    params_by_id: dict[int, dict] = field(default_factory=dict)
    provenance: dict[str, str] = field(default_factory=dict)
    root: Path | None = None

    @property
    def procedures_dir(self) -> Path | None:
        return self.root / "procedures" if self.root else None

    def command(self, mnemonic: str) -> dict | None:
        return self.commands.get(mnemonic)

    def param(self, name: str) -> dict | None:
        return self.params_by_name.get(name)

    def param_id(self, pid: int) -> dict | None:
        return self.params_by_id.get(int(pid))


def _as_int(v) -> int | None:
    if v is None:
        return None
    if isinstance(v, int):
        return v
    s = str(v).strip()
    return int(s, 16) if s.lower().startswith("0x") else int(s)


def load(root: str | Path | None = None) -> Catalogue:
    """Load the catalogues from an EOSAT-1 config root (default: the checkout's)."""
    cfg = eosat1.load(root, numbers=None) if root else eosat1.load(numbers=None)
    cat = Catalogue(root=cfg.root)
    tc = cfg.raw("commands/tc_catalog.yaml")
    for c in tc.get("commands", []):
        cat.commands[c["name"]] = c
    tm = cfg.raw("telemetry/parameters.yaml")
    plist = tm["parameters"] if isinstance(tm, dict) else tm
    for p in plist:
        pid = _as_int(p["id"])
        rec = dict(p, id=pid)
        cat.params_by_name[p["name"]] = rec
        cat.params_by_id[pid] = rec
    for rel in ("commands/tc_catalog.yaml", "telemetry/parameters.yaml"):
        cat.provenance[rel] = eosat1.git_blob_sha((cfg.root / rel).read_bytes())
    return cat


def empty() -> Catalogue:
    """A catalogue with nothing in it: every reference becomes a finding."""
    return Catalogue()
