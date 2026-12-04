"""Material properties from ``data/materials.yaml`` (or a user file of the same schema).

Values are SI floats. Rows of kind ``typical`` are handbook values for teaching
and are flagged in every output as not being design allowables.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from ._core import parse
from .datafiles import load_yaml

SCHEMA = "c2o.struct.materials/1"
_KEYS = {"E", "nu", "rho", "sy", "su", "alpha", "G", "kind", "source", "note"}


@dataclass(frozen=True)
class Material:
    name: str
    E: float
    nu: float
    rho: float = float("nan")
    sy: float = float("nan")
    su: float = float("nan")
    alpha: float = float("nan")
    kind: str = "typical"
    source: str = ""
    G: float = field(default=float("nan"))

    @property
    def shear_modulus(self) -> float:
        return self.G if self.G == self.G else self.E / (2.0 * (1.0 + self.nu))

    @property
    def flag(self) -> str:
        return "[TYPICAL, NOT AN ALLOWABLE]" if self.kind == "typical" else ""


def _stress(v, key: str, name: str) -> float:
    if isinstance(v, str):
        return parse(v, "pressure")
    raise ValueError(f"material {name}: {key} needs a unit (for example \"435 MPa\")")


def from_dict(name: str, d: dict) -> Material:
    unknown = set(d) - _KEYS
    if unknown:
        raise ValueError(f"material {name}: unknown keys {sorted(unknown)}")
    kw = {"name": name, "kind": d.get("kind", "typical"), "source": d.get("source", "case file"),
          "nu": float(d["nu"])}
    kw["E"] = _stress(d["E"], "E", name)
    for k in ("sy", "su", "G"):
        if k in d:
            kw[k] = _stress(d[k], k, name)
    for k in ("rho", "alpha"):
        if k in d:
            kw[k] = float(d[k])
    return Material(**kw)


def table(path_or_name: str = "materials") -> dict[str, Material]:
    doc = load_yaml(path_or_name, SCHEMA)
    return {k: from_dict(k, v) for k, v in (doc.get("materials") or {}).items()}


def material(spec) -> Material:
    """A material by name from the shipped table, or an inline mapping ``{name:, E:, nu:, ...}``."""
    if isinstance(spec, Material):
        return spec
    if isinstance(spec, str):
        t = table()
        if spec not in t:
            raise KeyError(f"unknown material {spec!r}; shipped: {sorted(t)}")
        return t[spec]
    if isinstance(spec, dict):
        d = dict(spec)
        name = d.pop("name", "inline")
        d.setdefault("kind", "case")
        return from_dict(name, d)
    raise TypeError(f"material must be a name or a mapping, not {type(spec).__name__}")
