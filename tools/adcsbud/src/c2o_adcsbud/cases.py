"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.adcsbud.disturbances/1`` worst-case torques, momentum bounds, density cases
* ``c2o.adcsbud.momentum/1``     torques along the orbit and wheel momentum build-up
* ``c2o.adcsbud.actuators/1``    wheel envelopes, desaturation trigger and interval,
                                 magnetorquer authority, slews, thrust misalignment
* ``c2o.adcsbud.pointing/1``     ECSS-E-ST-60-10C error budgets and stability helpers

Scalars are strings with units (``"513 km"``, ``"2 mN m"``, ``"5500 rpm"``,
``"31.2 uT"``) or ``{eosat1: <ref>}``. Matrices and vectors are bare numbers under
keys that name their unit (``inertia_kgm2``, ``residual_dipole_am2``). A few pure
numbers stay bare: ``cd``, ``cr``, fractions, counts, confidence levels.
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
from ._core import casefile, i18n, numbers, units
from . import env, mtq, pointing, profile, slew, torques, wheels

ARCSEC = math.pi / 180 / 3600
i18n.register(Path(__file__).resolve().parent / "i18n")
_LANG: list[str | None] = [None]


def _t(key: str, **kw) -> str:
    """User-facing text in the language of the current run (``--lang``)."""
    return i18n.t("adcsbud." + key, _LANG[0], **kw)
METHODS_ESTIMATE = {"gravity_gradient", "momentum", "wheels", "slew", "stability"}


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
    status: dict[str, str] = field(default_factory=dict)
    series: dict = field(default_factory=dict, repr=False)   # arrays for figures (not serialised)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed, "method_status": self.status,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data}


# ------------------------------------------------------------------ references and quantities
@dataclass
class Ref:
    """A resolved EOSAT-1 value (SI) with its provenance."""
    v: Any
    source: str


#: key suffixes c2o_core.eosat1 returns unconverted; converted here (see README)
_LOCAL_SUFFIX = {"_rpm": 2 * math.pi / 60, "_arcsec": ARCSEC, "_dps": math.pi / 180,
                 "_nm": 1.0, "_nms": 1.0, "_per_s": 1.0}


class _Resolver:
    """Wraps an Eosat1Config so that casefile.load_case keeps Ref objects."""

    def __init__(self, cfg):
        self.cfg = cfg

    def resolve(self, ref: str):
        val = self.cfg.resolve(ref)
        v = val.v
        leaf = ref.split(".")[-1].split(":")[-1].lower()
        if not val.unit:
            for suf, f in sorted(_LOCAL_SUFFIX.items(), key=lambda kv: -len(kv[0])):
                if leaf.endswith(suf):
                    v = _scale(val.raw, f)
                    break
        if leaf.endswith("_per_s"):       # c2o_core reads "_s" as seconds; the value is unchanged
            v = val.raw

        class _V:  # what casefile expects: .v and .source
            pass
        out = _V()
        out.v = Ref(v, str(val.source))
        out.source = val.source
        return out


def _scale(x, f):
    if isinstance(x, list):
        return [_scale(e, f) for e in x]
    return float(x) * f


def _has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(_has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_ref(v) for v in x)
    return False


def _load(path, schema: str, allowed: set[str], eosat1_root=None) -> tuple[dict, Path]:
    path = Path(path)
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    res = None
    if _has_ref(raw):
        from c2o_core import eosat1
        res = _Resolver(eosat1.load(eosat1_root) if eosat1_root else eosat1.load())
    try:
        doc = casefile.load_case(path, schema, allowed | {"title", "note"}, eosat1=res)
    except casefile.CaseError as exc:
        raise CaseError(str(exc)) from None
    doc["_cfg"] = res.cfg if res else None
    return doc, path.parent


_FIELD = {"T": 1.0, "mT": 1e-3, "uT": 1e-6, "µT": 1e-6, "nT": 1e-9}


def q(x, dim: str, key: str) -> float:
    """A scalar quantity in SI: string with units, a resolved EOSAT-1 reference, or a pure number."""
    if isinstance(x, Ref):
        return float(x.v)
    if isinstance(x, bool) or x is None:
        raise CaseError(f"{key}: missing or invalid value")
    if isinstance(x, (int, float)):
        if dim == "dimensionless":
            return float(x)
        raise CaseError(f"{key}: give a unit (for example \"{x} ...\"); bare numbers are only for "
                        "dimensionless keys")
    s = str(x).strip()
    if dim == "magnetic_field":
        num, _, unit = s.partition(" ")
        if unit not in _FIELD:
            raise CaseError(f"{key}: field unit must be one of {sorted(_FIELD)}")
        return float(num) * _FIELD[unit]
    if s.endswith("rpm") and dim == "angular_rate":
        return float(s[:-3]) * 2 * math.pi / 60
    try:
        return units.parse(s, dim)
    except Exception as exc:  # unit errors carry the key
        raise CaseError(f"{key}: {exc}") from None


def arr(x, key: str, shape=None) -> np.ndarray:
    a = np.asarray(x.v if isinstance(x, Ref) else x, float)
    if shape and a.shape != shape:
        raise CaseError(f"{key}: expected shape {shape}, got {a.shape}")
    return a


def _keys(d: dict, allowed: set[str], where: str) -> None:
    unknown = set(d or {}) - allowed
    if unknown:
        raise CaseError(f"{where}: unknown keys {sorted(unknown)}")


