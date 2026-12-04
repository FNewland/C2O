"""EEE part derating and part stress analysis (ECSS-Q-ST-30-11C Rev.2, EEE-INST-002).

The rules are data (``data/derating_*.yaml``, schema ``c2o.pcb.derating/1``); this module
evaluates them. A part stress analysis row is one part and one parameter: the applied stress
at the worst operating point, the rating, the stress ratio S = applied / rating and the
allowed load ratio L at the part's temperature (case temperature for ECSS, ambient for
EEE-INST-002, as each standard states). The part passes when S <= L. Junction temperature is
checked as a temperature against min(abs, Tjmax - dT[, f Tjmax]).

Parameters (keys of ``ratings`` and ``applied`` in a case file): ``voltage``, ``vds``, ``vgs``,
``supply``, ``input_cm`` (V); ``id``, ``output_current``, ``current`` (A); ``power`` (W);
``tj`` (applied junction temperature; rating key ``tjmax``).

A part's temperature is ``temperature_c`` (used for both standards) or ``temperature_case_c``
and ``temperature_ambient_c`` (each standard reads the one it is written against).
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parent / "data"
SHIPPED = {"ecss": "derating_ecss_q_st_30_11c_rev2.yaml", "eee-inst-002": "derating_eee_inst_002.yaml"}
DIMS = {"voltage": "voltage", "vds": "voltage", "vgs": "voltage", "supply": "voltage",
        "input_cm": "voltage", "id": "current", "output_current": "current", "current": "current",
        "power": "power", "tj": "temperature"}
UNITS = {"voltage": "V", "current": "A", "power": "W", "temperature": "degC"}


class DeratingError(ValueError):
    pass


@dataclass(frozen=True)
class Standard:
    id: str
    short: str
    document: str
    temperature: str
    families: dict
    path: str

    def rule(self, family: str, param: str) -> dict | None:
        fam = self.families.get(family)
        if fam is None:
            return None
        return fam["rules"].get(param)

    def cite(self, family: str) -> str:
        fam = self.families[family]
        tag = "" if fam.get("status", "C") == "V" else " [TO CONFIRM]"
        return f"{self.short} {fam['clause']}{tag}"


@lru_cache(maxsize=None)
def load_standard(name: str) -> Standard:
    path = DATA / SHIPPED[name] if name in SHIPPED else Path(name)
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.pcb.derating/1":
        raise DeratingError(f"{path}: schema must be c2o.pcb.derating/1")
    return Standard(doc["id"], doc.get("short", doc["id"]), doc["document"], doc["temperature"],
                    doc["families"], str(path))


def load_ratio(rule: dict, t_c: float | None) -> float:
    """Allowed load ratio of a ratio or temperature-curve rule at ``t_c`` (degC)."""
    if "ratio" in rule:
        return float(rule["ratio"])
    if rule.get("max_recommended"):
        return 1.0
    if "curve" in rule:
        if t_c is None:
            raise DeratingError("a temperature-dependent rule needs the part temperature")
        pts = [(float(a), float(b)) for a, b in rule["curve"]]
        if t_c <= pts[0][0]:
            return pts[0][1]
        for (t1, r1), (t2, r2) in zip(pts[:-1], pts[1:]):
            if t_c <= t2:
                return r1 + (r2 - r1) * (t_c - t1) / (t2 - t1)
        return float(rule.get("above", 0.0))
    raise DeratingError(f"rule {rule} has no ratio, curve or max_recommended")


def tj_limit(rule: dict, tjmax_c: float) -> float:
    """Derated junction temperature limit (degC)."""
    t = rule["tj"]
    lim = [float(t["abs"]), tjmax_c - float(t["below_max"])]
    if "max_fraction" in t:
        lim.append(float(t["max_fraction"]) * tjmax_c)
    return min(lim)


def min_rating(applied: float, rule: dict, t_c: float | None, series: list[float] | None = None):
    """Smallest rating meeting the rule, and the next value of a preferred series."""
    r = load_ratio(rule, t_c)
    if r <= 0:
        return float("inf"), None
    need = applied / r
    pick = None
    if series:
        cands = [s for s in series if s >= need - 1e-9]
        pick = min(cands) if cands else None
    return need, pick


@dataclass
class StressRow:
    ref: str
    part: str
    family: str
    parameter: str
    applied: float
    rating: float | None
    unit: str
    stress: float | None
    limits: dict              # standard id -> allowed ratio, or limit temperature for tj
    passes: dict              # standard id -> True/False/None (no rule)
    sources: dict             # standard id -> citation
    temperature_c: float | None

    def passed(self, policy: list[str]) -> bool:
        vals = [self.passes.get(s) for s in policy]
        return all(v is not False for v in vals)


def stress_rows(part: dict, standards: list[Standard]) -> list[StressRow]:
    """Evaluate one part (dict with SI ``ratings`` and ``applied``) against the standards."""
    fam = part["family"]
    if not any(fam in s.families for s in standards):
        raise DeratingError(f"{part['ref']}: family {fam!r} is in none of the standards "
                            f"({', '.join(sorted(set().union(*[s.families for s in standards])))})")
    rows = []
    t_c = part.get("temperature_c")
    for param, applied in part["applied"].items():
        if param not in DIMS:
            raise DeratingError(f"{part['ref']}: unknown parameter {param!r}")
        limits, passes, sources = {}, {}, {}
        if param == "tj":
            tjmax = part["ratings"].get("tjmax")
            if tjmax is None:
                raise DeratingError(f"{part['ref']}: tj needs ratings.tjmax")
            rating, stress = tjmax, None
            for s in standards:
                rule = s.rule(fam, "tj")
                if rule is None:
                    limits[s.id] = passes[s.id] = None
                    continue
                lim = tj_limit(rule, tjmax)
                limits[s.id] = lim
                passes[s.id] = applied <= lim + 1e-9
                sources[s.id] = s.cite(fam)
            unit = "degC"
        else:
            rating = part["ratings"].get(param)
            if rating is None:
                raise DeratingError(f"{part['ref']}: no rating for {param}")
            stress = applied / rating
            for s in standards:
                rule = s.rule(fam, param)
                if rule is None:
                    limits[s.id] = passes[s.id] = None
                    continue
                t_s = part.get(f"temperature_{s.temperature}_c", t_c)
                lim = load_ratio(rule, t_s)
                limits[s.id] = lim
                passes[s.id] = stress <= lim + 1e-12
                sources[s.id] = s.cite(fam)
            unit = UNITS[DIMS[param]]
        rows.append(StressRow(part["ref"], part.get("part", ""), fam, param, applied, rating, unit,
                              stress, limits, passes, sources, t_c))
    return rows
