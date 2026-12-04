"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors at every level):

* ``c2o.powerbal.array/1``     K stack, beta and eclipse over the year, orbit-average
  and peak generation by face, BOL and EOL, tumbling generation
* ``c2o.powerbal.balance/1``   energy balance over the year: margin per orbit, eclipse
  DoD, cycle count and cycle life, battery SoC by time stepping at the sizing cases
* ``c2o.powerbal.sizing/1``    D1 array chain, tracked-wing area for loads and margins,
  battery energy by DoD and by cycle life
* ``c2o.powerbal.battery/1``   SoC and voltage for a net-power profile
* ``c2o.powerbal.radiation/1`` equivalent 1 MeV fluence and remaining factors

Quantities with a dimension are strings with units (``"513 km"``, ``"65 degC"``,
``"22.9 W"``) or ``{eosat1: <file.yaml:key>}`` references; a bare number for a
dimensioned key is refused. Efficiencies, factors and fractions are bare numbers.
``source: eosat1`` fills the loss stack, panels, battery and orbit from the
read-only loader; any key given in the case overrides the loaded value.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from . import TOOL, __version__
from . import array as A
from . import battery as B
from . import geometry as G
from . import radiation as R
from . import sizing as S
from ._core import casefile, i18n, numbers, units
from .methods import status as method_status

YEAR_S = 365.25 * 86400.0
i18n.register(Path(__file__).resolve().parent / "i18n")
_LANG: list[str | None] = [None]


def _t(_key: str, **kw) -> str:
    """User-facing text in the run's language (TOOL_MAP principle 10)."""
    return i18n.t("powerbal." + _key, _LANG[0], **kw)


class CaseError(ValueError):
    pass


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    methods: dict[str, str] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed, "methods": self.methods,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data}


# ------------------------------------------------------------------ reading and quantities
class _Ctx:
    def __init__(self, path: Path, raw: dict, eosat1_root=None):
        self.path, self.raw, self.root = path, raw, eosat1_root
        self._cfg = None

    @property
    def cfg(self):
        if self._cfg is None:
            from . import eosat1io
            self._cfg = eosat1io.load(self.root)
        return self._cfg

    @property
    def eosat1(self) -> bool:
        return self.raw.get("source") == "eosat1"

    def q(self, raw, dim: str, key: str) -> float:
        if isinstance(raw, dict) and set(raw) == {"eosat1"}:
            return float(self.cfg.resolve(str(raw["eosat1"])).v)
        if isinstance(raw, bool):
            raise CaseError(_t("err.bool", field=key))
        if isinstance(raw, (int, float)):
            if dim == "dimensionless":
                return float(raw)
            raise CaseError(_t("err.unit", field=key, ex=f"{raw} {_EX_UNIT.get(dim, '')}"))
        try:
            return units.parse(raw, dim)
        except Exception as exc:  # noqa: BLE001
            raise CaseError(f"{key}: {exc}") from exc


_EX_UNIT = {"length": "km", "temperature": "degC", "time": "min", "power": "W", "energy": "Wh",
            "area": "m2", "angle": "deg", "irradiance": "W/m2", "density": "kg/m3",
            "resistance": "ohm", "voltage": "V"}


def _block(d: Any, key: str, allowed: set[str]) -> dict:
    if d is None:
        return {}
    if not isinstance(d, dict):
        raise CaseError(_t("err.mapping", field=key))
    unknown = set(d) - allowed
    if unknown:
        raise CaseError(_t("err.unknown", field=key, keys=sorted(unknown)))
    return d


def _open(path, kind: str, allowed: set[str], eosat1_root=None) -> _Ctx:
    path = Path(path)
    schema = f"c2o.powerbal.{kind}/1"
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    ctx = _Ctx(path, raw if isinstance(raw, dict) else {}, eosat1_root)
    # schema line, unknown top-level keys and {eosat1: ...} references checked by c2o_core
    casefile.load_case(path, schema, allowed | {"title", "note", "source", "expect"},
                       eosat1=ctx.cfg if _has_ref(raw) else None)
    if raw.get("source") not in (None, "eosat1"):
        raise CaseError(_t("err.source", path=path))
    return ctx


def _has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(_has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_ref(v) for v in x)
    return False


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=float(value), unit=unit, label=label, tool=TOOL,
                                  version=__version__, inputs_sha=numbers.inputs_sha(inputs),
                                  check=check, kind=kind, basis=basis))


# ------------------------------------------------------------------ builders
STACK_KEYS = {"cell_efficiency", "inherent_degradation", "temp_coeff_per_k", "temp_ref", "array_temp",
              "mppt_efficiency", "harness_efficiency", "annual_degradation", "life", "age_law",
              "solar_constant"}
GEOM_KEYS = {"faces", "wing_py", "wing_my", "wing_law", "wing_angle"}
ORBIT_KEYS = {"altitude", "alt", "inc", "raan0", "epoch", "node_rate", "eclipse_model", "days",
              "step_days", "cases", "points"}
BATT_KEYS = {"capacity", "soc_0_v", "soc_100_v", "internal_r", "charge_efficiency",
             "discharge_efficiency", "cv_taper_start", "max_charge"}


def build_stack(c: _Ctx) -> tuple[A.LossStack, dict]:
    d = _block(c.raw.get("loss_stack"), "loss_stack", STACK_KEYS)
    prov = {}
    if c.eosat1:
        from . import eosat1io
        ls, prov = eosat1io.loss_stack(c.cfg)
    else:
        if "cell_efficiency" not in d:
            raise CaseError(_t("err.required", field="loss_stack.cell_efficiency"))
        ls = A.LossStack(cell_efficiency=0.0)
    dimless = ("cell_efficiency", "inherent_degradation", "temp_coeff_per_k", "mppt_efficiency",
               "harness_efficiency", "annual_degradation")
    for k in dimless:
        if k in d:
            setattr(ls, k, c.q(d[k], "dimensionless", f"loss_stack.{k}"))
            prov[k] = "case file"
    for k, attr, dim in (("temp_ref", "temp_ref_k", "temperature"), ("array_temp", "array_temp_k", "temperature"),
                         ("solar_constant", "solar_constant", "irradiance")):
        if k in d:
            setattr(ls, attr, c.q(d[k], dim, f"loss_stack.{k}"))
            prov[k] = "case file"
    if "life" in d:
        ls.life_years = c.q(d["life"], "time", "loss_stack.life") / YEAR_S
    if "age_law" in d:
        ls.age_law = str(d["age_law"])
    A.age_factor(0.0, 0.0, ls.age_law)   # validates the law name
    return ls, prov


