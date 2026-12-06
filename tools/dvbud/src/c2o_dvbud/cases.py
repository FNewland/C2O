"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.dvbud.budget/1``    manoeuvre-by-manoeuvre dv budget, margins, capability, propellant
* ``c2o.dvbud.blowdown/1``  blow-down system summary, burn sequence, burn durations
* ``c2o.dvbud.disposal/1``  natural decay, propulsive disposal and drag sail on one table

Quantities are strings with units (``"513 km"``, ``"3.0 m/s"``, ``"0.05 deg"``, ``"2 yr"``) or
``{eosat1: <file.yaml:key>}`` references. Keys ending in a unit suffix take bare numbers:
``_kg_m2`` (ballistic coefficient), ``_s`` (Isp), ``_g`` (grams of propellant), ``_pct``.
A bare number for a key without a suffix is refused because its unit is ambiguous.

``propulsion: eosat1`` reads the blow-down system from ``subsystems/prop.yaml`` through
``c2o_core.eosat1``; a mapping in the prop.yaml key convention gives another system.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import TOOL, __version__
from ._core import casefile, i18n, numbers, units
from .blowdown import BlowdownSystem, adiabatic_end_temperature, gas_energy
from .electric import ElectricSystem
from .budget import Budget, Line, MarginStep
from .lifetime import (YEAR, lifetime_circular, lifetime_eccentric, lifetime_spacecdf, model_from_spec,
                       perigee_for_lifetime, sail_area_for_lifetime)
from .manoeuvres import (cam_alongtrack_dv, circular_speed, drag_acceleration, drag_makeup_per_year,
                         hohmann_total, mean_motion, perigee_after, perigee_lowering,
                         perigee_lowering_linear, plane_change, sma_change_linear)
from .rocket import burn_time, burn_time_constant_mass, propellant_for_dv

from c2o_core.constants import R_EARTH_EQ

#: methods and their validation status (TOOL_MAP principle 6): a method without a passing
#: open benchmark is labelled "engineering estimate" wherever its output is shown.
METHOD_STATUS = {
    "rocket": "benchmarked", "hohmann": "benchmarked", "plane_change": "benchmarked",
    "perigee_lowering": "benchmarked", "sma_change": "benchmarked", "drag_makeup": "benchmarked",
    "cam": "engineering estimate", "given": "input", "blowdown": "engineering estimate",
    "finite_burn": "benchmarked", "lifetime": "benchmarked", "sail": "benchmarked",
}


class CaseError(ValueError):
    pass


@dataclass(frozen=True)
class Msg:
    """A user-facing text kept as an i18n key, rendered in the output language."""
    key: str
    kw: dict = field(default_factory=dict)

    def text(self, lang: str | None = None) -> str:
        return i18n.t(self.key, lang, **{k: v.text(lang) if isinstance(v, Msg) else v
                                          for k, v in self.kw.items()})

    def __str__(self) -> str:
        return self.text("en")


def M_(key: str, **kw) -> Msg:
    return Msg(f"dvbud.{key}", kw)


@dataclass
class Check:
    name: str | Msg
    passed: bool
    detail: str | Msg


@dataclass
class CaseResult:
    kind: str
    title: str | Msg
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": str(self.title), "tool": TOOL, "version": __version__,
                "passed": self.passed,
                "checks": [{"name": str(c.name), "passed": c.passed, "detail": str(c.detail)} for c in self.checks],
                "result": self.data}


# ------------------------------------------------------------------ loading helpers
def _read(path: Path) -> dict:
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    return doc


def _has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(_has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_ref(v) for v in x)
    return False


def _cfg(eosat1_root=None):
    from c2o_core import eosat1
    return eosat1.load(eosat1_root) if eosat1_root else eosat1.load()


def _load(path, schema: str, allowed: set[str], eosat1_root=None) -> tuple[dict, Any]:
    path = Path(path)
    raw = _read(path)
    needs = _has_ref(raw) or raw.get("propulsion") == "eosat1"
    cfg = _cfg(eosat1_root) if needs else None
    try:
        doc = casefile.load_case(path, schema, allowed | {"title", "note"}, eosat1=cfg)
    except casefile.CaseError as exc:
        raise CaseError(str(exc)) from exc
    doc["_raw"] = raw
    return doc, cfg


_SUFFIX = {"_kg_m2": 1.0, "_s": 1.0, "_g": 1e-3, "_pct": 1.0, "_kg": 1.0, "_n": 1.0}


def _q(value, raw, dim: str, key: str) -> float:
    """A quantity: a resolved EOSAT-1 reference (already SI), a string with units, or a bare
    number for a key with a unit suffix."""
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        return float(value)
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        for suf, k in _SUFFIX.items():
            if key.endswith(suf):
                return float(raw) * k
        raise CaseError(f"{key}: give a unit (for example \"{raw} {_EXAMPLE_UNIT.get(dim, '')}\")")
    if isinstance(raw, str):
        return units.parse(raw, dim)
    raise CaseError(f"{key}: expected a quantity, got {raw!r}")


_EXAMPLE_UNIT = {"length": "km", "velocity": "m/s", "angle": "deg", "time": "yr", "mass": "kg",
                 "density": "kg/m3", "area": "m2"}


