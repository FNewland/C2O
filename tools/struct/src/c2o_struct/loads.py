"""Quasi-static limit loads, design factors and margins of safety (TOOL_MAP T3 ``loads``).

Two routes, both read from ``data/factors.yaml`` (the code holds no factor):

* ``chain`` (ECSS-E-ST-32-10C Rev.2, Table 4-1, satellite):
  DLL = KQ KP KM LL, DYL = FOSY KLD DLL, DUL = FOSU KLD DLL.
* ``direct`` (GSFC-STD-7000B, NASA-STD-5001B): design load = FoS x LL.

Margin of safety MoS = allowable / (factor x applied) - 1 (``c2o_core.margins.mos``).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from ._core import g0, margins
from .datafiles import load_yaml

SCHEMA = "c2o.struct.factors/1"
ALIASES = {"ecss-e-st-32-10": "ecss", "nasa5001": "nasa-std-5001", "nasa-std-5001b": "nasa-std-5001",
           "gsfc-std-7000": "gevs"}


@dataclass(frozen=True)
class Rule:
    standard: str
    key: str
    value: float
    clause: str
    status: str

    def cite(self) -> str:
        flag = "" if self.status == "V" else " [TO CONFIRM]"
        return f"{self.standard} {self.clause}{flag}"


@dataclass
class FactorSet:
    """Multipliers on limit load for one standard and verification approach."""
    label: str
    standard: str
    yield_factor: float
    ultimate_factor: float
    test_factor: float
    dll_factor: float = 1.0
    rules: list[Rule] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {"label": self.label, "standard": self.standard, "dll": self.dll_factor,
                "yield": self.yield_factor, "ultimate": self.ultimate_factor,
                "test": self.test_factor, "sources": sorted({r.cite() for r in self.rules})}


def _table(source: str = "factors") -> dict:
    return load_yaml(source, SCHEMA)["standards"]


def _pick(std: str, entry: dict, key: str, sel: str | None) -> Rule:
    v = entry["value"]
    if isinstance(v, dict):
        if sel not in v:
            raise KeyError(f"{std} {key}: choose one of {sorted(v)} (got {sel!r})")
        v = v[sel]
    return Rule(std, key, float(v), entry.get("clause", ""), entry.get("status", "C"))


def factor_set(standard: str = "ecss", verification: str = "test", model: str = "protoflight",
               km: str | float = "early", kld: float | str | None = None, label: str | None = None,
               source: str = "factors") -> FactorSet:
    """Yield, ultimate and test multipliers on limit load.

    ``verification``: ``test`` or ``analysis_only`` (ECSS, GEVS). ``model``:
    ``prototype`` or ``protoflight`` (NASA-STD-5001). ``km``: ``early`` /
    ``correlated`` or a number (ECSS). ``kld``: ``None`` (1.0), ``"typical"``
    (the KLD row of the file) or a number (ECSS joints and inserts).
    """
    std = ALIASES.get(standard.lower(), standard.lower())
    tab = _table(source)
    if std not in tab:
        raise KeyError(f"unknown standard {standard!r}; known: {sorted(tab)}")
    s = tab[std]
    rules: list[Rule] = []
    if s.get("route") == "chain":
        kq, kp = _pick(std, s["KQ"], "KQ", None), _pick(std, s["KP"], "KP", None)
        rules += [kq, kp]
        if isinstance(km, str):
            r = _pick(std, s["KM"], "KM", km)
            rules.append(r)
            km_v = r.value
        else:
            km_v = float(km)
        fy, fu = _pick(std, s["FOSY"], "FOSY", verification), _pick(std, s["FOSU"], "FOSU", verification)
        rules += [fy, fu]
        if kld == "typical":
            r = _pick(std, s["KLD"], "KLD", None)
            rules.append(r)
            kld_v = r.value
        else:
            kld_v = 1.0 if kld is None else float(kld)
        dll = kq.value * kp.value * km_v
        tf = _pick(std, s["test_factor"], "test_factor", None)
        rules.append(tf)
        lab = label or f"{std} {verification} KM {km_v:g}" + (f" KLD {kld_v:g}" if kld_v != 1 else "")
        return FactorSet(lab, std, dll * fy.value * kld_v, dll * fu.value * kld_v,
                         tf.value, dll, rules)
    sel = model if std == "nasa-std-5001" else verification
    fy, fu = _pick(std, s["yield"], "yield", sel), _pick(std, s["ultimate"], "ultimate", sel)
    tsel = model if isinstance(s["test_factor"]["value"], dict) else None
    tf = _pick(std, s["test_factor"], "test_factor", tsel)
    rules += [fy, fu, tf]
    return FactorSet(label or f"{std} {sel}", std, fy.value, fu.value, tf.value, 1.0, rules)


def bench_factor(standard: str, which: str, verification: str = "test", model: str = "protoflight",
                 km="early", kld=None) -> float:
    """Benchmark wrapper: one multiplier of :func:`factor_set`."""
    fs = factor_set(standard, verification, model, km, kld)
    return {"yield": fs.yield_factor, "ultimate": fs.ultimate_factor, "test": fs.test_factor,
            "dll": fs.dll_factor}[which]


def limit_force(mass_kg: float, n_g: float) -> float:
    """Quasi-static limit force m n g0 (N); ``n_g`` is a load factor in g."""
    return mass_kg * n_g * g0


@dataclass
class ElementMargin:
    element: str
    case: str
    factors: str
    applied: float           # limit stress, Pa
    yield_factor: float
    ultimate_factor: float
    mos_yield: float
    mos_ultimate: float

    @property
    def passed(self) -> bool:
        return min(self.mos_yield, self.mos_ultimate) >= 0.0


def element_margins(name: str, case: str, applied: float, sy: float, su: float,
                    fs: FactorSet) -> ElementMargin:
    """MoS on yield and ultimate for one limit stress under one factor set."""
    return ElementMargin(name, case, fs.label, applied, fs.yield_factor, fs.ultimate_factor,
                         margins.mos(sy, applied, fs.yield_factor),
                         margins.mos(su, applied, fs.ultimate_factor))


def interaction_mos(ratios: list[float], exponent: float = 1.0) -> float:
    """MoS of an interaction 1 / (sum R_i^e)^(1/e) - 1 (e = 1 linear, 2 quadratic)."""
    s = sum(abs(r) ** exponent for r in ratios) ** (1.0 / exponent)
    return float("inf") if s == 0 else 1.0 / s - 1.0
