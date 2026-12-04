"""FMECA worksheet in the ECSS-Q-ST-30-02C scheme.

Each row is one failure mode of one item: function, mode, cause, phase, local / next /
end effect, severity category (1 catastrophic ... 4 minor), detection, compensating
provision, probability and whether the mode is a single-point failure. The tool computes

* the mode probability over the period analysed, P = 1 - exp(-alpha lambda T) for a mode
  fraction alpha of a unit rate lambda, a one-shot failure probability, or a stated value;
* the probability number PN from the levels of the scheme file (ECSS Table 5-2 example
  levels by default; a tailored scale can be given in the case and a second scale compared);
* the severity number SN (Table 5-1) and the criticality number CN = SN x PN (clause 5.2n);
* critical items (clause 5.3a: catastrophic, or CN >= 6) and the single-point failure list;
* with an EOSAT-1 configuration, a traceability check that every on-board detection a row
  cites exists in the configuration (FDIR threshold rule, S12 monitor, S19 event-action,
  fault-propagation cascade, TT&C key), the severity 1-2 rows with no on-board detection,
  and the FDIR rules no row cites;
* optionally an RPN on SpaceCDF-style 1-5 scales and the Spearman rank correlation between
  CN and RPN, and a process FMECA (CN = SN x PN x DN, clauses 8.3-8.4).

The scheme numbers live in ``data/ecss_q_st_30_02c.yaml`` with clause references.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from . import life as L
from .rates import RateTable

DATA = Path(__file__).resolve().parent / "data"
ROW_KEYS = {"id", "item", "function", "mode", "cause", "phase", "local_effect", "next_effect",
            "end_effect", "severity", "probability", "detection", "compensation", "spf", "note",
            "fdir_rule"}
DETECTION_KINDS = ("fdir", "s12", "s19", "prop", "ttc", "ground")


class FMECAError(ValueError):
    pass


@lru_cache(maxsize=None)
def scheme(name: str = "ecss-q-st-30-02c") -> dict:
    p = DATA / "ecss_q_st_30_02c.yaml" if name == "ecss-q-st-30-02c" else Path(name)
    doc = yaml.safe_load(p.read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.dependability.fmeca_scheme/1":
        raise FMECAError(f"{p}: schema must be c2o.dependability.fmeca_scheme/1")
    return doc


def sn_of(severity: int, sch: dict | None = None) -> int:
    sch = sch or scheme()
    try:
        return int(sch["severity"]["categories"][int(severity)]["sn"])
    except KeyError:
        raise FMECAError(f"severity category {severity!r} is not in the scheme (1-4)") from None


def pn_of(p: float, levels: list[dict] | None = None) -> int:
    """Probability number: the first level (from the top) whose bound P exceeds."""
    levels = levels or scheme()["probability"]["levels"]
    for lv in sorted(levels, key=lambda x: -float(x["above"])):
        if p > float(lv["above"]):
            return int(lv["pn"])
    return int(min(levels, key=lambda x: float(x["above"]))["pn"])


def levels_from(spec) -> list[dict]:
    """A case scale: list of [above, pn] pairs or of {above, pn} mappings."""
    out = []
    for x in spec:
        if isinstance(x, dict):
            out.append({"above": float(x["above"]), "pn": int(x["pn"])})
        else:
            out.append({"above": float(x[0]), "pn": int(x[1])})
    if not any(o["above"] == 0.0 for o in out):
        out.append({"above": 0.0, "pn": 1})
    return out


def is_critical(severity: int, cn: int, sch: dict | None = None) -> bool:
    c = (sch or scheme())["criticality"]
    return int(severity) in c["always_critical_severity"] or cn >= int(c["cn_min"])


def process_critical(sn: int, pn: int, dn: int, sch: dict | None = None) -> bool:
    c = (sch or scheme())["process"]
    return (sn >= c["sn_min"] or pn == c["pn_max_level"] or dn == c["dn_max_level"]
            or sn * pn * dn >= c["cn_min"])


# ------------------------------------------------------------------ probability of a mode
def mode_probability(spec: dict, T: float, rates: RateTable | None) -> tuple[float | None, int | None, str]:
    """(P, PN given directly, basis text) for a row's ``probability`` mapping."""
    if not isinstance(spec, dict):
        raise FMECAError("probability: give a mapping (unit/fit + fraction, one_shot, given or level)")
    allowed = {"unit", "fit", "fraction", "one_shot", "one_shot_failure", "given", "basis", "level"}
    unknown = set(spec) - allowed
    if unknown:
        raise FMECAError(f"probability: unknown keys {sorted(unknown)}")
    if "level" in spec:
        return None, int(spec["level"]), str(spec.get("basis", "PN stated"))
    if "given" in spec:
        if "basis" not in spec:
            raise FMECAError("probability.given needs a basis ([ASSUMPTION: ...])")
        return float(spec["given"]), None, str(spec["basis"])
    if "one_shot_failure" in spec:
        return float(spec["one_shot_failure"]), None, "one-shot failure probability"
    if "one_shot" in spec:
        if rates is None:
            raise FMECAError("probability.one_shot needs a rates table")
        p = 1.0 - rates.one_shot(spec["one_shot"])
        return p, None, f"1 - one_shot ({rates.source(spec['one_shot'])})"
    frac = float(spec.get("fraction", 1.0))
    if not 0.0 < frac <= 1.0:
        raise FMECAError("probability.fraction must be in (0, 1]")
    if "fit" in spec:
        fit, src = float(spec["fit"]), f"{float(spec['fit']):g} FIT"
    elif "unit" in spec:
        if rates is None:
            raise FMECAError("probability.unit needs a rates table")
        fit, src = rates.fit(spec["unit"]), f"{rates.fit(spec['unit']):g} FIT ({rates.source(spec['unit'])})"
    else:
        raise FMECAError("probability: give unit, fit, one_shot, one_shot_failure, given or level")
    p = 1.0 - math.exp(-frac * L.fit_to_lambda(fit) * T)
    return p, None, f"{src} x {frac:g} over T"


