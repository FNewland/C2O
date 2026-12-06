"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.orbenv.density/1``  density, composition, temperature and scale height at
  given heights and F10.7 values; model comparison; optional mean along a track.
* ``c2o.orbenv.ao/1``       AO flux per face along a track, fluence over a duration
  at constant activity and along an F10.7 forecast, erosion of materials.
* ``c2o.orbenv.lifetime/1`` circular decay lifetime per start height, ballistic
  coefficient and activity scenario; closed form; altitude for a target life;
  decay rate and drag make-up delta-v; SpaceCDF comparison.

Heights, times, speeds are strings with units (``"513 km"``, ``"30 s"``, ``"2 yr"``,
``"7685 m/s"``) or ``{eosat1: <file.yaml:key>}`` references. A ballistic
coefficient is a bare number in a key ending ``_kg_m2``; F10.7 is a bare number
in sfu. Text of tables and checks is looked up in the i18n catalogues at
rendering time, so the same result prints in English or French.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from . import TOOL, __version__
from . import ao, atmosphere as atm, lifetime as lt, orbit_ao, solar
from ._core import casefile, numbers, units
from .track import Track, eosat1_track, sgp4_track


class CaseError(ValueError):
    pass


@dataclass
class Check:
    key: str                 # i18n key of the check name
    passed: bool
    detail: str
    kw: dict = field(default_factory=dict)


@dataclass
class Table:
    key: str                 # i18n key of the title
    head: list[str]          # i18n keys of the column headers
    rows: list[list[Any]]


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[Table] = field(default_factory=list)
    estimates: list[str] = field(default_factory=list)   # methods without a passing benchmark

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed, "engineering_estimates": self.estimates,
                "checks": [{"name": c.key, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data}


# ------------------------------------------------------------------ helpers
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


def _load(path, schema: str, allowed: set[str], eosat1_root=None):
    path = Path(path)
    raw = _read(path)
    cfg = _cfg(eosat1_root) if _has_ref(raw) else None
    doc = casefile.load_case(path, schema, allowed | {"title", "note"}, eosat1=cfg)
    doc["_raw"] = raw
    doc["_cfg"] = cfg
    doc["_root"] = eosat1_root
    return doc, path.parent


def _cfg(root=None):
    from c2o_core import eosat1
    return eosat1.load(root) if root else eosat1.load()


def _q(value, raw, dim: str, key: str) -> float:
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        return float(value)
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        raise CaseError(f"{key}: give a unit (for example \"{raw} km\")")
    try:
        return units.parse(raw, dim)
    except units.UnitError as exc:
        raise CaseError(f"{key}: {exc}") from None


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                  inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind,
                                  basis=basis))


def _track(spec: dict, case: dict) -> Track:
    hours = float(spec.get("hours", 24.0))
    step = _q(spec.get("step", "30 s"), spec.get("step", "30 s"), "time", "track.step")
    orb = spec.get("orbit", "eosat1")
    if orb == "eosat1":
        cfg = case["_cfg"] or _cfg(case["_root"])
        return eosat1_track(cfg, hours, step)
    if isinstance(orb, dict) and {"tle1", "tle2", "start"} <= set(orb):
        start = datetime.fromisoformat(str(orb["start"]).replace("Z", "+00:00"))
        return sgp4_track(orb["tle1"], orb["tle2"], start, hours, step)
    raise CaseError("orbit: give eosat1 or {tle1, tle2, start}")


def _file(base: Path, p):
    return None if p is None else (base / p).resolve()


# ------------------------------------------------------------------ density
DENSITY_KEYS = {"model", "cira_scale", "altitudes", "f107", "compare", "track", "checks", "ap"}