def build_geometry(c: _Ctx) -> A.ArrayGeometry:
    d = _block(c.raw.get("geometry"), "geometry", GEOM_KEYS)
    if c.eosat1:
        from . import eosat1io
        g = eosat1io.geometry(c.cfg)
    else:
        g = A.ArrayGeometry()
    faces = _block(d.get("faces"), "geometry.faces", set(A.FACES))
    for f, v in faces.items():
        g.faces[f] = c.q(v, "area", f"geometry.faces.{f}")
    for k in ("wing_py", "wing_my"):
        if k in d:
            setattr(g, k, c.q(d[k], "area", f"geometry.{k}"))
    if "wing_law" in d:
        if d["wing_law"] not in A.WING_LAWS:
            raise CaseError(_t("err.choice", field="geometry.wing_law", choices=A.WING_LAWS))
        g.wing_law = d["wing_law"]
    if "wing_angle" in d:
        g.wing_angle_rad = c.q(d["wing_angle"], "angle", "geometry.wing_angle")
    return g


def build_orbit(c: _Ctx) -> tuple[G.OrbitCase | None, dict]:
    d = _block(c.raw.get("orbit"), "orbit", ORBIT_KEYS)
    if not d and not c.eosat1:
        return None, d
    if c.eosat1 and "alt" not in d:
        oc = G.OrbitCase.from_spec(c.cfg.orbit, d.get("altitude", "tle"))
    else:
        if "alt" not in d:
            raise CaseError(_t("err.required", field="orbit.alt"))
        ep = d.get("epoch")
        ep = (datetime.fromisoformat(str(ep).replace("Z", "+00:00")) if ep
              else datetime(2026, 1, 1, tzinfo=timezone.utc))
        if ep.tzinfo is None:
            ep = ep.replace(tzinfo=timezone.utc)
        oc = G.OrbitCase.circular(c.q(d["alt"], "length", "orbit.alt"),
                                  c.q(d.get("inc", "0 deg"), "angle", "orbit.inc"),
                                  c.q(d.get("raan0", "0 deg"), "angle", "orbit.raan0"), ep)
    return oc, d


def orbit_points(c: _Ctx, oc: G.OrbitCase | None, d: dict) -> tuple[list[tuple[str, float, float, str]], dict]:
    """[(name, beta, f_ecl, note)] and the year-sweep summary (empty without a sweep)."""
    summary: dict = {}
    pts = []
    model = d.get("eclipse_model", "cylindrical")
    if oc is not None and "points" not in d or d.get("cases"):
        if oc is None:
            raise CaseError(_t("err.needs", field="orbit.cases", what="orbit"))
        sw = G.year_sweep(oc, float(d.get("days", 365)), float(d.get("step_days", 1.0)),
                          d.get("node_rate", "j2"), model)
        ab = np.abs(sw.beta_rad)
        summary = {"sweep": sw, "beta_abs_min_deg": math.degrees(ab.min()),
                   "beta_abs_max_deg": math.degrees(ab.max()),
                   "beta_sign": _t("year.sign_neg") if sw.beta_rad.max() < 0 else (
                       _t("year.sign_pos") if sw.beta_rad.min() > 0 else _t("year.sign_chg")),
                   "f_ecl_min": float(sw.f_ecl.min()), "f_ecl_max": float(sw.f_ecl.max()),
                   "period_min": oc.period_s / 60.0, "eclipse_alt_km": oc.alt_m / 1e3,
                   "node_rate_deg_day": math.degrees(oc.node_rate(d.get("node_rate", "j2"))) * 86400}
        for name in d.get("cases", ["worst_beta", "max_eclipse"]):
            b, f, day = sw.case(name)
            pts.append((name, b, f, _t("note.day", d=f"{day:g}", date=sw.date(day))))
    for i, p in enumerate(d.get("points", []) or []):
        p = _block(p, f"orbit.points[{i}]", {"name", "beta", "f_ecl"})
        b = c.q(p["beta"], "angle", f"orbit.points[{i}].beta")
        f = p.get("f_ecl", "auto")
        if f == "auto":
            if oc is None:
                raise CaseError(_t("err.needs", field="f_ecl: auto", what="orbit.alt"))
            f = oc.eclipse_fraction(b, model)
        pts.append((str(p.get("name", f"point{i+1}")), b, float(f), _t("note.given")))
    return pts, summary


def build_battery(c: _Ctx, key: str = "battery") -> B.BatterySpec:
    d = _block({k: v for k, v in (c.raw.get(key) or {}).items() if k in BATT_KEYS},
               key, BATT_KEYS)
    if c.eosat1:
        from . import eosat1io
        b = eosat1io.battery(c.cfg)
    else:
        for k in ("capacity", "soc_0_v", "soc_100_v"):
            if k not in d:
                raise CaseError(_t("err.required", field=f"{key}.{k}"))
        b = B.BatterySpec(0.0, 0.0, 0.0)
    if "capacity" in d:
        b.capacity_j = c.q(d["capacity"], "energy", f"{key}.capacity")
    for k in ("soc_0_v", "soc_100_v"):
        if k in d:
            setattr(b, k, c.q(d[k], "voltage", f"{key}.{k}"))
    if "internal_r" in d:
        b.internal_r_ohm = c.q(d["internal_r"], "resistance", f"{key}.internal_r")
    for k in ("charge_efficiency", "discharge_efficiency", "cv_taper_start"):
        if k in d:
            setattr(b, k, c.q(d[k], "dimensionless", f"{key}.{k}"))
    if "max_charge" in d:
        b.max_charge_w = c.q(d["max_charge"], "power", f"{key}.max_charge")
    return b