# ------------------------------------------------------------------ EOSAT-1 detection references
@dataclass
class ConfigIndex:
    """What a detection reference may point to, read from an EOSAT-1 configuration."""
    fdir: list[tuple[str, float]] = field(default_factory=list)
    s12: set[int] = field(default_factory=set)
    s19: set[int] = field(default_factory=set)
    prop: set[str] = field(default_factory=set)
    ttc: set[str] = field(default_factory=set)
    sources: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_eosat1(cls, cfg) -> "ConfigIndex":
        def first_list(doc):
            if isinstance(doc, list):
                return doc
            return next((v for v in doc.values() if isinstance(v, list)), [])
        idx = cls()
        fd = cfg.raw("subsystems/fdir.yaml:rules")
        idx.fdir = [(str(r["parameter"]), float(r["threshold"])) for r in fd]
        idx.s12 = {int(d["param_id"]) for d in first_list(cfg.raw("monitoring/s12_definitions.yaml"))
                   if "param_id" in d}
        idx.s19 = {int(r["ea_id"]) for r in first_list(cfg.raw("monitoring/s19_rules.yaml")) if "ea_id" in r}
        idx.prop = {str(c["fault_id"]) for c in cfg.raw("fdir/fault_propagation.yaml:fault_cascades")}
        idx.ttc = set(cfg.raw("subsystems/ttc.yaml"))
        for k, f in (("fdir", "subsystems/fdir.yaml"), ("s12", "monitoring/s12_definitions.yaml"),
                     ("s19", "monitoring/s19_rules.yaml"), ("prop", "fdir/fault_propagation.yaml"),
                     ("ttc", "subsystems/ttc.yaml")):
            idx.sources[k] = f"{f} (blob {cfg._file(f)[1][:10]})"
        return idx

    def exists(self, kind: str, ref: Any) -> bool:
        if kind == "fdir":
            par, thr = ref
            return any(p == par and abs(t - float(thr)) < 1e-9 for p, t in self.fdir)
        if kind == "s12":
            return int(ref) in self.s12
        if kind == "s19":
            return int(ref) in self.s19
        if kind == "prop":
            return str(ref) in self.prop
        if kind == "ttc":
            return str(ref) in self.ttc
        if kind == "ground":
            return True
        raise FMECAError(f"unknown detection kind {kind!r}")