def _get(doc: dict, raw: dict, key: str, dim: str, default=None, ctx: str = "") -> float | None:
    if key not in doc:
        if default is None:
            return None
        return default
    return _q(doc[key], raw.get(key), dim, f"{ctx}{key}")


def _check_keys(d: dict, allowed: set[str], ctx: str) -> None:
    unknown = set(d) - allowed
    if unknown:
        raise CaseError(f"{ctx}: unknown keys {sorted(unknown)}")


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                  inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind,
                                  basis=basis))


def _system(doc: dict, cfg, polytropic_n: float = 1.0) -> tuple[BlowdownSystem, dict]:
    p = doc.get("propulsion", "eosat1")
    if p == "eosat1":
        if cfg is None:
            raise CaseError("propulsion: eosat1 needs the EOSAT-1 configuration")
        # Since 2026-12 EOSAT-1 flies an iodine (constant-thrust) thruster.
        if "thrust_n" in (cfg.raw("subsystems/prop.yaml") or {}):
            return ElectricSystem.from_eosat1(cfg, polytropic_n)
        return BlowdownSystem.from_eosat1(cfg, polytropic_n)
    if isinstance(p, dict) and "thrust_n" in p:
        return ElectricSystem.from_prop_yaml(p, polytropic_n), {"propulsion": "case file"}
    if isinstance(p, dict):
        return BlowdownSystem.from_prop_yaml(p, polytropic_n), {"propulsion": "case file"}
    raise CaseError("propulsion: give 'eosat1' or a mapping in the prop.yaml key convention")


def _floor(doc: dict, raw: dict) -> float:
    if "propellant_floor_g" not in doc:
        return 0.0
    return float(doc["propellant_floor_g"]) * 1e-3           # grams in both forms (prop.yaml interlocks.prop_min_g is in g)


def _orbit(doc: dict, raw: dict, cfg) -> dict:
    o = doc.get("orbit") or {}
    ro = raw.get("orbit") or {}
    _check_keys(o, {"altitude", "period", "r_body"}, "orbit")
    alt = _q(o["altitude"], ro.get("altitude"), "length", "orbit.altitude")
    r_body = _q(o["r_body"], ro.get("r_body"), "length", "orbit.r_body") if "r_body" in o else R_EARTH_EQ
    out = {"alt": alt, "r": r_body + alt, "r_body": r_body}
    if "period" in o:
        if ro.get("period") == "eosat1_tle":
            if cfg is None:
                cfg = _cfg()
            out["period"] = 86400.0 / cfg.orbit.mean_motion_rev_day
            out["period_source"] = "orbit.yaml TLE mean motion"
        else:
            out["period"] = _q(o["period"], ro.get("period"), "time", "orbit.period")
            out["period_source"] = "case file"
    return out


def _years(yr) -> float:
    """start_year: a decimal year (bare number is allowed: it is a calendar label, not a unit)."""
    return float(yr)


# ------------------------------------------------------------------ budget
BUDGET_KEYS = {"propulsion", "orbit", "drag", "lines", "margins", "propellant_floor_g", "checks",
               "thrust_law"}
LINE_KEYS = {"name", "kind", "dv", "years", "perigee", "target_altitude", "da", "di", "separation",
             "after", "events", "burns", "margin_inline", "note"}


def _line(i: int, ln: dict, rl: dict, orb: dict, drag: dict | None, law: str) -> Line:
    _check_keys(ln, LINE_KEYS, f"lines[{i}]")
    kind = ln.get("kind", "given")
    name = ln.get("name", f"line {i + 1}")
    r = orb["r"]
    ctx = f"lines[{i}]."
    extra = {"burns": int(ln.get("burns", 1)), "margin_inline": bool(ln.get("margin_inline", True)),
             "thrust_law": law}
    if kind == "given":
        dv = _q(ln["dv"], rl.get("dv"), "velocity", ctx + "dv")
        n_ev = int(ln.get("events", 1))
        basis = f"given, {dv:g} m/s x {n_ev} events" if "events" in ln else "given"
        return Line(name, dv * n_ev, basis, kind=kind, method_status=METHOD_STATUS["given"], **extra)
    if kind == "drag_makeup":
        if not drag:
            raise CaseError(f"lines[{i}]: drag_makeup needs a drag: block")
        yrs = _q(ln["years"], rl.get("years"), "time", ctx + "years")
        per = drag_makeup_per_year(drag["rho"], r, drag["B"])
        return Line(name, per * yrs / YEAR,
                    f"rho {drag['rho']:.3g} kg/m3, B {drag['B']:g} kg/m2, {per:.4g} m/s per yr x {yrs / YEAR:g} yr",
                    kind=kind, method_status=METHOD_STATUS[kind], **extra)
    if kind == "perigee_lowering":
        hp = _q(ln["perigee"], rl.get("perigee"), "length", ctx + "perigee")
        dv = perigee_lowering(r, orb["r_body"] + hp)
        extra["loss_kind"] = "perigee"
        return Line(name, dv, f"vis-viva, {orb['alt'] / 1e3:g} km -> perigee {hp / 1e3:g} km "
                    f"(linear form {perigee_lowering_linear(r, orb['r_body'] + hp):.3f} m/s)",
                    kind=kind, method_status=METHOD_STATUS[kind], **extra)
    if kind == "hohmann":
        h2 = _q(ln["target_altitude"], rl.get("target_altitude"), "length", ctx + "target_altitude")
        return Line(name, hohmann_total(r, orb["r_body"] + h2),
                    f"Hohmann {orb['alt'] / 1e3:g} -> {h2 / 1e3:g} km", kind=kind,
                    method_status=METHOD_STATUS[kind], **extra)
    if kind == "sma_change":
        da = _q(ln["da"], rl.get("da"), "length", ctx + "da")
        return Line(name, sma_change_linear(r, da), f"v da/(2a), da = {da:g} m", kind=kind,
                    method_status=METHOD_STATUS[kind], **extra)
    if kind == "plane_change":
        di = _q(ln["di"], rl.get("di"), "angle", ctx + "di")
        return Line(name, plane_change(circular_speed(r), di), f"2 v sin(di/2), di = {math.degrees(di):g} deg",
                    kind=kind, method_status=METHOD_STATUS[kind], **extra)
    if kind == "cam":
        if "period" not in orb:
            raise CaseError(f"lines[{i}]: cam needs orbit.period")
        sep = _q(ln["separation"], rl.get("separation"), "length", ctx + "separation")
        k = float(ln.get("after", 1))
        n_ev = int(ln.get("events", 1))
        per = cam_alongtrack_dv(sep, k * orb["period"])
        return Line(name, per * n_ev, f"{per * 1e3:.2f} mm/s per event (|y| = 3 dv t, {k:g} orbit) x {n_ev}",
                    kind=kind, method_status=METHOD_STATUS[kind], **extra)
    raise CaseError(f"lines[{i}]: unknown kind {kind!r}")


