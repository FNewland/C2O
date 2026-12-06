"""Case-file reading: versioned schema, unknown-key refusal, EOSAT-1 references, units.

TOOL_MAP principle 3: every case starts with ``schema: c2o.launch_if.<case>/<n>``
and unknown keys are errors. A value may be

* a string with units: ``"12.4 kg"``, ``"-5.1 mm"``, ``"30 min"``;
* ``{value: <number or list>, unit: <unit>}`` for lists and matrices;
* ``{eosat1: <ref>}``: a value read through ``c2o_core.eosat1`` (already SI), for
  example ``{eosat1: prop.sc_dry_mass_kg}`` or an extension key from an overlay
  listed under ``extensions:``;
* a list of the above where a sum is meant (``mass: [{eosat1: ...}, {eosat1: ...}]``).

A bare number is refused for a dimensional quantity (principle 5).

``c2o_core.casefile.load_case`` resolves references to bare floats, which loses
the difference between "resolved SI value" and "bare number typed by the user";
this module keeps it with the :class:`Q` marker (README, 'What c2o_core should gain').
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from . import _core as _c2o_core_path  # noqa: F401,E402  (puts c2o_core on the path)
from c2o_core.casefile import without_meta  # provenance keys context, seeded_from  # noqa: E402

from ._core import units


class CaseError(ValueError):
    pass


class Q(float):
    """A float that came from an EOSAT-1 reference (already SI); carries its source."""
    source: str = ""

    def __new__(cls, v, source: str = ""):
        o = super().__new__(cls, float(v))
        o.source = source
        return o


def read_yaml(path: Path) -> dict:
    doc = without_meta(yaml.safe_load(Path(path).read_text(encoding="utf-8")))
    if not isinstance(doc, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    return doc


def _has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(_has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_ref(v) for v in x)
    return False


def load(path: str | Path, schema: str, allowed: set[str], eosat1_root=None) -> tuple[dict, Path, dict]:
    """Read and check a case; resolve ``{eosat1: ...}`` into :class:`Q` values.

    Returns (doc, base directory, provenance map key -> source)."""
    path = Path(path)
    raw = read_yaml(path)
    if raw.get("schema") != schema:
        raise CaseError(f"{path}: schema is {raw.get('schema')!r}, expected {schema!r}")
    unknown = set(raw) - allowed - {"schema", "title", "note", "extensions"}
    if unknown:
        raise CaseError(f"{path}: unknown keys {sorted(unknown)}")
    prov: dict[str, str] = {}
    cfg = None
    if _has_ref(raw):
        from c2o_core import eosat1
        ext = [(path.parent / e).resolve() for e in raw.get("extensions", []) or []]
        cfg = eosat1.load(eosat1_root, extensions=ext) if eosat1_root else eosat1.load(extensions=ext)

    def res(v, key):
        if isinstance(v, dict) and set(v) == {"eosat1"}:
            val = cfg.resolve(str(v["eosat1"]))
            prov[key] = f"{val.source}{' ' + val.tag if val.tag == '[EXTENSION]' else ''}"
            src = prov[key]
            if isinstance(val.v, list):
                return _wrap(val.v, src)
            if isinstance(val.v, (int, float)) and not isinstance(val.v, bool):
                return Q(val.v, src)
            return val.v
        if isinstance(v, dict):
            return {k: res(x, f"{key}.{k}" if key else k) for k, x in v.items()}
        if isinstance(v, list):
            return [res(x, f"{key}[{i}]") for i, x in enumerate(v)]
        return v

    doc = {k: res(v, k) for k, v in raw.items()}
    return doc, path.parent, prov


def _wrap(v, src):
    if isinstance(v, list):
        return [_wrap(x, src) for x in v]
    return Q(v, src)


def q(v: Any, dim: str, key: str) -> float:
    """One quantity in SI."""
    if isinstance(v, Q):
        return float(v)
    if isinstance(v, bool) or v is None:
        raise CaseError(f"{key}: a quantity is required")
    if isinstance(v, (int, float)):
        if dim == "dimensionless":
            return float(v)
        raise CaseError(f"{key}: give a unit (for example \"{v} {_example_unit(dim)}\")")
    if isinstance(v, dict) and set(v) == {"value", "unit"} and not isinstance(v["value"], list):
        return units.parse(f"{v['value']} {v['unit']}", dim)
    if isinstance(v, list):
        return sum(q(x, dim, f"{key}[{i}]") for i, x in enumerate(v))
    return units.parse(str(v), dim)


def qlist(v: Any, dim: str, key: str, n: int | None = None) -> list[float]:
    """A vector (or nested list) of quantities in SI."""
    if isinstance(v, dict) and set(v) == {"value", "unit"}:
        def conv(x):
            if isinstance(x, list):
                return [conv(y) for y in x]
            return units.parse(f"{x} {v['unit']}", dim)
        out = conv(v["value"])
    elif isinstance(v, list):
        out = [qlist(x, dim, f"{key}[{i}]") if isinstance(x, list) else q(x, dim, f"{key}[{i}]")
               for i, x in enumerate(v)]
    else:
        raise CaseError(f"{key}: give a list or {{value: [...], unit: ...}}")
    if n is not None and len(out) != n:
        raise CaseError(f"{key}: expected {n} components, got {len(out)}")
    return out


def check_keys(d: dict, allowed: set[str], where: str) -> None:
    if not isinstance(d, dict):
        raise CaseError(f"{where}: a mapping is required")
    bad = set(d) - allowed
    if bad:
        raise CaseError(f"{where}: unknown keys {sorted(bad)}")


def _example_unit(dim: str) -> str:
    return {"length": "mm", "mass": "kg", "time": "s", "velocity": "m/s",
            "angular_rate": "deg/s", "inertia": "kg m2",
            "angular_momentum": "N m s"}.get(dim, "<unit>")