def parse_detection(items) -> list[tuple[str, Any]]:
    out = []
    for d in items or []:
        if not (isinstance(d, dict) and len(d) == 1):
            raise FMECAError(f"detection entry {d!r}: one key of {DETECTION_KINDS}")
        (k, v), = d.items()
        if k not in DETECTION_KINDS:
            raise FMECAError(f"detection kind {k!r}: one of {DETECTION_KINDS}")
        if k == "fdir":
            if not (isinstance(v, list) and len(v) == 2):
                raise FMECAError("fdir detection: [parameter, threshold]")
            v = (str(v[0]), float(v[1]))
        out.append((k, v))
    return out


def ref_text(kind: str, v: Any) -> str:
    if kind == "fdir":
        return f"FDIR {v[0]} {v[1]:g}"
    if kind in ("s12", "s19"):
        return f"{kind.upper()} 0x{int(v):04X}" if kind == "s12" else f"S19 {int(v)}"
    if kind == "prop":
        return f"cascade {v}"
    if kind == "ttc":
        return f"ttc.yaml {v}"
    return f"ground: {v}"


# ------------------------------------------------------------------ the worksheet
@dataclass
class Row:
    id: str
    item: str
    mode: str
    severity: int
    P: float | None
    PN: int
    SN: int
    CN: int
    critical: bool
    spf: bool
    detection: list[tuple[str, Any]]
    basis: str
    data: dict

    @property
    def onboard(self) -> bool:
        return any(k != "ground" for k, _ in self.detection)


def score_rows(rows: list[dict], T: float, rates: RateTable | None = None,
               levels: list[dict] | None = None, sch: dict | None = None) -> list[Row]:
    sch = sch or scheme()
    out = []
    ids = set()
    for i, r in enumerate(rows):
        unknown = set(r) - ROW_KEYS
        if unknown:
            raise FMECAError(f"rows[{i}] ({r.get('id')}): unknown keys {sorted(unknown)}")
        for req in ("id", "item", "mode", "severity", "probability"):
            if req not in r:
                raise FMECAError(f"rows[{i}]: missing {req!r}")
        if r["id"] in ids:
            raise FMECAError(f"duplicate row id {r['id']!r}")
        ids.add(r["id"])
        p, pn_direct, basis = mode_probability(r["probability"], T, rates)
        pn = pn_direct if pn_direct is not None else pn_of(p, levels or sch["probability"]["levels"])
        sn = sn_of(r["severity"], sch)
        cn = sn * pn
        out.append(Row(id=str(r["id"]), item=str(r["item"]), mode=str(r["mode"]), severity=int(r["severity"]),
                       P=p, PN=pn, SN=sn, CN=cn, critical=is_critical(r["severity"], cn, sch),
                       spf=bool(r.get("spf", False)), detection=parse_detection(r.get("detection")),
                       basis=basis, data=r))
    return out


def ranks(vals: list[float]) -> list[float]:
    """Average ranks, largest value rank 1."""
    order = sorted(range(len(vals)), key=lambda i: -vals[i])
    rk = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        for k in range(i, j + 1):
            rk[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return rk


def spearman(a: list[float], b: list[float]) -> float:
    ra, rb = ranks(a), ranks(b)
    n = len(a)
    m = (n + 1) / 2
    num = sum((x - m) * (y - m) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - m) ** 2 for x in ra) * sum((y - m) ** 2 for y in rb))
    return num / den


def rpn(row: Row, spec: dict) -> int:
    s = int(spec["severity"][row.severity])
    o = int(spec["occurrence"][row.PN])
    det = spec["detection"]
    d = det["onboard"] if row.onboard else (det["ground"] if row.detection else det["none"])
    return s * o * int(d)