def run_budget(path, eosat1_root=None) -> CaseResult:
    case, cfg = _load(path, "c2o.dvbud.budget/1", BUDGET_KEYS, eosat1_root)
    raw = case["_raw"]
    system, prov = _system(case, cfg)
    orb = _orbit(case, raw, cfg)
    drag = None
    if case.get("drag"):
        dg, rd = case["drag"], raw["drag"]
        _check_keys(dg, {"rho", "ballistic_coefficient_kg_m2", "cd", "area", "mass"}, "drag")
        if "ballistic_coefficient_kg_m2" in dg:
            B = _q(dg["ballistic_coefficient_kg_m2"], rd["ballistic_coefficient_kg_m2"], "", "drag.ballistic_coefficient_kg_m2")
        else:
            B = _q(dg["mass"], rd["mass"], "mass", "drag.mass") / (
                float(dg.get("cd", 2.2)) * _q(dg["area"], rd["area"], "area", "drag.area"))
        drag = {"rho": _q(dg["rho"], rd["rho"], "density", "drag.rho"), "B": B}
    law = case.get("thrust_law", "tracking")
    lines = [_line(i, ln, raw["lines"][i], orb, drag, law) for i, ln in enumerate(case.get("lines", []))]
    margins = []
    for j, m in enumerate(case.get("margins", []) or []):
        _check_keys(m, {"name", "pct", "base"}, f"margins[{j}]")
        margins.append(MarginStep(m["name"], float(m["pct"]), m.get("base", "subtotal")))
    margins = margins or None
    bud = Budget(lines, margins) if margins else Budget(lines)
    floor = _floor(case, raw)
    caps = bud.capability(system, floor)
    n = mean_motion(orb["r"])
    pc = bud.propellant_check(system, floor, n)
    res = CaseResult("budget", case.get("title") or M_("title.budget"), {})
    d = res.data
    d["orbit"] = {"altitude_km": orb["alt"] / 1e3, "r_km": orb["r"] / 1e3,
                  "v_circ_m_s": circular_speed(orb["r"]), "mean_motion_rad_s": n}
    if drag:
        d["drag"] = {"rho_kg_m3": drag["rho"], "B_kg_m2": drag["B"],
                     "a_D_m_s2": drag_acceleration(drag["rho"], circular_speed(orb["r"]), drag["B"]),
                     "makeup_m_s_per_yr": drag_makeup_per_year(drag["rho"], orb["r"], drag["B"])}
    d["lines"] = [l.to_dict() for l in lines]
    d["subtotal_m_s"] = bud.subtotal
    d["margins"] = [{"name": m.name, "pct": m.pct, "on": m.on, "dv_m_s": a} for m, a in bud.margin_amounts()]
    d["total_m_s"] = bud.total
    d["margin_factor"] = bud.factor
    d["capability"] = caps
    d["propellant_check"] = pc
    d["system"] = system.summary(floor)
    d["provenance"] = prov
    # table: lines with dv, propellant (mission order, inline margins), burn time
    tab = []
    by_line: dict[str, dict] = {}
    for b in pc["burns"]:
        e = by_line.setdefault(b["line"], {"used": 0.0, "t": 0.0, "tmax": 0.0, "loss": 0.0, "n": 0})
        e["used"] += b["used_kg"]
        e["t"] += b["t_s"]
        e["tmax"] = max(e["tmax"], b["t_s"])
        e["loss"] += b.get("loss_dv_m_s", 0.0)
        e["n"] += 1
    for l in lines:
        e = by_line.get(l.name, {})
        tab.append([l.name, f"{l.dv:.3f}", f"{l.dv * (bud.factor if l.margin_inline else 1):.3f}",
                    f"{e.get('used', 0) * 1e3:.1f}", f"{e.get('n', 0)}", f"{e.get('tmax', 0):.1f}",
                    f"{e.get('loss', 0):.4f}", l.method_status, l.basis])
    for name, e in by_line.items():
        if name.endswith("(margin share)"):
            tab.append([name, "-", "-", f"{e['used'] * 1e3:.1f}", f"{e['n']}", f"{e['tmax']:.1f}",
                        f"{e['loss']:.4f}", "", ""])
    res.tables.append(("lines", ["line", "dv_m_s", "dv_with_margin_m_s", "propellant_g", "burns",
                                 "longest_burn_s", "finite_loss_m_s", "status", "basis"], tab))
    roll = [[M_("row.subtotal"), f"{bud.subtotal:.2f}"]]
    roll += [[M_("row.margin_step", name=m.name, pct=f"{m.pct:g}", base=M_(f"row.base_{m.on}")), f"{a:.2f}"]
             for m, a in bud.margin_amounts()]
    roll += [[M_("row.total"), f"{bud.total:.2f}"]]
    for k, c in caps.items():
        roll.append([M_(f"row.capability_{k}"),
                     M_("row.capability_value", cap=f"{c['capability_m_s']:.2f}",
                        margin=f"{c['margin_m_s']:+.2f}", pct=f"{c['margin_pct']:+.1f}")])
    res.tables.append(("rollup", ["item", "dv_m_s"], roll))
    inp = {"lines": d["lines"], "margins": d["margins"], "system": d["system"]}
    for l in lines:
        _row(res.rows, f"dv line: {l.name}", l.dv, "m/s", inp, l.basis or "input",
             kind="calculated" if l.kind != "given" else "assumed",
             basis="" if l.kind != "given" else "[ASSUMPTION: allocation given in the case file]")
    _row(res.rows, "dv subtotal", bud.subtotal, "m/s", inp, "sum of lines")
    _row(res.rows, "dv total with margins", bud.total, "m/s", inp,
         f"subtotal x {bud.factor:.4f}")
    for k, c in caps.items():
        _row(res.rows, f"dv capability ({k})", c["capability_m_s"], "m/s", inp,
             "mean-Isp rocket equation" if k == "mean_isp" else "blow-down quadrature",
             kind="calculated" if k == "mean_isp" else "estimated",
             basis="" if k == "mean_isp" else "engineering estimate: blow-down model checked against prop.yaml only")
    _row(res.rows, "propellant left after the budget", pc["left_kg"], "kg", inp, "burns in mission order")
    chk = case.get("checks", {}) or {}
    _check_keys(chk, {"min_margin_m_s", "basis"}, "checks")
    basis = chk.get("basis", "blowdown")
    if basis not in caps:
        raise CaseError(f"checks.basis must be one of {sorted(caps)}")
    mm = _q(chk.get("min_margin_m_s", 0.0), chk.get("min_margin_m_s", 0.0), "velocity", "checks.min_margin_m_s")
    res.checks.append(Check(M_("check.margin", basis=M_(f"row.capability_{basis}"), min=f"{mm:g}"),
                            caps[basis]["margin_m_s"] >= mm,
                            f"{caps[basis]['capability_m_s']:.2f} - {bud.total:.2f} = {caps[basis]['margin_m_s']:+.2f} m/s"))
    res.checks.append(Check(M_("check.propellant_lasts"), not pc["exhausted"],
                            M_("check.left_floor", left=f"{pc['left_kg'] * 1e3:.1f}", floor=f"{floor * 1e3:g}")))
    res.notes.append("dvbud.note.blowdown_estimate")
    if any(l.method_status == "engineering estimate" for l in lines):
        res.notes.append("dvbud.note.cam_estimate")
    return res