def _row(res: CaseResult, label, value, unit, inputs, check, kind="calculated", basis=""):
    res.rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                      inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind,
                                      basis=basis))


def _period(orb: dict, r: float, cfg) -> tuple[float, str]:
    if "period" in orb:
        return q(orb["period"], "time", "orbit.period"), "case file"
    if "mean_motion_rev_day" in orb:
        mm = orb["mean_motion_rev_day"]
        mm = float(mm.v if isinstance(mm, Ref) else mm)
        return env.period_from_mean_motion(mm), f"TLE mean motion {mm} rev/day"
    if orb.get("tle") == "eosat1" and cfg is not None:
        mm = cfg.orbit.mean_motion_rev_day
        return env.period_from_mean_motion(mm), f"EOSAT-1 TLE mean motion {mm} rev/day"
    return env.orbital_period(r), "circular orbit 2 pi sqrt(r^3/mu)"


def _status(res: CaseResult, method: str):
    res.status[method] = "engineering estimate" if method in METHODS_ESTIMATE else "benchmarked"


# ------------------------------------------------------------------ disturbances
DIST_KEYS = {"orbit", "inertia_kgm2", "aero", "srp", "magnetic", "checks"}


def run_disturbances(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c, _ = _load(path, "c2o.adcsbud.disturbances/1", DIST_KEYS, eosat1_root)
    cfg = c["_cfg"]
    orb, aero, srp, mag = c["orbit"], c["aero"], c["srp"], c["magnetic"]
    _keys(orb, {"altitude", "r_earth", "period", "mean_motion_rev_day", "tle"}, "orbit")
    _keys(aero, {"rho", "cd", "area", "cp_offset", "density_cases"}, "aero")
    _keys(srp, {"area", "cr", "q", "cp_offset", "flux", "incidence"}, "srp")
    _keys(mag, {"residual_dipole_am2", "b0", "r_ref", "field_model", "latitude"}, "magnetic")
    alt = q(orb["altitude"], "length", "orbit.altitude")
    r_e = q(orb["r_earth"], "length", "orbit.r_earth") if "r_earth" in orb else env.R_E
    r = r_e + alt
    P, p_src = _period(orb, r, cfg)
    I = arr(c["inertia_kgm2"], "inertia_kgm2")
    rho = q(aero["rho"], "density", "aero.rho")
    cd = q(aero["cd"], "dimensionless", "aero.cd")
    a_area = q(aero["area"], "area", "aero.area")
    a_arm = q(aero["cp_offset"], "length", "aero.cp_offset")
    s_area = q(srp["area"], "area", "srp.area")
    s_arm = q(srp["cp_offset"], "length", "srp.cp_offset")
    cr = q(srp["cr"], "dimensionless", "srp.cr") if "cr" in srp else 1.0 + q(srp["q"], "dimensionless", "srp.q")
    flux = q(srp["flux"], "irradiance", "srp.flux") if "flux" in srp else env.S_1AU
    inc = q(srp["incidence"], "angle", "srp.incidence") if "incidence" in srp else 0.0
    dip = arr(mag["residual_dipole_am2"], "magnetic.residual_dipole_am2")
    if "b0" in mag:
        b0 = q(mag["b0"], "magnetic_field", "magnetic.b0")
        r_ref = q(mag["r_ref"], "length", "magnetic.r_ref") if "r_ref" in mag else env.R_E
    else:
        fm = env.field_model(mag.get("field_model", "sim_tilted_dipole"))
        b0, r_ref = fm.b0, fm.r_ref
    b_eq, b_pole = env.dipole_field_range(r, b0, r_ref)
    lat = mag.get("latitude", "pole")
    b = b_pole if lat == "pole" else b_eq
    wc = torques.worst_case(r, I, rho, cd, a_area, a_arm, s_area, s_arm, cr, dip, b, flux, inc)
    n = env.orbit_rate(r)
    gg_search = torques.gravity_gradient_search(r, I)
    res = CaseResult("disturbances", c.get("title", _t("title.disturbances")), {})
    for m in ("gravity_gradient", "momentum"):
        _status(res, m)
    res.status.update(aerodynamic="benchmarked", solar_pressure="benchmarked", magnetic="benchmarked")
    inputs = {k: v for k, v in wc.inputs.items()}
    inputs["inertia"] = I.tolist()
    d = wc.to_dict()
    d.update(r_m=r, v_m_s=math.sqrt(env.MU / r), n_rad_s=n, period_s=P, period_source=p_src,
             b_equator_T=b_eq, b_pole_T=b_pole, b_used_T=b, gg_search_Nm=gg_search,
             gg_comment_formula_Nm=3 * env.MU / r ** 3 * (np.linalg.eigvalsh(I)[2] - np.linalg.eigvalsh(I)[0]))
    acc = {"bound_rss_x_period_Nms": wc.rss * P, "aero_secular_per_orbit_Nms": wc.aerodynamic * P,
           "magnetic_cyclic_amplitude_Nms": wc.magnetic / (2 * n)}
    d["momentum_per_orbit"] = acc
    tab = [[_t("source." + k), f"{v:.4g}", _t("status." + ("estimate" if res.status.get(k) == "engineering estimate" else "short"))]
           for k, v in wc.sources.items()]
    tab += [[_t("row.sum"), f"{wc.total:.4g}", ""], [_t("row.rss"), f"{wc.rss:.4g}", ""]]
    res.tables.append(("torques", [_t("h.source"), _t("h.torque_Nm"), _t("h.status")], tab))
    checks = {"gravity_gradient": _t("c.gg", v=f"{gg_search:.4e}"),
              "aerodynamic": _t("c.aero"),
              "solar_pressure": _t("c.srp", s=f"{flux:g}"),
              "magnetic": _t("c.mag", b=f"{b*1e6:.2f}", lat=_t("lat." + lat))}
    for k, v in wc.sources.items():
        _row(res, _t("n.worst", source=_t("source." + k)), v, "N m", inputs, checks[k],
             kind="estimated" if k == "gravity_gradient" else "calculated",
             basis=_t("basis.estimate") if k == "gravity_gradient" else "")
    _row(res, _t("n.rss"), wc.rss, "N m", inputs, _t("c.sum_bound", v=f"{wc.total:.4e}"))
    _row(res, _t("n.bound"), acc["bound_rss_x_period_Nms"] * 1e3, "mN m s/orbit", inputs,
         _t("c.period", P=f"{P:.1f}", src=p_src), kind="estimated", basis=_t("basis.bound"))
    _row(res, _t("n.aero_secular"), acc["aero_secular_per_orbit_Nms"] * 1e3,
         "mN m s/orbit", inputs, _t("c.aero_period"))
    _row(res, _t("n.mag_cyclic"), acc["magnetic_cyclic_amplitude_Nms"] * 1e3, "mN m s",
         inputs, _t("c.mag_cyclic"))
    dens = []
    for dc in aero.get("density_cases", []) or []:
        _keys(dc, {"name", "rho"}, "aero.density_cases[]")
        rr = q(dc["rho"], "density", f"density case {dc.get('name')}")
        ta = torques.aero_torque(rr, math.sqrt(env.MU / r), cd, a_area, a_arm)
        dens.append({"name": dc.get("name", ""), "rho_kg_m3": rr, "aero_torque_Nm": ta,
                     "aero_momentum_per_orbit_Nms": ta * P})
        _row(res, _t("n.density", name=dc.get("name", "")), ta, "N m",
             {"rho": rr, **inputs}, _t("c.linear_rho", k=f"{ta/rr:.4e}"))
    if dens:
        d["density_cases"] = dens
        res.tables.append(("density", [_t("h.case"), _t("h.rho"), _t("h.aero_torque"), _t("h.momentum_orbit")],
                           [[x["name"], f"{x['rho_kg_m3']:.4g}", f"{x['aero_torque_Nm']:.4g}",
                             f"{x['aero_momentum_per_orbit_Nms']*1e3:.4g}"] for x in dens]))
    res.data = d
    chk = c.get("checks", {}) or {}
    _keys(chk, {"max_rss", "gg_search_rel_tol"}, "checks")
    tol = float(chk.get("gg_search_rel_tol", 1e-3))
    res.checks.append(Check(_t("k.gg_search"),
                            abs(gg_search / wc.gravity_gradient - 1) <= tol,
                            f"{wc.gravity_gradient:.5e} vs {gg_search:.5e} N m"))
    if "max_rss" in chk:
        lim = q(chk["max_rss"], "torque", "checks.max_rss")
        res.checks.append(Check(_t("k.max_rss"), wc.rss <= lim,
                                f"{wc.rss:.3e} vs {lim:.3e} N m"))
    return res


# ------------------------------------------------------------------ momentum along the orbit
MOM_KEYS = {"orbit", "duration_orbits", "step", "model", "spacecraft", "field_year", "orbit_rate_altitude",
            "threshold", "checks"}
SC_KEYS = {"inertia_kgm2", "residual_dipole_am2", "rho", "cd", "drag_area", "cp_offset", "srp_area", "cr",
           "srp_offset", "aero_arm_m", "srp_arm_m", "srp_pressure", "field_model", "include_gyro"}


def run_momentum(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c, _ = _load(path, "c2o.adcsbud.momentum/1", MOM_KEYS, eosat1_root)
    cfg = c["_cfg"]
    orb = c["orbit"]
    _keys(orb, {"tle", "line1", "line2", "start", "circular"}, "orbit")
    sc = c["spacecraft"]
    _keys(sc, SC_KEYS, "spacecraft")
    step = q(c.get("step", "10 s"), "time", "step")
    n_orb = float(c.get("duration_orbits", 3))
    start = None
    if "start" in orb:
        start = datetime.fromisoformat(str(orb["start"]).replace("Z", "+00:00")).astimezone(timezone.utc)
    if "circular" in orb:
        co = orb["circular"]
        _keys(co, {"altitude", "inclination", "raan", "start"}, "orbit.circular")
        alt = q(co["altitude"], "length", "orbit.circular.altitude")
        P0 = env.orbital_period(env.R_E + alt)
        st = datetime.fromisoformat(str(co["start"]).replace("Z", "+00:00")).astimezone(timezone.utc)
        tr = profile.track_circular(alt, q(co["inclination"], "angle", "inclination"),
                                    q(co["raan"], "angle", "raan"), st, n_orb * P0, step)
    else:
        if orb.get("tle") == "eosat1":
            if cfg is None:
                from c2o_core import eosat1
                cfg = eosat1.load(eosat1_root) if eosat1_root else eosat1.load()
            l1, l2 = cfg.orbit.tle1, cfg.orbit.tle2
        else:
            l1, l2 = orb["line1"], orb["line2"]
        P0 = 86400.0 / float(l2[52:63])
        tr = profile.track_tle(l1, l2, n_orb * P0, step, start)
    I = arr(sc["inertia_kgm2"], "inertia_kgm2", (3, 3))
    dip = arr(sc["residual_dipole_am2"], "residual_dipole_am2", (3,))
    year = float(c.get("field_year", env.decimal_year(float(tr.jd[0]))))
    preset = c.get("model", "sim")
    m = profile.model_preset(preset, I, dip, q(sc["rho"], "density", "rho"), q(sc["cd"], "dimensionless", "cd"),
                             q(sc["drag_area"], "area", "drag_area"), q(sc["cp_offset"], "length", "cp_offset"),
                             q(sc["srp_area"], "area", "srp_area"), q(sc["cr"], "dimensionless", "cr"),
                             q(sc.get("srp_offset", "0.05 m"), "length", "srp_offset"), year)
    if "aero_arm_m" in sc:
        m.aero_arm = arr(sc["aero_arm_m"], "aero_arm_m", (3,))
    if "srp_arm_m" in sc:
        m.srp_arm = arr(sc["srp_arm_m"], "srp_arm_m", (3,))
    if "srp_pressure" in sc:
        m.srp_pressure = q(sc["srp_pressure"], "pressure", "srp_pressure")
    if "field_model" in sc:
        m.field = env.field_model(sc["field_model"], year=year)
    m.include_gyro = bool(sc.get("include_gyro", True))
    n = None
    if "orbit_rate_altitude" in c:
        n = env.orbit_rate(env.R_E + q(c["orbit_rate_altitude"], "length", "orbit_rate_altitude"))
    hist = profile.torques_along(tr, m, n)
    summ = profile.momentum_summary(hist)
    st = hist.stats()
    res = CaseResult("momentum", c.get("title", _t("title.momentum", model=preset)), {})
    _status(res, "momentum")
    inputs = {"model": preset, "track": tr.source, "step": step, "orbits": n_orb, "I": I.tolist(),
              "dipole": dip.tolist(), "rho": m.rho, "field": m.field.name, "year": year}
    tab = []
    for k, v in summ.per_source.items():
        tab.append([_t("source." + k), f"{v['tau_peak_Nm']:.3g}", f"{st[k]['rms_Nm']:.3g}", f"{v['h_1orbit_Nms']*1e3:.4f}",
                    f"{v['h_end_Nms']*1e3:.4f}", f"{v['h_peak_Nms']*1e3:.4f}"])
        _row(res, _t("n.h1", model=preset, source=_t("source." + k)), v["h_1orbit_Nms"] * 1e3, "mN m s", inputs,
             _t("c.peak_tau", v=f"{v['tau_peak_Nm']:.3e}"), kind="estimated",
             basis=_t("basis.along"))
        _row(res, _t("n.hend", model=preset, n=f"{n_orb:g}", source=_t("source." + k)), v["h_end_Nms"] * 1e3, "mN m s", inputs,
             _t("c.peak_h", v=f"{v['h_peak_Nms']*1e3:.4f}"), kind="estimated",
             basis=_t("basis.along"))
    res.tables.append(("momentum", [_t("h.source"), _t("h.peak_tau"), _t("h.rms_tau"), _t("h.h1"),
                                    _t("h.hend", n=f"{n_orb:g}"), _t("h.hpeak")], tab))
    res.series = {"t": tr.t, "period": summ.period,
                  "h": {k: np.linalg.norm(profile.wheel_momentum(tr.t, tau, hist.omega_body), axis=1)
                        for k, tau in list(hist.torques.items()) + [("total", hist.total)]}}
    d = summ.to_dict()
    d.update(model=preset, track=tr.source, step_s=step, field=m.field.name, field_year=year,
             eclipse_fraction=float(hist.eclipse.mean()), torque_stats=st)
    if "threshold" in c:
        thr = q(c["threshold"], "angular_momentum", "threshold")
        orbits = wheels.orbits_to_threshold(thr, summ.growth_per_orbit)
        d["threshold_Nms"] = thr
        d["orbits_to_threshold"] = orbits
        d["days_to_threshold"] = orbits * summ.period / 86400
        _row(res, _t("n.orbits_thr", model=preset, v=f"{thr*1e3:.1f}"), orbits, "orbits", inputs,
             _t("c.growth", v=f"{summ.growth_per_orbit*1e3:.3f}"), kind="estimated", basis=_t("basis.linear"))
        chk = c.get("checks", {}) or {}
        _keys(chk, {"min_orbits_to_threshold"}, "checks")
        if "min_orbits_to_threshold" in chk:
            lim = float(chk["min_orbits_to_threshold"])
            res.checks.append(Check(_t("k.threshold"), orbits >= lim,
                                    f"{orbits:.1f} orbits vs {lim:g}"))
    res.data = d
    return res


# ------------------------------------------------------------------ actuators
ACT_KEYS = {"wheels", "period", "accumulation", "magnetorquers", "slews", "thrust", "checks", "orbit_altitude"}


def run_actuators(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c, _ = _load(path, "c2o.adcsbud.actuators/1", ACT_KEYS, eosat1_root)
    res = CaseResult("actuators", c.get("title", _t("title.actuators")), {})
    for m_ in ("wheels", "slew"):
        _status(res, m_)
    res.status["magnetorquers"] = "benchmarked"
    P = q(c["period"], "time", "period") if "period" in c else None
    d: dict = {}
    w = c.get("wheels")
    arr_ = None
    if w:
        _keys(w, {"geometry", "elevation", "azimuths", "axes", "rotor_inertia", "max_speed", "capacity",
                  "max_torque", "bias_speed", "bias_signs", "trigger_fraction"}, "wheels")
        if w.get("geometry", "pyramid") == "pyramid":
            el = q(w["elevation"], "angle", "wheels.elevation")
            az = [q(a, "angle", "wheels.azimuths") for a in w.get("azimuths", ["45 deg", "135 deg", "225 deg", "315 deg"])]
            A = wheels.pyramid(el, az)
        else:
            A = wheels.axes_from_list(w["axes"])
        cap = (q(w["capacity"], "angular_momentum", "wheels.capacity") if "capacity" in w else
               wheels.wheel_capacity(q(w["rotor_inertia"], "inertia", "wheels.rotor_inertia"),
                                     q(w["max_speed"], "angular_rate", "wheels.max_speed")))
        tmax = q(w["max_torque"], "torque", "wheels.max_torque")
        bias = None
        if "bias_speed" in w:
            hb = q(w["rotor_inertia"], "inertia", "wheels.rotor_inertia") * q(w["bias_speed"], "angular_rate", "bias_speed")
            bias = hb * np.asarray(w.get("bias_signs", [1, -1, 1, -1]), float)
        frac = float(w.get("trigger_fraction", 0.7))
        arr_ = wheels.WheelArray(A, cap, tmax, bias)
        s = arr_.summary(frac)
        s["lp_envelope_xyz_Nms"] = [wheels.envelope(A, cap, e) for e in np.eye(3)]
        s["bias_per_wheel_Nms"] = None if bias is None else float(abs(bias[0]))
        s["subsets"] = wheels.subsets(A, cap) if A.shape[1] == 4 else []
        d["wheels"] = s
        inp = {"A": A.tolist(), "cap": cap, "tmax": tmax, "bias": None if bias is None else bias.tolist()}
        lp = s["lp_envelope_xyz_Nms"]
        for ax, v, v_lp in zip("XYZ", s["envelope_xyz_Nms"], lp):
            _row(res, _t("n.envelope", axis=ax), v * 1e3, "mN m s", inp,
                 _t("c.lp", v=f"{v_lp*1e3:.3f}"), kind="estimated", basis=_t("status.estimate"))
        _row(res, _t("n.inscribed"), s["inscribed_Nms"] * 1e3, "mN m s", inp,
             _t("c.facets"), kind="estimated", basis=_t("status.estimate"))
        for ax, v in zip("XYZ", s["trigger_xyz_Nms"]):
            _row(res, _t("n.trigger", f=f"{100*frac:.0f}", axis=ax), v * 1e3, "mN m s", inp,
                 _t("c.bisection"), kind="estimated", basis=_t("status.estimate"))
        _row(res, _t("n.trigger_worst"), s["trigger_worst_Nms"] * 1e3, "mN m s", inp,
             _t("c.sphere"), kind="estimated", basis=_t("status.estimate"))
        res.tables.append(("wheels", [_t("h.axis"), _t("h.envelope"), _t("h.lp"), _t("h.torque_mNm"),
                                      _t("h.trigger", f=f"{100*frac:.0f}")],
                           [[ax, f"{e*1e3:.2f}", f"{l*1e3:.2f}", f"{t*1e3:.3f}", f"{tg*1e3:.2f}"]
                            for ax, e, l, t, tg in zip("XYZ", s["envelope_xyz_Nms"], lp, s["torque_xyz_Nm"],
                                                       s["trigger_xyz_Nms"])]
                           + [[_t("row.worst"), f"{s['inscribed_Nms']*1e3:.2f}", "", "", f"{s['trigger_worst_Nms']*1e3:.2f}"]]))
        acc_rows = []
        chk = c.get("checks", {}) or {}
        for a in c.get("accumulation", []) or []:
            _keys(a, {"name", "per_orbit", "direction"}, "accumulation[]")
            rate = q(a["per_orbit"], "angular_momentum", "accumulation.per_orbit")
            dname = a.get("direction", "worst")
            thr = s["trigger_worst_Nms"] if dname == "worst" else s["trigger_xyz_Nms"]["XYZ".index(dname.upper())]
            orbits = wheels.orbits_to_threshold(thr, rate)
            acc_rows.append({"name": a.get("name", ""), "per_orbit_Nms": rate, "direction": dname,
                             "threshold_Nms": thr, "orbits": orbits,
                             "days": orbits * P / 86400 if P else None})
            _row(res, _t("n.orbits_trigger", name=a.get("name", ""), d=dname), orbits, "orbits",
                 {"rate": rate, "thr": thr}, f"{thr*1e3:.2f} / {rate*1e3:.3f} mN m s", kind="estimated",
                 basis=_t("basis.constant"))
            if "min_orbits_to_trigger" in chk:
                lim = float(chk["min_orbits_to_trigger"])
                res.checks.append(Check(_t("k.interval", name=a.get("name", "")), orbits >= lim,
                                        _t("c.orbits_vs", v=f"{orbits:.1f}", lim=f"{lim:g}")))
        if acc_rows:
            d["desaturation_interval"] = acc_rows
    mq = c.get("magnetorquers")
    if mq:
        _keys(mq, {"max_dipole", "b_min", "b_max", "b0", "desat_gain_per_s", "dump_momentum", "dump_field",
                   "disturbance_torque", "sizing_field", "margin", "momentum_per_orbit", "efficiency"},
              "magnetorquers")
        mmax = q(mq["max_dipole"], "magnetic_dipole", "magnetorquers.max_dipole")
        out = {"max_dipole_Am2": mmax}
        alt = q(c["orbit_altitude"], "length", "orbit_altitude") if "orbit_altitude" in c else None
        if "b_min" in mq:
            bmin, bmax = q(mq["b_min"], "magnetic_field", "b_min"), q(mq["b_max"], "magnetic_field", "b_max")
        elif "b0" in mq and alt is not None:
            bmin, bmax = env.dipole_field_range(env.R_E + alt, q(mq["b0"], "magnetic_field", "b0"))
        else:
            bmin = bmax = None
        if bmin is not None:
            tr_ = mtq.torque_range(mmax, bmin, bmax)
            out.update(b_range_T=[bmin, bmax], torque_range_Nm=list(tr_))
            _row(res, _t("n.mtq_torque"), tr_[0], "N m", {"m": mmax, "b": bmin},
                 _t("c.pole", v=f"{tr_[1]:.4e}"))
        if "dump_momentum" in mq:
            hd = q(mq["dump_momentum"], "angular_momentum", "dump_momentum")
            bd = q(mq["dump_field"], "magnetic_field", "dump_field")
            tlb = mtq.dump_time_lower_bound(hd, mmax, bd)
            out["dump_time_lower_bound_s"] = tlb
            _row(res, _t("n.dump", v=f"{hd*1e3:g}"), tlb, "s", {"h": hd, "m": mmax, "b": bd},
                 _t("c.dump"))
        if "desat_gain_per_s" in mq and alt is not None:
            k = float(mq["desat_gain_per_s"].v if isinstance(mq["desat_gain_per_s"], Ref) else mq["desat_gain_per_s"])
            ratio = mtq.desat_gain_ratio(k, env.orbit_rate(env.R_E + alt))
            out["desat_gain_over_2n"] = ratio
            _row(res, _t("n.gain"), ratio, "-", {"k": k, "alt": alt}, "k / (2 n)")
        if "disturbance_torque" in mq:
            td = q(mq["disturbance_torque"], "torque", "disturbance_torque")
            bs = q(mq["sizing_field"], "magnetic_field", "sizing_field")
            mg = float(mq.get("margin", 1.0))
            need = mtq.dipole_needed(td, bs, mg)
            out["dipole_needed_Am2"] = need
            _row(res, _t("n.dipole_need"), need, "A m2", {"T": td, "B": bs, "margin": mg},
                 _t("c.dipole_need", m=f"{mmax:g}", r=f"{mmax/need:.1f}"))
            res.checks.append(Check(_t("k.dipole"), mmax >= need,
                                    f"{mmax:g} vs {need:.4g} A m2"))
        if "momentum_per_orbit" in mq and P:
            hp = q(mq["momentum_per_orbit"], "angular_momentum", "momentum_per_orbit")
            bs = q(mq["sizing_field"], "magnetic_field", "sizing_field")
            eta = float(mq.get("efficiency", 1.0))
            need = mtq.dipole_for_momentum(hp, P, bs, eta)
            out["dipole_for_momentum_Am2"] = need
            _row(res, _t("n.dipole_orbit"), need, "A m2",
                 {"h": hp, "P": P, "B": bs, "eta": eta}, f"H/(P B eta), eta {eta:g}")
        d["magnetorquers"] = out
    sl = c.get("slews")
    if sl:
        rows = []
        for s_ in sl:
            _keys(s_, {"name", "angle", "inertia", "torque", "axis", "rate_max"}, "slews[]")
            th = q(s_["angle"], "angle", "slew.angle")
            Iax = q(s_["inertia"], "inertia", "slew.inertia")
            if "torque" in s_:
                T = q(s_["torque"], "torque", "slew.torque")
            elif arr_ is not None and "axis" in s_:
                T = wheels.envelope_exact(arr_.A, arr_.torque_max, np.eye(3)["XYZ".index(s_["axis"].upper())])
            else:
                raise CaseError("slew: give torque, or axis with a wheels block")
            wm = q(s_["rate_max"], "angular_rate", "slew.rate_max") if "rate_max" in s_ else None
            r_ = slew.slew(th, Iax, T, wm)
            num = slew.simulate(th, Iax, T, wm)
            dd = r_.to_dict()
            dd.update(name=s_.get("name", ""), simulated_time_s=num)
            rows.append(dd)
            _row(res, _t("n.slew_time", name=s_.get("name", "")), r_.time_s, "s", dd, _t("c.stepped", v=f"{num:.3f}"),
                 kind="estimated", basis=_t("status.estimate"))
            _row(res, _t("n.slew_h", name=s_.get("name", "")), r_.peak_momentum * 1e3, "mN m s", dd,
                 _t("c.i_rate"), kind="estimated", basis=_t("status.estimate"))
            if arr_ is not None:
                ok = r_.peak_momentum <= arr_.summary()["inscribed_Nms"]
                res.checks.append(Check(_t("k.slew", name=s_.get("name", "")), ok,
                                        f"{r_.peak_momentum*1e3:.2f} mN m s"))
        d["slews"] = rows
        res.tables.append(("slews", [_t("h.slew"), _t("h.angle"), _t("h.torque_mNm"), _t("h.time"), _t("h.peak_rate"),
                                     _t("h.peak_h")],
                           [[r["name"], f"{r['theta_deg']:.1f}", f"{r['torque_Nm']*1e3:.3f}", f"{r['time_s']:.2f}",
                             f"{r['peak_rate_deg_s']:.3f}", f"{r['peak_momentum_Nms']*1e3:.3f}"] for r in rows]))
    th_ = c.get("thrust")
    if th_:
        _keys(th_, {"thrust", "offset", "mass", "delta_v", "axis", "fraction"}, "thrust")
        F = q(th_["thrust"], "force", "thrust.thrust")
        off = q(th_["offset"], "length", "thrust.offset")
        mass = q(th_["mass"], "mass", "thrust.mass")
        dv = q(th_["delta_v"], "velocity", "thrust.delta_v")
        Hb = torques.thrust_angular_impulse(mass, dv, off)
        out = {"torque_Nm": torques.thrust_misalignment(F, off), "angular_impulse_Nms": Hb,
               "impulse_Ns": mass * dv, "burn_time_s": mass * dv / F}
        if arr_ is not None:
            ax = th_.get("axis", "Y").upper()
            env_ax = wheels.envelope_exact(arr_.A, arr_.cap, np.eye(3)["XYZ".index(ax)])
            frac = float(th_.get("fraction", 0.7))
            out.update(envelope_axis_Nms=env_ax, ratio_to_envelope=Hb / env_ax,
                       saturation_time_s=env_ax / out["torque_Nm"],
                       max_offset_m=torques.max_offset_for_momentum(frac * env_ax, mass, dv))
            res.checks.append(Check(_t("k.thrust", f=f"{100*frac:.0f}", axis=ax),
                                    Hb <= frac * env_ax, f"{Hb*1e3:.1f} vs {frac*env_ax*1e3:.1f} mN m s"))
            _row(res, _t("n.max_offset"), out["max_offset_m"] * 1e3, "mm",
                 {"m": mass, "dv": dv, "env": env_ax}, _t("c.offset", f=f"{100*frac:.0f}"))
        _row(res, _t("n.thrust_torque"), out["torque_Nm"] * 1e3, "mN m", {"F": F, "d": off}, "F d")
        _row(res, _t("n.impulse"), Hb * 1e3, "mN m s", {"m": mass, "dv": dv, "d": off},
             _t("c.impulse"))
        d["thrust"] = out
    res.data = d
    return res


# ------------------------------------------------------------------ pointing
PNT_KEYS = {"confidence", "radial", "budgets", "stability", "output_unit"}
CON_KEYS = {"name", "kind", "value", "value_type", "scale", "indices", "knowledge", "frequency", "group", "basis"}


def _angle_value(v, key: str) -> float:
    if isinstance(v, dict) and not isinstance(v, Ref):
        if set(v) == {"position", "range"}:
            return pointing.position_to_angle(q(v["position"], "length", key), q(v["range"], "length", key))
        if set(v) == {"time", "rate"}:
            return pointing.timing_to_angle(q(v["time"], "time", key), q(v["rate"], "angular_rate", key))
        raise CaseError(f"{key}: an angle is a string with units, an EOSAT-1 reference, "
                        "{position, range} or {time, rate}")
    return q(v, "angle", key)


def run_pointing(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c, _ = _load(path, "c2o.adcsbud.pointing/1", PNT_KEYS, eosat1_root)
    conf = float(c.get("confidence", 0.9973))
    radial = c.get("radial")
    unit_name = c.get("output_unit", "arcsec")
    unit = {"arcsec": ARCSEC, "deg": math.pi / 180, "urad": 1e-6}[unit_name]
    res = CaseResult("pointing", c.get("title", _t("title.pointing")), {"unit": unit_name})
    res.status["pointing"] = "benchmarked"
    for b in c.get("budgets", []) or []:
        _keys(b, {"name", "contributors", "windows", "requirements", "confidence", "radial"}, "budgets[]")
        cons = []
        for k in b["contributors"]:
            _keys(k, CON_KEYS, f"contributor {k.get('name')}")
            vt = k.get("value_type", "sigma")
            key = f"{b['name']}/{k.get('name')}"
            val = (q(k["value"], "angular_rate", key) if vt == "rate" else _angle_value(k["value"], key))
            val *= float(k.get("scale", 1.0))
            cons.append(pointing.Contributor(
                name=k["name"], kind=k["kind"], value=val, value_type=vt,
                indices=tuple(k["indices"]) if "indices" in k else None, knowledge=bool(k.get("knowledge", True)),
                frequency_hz=q(k["frequency"], "frequency", key) if "frequency" in k else None,
                group=k.get("group"), basis=k.get("basis", "")))
        bud = pointing.Budget(b["name"], cons, float(b.get("confidence", conf)),
                              {i: q(v, "time", f"{b['name']} window {i}") for i, v in (b.get("windows") or {}).items()},
                              {i: q(v, "angle", f"{b['name']} requirement {i}") for i, v in (b.get("requirements") or {}).items()},
                              b.get("radial", radial))
        out = bud.evaluate()
        res.data[b["name"]] = {i: r.to_dict(unit) for i, r in out.items()}
        tab = []
        for i, r in out.items():
            tab.append([i, f"{r.mean/unit:.4g}", f"{r.sigma/unit:.4g}", f"{r.n_p:.3g}", f"{r.total/unit:.4g}",
                        "" if r.radial is None else f"{r.radial/unit:.4g}",
                        "" if r.requirement is None else f"{r.requirement/unit:.4g}",
                        "" if r.margin_pct is None else f"{r.margin_pct:+.0f} %"])
            _row(res, _t("n.per_axis", b=b["name"], i=i, conf=f"{conf:.4g}"), r.total / unit, unit_name,
                 [(l["name"], l["mean"], l["sigma"]) for l in r.lines],
                 _t("c.mu_sigma", m=f"{r.mean/unit:.4g}", n=f"{r.n_p:.3g}", s=f"{r.sigma/unit:.4g}"))
            if r.radial is not None:
                _row(res, _t("n.los", b=b["name"], i=i, m=r.radial_method), r.radial / unit, unit_name,
                     [(l["name"], l["mean"], l["sigma"]) for l in r.lines],
                     _t("c.per_axis", v=f"{r.total/unit:.4g}"))
            if r.requirement is not None:
                res.checks.append(Check(_t("k.req", b=b["name"], i=i), bool(r.passed),
                                        f"{r.value_for_check/unit:.4g} vs {r.requirement/unit:.4g} {unit_name}"))
        res.tables.append((b["name"], [_t("h.index"), _t("h.mean", u=unit_name), _t("h.sigma", u=unit_name), "n_P",
                                       _t("h.per_axis", u=unit_name), _t("h.los", u=unit_name),
                                       _t("h.req", u=unit_name), _t("h.margin")], tab))
        lines = next(iter(out.values())).lines if out else []
        res.tables.append((f"{b['name']} lines", [_t("h.contributor"), _t("h.class"), _t("h.sigma_first", u=unit_name),
                                                  _t("h.share")],
                           [[l["name"], _t("kind." + l["kind"]), f"{l['sigma']/unit:.3f}",
                             "" if l["variance_share"] is None else f"{100*l['variance_share']:.1f} %"]
                            for l in lines]))
    stab = c.get("stability") or {}
    _keys(stab, {"deadband", "imbalance", "rate_gate"}, "stability")
    if stab:
        _status(res, "stability")
        sd = {}
        for db in stab.get("deadband", []) or []:
            _keys(db, {"name", "torque", "inertia", "deadband", "window", "rate_gate"}, "deadband[]")
            o = pointing.deadband_drift(q(db["torque"], "torque", "torque"), q(db["inertia"], "inertia", "inertia"),
                                        q(db["deadband"], "angle", "deadband"), q(db["window"], "time", "window"),
                                        q(db["rate_gate"], "angular_rate", "rate_gate") if "rate_gate" in db else None)
            o["drift_in_window"] = o["drift_in_window_rad"] / unit
            sd[f"deadband {db.get('name', '')}"] = o
            _row(res, _t("n.deadband", name=db.get("name", "")), o["drift_in_window"], unit_name, o,
                 _t("c.exit", v=f"{o['exit_time_s']:.1f}"), kind="estimated", basis=_t("status.estimate"))
        for im in stab.get("imbalance", []) or []:
            _keys(im, {"name", "angle", "inertia", "lever_arm"}, "imbalance[]")
            o = pointing.imbalance_allocation(q(im["angle"], "angle", "angle"), q(im["inertia"], "inertia", "inertia"),
                                              q(im["lever_arm"], "length", "lever_arm"))
            sd[f"imbalance {im.get('name', '')}"] = o
            _row(res, _t("n.ud", name=im.get("name", "")), o["dynamic_kgm2"] * 1e9, "g mm2", o,
                 "theta I", kind="estimated", basis=_t("basis.rigid"))
            _row(res, _t("n.us", name=im.get("name", "")), o["static_kgm"] * 1e6, "g mm", o,
                 "theta I / r", kind="estimated", basis=_t("basis.rigid"))
        rg = stab.get("rate_gate")
        if rg:
            _keys(rg, {"rate", "window"}, "rate_gate")
            mv = q(rg["rate"], "angular_rate", "rate") * q(rg["window"], "time", "window")
            sd["rate_gate_motion"] = mv / unit
            _row(res, _t("n.rate_gate"), mv / unit, unit_name, rg, _t("c.rate_window"))
        res.data["stability"] = sd
    return res


RUNNERS = {"c2o.adcsbud.disturbances/1": run_disturbances, "c2o.adcsbud.momentum/1": run_momentum,
           "c2o.adcsbud.actuators/1": run_actuators, "c2o.adcsbud.pointing/1": run_pointing}


def run_case(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    """Dispatch on the schema line."""
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    sch = (doc or {}).get("schema")
    if sch not in RUNNERS:
        raise CaseError(f"{path}: schema {sch!r} is not one of {sorted(RUNNERS)}")
    return RUNNERS[sch](path, eosat1_root, lang)
