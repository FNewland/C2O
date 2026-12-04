"""Parts-count reliability prediction.

lambda_equipment = sum_i N_i lambda_i prod(pi factors of row i), the parts-count form of
MIL-HDBK-217F section 5 with the generic rates and quality factors supplied by the user:
the tool ships no rate table (MIL-HDBK-217F tables are public but the planning values a team
uses must come from its own sources). Every row must cite its source; a row without one is
refused. R(t) = exp(-lambda t), MTBF = 1/lambda, and the Pareto share of each row.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from . import life as L
from ._core import units

ROW_KEYS = {"part", "family", "group", "quantity", "fit", "lambda_per_1e6h", "mtbf", "pi", "source", "note"}


class PartsCountError(ValueError):
    pass


@dataclass
class PartRow:
    part: str
    quantity: int
    lam_each: float                      # per s, before pi factors
    pi: dict[str, float] = field(default_factory=dict)
    source: str = ""
    group: str = ""
    family: str = ""

    @property
    def lam(self) -> float:
        return self.quantity * self.lam_each * math.prod(self.pi.values())

    @property
    def fit(self) -> float:
        return L.lambda_to_fit(self.lam)


def parse_rows(rows: list[dict]) -> list[PartRow]:
    out = []
    for i, r in enumerate(rows):
        unknown = set(r) - ROW_KEYS
        if unknown:
            raise PartsCountError(f"parts[{i}]: unknown keys {sorted(unknown)}")
        if not str(r.get("source", "")).strip():
            raise PartsCountError(f"parts[{i}] ({r.get('part')}): every row needs a source")
        given = [k for k in ("fit", "lambda_per_1e6h", "mtbf") if k in r]
        if len(given) != 1:
            raise PartsCountError(f"parts[{i}] ({r.get('part')}): give exactly one of fit, lambda_per_1e6h, mtbf")
        if "fit" in r:
            lam = L.fit_to_lambda(float(r["fit"]))
        elif "lambda_per_1e6h" in r:
            lam = L.fit_to_lambda(float(r["lambda_per_1e6h"]) * 1e3)
        else:
            m = r["mtbf"]
            if isinstance(m, (int, float)):
                raise PartsCountError(f"parts[{i}]: mtbf needs a unit (for example \"{m} h\")")
            lam = 1.0 / units.parse(m, "time")
        q = int(r.get("quantity", 1))
        if q < 0:
            raise PartsCountError(f"parts[{i}]: quantity must be >= 0")
        pi = {str(k): float(v) for k, v in (r.get("pi") or {}).items()}
        out.append(PartRow(part=str(r.get("part", f"row {i}")), quantity=q, lam_each=lam, pi=pi,
                           source=str(r["source"]), group=str(r.get("group", "")), family=str(r.get("family", ""))))
    return out


def total_lambda(rows: list[PartRow]) -> float:
    return sum(r.lam for r in rows)


def summary(rows: list[PartRow], t: float) -> dict:
    lam = total_lambda(rows)
    groups: dict[str, float] = {}
    for r in rows:
        groups[r.group or "-"] = groups.get(r.group or "-", 0.0) + r.lam
    return {"lambda_per_s": lam, "fit": L.lambda_to_fit(lam), "per_1e6h": L.lambda_to_fit(lam) / 1e3,
            "mtbf_h": (1.0 / lam / L.HOUR) if lam else math.inf, "R": math.exp(-lam * t),
            "groups_fit": {g: L.lambda_to_fit(v) for g, v in groups.items()},
            "pareto": sorted(((r.part, r.fit, r.fit / L.lambda_to_fit(lam) if lam else 0.0) for r in rows),
                             key=lambda x: -x[1])}