# ------------------------------------------------------------------ blowdown
BLOWDOWN_KEYS = {"propulsion", "polytropic_n", "propellant_floor_g", "sequence", "burn_times",
                 "gas", "orbit"}


def run_blowdown(path, eosat1_root=None) -> CaseResult:
    case, cfg = _load(path, "c2o.dvbud.blowdown/1", BLOWDOWN_KEYS, eosat1_root)
    raw = case["_raw"]
    n_poly = float(case.get("polytropic_n", 1.0))
    system, prov = _system(case, cfg, n_poly)
    floor = _floor(case, raw)
    res = CaseResult("blowdown", case.get("title") or M_("title.blowdown"), {})
    s = system.summary(floor)
    res.data["system"] = s
    res.data["provenance"] = prov
    inp = {"system": {k: v for k, v in s.items() if not isinstance(v, str)}}
    if isinstance(system, ElectricSystem):
        _electric_rows(res, s, inp, floor)
    else:
        _blowdown_rows(res, s, inp, floor, n_poly)
    _blowdown_tail(res, case, raw, system, floor)
    return res


def _electric_rows(res, s, inp, floor):
    """A constant-thrust electric system (prop.yaml since 2026-12): closed forms, no tank."""
    for key, unit, label, chk in (
            ("dv_mean_isp", "m/s", "dv capability, constant Isp", "Isp g0 ln(m_wet/m_dry)"),
            ("dv_blowdown_floor", "m/s", "dv capability to the propellant floor", "Isp g0 ln((m_d+m_p)/(m_d+floor))"),
            ("total_impulse_blowdown_Ns", "N s", "total impulse", "m_p Isp g0"),
            ("firing_time_s", "s", "total firing time", "I / F")):
        _row(res.rows, label, s[key], unit, inp, chk, kind="calculated", basis="")
    tab = [["type", s["type"]],
           ["thrust / Isp / firing power", f"{s['thrust_N'] * 1e3:.3f} mN / {s['isp_s']:.0f} s / {s['firing_power_W']:.0f} W"],
           [M_("row.dv_floor", floor=f"{floor * 1e3:g}"), f"{s['dv_blowdown_floor']:.2f}"],
           ["dv capability (m/s)", f"{s['dv_mean_isp']:.2f}"],
           ["total impulse (N s)", f"{s['total_impulse_blowdown_Ns']:.0f}"],
           ["firing time (h); firing energy (kWh)", f"{s['firing_time_h']:.1f}; {s['firing_energy_kWh']:.1f}"]]
    res.tables.append(("system", ["item", "value"], tab))


