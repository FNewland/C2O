"""Case-file input helpers: EOSAT-1 references, quantities with units, unknown-key checks.

Quantities in a case file are strings with units (``"513 km"``, ``"6 arcsec"``,
``"0.001 deg/rt(s)"``), ``{eosat1: <ref>}`` references, or bare numbers under keys whose
name carries the unit in the simulator's suffix convention (``arw_dps_rtsec``,
``bias_tau_s``, ``inertia_kgm2``, ``bdot_gain_am2_per_tps``). Units ``c2o_core.units`` does
not have are handled here: ``deg/h``, ``deg/rt(h)``, ``deg/rt(s)``, ``rad/rt(s)``, ``rpm``,
``T``/``mT``/``uT``/``nT``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from ._core import casefile, units

DEG = math.pi / 180.0
ARCSEC = DEG / 3600.0


class CaseError(ValueError):
    pass


@dataclass
class Ref:
    """A resolved EOSAT-1 value (SI where the key suffix allows) with its provenance."""
    v: Any
    source: str
    raw: Any = None


#: suffixes the core loader leaves unconverted, converted here
_RAW_SUFFIX = {"_dps_rtsec": DEG, "_rtsec": DEG, "_per_tps": 1.0}


class _Resolver:
    def __init__(self, cfg):
        self.cfg = cfg

    def resolve(self, ref: str):
        val = self.cfg.resolve(ref)
        v = val.v
        leaf = ref.split(".")[-1].split(":")[-1].lower()
        for suf, f in _RAW_SUFFIX.items():
            if leaf.endswith(suf):
                v = _scale(val.raw, f)
                break

        class _V:
            pass
        out = _V()
        out.v = Ref(v, str(val.source), val.raw)
        out.source = val.source
        return out


def _scale(x, f):
    if isinstance(x, list):
        return [_scale(e, f) for e in x]
    return float(x) * f


def has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(has_ref(v) for v in x)
    return False


def load(path, schema: str, allowed: set[str], eosat1_root=None) -> tuple[dict, Path]:
    path = Path(path)
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    res = None
    if has_ref(raw) or raw.get("eosat1_config"):
        from c2o_core import eosat1
        res = _Resolver(eosat1.load(eosat1_root) if eosat1_root else eosat1.load())
    try:
        doc = casefile.load_case(path, schema, allowed | {"title", "note"}, eosat1=res)
    except casefile.CaseError as exc:
        raise CaseError(str(exc)) from None
    doc["_cfg"] = res.cfg if res else None
    doc["_raw"] = raw
    return doc, path.parent


_EXTRA = {"deg/h": DEG / 3600.0, "deg/hr": DEG / 3600.0, "deg/rt(h)": DEG / 60.0,
          "deg/sqrt(h)": DEG / 60.0, "deg/rt(s)": DEG, "deg/sqrt(s)": DEG, "rad/rt(s)": 1.0,
          "rad/sqrt(s)": 1.0, "urad/rt(s)": 1e-6, "rad/s/rt(s)": 1.0, "deg/s/rt(s)": DEG,
          "rad/s^1.5": 1.0, "urad/s^1.5": 1e-6, "rpm": 2 * math.pi / 60,
          "T": 1.0, "mT": 1e-3, "uT": 1e-6, "µT": 1e-6, "nT": 1e-9,
          "A m2 s/T": 1.0, "deg/s^2": DEG, "rad/s^2": 1.0}

_SUFFIX = {"_kgm2": 1.0, "_am2": 1.0, "_am2_per_tps": 1.0, "_per_s": 1.0, "_dps_rtsec": DEG,
           "_dps": DEG, "_arcsec": ARCSEC, "_deg": DEG, "_rad": 1.0, "_s": 1.0, "_km": 1e3,
           "_m": 1.0, "_nm": 1.0, "_nms": 1.0, "_rpm": 2 * math.pi / 60, "_nt": 1e-9, "_ut": 1e-6,
           "_t": 1.0, "_kg": 1.0, "_m2": 1.0, "_rad_s": 1.0, "_kgm3": 1.0, "_m_s": 1.0}


def suffix_factor(key: str) -> float | None:
    leaf = key.split(".")[-1].lower()
    for suf in sorted(_SUFFIX, key=len, reverse=True):
        if leaf.endswith(suf):
            return _SUFFIX[suf]
    return None


def q(x, dim: str, key: str) -> float:
    """A scalar in SI: a string with units, an EOSAT-1 reference, a suffixed-key number or a
    dimensionless number."""
    if isinstance(x, Ref):
        return float(x.v)
    if isinstance(x, bool) or x is None:
        raise CaseError(f"{key}: missing or invalid value")
    if isinstance(x, (int, float)):
        if dim == "dimensionless":
            return float(x)
        f = suffix_factor(key)
        if f is None:
            raise CaseError(f"{key}: give a unit (for example \"{x} ...\"); bare numbers are only "
                            "for dimensionless keys or keys named with a unit suffix")
        return float(x) * f
    s = str(x).strip()
    num, _, unit = s.partition(" ")
    unit = unit.strip()
    if unit in _EXTRA:
        try:
            return float(num) * _EXTRA[unit]
        except ValueError:
            raise CaseError(f"{key}: cannot read {s!r}") from None
    try:
        return units.parse(s, dim)
    except Exception as exc:
        raise CaseError(f"{key}: {exc}") from None


def opt(d: dict, k: str, dim: str, default=None, where: str = ""):
    if k not in d or d[k] is None:
        return default
    return q(d[k], dim, f"{where}{k}")


def arr(x, key: str, shape=None) -> np.ndarray:
    a = np.asarray(x.v if isinstance(x, Ref) else x, float)
    f = suffix_factor(key)
    if f is not None and not isinstance(x, Ref):
        a = a * f
    if shape and a.shape != shape:
        raise CaseError(f"{key}: expected shape {shape}, got {a.shape}")
    return a


def keys(d: dict | None, allowed: set[str], where: str) -> None:
    unknown = set(d or {}) - allowed
    if unknown:
        raise CaseError(f"{where}: unknown keys {sorted(unknown)}")


def source_of(x) -> str:
    return x.source if isinstance(x, Ref) else "case file"
