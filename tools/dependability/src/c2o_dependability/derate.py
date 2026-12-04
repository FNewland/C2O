"""Part derating checks against a derating table (EEE-INST-002, ECSS-Q-ST-30-11C Rev.2, or
the user's own table in the same schema).

For each part and stressed parameter: stress ratio S = applied / rated, compared with the
allowed load ratio of the part family at the part's temperature (constant, or a curve
against ambient or case temperature, linear between points and not allowed above the last
point). Junction temperature Tj = T_ref + P theta is compared with
min(abs limit, Tjmax - margin, fraction x Tjmax). A selection helper gives the minimum
rating (applied / allowed ratio) and the next standard rating.

The tables are data in ``data/derating_*.yaml`` with the clause of every row; the code
holds no factor.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parent / "data"
SHIPPED = {"eee-inst-002": "derating_eee_inst_002.yaml",
           "ecss-q-st-30-11c-r2": "derating_ecss_q_st_30_11c_r2.yaml"}
PARAM_DIMS = {"voltage": "voltage", "vds": "voltage", "vgs": "voltage", "current": "current",
              "output_current": "current", "power": "power"}


class DerateError(ValueError):
    pass


@dataclass
class Table:
    id: str
    document: str
    families: dict
    voltage_ratings_v: list[float]
    path: str
    url: str = ""

    def family(self, name: str) -> dict:
        try:
            return self.families[name]
        except KeyError:
            raise DerateError(f"family {name!r} not in {self.id} (has {sorted(self.families)})") from None

    def rule(self, family: str, parameter: str) -> dict:
        fam = self.family(family)
        try:
            return fam["parameters"][parameter]
        except KeyError:
            raise DerateError(f"{self.id} {family}: no rule for {parameter!r} "
                              f"(has {sorted(fam['parameters'])})") from None

    def cite(self, family: str) -> str:
        fam = self.family(family)
        flag = "" if fam.get("status") == "V" else " [TO CONFIRM]"
        return f"{self.document.split(',')[0]} {fam['clause']}{flag}"


def shipped() -> dict[str, Path]:
    return {k: DATA / v for k, v in SHIPPED.items()}


@lru_cache(maxsize=None)
def load_table(name: str) -> Table:
    p = DATA / SHIPPED[name] if name in SHIPPED else Path(name)
    doc = yaml.safe_load(p.read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.dependability.derating/1":
        raise DerateError(f"{p}: schema must be c2o.dependability.derating/1")
    return Table(id=doc["id"], document=doc["document"], families=doc["families"],
                 voltage_ratings_v=[float(x) for x in doc.get("voltage_ratings_v", [])], path=str(p),
                 url=doc.get("url", ""))


def allowed_ratio(rule: dict, temp_c: float | None) -> float:
    """Allowed load ratio of one rule at a temperature (degC)."""
    if "factor" in rule:
        lim = rule.get("max_temperature_c")
        if lim is not None and temp_c is not None and temp_c > lim:
            return 0.0
        return float(rule["factor"])
    pts = [(float(a), float(b)) for a, b in rule["curve"]]
    if temp_c is None:
        raise DerateError("a temperature-dependent rule needs the part temperature")
    if temp_c <= pts[0][0]:
        return pts[0][1]
    for (t0, f0), (t1, f1) in zip(pts[:-1], pts[1:]):
        if temp_c <= t1:
            return f0 + (f1 - f0) * (temp_c - t0) / (t1 - t0)
    return 0.0


def junction_limit_c(junction: dict, tjmax_c: float) -> float:
    lims = []
    if "abs_c" in junction:
        lims.append(float(junction["abs_c"]))
    if "below_max_c" in junction:
        lims.append(tjmax_c - float(junction["below_max_c"]))
    if "frac" in junction:
        lims.append(float(junction["frac"]) * tjmax_c)
    if not lims:
        raise DerateError("junction rule without a limit")
    return min(lims)


def next_rating(value: float, series: list[float]) -> float | None:
    for s in sorted(series):
        if s >= value - 1e-9:
            return s
    return None


@dataclass
class StressResult:
    part: str
    family: str
    parameter: str
    applied: float
    rated: float
    ratio: float
    allowed: float
    passed: bool
    temperature_c: float | None
    source: str

    @property
    def allowed_applied(self) -> float:
        return self.allowed * self.rated


def check_stress(table: Table, part: str, family: str, parameter: str, applied: float, rated: float,
                 temp_c: float | None = None) -> StressResult:
    rule = table.rule(family, parameter)
    allowed = allowed_ratio(rule, temp_c)
    ratio = applied / rated
    return StressResult(part, family, parameter, applied, rated, ratio, allowed,
                        ratio <= allowed + 1e-12 and allowed > 0, temp_c, table.cite(family))


def minimum_rating(table: Table, family: str, parameter: str, applied: float,
                   temp_c: float | None = None, series: list[float] | None = None) -> dict:
    rule = table.rule(family, parameter)
    a = allowed_ratio(rule, temp_c)
    if a <= 0:
        return {"allowed": 0.0, "min_rating": float("inf"), "selected": None, "ratio": None,
                "source": table.cite(family)}
    mn = applied / a
    sel = next_rating(mn, series if series is not None else table.voltage_ratings_v)
    return {"allowed": a, "min_rating": mn, "selected": sel, "ratio": applied / sel if sel else None,
            "source": table.cite(family)}