def _blowdown_rows(res, s, inp, floor, n_poly):
    for key, unit, label, chk in (
            ("dv_mean_isp", "m/s", "dv capability, mean Isp", "Isp (BOL+EOL)/2 in the rocket equation"),
            ("dv_bol_isp", "m/s", "dv capability, BOL Isp", "bound"),
            ("dv_eol_isp", "m/s", "dv capability, EOL Isp", "bound"),
            ("dv_blowdown", "m/s", "dv capability, blow-down integrated", "between the EOL and BOL bounds"),
            ("dv_blowdown_floor", "m/s", "dv capability to the propellant floor", "hand: Isp_EOL g0 ln((m_d+floor)/m_d) below"),
            ("total_impulse_blowdown_Ns", "N s", "total impulse, blow-down", "mass-averaged Isp x m_p g0"),
            ("firing_time_s", "s", "total firing time, blow-down", "I / mean thrust"),
            ("p_end_bar", "bar", "tank pressure at depletion", "Boyle P0 V_u0/V_tank" if n_poly == 1 else "polytropic")):
        _row(res.rows, label, s[key], unit, inp, chk,
             kind="calculated" if key in ("dv_mean_isp", "dv_bol_isp", "dv_eol_isp", "p_end_bar") else "estimated",
             basis="" if key in ("dv_mean_isp", "dv_bol_isp", "dv_eol_isp", "p_end_bar")
             else "engineering estimate: blow-down Isp(P), F(P) law from prop.yaml, no open benchmark")
    tab = [[M_("row.volumes"), f"{s['v_prop_cm3']:.1f} / {s['v_ullage_cm3']:.1f}"],
           [M_("row.blowdown_ratio"), f"{s['blowdown_ratio']:.3f}"],
           [M_("row.p_end"), M_("row.p_end_value", p=f"{s['p_end_bar']:.2f}", stated=f"{s['p_eol_stated_bar']:g}")],
           [M_("row.dv_isp"), f"{s['dv_bol_isp']:.2f} / {s['dv_mean_isp']:.2f} / {s['dv_eol_isp']:.2f}"],
           [M_("row.dv_blowdown"), f"{s['dv_blowdown']:.2f}"],
           [M_("row.dv_floor", floor=f"{floor * 1e3:g}"), f"{s['dv_blowdown_floor']:.2f}"],
           [M_("row.impulse"), f"{s['total_impulse_mean_isp_Ns']:.0f} / {s['total_impulse_blowdown_Ns']:.0f}"],
           [M_("row.firing"), f"{s['firing_time_s']:.0f}; {s['mean_thrust_N']:.3f}"],
           [M_("row.isp_avg"), f"{s['mass_averaged_isp_s']:.1f}"]]
    res.tables.append(("system", ["item", "value"], tab))