def run_density(path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.orbenv.density/1", DENSITY_KEYS, eosat1_root)
    raw = case["_raw"]
    model = case.get("model", "table")
    scale = float(case.get("cira_scale", 1.0))
    rho_fn = atm.density_function(model, scale)
    hs = [_q(h, r, "length", "altitudes") for h, r in zip(case["altitudes"], raw["altitudes"])]
    fs = [float(f) for f in case.get("f107", [140])]
    res = CaseResult("density", case.get("title", "neutral density"), {"model": model, "points": []})
    if model == "cira72":
        res.estimates.append("cira72")
    tab = atm.table() if model == "table" else None
    comps = case.get("compare", []) or []
    rows = []
    for f in fs:
        for h in hs:
            rho = rho_fn(h, f)
            H = atm.scale_height(rho_fn, h, f)
            d = {"h_km": h / 1e3, "f107": f, "rho_kg_m3": rho, "scale_height_km": H / 1e3}
            if tab is not None:
                c = tab.composition(h, f)
                d.update({"T_K": c["T"], "n_O_m3": c["n"]["O"],
                          "O_number_fraction": c["number_fraction"]["O"],
                          "O_mass_fraction": c["mass_fraction"]["O"],
                          "He_number_fraction": c["number_fraction"]["He"]})
            for other in comps:
                try:
                    d[f"ratio_to_{other}"] = rho / atm.density_function(other)(h, f)
                except (atm.ModelError, ImportError) as exc:
                    d[f"ratio_to_{other}"] = f"n/a ({exc})"
            res.data["points"].append(d)
            rows.append([f"{h/1e3:g}", f"{f:g}", f"{rho:.4g}", f"{H/1e3:.1f}",
                         f"{d.get('T_K', float('nan')):.0f}", f"{d.get('n_O_m3', float('nan')):.4g}",
                         f"{d.get('O_mass_fraction', float('nan')):.3f}"])
            _row(res.rows, f"rho {model} h={h/1e3:g} km F10.7={f:g}", rho, "kg/m3",
                 {"model": model, "h": h, "f": f, "scale": scale},
                 f"scale height {H/1e3:.1f} km" + "".join(
                     f"; /{o} {d[f'ratio_to_{o}']:.3f}" for o in comps
                     if isinstance(d.get(f"ratio_to_{o}"), float)))
    res.tables.append(Table("orbenv.table.density",
                            ["orbenv.col.h_km", "orbenv.col.f107", "orbenv.col.rho", "orbenv.col.H_km",
                             "orbenv.col.T_K", "orbenv.col.nO", "orbenv.col.O_mass_fraction"], rows))
    tr = case.get("track")
    if tr:
        trk = _track(tr, case)
        res.data["track"] = {"mean_h_km": trk.mean_altitude_m() / 1e3, "v_rel_mean_m_s": float(trk.vrel_mag.mean())}
        trows = []
        for f in fs:
            a = orbit_ao.track_atmosphere(trk, f, tr.get("source", "table"), _file(base, tr.get("file")))
            gm = atm.table().rho(trk.mean_altitude_m(), f)
            m = a.mean()
            res.data["track"][f"F{f:g}"] = {**m, "global_mean_at_mean_h": gm, "ratio": m["rho"] / gm}
            trows.append([f"{f:g}", f"{m['rho']:.4g}", f"{gm:.4g}", f"{m['rho']/gm:.3f}", a.source])
            _row(res.rows, f"track-mean rho F10.7={f:g}", m["rho"], "kg/m3", {"f": f, "src": a.source},
                 f"global mean at the mean height {gm:.4g} (ratio {m['rho']/gm:.3f})")
        res.tables.append(Table("orbenv.table.track_density",
                                ["orbenv.col.f107", "orbenv.col.rho_track", "orbenv.col.rho_gm",
                                 "orbenv.col.ratio", "orbenv.col.source"], trows))
    for i, c in enumerate(case.get("checks", []) or []):
        h = _q(c["altitude"], raw["checks"][i]["altitude"], "length", "checks.altitude")
        got = rho_fn(h, float(c["f107"]))
        tol = float(c.get("tol_pct", 1.0))
        err = 100 * (got / float(c["rho_kg_m3"]) - 1)
        res.checks.append(Check("orbenv.check.density", abs(err) <= tol,
                                f"{got:.4g} vs {c['rho_kg_m3']:.4g} kg/m3 ({err:+.2f} %, tol {tol} %)",
                                {"h": f"{h/1e3:g}", "f": f"{c['f107']:g}"}))
    return res


# ------------------------------------------------------------------ AO
AO_KEYS = {"track", "duration", "source", "file", "ap", "f107", "faces", "wings", "forecast",
           "materials", "yield_set", "thickness", "limits", "cira_check"}


def run_ao(path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.orbenv.ao/1", AO_KEYS, eosat1_root)
    raw = case["_raw"]
    trk = _track(case.get("track", {}) or {}, case)
    dur = _q(case.get("duration", "2 yr"), raw.get("duration", "2 yr"), "time", "duration")
    src = case.get("source", "table")
    fpath = _file(base, case.get("file"))
    ap_ = float(case.get("ap", 15.0))
    faces = case.get("faces") or None
    if faces:
        faces = {k: tuple(float(x) for x in v) for k, v in faces.items()}
    cos = orbit_ao.face_cosines(trk, faces, case.get("wings", True))
    ys = case.get("yield_set", "misse2")
    mats = case.get("materials", ["Kapton H"])
    res = CaseResult("ao", case.get("title", "atomic oxygen"), {
        "track": {"points": len(trk), "step_s": trk.step_s, "mean_h_km": trk.mean_altitude_m() / 1e3,
                  "v_rel_mean_m_s": float(trk.vrel_mag.mean())},
        "duration_yr": dur / lt.YEAR_S, "density_source": src, "yield_set": ao.yield_source(ys)})
    if src == "table":
        res.estimates.append("ao_table_density")
    flux_rows, flu_rows, ero_rows = [], [], []
    ram_key = next((k for k in cos if k.startswith("+X")), next(iter(cos)))
    res.data["constant"] = {}
    for f in [float(x) for x in case.get("f107", [140])]:
        a = orbit_ao.track_atmosphere(trk, f, src, fpath, ap_)
        fl = orbit_ao.face_fluxes(trk, a, cos)
        means = {k: float(v.mean()) for k, v in fl.items()}
        ram = means[ram_key]
        T = float(a.T.mean())
        V = float(trk.vrel_mag.mean())
        d = {"atmosphere": a.mean(), "source": a.source, "speed_ratio": ao.speed_ratio(V, T),
             "flux_cm2_s": {k: v * 1e-4 for k, v in means.items()},
             "ratio_to_ram": {k: v / ram for k, v in means.items()},
             "fluence_cm2": {k: v * dur * 1e-4 for k, v in means.items()},
             "erosion_um": {}}
        for k, v in means.items():
            flux_rows.append([f"{f:g}", k, f"{v*1e-4:.4g}", f"{v/ram:.4g}", f"{v*dur*1e-4:.4g}"])
        for mat in mats:
            ey = ao.erosion_yield(mat, ys)
            d["erosion_um"][mat] = {k: ao.erosion_depth(ey, v * dur) * 1e6 for k, v in means.items()}
            dep = d["erosion_um"][mat][ram_key]
            ero_rows.append([f"{f:g}", mat, f"{ey/1e-30:.3g}", ram_key, f"{dep:.4g}"])
            _row(res.rows, f"{mat} recession, {ram_key}, F10.7={f:g}", dep, "um",
                 {"f": f, "mat": mat, "set": ys, "dur": dur, "src": a.source},
                 f"E_y {ey/1e-30:.3g}e-24 cm3/atom x fluence {means[ram_key]*dur*1e-4:.4g} cm-2")
        if case.get("thickness"):
            th = _q(case["thickness"], raw["thickness"], "length", "thickness")
            d["days_to_erode"] = {mat: ao.time_to_erode(th, ao.erosion_yield(mat, ys), ram) / 86400
                                  for mat in mats}
        cold = means["cold beam ram"]
        _row(res.rows, f"ram AO flux F10.7={f:g}", ram * 1e-4, "cm-2 s-1",
             {"f": f, "src": a.source, "n": len(trk)},
             f"cold beam n V {cold*1e-4:.4g} (ratio {ram/cold:.4f}); side/ram {means.get('+Y', float('nan'))/ram:.4f}")
        _row(res.rows, f"ram AO fluence F10.7={f:g}, {dur/lt.YEAR_S:g} yr", ram * dur * 1e-4, "cm-2",
             {"f": f, "src": a.source, "dur": dur}, "mean flux x duration")
        res.data["constant"][f"F{f:g}"] = d
    res.tables.append(Table("orbenv.table.ao_flux", ["orbenv.col.f107", "orbenv.col.face",
                                                     "orbenv.col.flux", "orbenv.col.ratio_ram",
                                                     "orbenv.col.fluence"], flux_rows))
    fc = case.get("forecast")
    if fc:
        res.data["forecast"] = {}
        whichs = fc.get("swpc", ["predicted_f10.7"])
        whichs = [whichs] if isinstance(whichs, str) else whichs
        fsrc = fc.get("source", "table" if src == "file" else src)
        for w in whichs:
            fn = solar.swpc_series(w, fc.get("after", "analogue"))
            months = solar.series_months(fn, fc.get("start", "2026-08"), int(fc.get("months", 24)))
            r = orbit_ao.monthly_forecast_fluence(trk, months, dur, fsrc, ap_, int(fc.get("stride", 4)))
            F = r["fluence_m2"]
            ero = {mat: ao.erosion_depth(ao.erosion_yield(mat, ys), F) * 1e6 for mat in mats}
            res.data["forecast"][w] = {"fluence_ram_cm2": F * 1e-4, "mean_f107": r["mean_f107"],
                                       "source": fsrc, "erosion_um": ero,
                                       "curve": [{**c, "fluence_cm2": c["fluence_m2"] * 1e-4}
                                                 for c in r["curve"]]}
            flu_rows.append([w, f"{r['mean_f107']:.1f}", fsrc, f"{F*1e-4:.4g}",
                             ", ".join(f"{m} {v:.3g}" for m, v in ero.items())])
            _row(res.rows, f"ram AO fluence, forecast {w}", F * 1e-4, "cm-2",
                 {"w": w, "src": fsrc, "months": months}, f"mean F10.7 {r['mean_f107']:.1f}; month-by-month sum")
            if fsrc == "table":
                res.estimates.append("ao_forecast_table")
        res.tables.append(Table("orbenv.table.ao_forecast", ["orbenv.col.scenario", "orbenv.col.mean_f107",
                                                             "orbenv.col.source", "orbenv.col.fluence",
                                                             "orbenv.col.erosion"], flu_rows))
    res.tables.append(Table("orbenv.table.erosion", ["orbenv.col.f107", "orbenv.col.material",
                                                     "orbenv.col.ey", "orbenv.col.face",
                                                     "orbenv.col.recession"], ero_rows))
    if case.get("cira_check"):
        # second route of D3 H4: CIRA-72 x O mass fraction / m_O x V
        cc = case["cira_check"]
        h = _q(cc["altitude"], raw["cira_check"]["altitude"], "length", "cira_check.altitude")
        n_o = float(cc.get("o_mass_fraction", 0.9)) * atm.cira72_density(h) / atm.M_O
        V = float(trk.vrel_mag.mean())
        f_ref = float(cc.get("f107", 140))
        ref = res.data["constant"].get(f"F{f_ref:g}", {}).get("flux_cm2_s", {}).get(ram_key)
        res.data["cira_check"] = {"n_O_m3": n_o, "ram_flux_cm2_s": n_o * V * 1e-4,
                                  "ratio_to_model": (n_o * V * 1e-4 / ref) if ref else None}
    for lim in case.get("limits", []) or []:
        f = float(lim["f107"])
        face = lim.get("face", ram_key)
        mat = lim["material"]
        mx = _q(lim["max"], lim["max"], "length", "limits.max")
        got = res.data["constant"][f"F{f:g}"]["erosion_um"][mat][face] * 1e-6
        res.checks.append(Check("orbenv.check.recession", got <= mx,
                                f"{got*1e6:.3g} um vs {mx*1e6:.3g} um",
                                {"material": mat, "face": face, "f": f"{f:g}"}))
    return res


# ------------------------------------------------------------------ lifetime
LIFE_KEYS = {"start", "h0", "ballistic_coefficients_kg_m2", "r_ref", "density", "cira_scale",
             "h_end", "dh_step", "max_years", "scenarios", "closed_form", "quadrature", "targets",
             "makeup", "spacecdf", "checks"}


def run_lifetime(path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.orbenv.lifetime/1", LIFE_KEYS, eosat1_root)
    raw = case["_raw"]
    start = datetime.fromisoformat(str(case.get("start", "2026-08-20T12:00:00Z")).replace("Z", "+00:00"))
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    h0s = [_q(h, r, "length", "h0") for h, r in zip(case["h0"], raw["h0"])]
    Bs = [float(b) for b in case["ballistic_coefficients_kg_m2"]]
    rr = case.get("r_ref", "wgs84")
    r_ref = lt.RE if rr == "wgs84" else _q(rr, raw.get("r_ref"), "length", "r_ref")
    model = case.get("density", "table")
    rho_fn = atm.density_function(model, float(case.get("cira_scale", 1.0)))
    kw = {"h_end_m": _q(case.get("h_end", "120 km"), raw.get("h_end", "120 km"), "length", "h_end"),
          "dh_step_m": _q(case.get("dh_step", "0.5 km"), raw.get("dh_step", "0.5 km"), "length", "dh_step"),
          "max_years": float(case.get("max_years", 200.0)), "t0": start}
    scen = {}
    for name, spec in (case.get("scenarios") or {"F140": 140}).items():
        scen[name] = solar.scenario(spec)
    res = CaseResult("lifetime", case.get("title", "orbital lifetime"),
                     {"density": model, "r_ref_km": r_ref / 1e3, "start": start.isoformat(),
                      "scenarios": {k: v[0] for k, v in scen.items()}, "lifetimes": {}})
    if model == "cira72":
        res.estimates.append("cira72")
    rows = []
    for name, (desc, fn) in scen.items():
        for B in Bs:
            for h0 in h0s:
                r = lt.decay_circular(h0, B, fn, rho_fn, r_ref, **kw)
                key = f"{name}|h{h0/1e3:g}|B{B:g}"
                d = {"lifetime_yr": r.years, "reentered": r.reentered}
                # altitude against time for the web view's decay curve (additive; at most ~150 points)
                stp = max(1, len(r.history) // 150)
                d["history"] = [[round(t_, 5), round(h_ / 1e3, 3)] for t_, h_ in
                                (r.history[::stp] + ([r.history[-1]] if (len(r.history) - 1) % stp else []))]
                chk = "RK4, F10.7 per step"
                const = getattr(fn, "describe", "").startswith("constant")
                if const and case.get("quadrature", True):
                    f = fn(start)
                    q = lt.lifetime_quadrature(h0, B, lambda h: rho_fn(h, f), r_ref, kw["h_end_m"])
                    d["quadrature_yr"] = q
                    chk = f"quadrature {q:.4g} yr ({100*(r.years/q-1):+.3f} %)"
                res.data["lifetimes"][key] = d
                rows.append([name, f"{h0/1e3:g}", f"{B:g}", f"{r.years:.3f}",
                             f"{d.get('quadrature_yr', float('nan')):.3f}", desc])
                _row(res.rows, f"lifetime {name} h0={h0/1e3:g} km B={B:g} kg/m2", r.years, "yr",
                     {"h0": h0, "B": B, "scen": desc, "model": model, "r_ref": r_ref, "kw": str(kw)}, chk)
    res.tables.append(Table("orbenv.table.lifetime", ["orbenv.col.scenario", "orbenv.col.h0_km",
                                                      "orbenv.col.B", "orbenv.col.life_yr",
                                                      "orbenv.col.quad_yr", "orbenv.col.description"], rows))
    if case.get("closed_form"):
        cf = case["closed_form"]
        h = _q(cf["altitude"], raw["closed_form"]["altitude"], "length", "closed_form.altitude")
        f = float(cf.get("f107", 140))
        B = float(cf.get("ballistic_coefficient_kg_m2", Bs[0]))
        H = atm.scale_height(rho_fn, h, f)
        tau = lt.closed_form_lifetime(H, B, rho_fn(h, f), r_ref + h)
        num = lt.decay_circular(h, B, solar.constant(f), rho_fn, r_ref, **kw).years
        res.data["closed_form"] = {"h_km": h / 1e3, "f107": f, "scale_height_km": H / 1e3,
                                   "tau_yr": tau, "integration_yr": num, "error_pct": 100 * (tau / num - 1)}
        _row(res.rows, f"closed-form lifetime h={h/1e3:g} km F10.7={f:g}", tau, "yr", res.data["closed_form"],
             f"integration {num:.3f} yr ({100*(tau/num-1):+.1f} %)")
    tg = []
    for i, t in enumerate(case.get("targets", []) or []):
        yrs = _q(t["lifetime"], raw["targets"][i]["lifetime"], "time", "targets.lifetime") / lt.YEAR_S
        name = t["scenario"]
        B = float(t.get("ballistic_coefficient_kg_m2", Bs[0]))
        h = lt.altitude_for_lifetime(yrs, B, scen[name][1], rho_fn, r_ref, h_end_m=kw["h_end_m"],
                                     dh_step_m=kw["dh_step_m"], t0=start)
        tg.append({"lifetime_yr": yrs, "scenario": name, "B": B, "h_km": h / 1e3})
        _row(res.rows, f"start height for {yrs:g} yr, {name}, B={B:g}", h / 1e3, "km",
             tg[-1], "bisection on the RK4 lifetime, 30 halvings of 300-700 km")
    if tg:
        res.data["targets"] = tg
        res.tables.append(Table("orbenv.table.targets", ["orbenv.col.life_yr", "orbenv.col.scenario",
                                                         "orbenv.col.B", "orbenv.col.h0_km"],
                                [[f"{t['lifetime_yr']:g}", t["scenario"], f"{t['B']:g}", f"{t['h_km']:.1f}"]
                                 for t in tg]))
    mk = case.get("makeup")
    if mk:
        trk = _track(mk.get("track", {}) or {}, case)
        V = float(trk.vrel_mag.mean())
        a_m = r_ref + trk.mean_altitude_m()
        if "a" in mk:
            a_m = _q(mk["a"], raw["makeup"]["a"], "length", "makeup.a")
        mrows = []
        res.data["makeup"] = {"v_rel_m_s": V, "a_km": a_m / 1e3}
        for f in [float(x) for x in mk.get("f107", [140])]:
            a_ = orbit_ao.track_atmosphere(trk, f, mk.get("source", "table"), _file(base, mk.get("file")))
            rho_t = float(a_.rho.mean())
            for B in Bs:
                dadt = lt.decay_rate(rho_t, a_m, B)
                aD = lt.drag_acceleration(rho_t, V, B)
                dv = lt.makeup_dv_per_year(rho_t, V, B)
                dv2 = lt.dv_from_decay(dadt * lt.YEAR_S, a_m)
                res.data["makeup"][f"F{f:g}|B{B:g}"] = {"rho_track": rho_t, "decay_km_yr": dadt * lt.YEAR_S / 1e3,
                                                        "a_D_m_s2": aD, "dv_m_s_yr": dv,
                                                        "dv_from_decay_m_s_yr": dv2}
                mrows.append([f"{f:g}", f"{B:g}", f"{rho_t:.4g}", f"{dadt*lt.YEAR_S/1e3:.3f}",
                              f"{aD:.3g}", f"{dv:.3f}"])
                _row(res.rows, f"drag make-up dv/yr F10.7={f:g} B={B:g}", dv, "m/s",
                     {"f": f, "B": B, "rho": rho_t, "V": V}, f"v da/(2a) from the decay rate {dv2:.3f} m/s")
        res.tables.append(Table("orbenv.table.makeup", ["orbenv.col.f107", "orbenv.col.B",
                                                        "orbenv.col.rho_track", "orbenv.col.decay_km_yr",
                                                        "orbenv.col.aD", "orbenv.col.dv_yr"], mrows))
    sc = case.get("spacecdf")
    if sc:
        if not lt.spacecdf_available():
            res.data["spacecdf"] = "spacecdf-common not installed"
        else:
            rs = raw["spacecdf"]
            m = _q(sc["mass"], rs["mass"], "mass", "spacecdf.mass")
            A = _q(sc["area"], rs["area"], "area", "spacecdf.area")
            cd = float(sc.get("cd", 2.2))
            y0 = solar.decimal_year(start)
            out = {}
            for h0 in h0s:
                for s in sc.get("scenarios", ["nominal"]):
                    out[f"{s}|h{h0/1e3:g}"] = lt.spacecdf_lifetime(h0, y0, m, A, s, cd)
            res.data["spacecdf"] = {"mass_kg": m, "area_m2": A, "cd": cd, "B": m / (cd * A),
                                    "lifetimes_yr": out}
    ck = case.get("checks") or {}
    if "max_lifetime" in ck:
        mx = _q(ck["max_lifetime"], raw["checks"]["max_lifetime"], "time", "checks.max_lifetime") / lt.YEAR_S
        for key, d in res.data["lifetimes"].items():
            name = key.split("|")[0]
            if ck.get("scenarios") and name not in ck["scenarios"]:
                continue
            res.checks.append(Check("orbenv.check.lifetime", d["lifetime_yr"] <= mx,
                                    f"{d['lifetime_yr']:.2f} yr vs {mx:g} yr", {"case": key}))
    return res


RUNNERS = {"density": run_density, "ao": run_ao, "lifetime": run_lifetime}


def run_case(path, eosat1_root=None) -> CaseResult:
    doc = _read(Path(path))
    schema = str(doc.get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.orbenv.{kind}/"):
            return fn(path, eosat1_root)
    raise CaseError(f"{path}: schema {schema!r} is not an orbenv case")

