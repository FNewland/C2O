"""Earned value management (EVM) and earned schedule.

Indicators as the NASA EVM Implementation Handbook (NASA/SP-2018-599, Appendix H glossary) and
books/D2 Chapter 11 and Appendix D.3 define them::

    CV = EV - AC          SV = EV - PV          CPI = EV / AC        SPI = EV / PV
    EAC_CPI = BAC / CPI   EAC_budget = AC + (BAC - EV)
    EAC_comp = AC + (BAC - EV) / (CPI * SPI)    VAC = BAC - EAC_CPI
    TCPI_BAC = (BAC - EV) / (BAC - AC)          TCPI_EAC = (BAC - EV) / (EAC - AC)

Schedule forecast by T / SPI (the cost-based SPI) and by earned schedule (Lipke 2003, the APM
Earned Schedule guide 2010): ES is the time at which the planned value curve reached today's EV,
found by linear interpolation in a time-phased PV table (``ES = C + (EV - PV_C) / (PV_C+1 - PV_C)``)
or as the root of a continuous PV curve. SV(t) = ES - AT, SPI(t) = ES / AT, IEAC(t) = T / SPI(t).

Money is carried in the unit the input gives (kCAD in D2); it is a label, not an SI quantity.
"""
from __future__ import annotations

import bisect
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Sequence

import yaml

EVM_SCHEMA = "c2o.review_pack.evm/1"
EVM_KEYS = {"schema", "title", "note", "source", "unit", "duration_months", "status_month", "bac",
            "pv", "ev", "ac", "eac_management", "elements", "kind", "basis"}
ELEMENT_KEYS = {"wbs", "name", "bac", "pv", "ev", "ac", "note"}


class EvmError(ValueError):
    pass


# ------------------------------------------------------------------ indicators
def indicators(bac: float, pv: float, ev: float, ac: float, eac: float | None = None) -> dict:
    """Every cost and schedule indicator of one status point (D2 Appendix D.3)."""
    if ac <= 0 or pv <= 0:
        raise EvmError("AC and PV must be positive to form CPI and SPI")
    cpi, spi = ev / ac, ev / pv
    out = {"bac": bac, "pv": pv, "ev": ev, "ac": ac,
           "cv": ev - ac, "sv": ev - pv, "cv_pct": 100.0 * (ev - ac) / ev if ev else float("nan"),
           "sv_pct": 100.0 * (ev - pv) / pv, "cpi": cpi, "spi": spi,
           "percent_complete": 100.0 * ev / bac, "percent_spent": 100.0 * ac / bac,
           "eac_cpi": bac / cpi, "eac_budget": ac + (bac - ev),
           "eac_composite": ac + (bac - ev) / (cpi * spi)}
    out["etc_cpi"] = out["eac_cpi"] - ac
    out["vac"] = bac - out["eac_cpi"]
    out["tcpi_bac"] = (bac - ev) / (bac - ac) if bac != ac else float("inf")
    if eac is not None:
        out["eac_management"] = eac
        out["tcpi_eac"] = (bac - ev) / (eac - ac) if eac != ac else float("inf")
    return out


def forecast_duration(duration: float, spi: float) -> float:
    """Schedule forecast T / SPI (cost-based SPI; D2 Chapter 11 "SPI($) method")."""
    return duration / spi


# ------------------------------------------------------------------ earned schedule
def earned_schedule(pv_table: Sequence[Sequence[float]], ev: float) -> float:
    """ES from a time-phased cumulative PV table [(t, PV_cum), ...] by Lipke's interpolation.

    C is the last tabulated time whose PV does not exceed EV; ES = t_C + (EV - PV_C) /
    (PV_C+1 - PV_C) x (t_C+1 - t_C). The table must start at the project start and rise.
    """
    pts = sorted((float(t), float(p)) for t, p in pv_table)
    ts, ps = [t for t, _ in pts], [p for _, p in pts]
    if any(b < a for a, b in zip(ps, ps[1:])):
        raise EvmError("cumulative PV must not decrease")
    if ev <= ps[0]:
        return ts[0]
    if ev >= ps[-1]:
        return ts[-1]
    i = bisect.bisect_right(ps, ev) - 1          # last index with PV <= EV
    while i + 1 < len(ps) and ps[i + 1] == ps[i]:
        i += 1
    return ts[i] + (ev - ps[i]) / (ps[i + 1] - ps[i]) * (ts[i + 1] - ts[i])