def _blowdown_tail(res, case, raw, system, floor):
    seq = case.get("sequence")
    if seq:
        rs = raw["sequence"]
        _check_keys(seq, {"start_propellant", "burns"}, "sequence")
        m0 = _q(seq["start_propellant"], rs.get("start_propellant"), "mass", "sequence.start_propellant") \
            if "start_propellant" in seq else system.m_prop
        dvs = []
        for j, b in enumerate(seq.get("burns", [])):
            _check_keys(b, {"dv", "repeat"}, f"sequence.burns[{j}]")
            dvs += [_q(b["dv"], rs["burns"][j]["dv"], "velocity", f"sequence.burns[{j}].dv")] * int(b.get("repeat", 1))
        burns = system.sequence(dvs, m0, floor)
        res.data["sequence"] = [b.to_dict() for b in burns]
        res.tables.append(("sequence", ["burn", "dv_m_s", "p_before_bar", "thrust_before_N", "isp_mean_s",
                                        "t_s", "used_g", "left_g"],
                           [[k + 1, f"{b.dv:.3f}", f"{b.p_before / 1e5:.2f}", f"{b.thrust_before:.3f}",
                             f"{b.isp_mean:.1f}", f"{b.t:.1f}", f"{b.used * 1e3:.2f}", f"{b.m_p_after * 1e3:.2f}"]
                            for k, b in enumerate(burns)]))
        for k, b in enumerate(burns):
            _row(res.rows, f"sequence burn {k + 1} duration", b.t, "s", {"m0": m0, "dvs": dvs}, "blow-down quadrature",
                 kind="estimated", basis="engineering estimate: blow-down model")
        _row(res.rows, "propellant left after the sequence", burns[-1].m_p_after if burns else m0, "kg",
             {"m0": m0, "dvs": dvs}, "blow-down quadrature", kind="estimated",
             basis="engineering estimate: blow-down model")
        if any(b.exhausted for b in burns):
            res.checks.append(Check(M_("check.sequence_fits"), False, M_("check.ran_out")))
        else:
            res.checks.append(Check(M_("check.sequence_fits"), True,
                                    M_("check.left", left=f"{burns[-1].m_p_after * 1e3:.2f}") if burns else "-"))
    bt = case.get("burn_times")
    if bt:
        out = []
        for j, b in enumerate(bt):
            _check_keys(b, {"name", "dv", "start_propellant"}, f"burn_times[{j}]")
            rb = raw["burn_times"][j]
            dv = _q(b["dv"], rb["dv"], "velocity", f"burn_times[{j}].dv")
            mp = _q(b["start_propellant"], rb["start_propellant"], "mass", f"burn_times[{j}].start_propellant") \
                if "start_propellant" in b else system.m_prop
            m = system.m_dry + mp
            p, isp, f = system.state(mp)
            r = system.burn(mp, dv, floor)
            out.append({"name": b.get("name", f"burn {j + 1}"), "dv_m_s": dv, "m_p_kg": mp,
                        "t_constant_mass_s": burn_time_constant_mass(m, dv, f),
                        "t_rocket_s": burn_time(m, dv, f, isp), "t_blowdown_s": r.t,
                        "propellant_g": r.used * 1e3})
        res.data["burn_times"] = out
        res.tables.append(("burn_times", ["name", "dv_m_s", "start_propellant_g", "t_constant_mass_s",
                                          "t_constant_thrust_s", "t_blowdown_s", "propellant_g"],
                           [[o["name"], f"{o['dv_m_s']:.4g}", f"{o['m_p_kg'] * 1e3:.1f}",
                             f"{o['t_constant_mass_s']:.2f}", f"{o['t_rocket_s']:.2f}", f"{o['t_blowdown_s']:.2f}",
                             f"{o['propellant_g']:.3f}"] for o in out]))
    gas = case.get("gas")
    if gas and isinstance(system, ElectricSystem):
        raise CaseError("gas: the propulsion system is electric (no pressurant); remove the gas block")
    if gas:
        rg = raw["gas"]
        _check_keys(gas, {"gamma", "load_temperature", "molar_mass_kg_mol"}, "gas")
        gamma = float(gas.get("gamma", 1.4))
        t0 = _q(gas["load_temperature"], rg["load_temperature"], "temperature", "gas.load_temperature")
        mm = float(gas.get("molar_mass_kg_mol", 0.0280134))
        vu0 = system.v_ullage0
        ad = BlowdownSystem(**{**system.__dict__, "polytropic_n": gamma})
        res.data["gas"] = {
            "pressurant_mass_g": system.p_bol * vu0 * mm / (8.314462618 * t0) * 1e3,
            "energy_bol_J": gas_energy(system.p_bol, vu0, gamma),
            "energy_end_J": gas_energy(system.p_end, system.v_tank, gamma),
            "p_end_adiabatic_bar": ad.p_end / 1e5,
            "t_end_adiabatic_C": adiabatic_end_temperature(t0, vu0, system.v_tank, gamma) - 273.15,
            "thrust_end_adiabatic_N": ad.thrust(0.0)}
        g = res.data["gas"]
        res.tables.append(("gas", ["item", "value"],
                           [[M_("row.gas_mass"), f"{g['pressurant_mass_g']:.2f}"],
                            [M_("row.gas_energy"), f"{g['energy_bol_J']:.0f} / {g['energy_end_J']:.0f}"],
                            [M_("row.ad_p"), f"{g['p_end_adiabatic_bar']:.2f}"],
                            [M_("row.ad_t"), f"{g['t_end_adiabatic_C']:.1f}"],
                            [M_("row.ad_f"), f"{g['thrust_end_adiabatic_N']:.3f}"]]))
    if not isinstance(system, ElectricSystem):
        res.notes.append("dvbud.note.blowdown_estimate")
    return res


# ------------------------------------------------------------------ disposal
DISPOSAL_KEYS = {"orbit", "spacecraft", "start_year", "stop_altitude", "target_lifetime", "models",
                 "natural", "propulsive", "sail", "checks"}