def _expect(c: _Ctx, res: CaseResult) -> None:
    exp = c.raw.get("expect") or {}
    vals = res.data.get("values", {})
    for name, e in exp.items():
        e = _block(e, f"expect.{name}", {"value", "tol_abs", "tol_pct", "source"})
        if name not in vals:
            raise CaseError(_t("err.expect", name=name, have=sorted(vals)))
        got, want = float(vals[name]), float(e["value"])
        tol = float(e["tol_abs"]) if "tol_abs" in e else abs(want) * float(e.get("tol_pct", 0.5)) / 100
        res.checks.append(Check(_t("check.expect", name=name, src=e.get("source", _t("check.expect_default"))),
                                abs(got - want) <= tol, _t("det.tol", a=f"{got:.6g}", b=f"{want:g}", t=f"{tol:.3g}")))


def _lives(ls: A.LossStack) -> list[tuple[str, float]]:
    return [("BOL", ls.k_bol()), ("EOL", ls.k())]


# ------------------------------------------------------------------ array
ARRAY_KEYS = {"loss_stack", "geometry", "orbit", "tumbling"}


def run_array(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c = _open(path, "array", ARRAY_KEYS, eosat1_root)
    ls, prov = build_stack(c)
    geom = build_geometry(c)
    oc, od = build_orbit(c)
    pts, sweep = orbit_points(c, oc, od)
    res = CaseResult("array", c.raw.get("title", _t("title.array")), {})
    res.methods = {m: method_status(m) for m in ("k_stack", "orbit_average", "peak", "tumbling")}
    v = {}
    v["K_BOL_W_m2"], v["K_EOL_W_m2"] = ls.k_bol(), ls.k()
    v["temp_factor"], v["age_factor_EOL"] = ls.temp_factor(), ls.age_factor()
    v["wing_area_m2"], v["body_area_m2"] = geom.wing_area, geom.body_area
    stack_in = ls.to_dict()
    _row(res.rows, _t("row.k_bol"), v["K_BOL_W_m2"], "W/m2", stack_in,
         _t("chk.k_bol", tf=f"{ls.temp_factor():.4f}"))
    _row(res.rows, _t("row.k_eol", yr=f"{ls.life_years:g}", law=ls.age_law), v["K_EOL_W_m2"],
         "W/m2", stack_in, _t("chk.k_eol", a=f"{ls.age_factor():.4f}",
            b=f"{ls.age_factor(law='compounded' if ls.age_law == 'linear' else 'linear'):.4f}"))
    if sweep:
        for k in ("beta_abs_min_deg", "beta_abs_max_deg", "f_ecl_min", "f_ecl_max", "period_min",
                  "node_rate_deg_day", "eclipse_alt_km"):
            v[k] = sweep[k]
        v["eclipse_min_min"] = sweep["f_ecl_min"] * oc.period_s / 60
        v["eclipse_max_min"] = sweep["f_ecl_max"] * oc.period_s / 60
        res.data["year"] = {"beta_sign": sweep["beta_sign"], "node_rate": od.get("node_rate", "j2"),
                            "eclipse_model": od.get("eclipse_model", "cylindrical")}
        _row(res.rows, _t("row.beta_max"), v["beta_abs_max_deg"], "deg", {"orbit": repr(oc.__dict__)},
             _t("chk.beta", b=f"{v['beta_abs_min_deg']:.2f}", rate=od.get('node_rate', 'j2')))
        _row(res.rows, _t("row.f_max"), v["f_ecl_max"], "-", {"orbit": repr(oc.__dict__)},
             _t("chk.f", model=od.get('eclipse_model', 'cylindrical'), alt=f"{oc.alt_m/1e3:.1f}", f=f"{v['f_ecl_min']:.4f}"))
    table = []
    comps = {}
    for name, b, f, note in pts:
        for life, k in _lives(ls):
            closed = A.orbit_average(geom, k, b, f)
            num = A.orbit_average_numeric(geom, k, b, f)
            g, gn = A.total(closed), A.total(num)
            key = f"gen_{life}_{name}_W"
            v[key] = g
            comps[f"{life}_{name}"] = {kk: float(x) for kk, x in closed.items()}
            body = g - closed["wings"]
            table.append([name, f"{math.degrees(b):.2f}", f"{f:.4f}", life, f"{k:.1f}", f"{g:.2f}",
                          f"{closed['wings']:.2f}", f"{body:.2f}", f"{gn:.3f}", note])
            _row(res.rows, _t("row.gen", life=life, name=name, b=f"{math.degrees(b):.2f}", f=f"{f:.4f}"),
                 g, "W", {"stack": stack_in, "beta": b, "f": f, "geom": repr(geom)},
                 _t("chk.quad", g=f"{gn:.4f}"))
        if geom.wing_law != "fixed":
            v[f"sunlit_avg_EOL_{name}_W"] = A.sunlit_average(geom, ls.k(), b, f)
    res.data["components"] = comps
    res.tables.append(("generation", _t("hdr.generation").split("|"), table))
    pk, phi = A.peak(geom, ls.k_bol(), 0.0)
    v["peak_BOL_beta0_W"], v["peak_phi_deg"] = pk, math.degrees(phi)
    v["wings_BOL_normal_W"] = ls.k_bol() * geom.wing_area
    _row(res.rows, _t("row.peak"), pk, "W", {"stack": stack_in, "geom": repr(geom)},
         _t("chk.peak", phi=f"{abs(math.degrees(phi)):.1f}"))
    tum = c.raw.get("tumbling", True)
    if tum and pts:
        for name, b, f, _ in pts:
            v[f"tumbling_body_BOL_{name}_W"] = A.tumbling_average(geom.body_area, ls.k_bol(), f)
            v[f"tumbling_body_BOL_{name}_sim_law_W"] = A.tumbling_average(geom.body_area, ls.k_bol(), f,
                                                                          abs(math.cos(b)))
    res.data["values"] = v
    res.data["loss_stack"] = stack_in
    res.data["provenance"] = prov
    _expect(c, res)
    return res


# ------------------------------------------------------------------ balance
BAL_KEYS = ARRAY_KEYS | {"loads", "battery", "life", "simulate", "checks"}


def _loads(c: _Ctx) -> dict:
    d = _block(c.raw.get("loads"), "loads", {"orbit_average", "eclipse", "sunlit"})
    if "orbit_average" not in d:
        raise CaseError(_t("err.required", field="loads.orbit_average"))
    p = c.q(d["orbit_average"], "power", "loads.orbit_average")
    return {"orbit_average": p,
            "eclipse": c.q(d["eclipse"], "power", "loads.eclipse") if "eclipse" in d else p,
            "sunlit": c.q(d["sunlit"], "power", "loads.sunlit") if "sunlit" in d else None}


def run_balance(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c = _open(path, "balance", BAL_KEYS, eosat1_root)
    ls, prov = build_stack(c)
    geom = build_geometry(c)
    oc, od = build_orbit(c)
    if oc is None:
        raise CaseError(_t("err.needs", field="balance", what="orbit.alt / source: eosat1"))
    pts, sweep = orbit_points(c, oc, {**od, "cases": od.get("cases", ["worst_beta", "max_eclipse"])})
    sw: G.Sweep = sweep["sweep"]
    loads = _loads(c)
    bat = build_battery(c)
    batt_raw = _block(c.raw.get("battery"), "battery", BATT_KEYS | {"soc_start"})
    soc_start = c.q(batt_raw.get("soc_start", 1.0), "dimensionless", "battery.soc_start")
    life = _block(c.raw.get("life"), "life", {"chemistry", "mission", "fade", "eclipses_per_orbit"})
    chem = life.get("chemistry", "NMC")
    mission_yr = (c.q(life["mission"], "time", "life.mission") / YEAR_S) if "mission" in life else ls.life_years
    fade = c.q(life.get("fade", 0.0), "dimensionless", "life.fade")
    chk = _block(c.raw.get("checks"), "checks", {"min_margin_ratio", "max_dod", "min_cycle_life_ratio",
                                                  "min_soc", "min_voltage", "min_gsfc_margin"})
    res = CaseResult("balance", c.raw.get("title", _t("title.balance")), {})
    res.methods = {m: method_status(m) for m in ("k_stack", "orbit_average", "soc_stepping", "cycle_life")}
    eta_ecl = bat.charge_efficiency * bat.discharge_efficiency
    T = oc.period_s
    k_eol = ls.k()
    v: dict[str, float] = {"period_min": T / 60, "K_EOL_W_m2": k_eol, "load_W": loads["orbit_average"],
                           "eclipse_load_W": loads["eclipse"]}
    # year table
    days = []
    for i in range(sw.days.size):
        b, f = float(sw.beta_rad[i]), float(sw.f_ecl[i])
        g = A.total(A.orbit_average(geom, k_eol, b, f))
        e_ecl = loads["eclipse"] * f * T / bat.discharge_efficiency
        days.append({"day": float(sw.days[i]), "beta_deg": math.degrees(b), "f_ecl": f, "gen_W": g,
                     "margin_W": g - loads["orbit_average"], "ratio": g / loads["orbit_average"],
                     "e_ecl_Wh": e_ecl / 3600, "dod": e_ecl / bat.capacity_j})
    gens = np.array([d["gen_W"] for d in days])
    dods = np.array([d["dod"] for d in days])
    i_min = int(np.argmin(gens))
    v["gen_EOL_min_W"] = float(gens.min())
    v["gen_EOL_min_day"] = days[i_min]["day"]
    v["margin_ratio_min"] = float(gens.min() / loads["orbit_average"])
    v["margin_Wh_orbit_min"] = float((gens.min() - loads["orbit_average"]) * T / 3600)
    v["gsfc_margin_min"] = float((gens.min() - loads["orbit_average"]) / gens.min())
    v["dod_max"] = float(dods.max())
    v["dod_max_faded"] = float(dods.max() / (1 - fade))
    v["eclipse_energy_max_Wh"] = float(max(d["e_ecl_Wh"] for d in days))
    cyc = S.cycles_per_year(T, float(life.get("eclipses_per_orbit", 1.0)))
    need = cyc * mission_yr
    v["cycles_per_year"], v["cycles_required"] = cyc, need
    v["cycle_life_at_dod"] = S.cycle_life(v["dod_max_faded"], chem)
    v["cycle_life_ratio"] = v["cycle_life_at_dod"] / need
    v["dod_allowed"] = S.dod_allowed(need, chem)
    v["ocv_eclipse_end_from_taper_V"] = B.ocv_after_discharge(bat, bat.cv_taper_start, loads["eclipse"],
                                                              sw.f_ecl.max() * T)
    # sizing cases: generation, margin, area for margin, SoC by time stepping
    sim = _block(c.raw.get("simulate"), "simulate", {"dt", "max_orbits"})
    dt = c.q(sim.get("dt", "10 s"), "time", "simulate.dt")
    table = []
    for name, b, f, note in pts:
        g = A.total(A.orbit_average(geom, k_eol, b, f))
        v[f"gen_EOL_{name}_W"] = g
        v[f"margin_W_{name}"] = g - loads["orbit_average"]
        v[f"margin_Wh_orbit_{name}"] = (g - loads["orbit_average"]) * T / 3600
        v[f"gsfc_margin_{name}"] = (g - loads["orbit_average"]) / g
        v[f"dod_{name}"] = B.eclipse_dod(loads["eclipse"], f * T, bat)
        wa = S.wing_area_required(loads["orbit_average"], geom, k_eol, b, f, eta_ecl)
        v[f"wing_area_required_{name}_m2"] = wa["wing_area_m2"]
        t, p_gen = A.profile(geom, k_eol, b, f, T, dt)
        lit = np.abs(((2 * math.pi * t / T + math.pi) % (2 * math.pi)) - math.pi) < math.pi * (1 - f)
        load_t = np.where(lit, loads["sunlit"] if loads["sunlit"] is not None else loads["orbit_average"],
                          loads["eclipse"])
        tr, n_orb = B.periodic(bat, p_gen - load_t, dt, soc_start, int(sim.get("max_orbits", 200)))
        sw_ = B.orbit_swing(tr)
        v[f"soc_min_{name}"] = sw_["soc_min"]
        v[f"v_min_{name}_V"] = sw_["v_min"]
        v[f"soc_swing_{name}"] = sw_["dod"]
        table.append([name, f"{math.degrees(b):.2f}", f"{f:.4f}", f"{g:.2f}", f"{g/loads['orbit_average']:.3f}",
                      f"{(g-loads['orbit_average'])*T/3600:.2f}", f"{100*v[f'dod_{name}']:.2f}",
                      f"{100*sw_['soc_min']:.2f}", f"{sw_['v_min']:.2f}", f"{wa['wing_area_m2']:.4f}", note])
        _row(res.rows, _t("row.margin", name=name), v[f"margin_Wh_orbit_{name}"], "Wh",
             {"gen": g, "load": loads, "T": T}, _t("chk.margin", g=f"{g:.2f}", l=f"{loads['orbit_average']:.2f}", T=f"{T/60:.2f}"))
        _row(res.rows, _t("row.dod", name=name), 100 * v[f"dod_{name}"], "%",
             {"load": loads["eclipse"], "t": f * T, "E": bat.capacity_j},
             _t("chk.dod", s=f"{100*sw_['dod']:.2f}", n=n_orb))
        _row(res.rows, _t("row.socmin", name=name), 100 * sw_["soc_min"], "%",
             {"bat": bat.to_dict(), "gen": float(p_gen.mean()), "load": loads}, _t("chk.socmin"))
    res.tables.append(("sizing cases", _t("hdr.sizing_cases").split("|"), table))
    res.tables.append(("year", _t("hdr.qv").split("|"), [
        [_t("year.gen_min"), _t("year.day", g=f"{v['gen_EOL_min_W']:.2f}", d=f"{v['gen_EOL_min_day']:g}")],
        [_t("year.ratio"), f"{v['margin_ratio_min']:.3f}"],
        [_t("year.gsfc"), f"{100*v['gsfc_margin_min']:.1f} %"],
        [_t("year.dod"), f"{100*v['dod_max']:.2f} % ({100*v['dod_max_faded']:.2f} %)"],
        [_t("year.cycles", yr=f"{mission_yr:g}"), f"{cyc:.0f} / {need:.0f}"],
        [_t("year.life", chem=chem), f"{v['cycle_life_at_dod']:.0f} / {v['cycle_life_ratio']:.2f}"],
        [_t("year.dod_allowed", chem=chem), f"{100*v['dod_allowed']:.2f} %"],
        [_t("year.ocv"), f"{v['ocv_eclipse_end_from_taper_V']:.2f} V"]]))
    _row(res.rows, _t("row.cyclelife", chem=chem), v["cycle_life_at_dod"], "cycles",
         {"dod": v["dod_max_faded"], "chem": chem}, _t("chk.cyclelife", n=f"{need:.0f}", r=f"{v['cycle_life_ratio']:.2f}"),
         kind="estimated", basis=S.CYCLE_LIFE_SOURCE)
    _row(res.rows, _t("row.cycles_yr"), cyc, "1/yr", {"T": T}, _t("chk.cycles_yr"))
    if "min_margin_ratio" in chk:
        lim = float(chk["min_margin_ratio"])
        res.checks.append(Check(_t("check.ratio"), v["margin_ratio_min"] >= lim,
                                _t("det.min_vs", a=f"{v['margin_ratio_min']:.3f}", b=lim)))
    if "min_gsfc_margin" in chk:
        lim = float(chk["min_gsfc_margin"])
        res.checks.append(Check(_t("check.gsfc"), v["gsfc_margin_min"] >= lim,
                                _t("det.min_vs", a=f"{100*v['gsfc_margin_min']:.1f} %", b=f"{100*lim:.0f} %")))
    if "max_dod" in chk:
        lim = float(chk["max_dod"])
        res.checks.append(Check(_t("check.dod"), v["dod_max_faded"] <= lim,
                                _t("det.vs", a=f"{100*v['dod_max_faded']:.2f} %", b=f"{100*lim:.0f} %")))
    if "min_cycle_life_ratio" in chk:
        lim = float(chk["min_cycle_life_ratio"])
        res.checks.append(Check(_t("check.cyclelife", chem=chem), v["cycle_life_ratio"] >= lim,
                                _t("det.cyclelife", a=f"{v['cycle_life_ratio']:.2f}", b=lim)))
    for key, nm, lim_key, fmt in (("soc_min", _t("check.socmin"), "min_soc", "{:.3f}"),
                                  ("v_min", _t("check.vmin"), "min_voltage", "{:.2f}")):
        if lim_key in chk:
            lim = c.q(chk[lim_key], "dimensionless" if lim_key == "min_soc" else "voltage", f"checks.{lim_key}")
            worst = min(v[f"{key}_{n}" + ("_V" if key == "v_min" else "")] for n, *_ in pts)
            res.checks.append(Check(nm, worst >= lim, _t("det.vs", a=fmt.format(worst), b=fmt.format(lim))))
    res.data["values"] = v
    res.data["year_table"] = days
    res.data["battery"] = bat.to_dict()
    res.data["provenance"] = prov
    _expect(c, res)
    return res


# ------------------------------------------------------------------ sizing
SIZ_KEYS = ARRAY_KEYS | {"d1_chain", "wing", "battery_sizing", "battery", "checks"}
D1_KEYS = {"p_sun", "p_ecl", "t_sun", "t_ecl", "eta_sun", "eta_ecl", "annual_degradation", "life",
           "temp_coeff_per_k", "cell_temp", "temp_ref", "eta_cell", "theta", "f_pack", "f_cover",
           "age_law", "solar_constant"}


def run_sizing(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c = _open(path, "sizing", SIZ_KEYS, eosat1_root)
    res = CaseResult("sizing", c.raw.get("title", _t("title.sizing")), {})
    v: dict[str, float] = {}
    meths = []
    if "d1_chain" in c.raw:
        meths.append("array_sizing")
        d = _block(c.raw["d1_chain"], "d1_chain", D1_KEYS)
        q = lambda k, dim: c.q(d[k], dim, f"d1_chain.{k}")
        r = S.d1_chain(q("p_sun", "power"), q("p_ecl", "power"), q("t_sun", "time"), q("t_ecl", "time"),
                       q("eta_sun", "dimensionless"), q("eta_ecl", "dimensionless"),
                       q("annual_degradation", "dimensionless"), q("life", "time") / YEAR_S,
                       q("temp_coeff_per_k", "dimensionless"), q("cell_temp", "temperature"),
                       q("temp_ref", "temperature"), q("eta_cell", "dimensionless"), q("theta", "angle"),
                       q("f_pack", "dimensionless"), q("f_cover", "dimensionless"),
                       c.q(d.get("solar_constant", "1361 W/m2"), "irradiance", "d1_chain.solar_constant"),
                       d.get("age_law", "compounded"))
        v.update({"d1_p_eol_W": r.p_eol_w, "d1_p_bol_W": r.p_bol_w, "d1_area_m2": r.area_m2,
                  "d1_L_d": r.l_d, "d1_L_T": r.l_t})
        res.tables.append(("D1 chain", _t("hdr.step").split("|"), [["P_SA,EOL (W)", f"{r.p_eol_w:.3f}"],
                           [_t("d1.ecl"), f"{r.ecl_term_w:.3f}"], ["L_d", f"{r.l_d:.4f}"],
                           ["L_T", f"{r.l_t:.4f}"], ["P_SA,BOL (W)", f"{r.p_bol_w:.3f}"],
                           [_t("d1.area"), f"{r.area_m2:.5f}"]]))
        _row(res.rows, _t("row.d1_eol"), r.p_eol_w, "W", d, _t("chk.d1_eol", x=f"{r.ecl_term_w:.3f}"))
        _row(res.rows, _t("row.d1_bol"), r.p_bol_w, "W", d, f"L_d {r.l_d:.4f} x L_T {r.l_t:.4f}")
        _row(res.rows, _t("row.d1_area"), r.area_m2, "m2", d,
             _t("chk.d1_area", x=f"{r.p_bol_w / r.area_m2:.2f}"))
    pts = []
    if "wing" in c.raw or "battery_sizing" in c.raw:
        ls, _ = build_stack(c)
        geom = build_geometry(c)
        oc, od = build_orbit(c)
        pts, sweep = orbit_points(c, oc, od)
    if "wing" in c.raw:
        meths.append("wing_sizing")
        w = _block(c.raw["wing"], "wing", {"loads", "eta_ecl", "margin"})
        eta = c.q(w.get("eta_ecl", 1.0), "dimensionless", "wing.eta_ecl") if "eta_ecl" in w else None
        if eta is None:
            bat = build_battery(c)
            eta = bat.charge_efficiency * bat.discharge_efficiency
        margin = c.q(w.get("margin", 0.0), "dimensionless", "wing.margin")
        tab = []
        k = ls.k()
        for lname, lraw in (w.get("loads") or {}).items():
            p = c.q(lraw, "power", f"wing.loads.{lname}")
            for name, b, f, note in pts:
                r = S.wing_area_required(p, geom, k, b, f, eta, margin)
                v[f"wing_area_{name}_{lname}_m2"] = r["wing_area_m2"]
                v[f"configured_ratio_{name}_{lname}"] = r["configured_ratio"]
                tab.append([lname, f"{p:.2f}", name, f"{r['p_sa_sun_w']:.2f}", f"{r['body_sun_avg_w']:.2f}",
                            f"{r['wing_area_m2']:.4f}", f"{r['configured_ratio']:.3f}"])
                _row(res.rows, _t("row.wing", l=lname, p=f"{p:.1f}", name=name), r["wing_area_m2"], "m2",
                     {"p": p, "b": b, "f": f, "k": k, "eta": eta, "m": margin},
                     _t("chk.wing", a=f"{r['wing_area_forward_m2']:.5f}"))
        for name, b, f, note in pts:
            v[f"max_load_{name}_W"] = S.max_load_for_area(geom, k, b, f, eta)
        res.tables.append(("wing sizing", _t("hdr.wing").split("|"), tab))
    if "battery_sizing" in c.raw:
        meths += ["battery_sizing", "cycle_life"]
        bs = _block(c.raw["battery_sizing"], "battery_sizing", {"cases", "chemistry", "mission"})
        chem = bs.get("chemistry", "NMC")
        T = oc.period_s if oc else None
        f_max = max((f for _, _, f, _ in pts), default=None)
        mission = c.q(bs.get("mission", f"{ls.life_years} yr"), "time", "battery_sizing.mission") / YEAR_S
        need = S.cycles_per_year(T) * mission if T else None
        tab = []
        for i, cs in enumerate(bs.get("cases", []) or []):
            cs = _block(cs, f"battery_sizing.cases[{i}]", {"name", "p_ecl", "t_ecl", "dod", "eta_dis", "fade"})
            nm = cs.get("name", f"case{i+1}")
            p = c.q(cs["p_ecl"], "power", f"{nm}.p_ecl")
            t = (f_max * T if cs.get("t_ecl", "max_eclipse") == "max_eclipse"
                 else c.q(cs["t_ecl"], "time", f"{nm}.t_ecl"))
            dod_raw = cs.get("dod", "cycle_life")
            dod = S.dod_allowed(need, chem) if dod_raw == "cycle_life" else c.q(dod_raw, "dimensionless", f"{nm}.dod")
            fade = c.q(cs.get("fade", 0.0), "dimensionless", f"{nm}.fade")
            eta = c.q(cs.get("eta_dis", 1.0), "dimensionless", f"{nm}.eta_dis")
            e = S.battery_energy(p, t, dod, eta) / (1 - fade)
            v[f"battery_{nm}_Wh"] = e / 3600
            tab.append([nm, f"{p:.2f}", f"{t/60:.2f}", f"{100*dod:.2f}", f"{fade:g}", f"{e/3600:.2f}"])
            _row(res.rows, _t("row.batt", nm=nm), e / 3600, "Wh", cs,
                 f"P t / (DoD eta (1 - fade)) = {p:.2f} x {t/3600:.4f} h / ({dod:.4f} x {eta:g} x {1-fade:g})",
                 kind="estimated" if dod_raw == "cycle_life" else "calculated",
                 basis=S.CYCLE_LIFE_SOURCE if dod_raw == "cycle_life" else "")
        if need:
            v["cycles_required"] = need
            v[f"dod_allowed_{chem}"] = S.dod_allowed(need, chem)
        res.tables.append(("battery sizing", _t("hdr.batt").split("|"), tab))
    res.methods = {m: method_status(m) for m in meths}
    chk = _block(c.raw.get("checks"), "checks", {"min_configured_ratio"})
    if "min_configured_ratio" in chk:
        ratios = {k: x for k, x in v.items() if k.startswith("configured_ratio_")}
        worst = min(ratios.values()) if ratios else math.inf
        res.checks.append(Check(_t("check.configured"), worst >= float(chk["min_configured_ratio"]),
                                _t("det.vs", a=f"{worst:.3f}", b=chk['min_configured_ratio'])))
    res.data["values"] = v
    _expect(c, res)
    return res


# ------------------------------------------------------------------ battery
BATTERY_KEYS = ARRAY_KEYS | {"battery", "profile", "checks"}


def run_battery(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c = _open(path, "battery", BATTERY_KEYS, eosat1_root)
    bat = build_battery(c)
    braw = _block(c.raw.get("battery"), "battery", BATT_KEYS | {"soc_start"})
    soc0 = c.q(braw.get("soc_start", 1.0), "dimensionless", "battery.soc_start")
    pr = _block(c.raw.get("profile"), "profile", {"segments", "repeat", "dt", "periodic", "array"})
    dt = c.q(pr.get("dt", "10 s"), "time", "profile.dt")
    res = CaseResult("battery", c.raw.get("title", _t("title.battery")), {})
    res.methods = {"soc_stepping": method_status("soc_stepping")}
    if "segments" in pr:
        p, dts = [], []
        for i, s in enumerate(pr["segments"]):
            s = _block(s, f"profile.segments[{i}]", {"duration", "power", "name"})
            dur = c.q(s["duration"], "time", f"segments[{i}].duration")
            n, rem = int(dur // dt), dur - int(dur // dt) * dt
            pw = c.q(s["power"], "power", f"segments[{i}].power")
            p += [pw] * n
            dts += [dt] * n
            if rem > 1e-9 * dt:                 # partial last step keeps the segment energy exact
                p.append(pw)
                dts.append(rem)
        p, dt = np.array(p), np.array(dts)
        label = _t("prof.segments")
    elif "array" in pr:
        ar = _block(pr["array"], "profile.array", {"case", "life", "load", "eclipse_load"})
        ls, _ = build_stack(c)
        geom = build_geometry(c)
        oc, od = build_orbit(c)
        pts, _ = orbit_points(c, oc, {**od, "cases": [ar.get("case", "worst_beta")]})
        name, b, f, _n = pts[0]
        k = ls.k() if ar.get("life", "EOL") == "EOL" else ls.k_bol()
        t, gen = A.profile(geom, k, b, f, oc.period_s, dt)
        lit = gen > 0
        load = c.q(ar["load"], "power", "profile.array.load")
        el = c.q(ar.get("eclipse_load", ar["load"]), "power", "profile.array.eclipse_load")
        p = gen - np.where(lit, load, el)
        label = f"array {name} {ar.get('life', 'EOL')}"
    else:
        raise CaseError(_t("err.needs", field="profile", what="segments / array"))
    if pr.get("periodic", False):
        tr, n = B.periodic(bat, p, dt, soc0)
        label += _t("prof.periodic", n=n)
    else:
        rep = int(pr.get("repeat", 1))
        tr = B.simulate(bat, np.tile(p, rep), np.tile(np.broadcast_to(dt, p.shape), rep), soc0)
    sw = B.orbit_swing(tr)
    e_out = -float(np.sum(np.minimum(p, 0.0) * dt)) / bat.discharge_efficiency
    v = {"soc_min": sw["soc_min"], "soc_max": sw["soc_max"], "soc_end": float(tr.soc[-1]),
         "v_min_V": sw["v_min"], "v_max_V": sw["v_max"], "swing": sw["dod"],
         "discharge_energy_per_profile_Wh": e_out / 3600}
    res.data["values"] = v
    res.data["trace"] = {"t_s": tr.t_s[:: max(1, tr.t_s.size // 500)].tolist(),
                         "soc": tr.soc[:: max(1, tr.t_s.size // 500)].tolist()}
    res.tables.append(("battery", _t("hdr.qv").split("|"), [[_t("bt.profile"), label], [_t("bt.socmin"), f"{100*sw['soc_min']:.3f}"],
                       [_t("bt.socmax"), f"{100*sw['soc_max']:.3f}"], ["V min", f"{sw['v_min']:.3f}"],
                       ["V max", f"{sw['v_max']:.3f}"]]))
    _row(res.rows, _t("check.socmin"), 100 * sw["soc_min"], "%", {"bat": bat.to_dict(), "p": p.tolist()[:50]},
         _t("chk.discharge", e=f"{e_out/3600:.3f}", p=f"{100*e_out/bat.capacity_j:.3f}"))
    chk = _block(c.raw.get("checks"), "checks", {"min_soc", "min_voltage"})
    if "min_soc" in chk:
        lim = c.q(chk["min_soc"], "dimensionless", "checks.min_soc")
        res.checks.append(Check(_t("check.socmin"), sw["soc_min"] >= lim, _t("det.vs", a=f"{sw['soc_min']:.4f}", b=lim)))
    if "min_voltage" in chk:
        lim = c.q(chk["min_voltage"], "voltage", "checks.min_voltage")
        res.checks.append(Check(_t("check.vmin"), sw["v_min"] >= lim, _t("det.vs", a=f"{sw['v_min']:.3f} V", b=f"{lim} V")))
    _expect(c, res)
    return res


# ------------------------------------------------------------------ radiation
RAD_KEYS = {"loss_stack", "alt", "inc", "years", "front", "rear", "solar", "params", "cells", "floor",
            "fluence", "interpolation"}


def run_radiation(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c = _open(path, "radiation", RAD_KEYS, eosat1_root)
    d = c.raw
    res = CaseResult("radiation", d.get("title", _t("title.radiation")), {})
    res.methods = {m: method_status(m) for m in ("fluence_tables", "remaining_factor")}
    if c.eosat1:
        alt = c.q(d.get("alt", {"eosat1": "orbit.yaml:altitude_km"}), "length", "alt")
        inc = c.q(d.get("inc", {"eosat1": "orbit.yaml:inclination_deg"}), "angle", "inc")
    else:
        alt, inc = c.q(d["alt"], "length", "alt"), c.q(d["inc"], "angle", "inc")
    ls = None
    if c.eosat1 or "loss_stack" in d:
        ls, _ = build_stack(c)
    years = (c.q(d["years"], "time", "years") / YEAR_S) if "years" in d else (ls.life_years if ls else None)
    if years is None:
        raise CaseError(_t("err.required", field="years"))
    fr = _block(d.get("front"), "front", {"thickness", "density"})
    rr = _block(d.get("rear"), "rear", {"thickness", "density"}) if d.get("rear") else None
    t_f = R.equivalent_thickness_cm(c.q(fr["thickness"], "length", "front.thickness"),
                                    c.q(fr.get("density", "2200 kg/m3"), "density", "front.density") / 1000)
    t_r = (R.equivalent_thickness_cm(c.q(rr["thickness"], "length", "rear.thickness"),
                                     c.q(rr.get("density", "2200 kg/m3"), "density", "rear.density") / 1000)
           if rr else None)
    mode = d.get("interpolation", "loglog")
    solar = d.get("solar", "e_max")
    floor = bool(d.get("floor", True))
    given = _block(d.get("fluence"), "fluence", {"pmax", "voc", "isc"})
    v = {"front_equiv_fused_silica_um": t_f * 1e4, "years": years}
    if t_r is not None:
        v["rear_equiv_fused_silica_mm"] = t_r * 10
    tab = []
    phis = {}
    for prm in d.get("params", ["pmax", "voc", "isc"]):
        if prm in given:
            phi = float(given[prm])
            src = _t("rad.given")
        else:
            mf = R.mission_fluence(t_f, alt, inc, years, prm, solar, t_r, mode)
            phi = mf["total"]
            src = _t("rad.tables", e=f"{mf['electrons_front']:.3g}", p=f"{mf['protons_front']:.3g}")
        phis[prm] = phi
        v[f"fluence_{prm}"] = phi
        _row(res.rows, _t("row.fluence", yr=f"{years:g}", prm=prm), phi, "e/cm2",
             {"alt": alt, "inc": inc, "t_f": t_f, "t_r": t_r, "solar": solar, "mode": mode}, src)
        for cell in d.get("cells", ["ASEC", "Spectrolab"]):
            rf = R.remaining_factor({"pmax": "Pmax", "voc": "Voc", "isc": "Isc"}[prm], phi, cell, floor)
            v[f"RF_{prm}_{cell}"] = rf
            tab.append([prm, f"{phi:.4g}", cell, f"{rf:.5f}", src])
            _row(res.rows, _t("row.rf", prm=prm, cell=cell), rf, "-", {"phi": phi, "cell": cell, "floor": floor},
                 _t("chk.rf") + (_t("chk.rf_floor") if floor and phi < 1e13 else ""),
                 kind="estimated", basis=_t("basis.rf"))
    if ls is not None and "pmax" in phis:
        cell = d.get("cells", ["ASEC"])[0]
        rf = v[f"RF_pmax_{cell}"]
        v["K_EOL_radiation_only_W_m2"] = ls.k_bol() * rf
        v["config_age_factor"] = ls.age_factor()
        v["nonradiation_allowance"] = ls.age_factor() / rf
    res.tables.append(("radiation", _t("hdr.rad").split("|"), tab))
    res.data["values"] = v
    _expect(c, res)
    return res


RUNNERS = {"array": run_array, "balance": run_balance, "sizing": run_sizing, "battery": run_battery,
           "radiation": run_radiation}


def run_case(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    schema = str((doc or {}).get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.powerbal.{kind}/"):
            return fn(path, eosat1_root, lang)
    raise CaseError(_t("err.schema", path=path, schema=repr(schema)))