def earned_schedule_curve(pv_fn: Callable[[float], float], ev: float, t_max: float) -> float:
    """ES as the root of PV(t) = EV on [0, t_max] for a continuous rising PV curve."""
    from scipy import optimize
    if ev <= pv_fn(0.0):
        return 0.0
    if ev >= pv_fn(t_max):
        return t_max
    return float(optimize.brentq(lambda t: pv_fn(t) - ev, 0.0, t_max, xtol=1e-12))


def schedule_indicators(es: float, at: float, duration: float) -> dict:
    spi_t = es / at
    return {"es": es, "at": at, "sv_t": es - at, "spi_t": spi_t, "ieac_t": duration / spi_t,
            "slip_t": duration / spi_t - duration}


# ------------------------------------------------------------------ planned value curves
def beta_pv(bac: float, duration: float, a: float, b: float) -> Callable[[float], float]:
    """PV(t) = BAC x I_(t/T)(a, b), the regularised incomplete beta function (D2 Chapter 11, 11D)."""
    from scipy import special

    def pv(t: float) -> float:
        x = min(max(float(t) / duration, 0.0), 1.0)
        return bac * float(special.betainc(a, b, x))
    return pv


def fit_beta_b(a: float, t: float, duration: float, fraction: float) -> float:
    """b such that I_(t/T)(a, b) equals the planned fraction at time t."""
    from scipy import optimize, special
    x = t / duration
    f = lambda b: float(special.betainc(a, b, x)) - fraction  # noqa: E731
    lo, hi = 1e-3, 1e3
    if f(lo) * f(hi) > 0:
        raise EvmError(f"no beta curve with a = {a} reaches {fraction} at t/T = {x:.3f}")
    return float(optimize.brentq(f, lo, hi, xtol=1e-14))


# ------------------------------------------------------------------ input file
@dataclass
class EvmCase:
    title: str
    unit: str
    duration: float
    status: float
    bac: float
    pv: float
    ev: float
    ac: float
    eac_management: float | None = None
    pv_fn: Callable[[float], float] | None = None
    pv_table: list[tuple[float, float]] | None = None
    pv_model: dict = field(default_factory=dict)
    elements: list[dict] = field(default_factory=list)
    source: str = ""
    note: str = ""
    kind: str = "calculated"
    basis: str = ""
    path: str = ""


def _money(x, what: str, bac: float | None) -> float:
    if isinstance(x, bool):
        raise EvmError(f"{what}: give a number")
    if isinstance(x, (int, float)):
        return float(x)
    if isinstance(x, dict) and set(x) == {"fraction"}:
        if bac is None:
            raise EvmError(f"{what}: a fraction needs bac")
        return float(x["fraction"]) * bac
    raise EvmError(f"{what}: give a number or {{fraction: f}}")


def load_evm(path: str | Path, status_month: float | None = None) -> EvmCase:
    path = Path(path)
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("schema") != EVM_SCHEMA:
        raise EvmError(f"{path}: schema must be {EVM_SCHEMA}")
    return evm_from_dict(doc, str(path), status_month)