def _history(dec, n: int = 120) -> list[list[float]]:
    """[[years, perigee km, apogee km], ...] of one decay, at most ~n points (for the web view)."""
    t = list(dec.t)
    if not t:
        return []
    step = max(1, len(t) // n)
    idx = list(range(0, len(t), step)) + ([len(t) - 1] if (len(t) - 1) % step else [])
    return [[round(float(dec.t[i]) / YEAR, 5), round(float(dec.perigee_alt[i]) / 1e3, 3),
             round(float(dec.apogee_alt[i]) / 1e3, 3)] for i in idx]


def _lt(alt_p, alt_a, B, model, start, stop) -> float:
    return lifetime_eccentric(alt_p, alt_a, B, model, start, stop).lifetime


def run_disposal(path, eosat1_root=None) -> CaseResult:
    case, cfg = _load(path, "c2o.dvbud.disposal/1", DISPOSAL_KEYS, eosat1_root)
    raw = case["_raw"]
    orb = _orbit(case, raw, cfg)
    sc, rsc = case.get("spacecraft") or {}, raw.get("spacecraft") or {}
    _check_keys(sc, {"mass", "ballistic_coefficient_kg_m2", "cd", "area"}, "spacecraft")
    mass = _q(sc["mass"], rsc.get("mass"), "mass", "spacecraft.mass") if "mass" in sc else None
    if "ballistic_coefficient_kg_m2" in sc:
        B = float(sc["ballistic_coefficient_kg_m2"])
    else:
        B = mass / (float(sc.get("cd", 2.2)) * _q(sc["area"], rsc.get("area"), "area", "spacecraft.area"))
    start = _years(case.get("start_year", 0.0))
    stop = _get(case, raw, "stop_altitude", "length", 120e3)
    target = _get(case, raw, "target_lifetime", "time", 5 * YEAR)
    specs = case.get("models") or {"exp_mean": {"model": "exponential", "scale": "mean"}}
    models = {k: model_from_spec(v) for k, v in specs.items()}
    alt = orb["alt"]
    res = CaseResult("disposal", case.get("title") or M_("title.disposal"), {})
    d = res.data
    d["inputs"] = {"altitude_km": alt / 1e3, "B_kg_m2": B, "mass_kg": mass, "start_year": start,
                   "stop_altitude_km": stop / 1e3, "target_lifetime_yr": target / YEAR,
                   "models": {k: m.label for k, m in models.items()}}
    inp = d["inputs"]
    table = []
    # natural decay
    nat_dec = {k: lifetime_eccentric(alt, alt, B, m, start, stop, history=True) for k, m in models.items()}
    nat = {k: dec.lifetime / YEAR for k, dec in nat_dec.items()}
    d["natural"] = {"lifetime_yr": nat, "history": {k: _history(dec) for k, dec in nat_dec.items()}}
    table.append([M_("row.natural"), "0", "0"] + [f"{nat[k]:.2f}" for k in models])
    for k, v in nat.items():
        _row(res.rows, f"natural lifetime from {alt / 1e3:g} km ({k})", v, "yr", {**inp, "model": k},
             "orbit-averaged decay, solve_ivp")
    # propulsive
    pr = case.get("propulsive")
    if pr:
        rp_ = raw["propulsive"]
        _check_keys(pr, {"perigee", "burns", "propellant_mass", "isp_s", "partial"}, "propulsive")
        hp = _q(pr["perigee"], rp_["perigee"], "length", "propulsive.perigee")
        dv = perigee_lowering(orb["r"], orb["r_body"] + hp)
        nb = int(pr.get("burns", 1))
        life_dec = {k: lifetime_eccentric(hp, alt, B, m, start, stop, history=True) for k, m in models.items()}
        life = {k: dec.lifetime / YEAR for k, dec in life_dec.items()}
        size = {}
        for k, m in models.items():
            h = perigee_for_lifetime(target, alt, B, m, start, stop)
            size[k] = None if h is None else {"perigee_km": h / 1e3,
                                              "dv_m_s": perigee_lowering(orb["r"], orb["r_body"] + h) if h < alt else 0.0}
        prop_mass = None
        if mass is not None and "isp_s" in pr:
            prop_mass = propellant_for_dv(mass, dv, float(pr["isp_s"]))
        d["propulsive"] = {"perigee_km": hp / 1e3, "dv_m_s": dv, "per_burn_m_s": dv / nb, "burns": nb,
                           "dv_linear_m_s": perigee_lowering_linear(orb["r"], orb["r_body"] + hp),
                           "dv_direct_reentry_50km_m_s": perigee_lowering(orb["r"], orb["r_body"] + 50e3),
                           "residual_lifetime_yr": life, "perigee_for_target": size,
                           "propellant_kg": prop_mass,
                           "history": {k: _history(dec) for k, dec in life_dec.items()}}
        table.append([M_("row.propulsive", hp=f"{hp / 1e3:g}", n=nb), f"{dv:.2f}",
                      f"{prop_mass:.3f}" if prop_mass is not None else "-"] + [f"{life[k]:.2f}" for k in models])
        _row(res.rows, f"disposal dv {alt / 1e3:g} km -> perigee {hp / 1e3:g} km", dv, "m/s", inp,
             f"linear v dr/(4a) = {d['propulsive']['dv_linear_m_s']:.2f} m/s")
        for k, v in life.items():
            _row(res.rows, f"residual lifetime after disposal ({k})", v, "yr", {**inp, "model": k, "hp": hp},
                 "orbit-averaged Gauss a, e")
        for k, v in size.items():
            if v:
                _row(res.rows, f"perigee for {target / YEAR:g} yr ({k})", v["perigee_km"], "km",
                     {**inp, "model": k}, f"dv {v['dv_m_s']:.2f} m/s (Brent on the lifetime)")
        if pr.get("partial"):
            part = []
            for k in range(nb + 1):
                h = perigee_after(orb["r"], k * dv / nb) - orb["r_body"]
                part.append({"burns_done": k, "perigee_km": h / 1e3,
                             **{f"life_{m}_yr": _lt(h, alt, B, models[m], start, stop) / YEAR for m in models}})
            d["propulsive"]["partial"] = part
            res.tables.append(("partial", ["burns_done", "perigee_km"] + [f"life:{m}" for m in models],
                               [[p["burns_done"], f"{p['perigee_km']:.1f}"] +
                                [f"{p[f'life_{m}_yr']:.2f}" for m in models] for p in part]))
    # sail
    sl = case.get("sail")
    if sl:
        rs = raw["sail"]
        _check_keys(sl, {"area", "mass", "factor", "body_area", "cd", "size_for", "size_factor",
                         "integrator", "stop_altitude", "spacecraft_mass"}, "sail")
        a_sail = _q(sl["area"], rs["area"], "area", "sail.area")
        m_sail = _q(sl["mass"], rs["mass"], "mass", "sail.mass") if "mass" in sl else 0.0
        m_sc = _q(sl["spacecraft_mass"], rs["spacecraft_mass"], "mass", "sail.spacecraft_mass") \
            if "spacecraft_mass" in sl else mass
        if m_sc is None:
            raise CaseError("sail needs spacecraft.mass or sail.spacecraft_mass")
        m_tot = m_sc + m_sail
        body = _q(sl["body_area"], rs["body_area"], "area", "sail.body_area")
        cd = float(sl.get("cd", 2.2))
        factors = sl.get("factor", 0.5)
        factors = factors if isinstance(factors, list) else [factors]
        sstop = _q(sl["stop_altitude"], rs["stop_altitude"], "length", "sail.stop_altitude") \
            if "stop_altitude" in sl else 150e3
        integ = sl.get("integrator", "auto")

        def sail_life(area, k, m):
            use_scdf = integ == "spacecdf" or (integ == "auto" and getattr(m, "scenario", None))
            if use_scdf:
                return lifetime_spacecdf(alt, start, m_tot, area, m.scenario or "nominal", cd, sstop).lifetime
            return lifetime_circular(alt, m_tot / (cd * area), m, start, sstop).lifetime

        sail_out = {"mass_kg": m_tot, "sail_area_m2": a_sail, "body_area_m2": body, "cd": cd,
                    "stop_altitude_km": sstop / 1e3, "cases": {}}
        for fac in factors:
            area = body + float(fac) * a_sail
            life = {k: sail_life(area, k, m) / YEAR for k, m in models.items()}
            sail_out["cases"][str(fac)] = {"effective_area_m2": area, "B_kg_m2": m_tot / (cd * area),
                                           "lifetime_yr": life}
            table.append([M_("row.sail", area=f"{a_sail:g}", fac=fac), "0", f"{m_sail:.3f}"] +
                         [f"{life[k]:.2f}" for k in models])
            for k, v in life.items():
                _row(res.rows, f"lifetime with sail, factor {fac} ({k})", v, "yr", {**inp, "fac": fac, "model": k},
                     "circular decay" if not getattr(models[k], "scenario", None) else "SpaceCDF decay_lifetime_years")
        need = {}
        fac0 = float(sl.get("size_factor", factors[0]))
        for k in (sl.get("size_for") or []):
            m = models[k]
            use_scdf = integ == "spacecdf" or (integ == "auto" and getattr(m, "scenario", None))
            a = sail_area_for_lifetime(target, alt, m_tot, cd, body, fac0, None if use_scdf else m, start,
                                       sstop, m.scenario if use_scdf else None)
            need[k] = a
            if a is not None:
                _row(res.rows, f"sail area for {target / YEAR:g} yr, factor {fac0} ({k})", a, "m2",
                     {**inp, "model": k}, "Brent on the lifetime")
        sail_out["area_for_target_m2"] = need
        sail_out["size_factor"] = fac0
        d["sail"] = sail_out
    res.tables.insert(0, ("options", ["option", "dv_m_s", "mass_kg"] + [f"life:{k}" for k in models], table))
    # checks
    chk = case.get("checks") or {}
    rc = raw.get("checks") or {}
    _check_keys(chk, {"rule_lifetime", "model", "option"}, "checks")
    if chk:
        rule = _q(chk["rule_lifetime"], rc.get("rule_lifetime"), "time", "checks.rule_lifetime")
        mk = chk.get("model", next(iter(models)))
        opt = chk.get("option", "propulsive")
        if opt == "propulsive" and "propulsive" in d:
            v = d["propulsive"]["residual_lifetime_yr"][mk]
        elif opt == "natural":
            v = nat[mk]
        elif opt == "sail" and "sail" in d:
            v = next(iter(d["sail"]["cases"].values()))["lifetime_yr"][mk]
        else:
            raise CaseError(f"checks.option {opt!r} has no result in this case")
        res.checks.append(Check(M_("check.reentry", option=M_(f"row.option_{opt}"), years=f"{rule / YEAR:g}",
                                   model=mk), v * YEAR <= rule, f"{v:.2f} yr"))
    return res


RUNNERS = {"budget": run_budget, "blowdown": run_blowdown, "disposal": run_disposal}


def run_case(path, eosat1_root=None) -> CaseResult:
    """Dispatch on the schema line."""
    schema = str(_read(Path(path)).get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.dvbud.{kind}/"):
            return fn(path, eosat1_root)
    raise CaseError(f"{path}: schema {schema!r} is not a dvbud case")


__all__ = ["run_case", "run_budget", "run_blowdown", "run_disposal", "CaseResult", "CaseError",
           "METHOD_STATUS"]