def evm_from_dict(doc: dict, where: str = "evm", status_month: float | None = None) -> EvmCase:
    unknown = set(doc) - EVM_KEYS
    if unknown:
        raise EvmError(f"{where}: unknown keys {sorted(unknown)}")
    for k in ("duration_months", "status_month"):
        if k not in doc and not (k == "status_month" and status_month is not None):
            raise EvmError(f"{where}: {k} is required")
    T = float(doc["duration_months"])
    t = float(status_month if status_month is not None else doc["status_month"])
    els = []
    for i, e in enumerate(doc.get("elements") or []):
        bad = set(e) - ELEMENT_KEYS
        if bad:
            raise EvmError(f"{where}: elements[{i}]: unknown keys {sorted(bad)}")
        if "bac" not in e:
            raise EvmError(f"{where}: elements[{i}] needs bac")
        els.append(dict(e))
    bac = doc.get("bac")
    if bac is None:
        if not els:
            raise EvmError(f"{where}: give bac or elements with bac")
        bac = sum(float(e["bac"]) for e in els)
    bac = float(bac)
    el_sum = sum(float(e["bac"]) for e in els)
    if els and abs(el_sum - bac) > 1e-9 * max(1.0, abs(bac)):
        raise EvmError(f"{where}: elements sum to {el_sum:g}, bac is {bac:g}")
    case = EvmCase(title=str(doc.get("title", "earned value status")), unit=str(doc.get("unit", "")),
                   duration=T, status=t, bac=bac, pv=0.0, ev=0.0, ac=0.0,
                   eac_management=doc.get("eac_management"), source=str(doc.get("source", "")),
                   note=str(doc.get("note", "")), kind=str(doc.get("kind", "calculated")),
                   basis=str(doc.get("basis", "")), path=where, elements=els)
    # planned value: a number, a fraction of BAC, a curve or a time-phased table
    pv = doc.get("pv")
    if pv is None and els and all("pv" in e for e in els):
        pv = sum(float(e["pv"]) for e in els)
    if isinstance(pv, dict) and "curve" in pv:
        bad = set(pv) - {"curve", "a", "b", "fit_fraction", "fit_month"}
        if bad:
            raise EvmError(f"{where}: pv: unknown keys {sorted(bad)}")
        if pv["curve"] != "beta":
            raise EvmError(f"{where}: pv curve must be beta")
        a = float(pv.get("a", 2.0))
        if "b" in pv:
            b = float(pv["b"])
        elif "fit_fraction" in pv:
            b = fit_beta_b(a, float(pv.get("fit_month", t)), T, float(pv["fit_fraction"]))
        else:
            raise EvmError(f"{where}: pv curve needs b or fit_fraction")
        case.pv_fn = beta_pv(bac, T, a, b)
        case.pv_model = {"curve": "beta", "a": a, "b": b}
        case.pv = case.pv_fn(t)
    elif isinstance(pv, dict) and "cumulative" in pv:
        tab = [(float(x), float(y)) for x, y in pv["cumulative"]]
        case.pv_table = sorted(tab)
        case.pv_model = {"table_points": len(tab)}
        ts = [x for x, _ in case.pv_table]
        if not ts[0] <= t <= ts[-1]:
            raise EvmError(f"{where}: status month {t} outside the PV table")
        # PV at the status month by linear interpolation in the table
        j = bisect.bisect_right(ts, t) - 1
        if j >= len(ts) - 1:
            case.pv = case.pv_table[-1][1]
        else:
            (t0, p0), (t1, p1) = case.pv_table[j], case.pv_table[j + 1]
            case.pv = p0 + (p1 - p0) * (t - t0) / (t1 - t0)
    elif pv is not None:
        case.pv = _money(pv, "pv", bac)
    else:
        raise EvmError(f"{where}: pv is required")
    for k in ("ev", "ac"):
        v = doc.get(k)
        if v is None and els and all(k in e for e in els):
            v = sum(float(e[k]) for e in els)
        if v is None:
            raise EvmError(f"{where}: {k} is required")
        setattr(case, k, _money(v, k, bac))
    if case.eac_management is not None:
        case.eac_management = float(case.eac_management)
    return case


def evaluate(case: EvmCase) -> dict:
    """Indicators, schedule forecasts and per-element indicators of an EVM case."""
    ind = indicators(case.bac, case.pv, case.ev, case.ac, case.eac_management)
    out = {"title": case.title, "unit": case.unit, "duration_months": case.duration,
           "status_month": case.status, "indicators": ind,
           "forecast_spi_months": forecast_duration(case.duration, ind["spi"]),
           "slip_spi_months": forecast_duration(case.duration, ind["spi"]) - case.duration,
           "identity_check": abs((case.ac + (case.bac - case.ev) / ind["cpi"]) - ind["eac_cpi"]),
           "pv_model": case.pv_model}
    es = None
    if case.pv_fn is not None:
        es = earned_schedule_curve(case.pv_fn, case.ev, case.duration)
    elif case.pv_table is not None:
        es = earned_schedule(case.pv_table, case.ev)
    if es is not None:
        out["earned_schedule"] = schedule_indicators(es, case.status, case.duration)
    rows = []
    for e in case.elements:
        if all(k in e for k in ("pv", "ev", "ac")):
            r = indicators(float(e["bac"]), float(e["pv"]), float(e["ev"]), float(e["ac"]))
            rows.append({"wbs": str(e.get("wbs", "")), "name": str(e.get("name", "")), **r})
        else:
            rows.append({"wbs": str(e.get("wbs", "")), "name": str(e.get("name", "")), "bac": float(e["bac"])})
    out["elements"] = rows
    return out
