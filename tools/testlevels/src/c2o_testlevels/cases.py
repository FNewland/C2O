"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.testlevels.environment/1`` - a launch environment supplied by the user
  (launch provider's user's guide or dispenser specification): random MPE,
  sine MPE, quasi-static limit loads, shock SRS, each with its source clause.
* ``c2o.testlevels.random/1``  random test levels for one or more models
* ``c2o.testlevels.sine/1``    sine test levels, stroke limit, notching
* ``c2o.testlevels.shock/1``   SRS test levels, envelope, margin check
* ``c2o.testlevels.thermal/1`` TVAC ranges per unit, cycles and durations

Levels in g and g^2/Hz are bare numbers in keys suffixed ``_g`` /
``breakpoints`` (TOOL_MAP principle 5: g is never parsed from a string; the
tool multiplies by g0 itself where SI is needed). Temperatures, times and
lengths are strings with units (``"-12.6 degC"``, ``"2 h"``, ``"25.4 mm"``) or
``{eosat1: <file.yaml:key>}`` references; a bare number for a temperature is
refused because it is ambiguous.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import TOOL, __version__
from ._core import casefile, g0, numbers, units
from .psd import PSD, as_psd, psd_from_spec
from .response import miles, random_equivalent_srs, relative_displacement_peak_m, sdof_grms
from .shock import as_srs, random_equivalent_limit, srs_envelope, srs_level, srs_margin_db
from .sine import (displacement_m, halfpower_time_s, notch_depth_db, sine_level, sine_test_needed,
                   velocity_m_s)
from .standards import MODELS, load_standard
from .thermal import (TempRange, campaign_duration_s, capped, cycle_duration_s, cycles,
                      ecss_ranges, gevs_ranges, margins_to)
from .vibration import margin_factor, random_level, runup_levels, tolerance_band, workmanship

ENV_SCHEMA = "c2o.testlevels.environment/1"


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

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data}


# ------------------------------------------------------------------ loading helpers
def _read(path: Path) -> dict:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    return doc


def load_environment(path: str | Path) -> dict:
    path = Path(path)
    doc = _read(path)
    if doc.get("schema") != ENV_SCHEMA:
        raise CaseError(f"{path}: schema must be {ENV_SCHEMA}")
    allowed = {"schema", "name", "source", "url", "licence_note", "random_mpe", "sine_mpe",
               "quasi_static", "shock_srs", "note"}
    unknown = set(doc) - allowed
    if unknown:
        raise CaseError(f"{path}: unknown keys {sorted(unknown)}")
    return doc


def _env_for(case: dict, base: Path) -> dict | None:
    if "environment" not in case:
        return None
    return load_environment((base / case["environment"]).resolve())


def _load(path: str | Path, schema: str, allowed: set[str], eosat1_root=None) -> tuple[dict, Path]:
    path = Path(path)
    raw = _read(path)
    cfg = None
    if _has_ref(raw):
        from c2o_core import eosat1
        cfg = eosat1.load(eosat1_root) if eosat1_root else eosat1.load()
    doc = casefile.load_case(path, schema, allowed | {"title", "note"}, eosat1=cfg)
    doc["_raw"] = raw
    return doc, path.parent


def _has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(_has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_ref(v) for v in x)
    return False


def _q(value, raw, dim: str, key: str) -> float:
    """Quantity: a resolved EOSAT-1 reference (already SI) or a string with units."""
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        return float(value)
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        raise CaseError(f"{key}: give a unit (for example \"{raw} {'degC' if dim == 'temperature' else 'h'}\")")
    return units.parse(raw, dim)


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL,
                                  version=__version__, inputs_sha=numbers.inputs_sha(inputs),
                                  check=check, kind=kind, basis=basis))


def _mpe(case: dict, env: dict | None) -> tuple[PSD, float | None, str]:
    if "mpe" in case:
        spec = case["mpe"]
        return psd_from_spec(spec), spec.get("grms_published"), spec.get("source", "case file")
    if env and "random_mpe" in env:
        spec = env["random_mpe"]
        src = f"{env.get('name', '')} {spec.get('clause', '')}".strip()
        return psd_from_spec(spec), spec.get("grms_published"), src
    raise CaseError("give mpe: {breakpoints: ...} or an environment file with random_mpe")


# ------------------------------------------------------------------ random
RANDOM_KEYS = {"environment", "mpe", "standard", "models", "workmanship_floor", "floor",
               "margin_db", "duration_s", "three_db_as_two", "article", "responses",
               "tolerance", "runup_db", "checks"}


def run_random(path: str | Path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.testlevels.random/1", RANDOM_KEYS, eosat1_root)
    env = _env_for(case, base)
    mpe, published, src = _mpe(case, env)
    std = load_standard(case.get("standard", "gevs"))
    models = case.get("models", ["protoflight"])
    res = CaseResult("random", case.get("title", "random vibration test levels"), {})
    chk = case.get("checks", {}) or {}
    g_mpe = mpe.grms()
    res.data["mpe"] = {"grms": g_mpe, "grms_numeric": mpe.grms_numeric(), "source": src,
                       "grms_published": published, "segments": mpe.segment_table(),
                       "breakpoints": [[f, p] for f, p in mpe.points()]}
    _row(res.rows, "MPE g_rms", g_mpe, "grms", mpe.points(),
         f"published {published} grms; trapezoid on 200 001-point log grid {mpe.grms_numeric():.4f}")
    if published is not None:
        tol = float(chk.get("mpe_published_tol_pct", 1.0))
        err = 100 * (g_mpe - published) / published
        res.checks.append(Check("MPE g_rms reproduces the published value", abs(err) <= tol,
                                f"{g_mpe:.3f} vs {published} grms ({err:+.2f} %, tolerance {tol} %)"))
    table = []
    article = case.get("article", {}) or {}
    raw_art = case["_raw"].get("article", {}) or {}
    for m in models:
        lvl = random_level(mpe, m, std, workmanship_floor=case.get("workmanship_floor"),
                           floor=case.get("floor"), margin_db=case.get("margin_db"),
                           duration_s=case.get("duration_s"),
                           three_db_as_two=case.get("three_db_as_two", True))
        d = lvl.to_dict()
        d["grms_numeric"] = lvl.psd.grms_numeric()
        d["velocity_rms_m_s"] = lvl.psd.velocity_rms()
        d["displacement_rms_mm"] = lvl.psd.displacement_rms() * 1e3
        d["displacement_3sigma_pp_mm"] = 6 * lvl.psd.displacement_rms() * 1e3
        d["input_3sigma_g"] = 3 * lvl.grms
        if case.get("tolerance", True):
            tb = tolerance_band(lvl.psd, std)
            d["tolerance"] = {k: v for k, v in tb.items() if isinstance(v, (float, str))}
        if case.get("runup_db"):
            d["runup"] = [[db, g] for db, g in runup_levels(lvl.grms, case["runup_db"])]
        if "moving_mass_kg" in article:
            mm = float(article["moving_mass_kg"])
            d["shaker_force_3sigma_kN"] = mm * 3 * lvl.grms * g0 / 1e3
        if "stroke_pp" in article:
            stroke = _q(article["stroke_pp"], raw_art.get("stroke_pp"), "length", "article.stroke_pp")
            ok = 6 * lvl.psd.displacement_rms() < stroke
            res.checks.append(Check(f"{m}: 3-sigma peak-to-peak input displacement within the stroke", ok,
                                    f"{6*lvl.psd.displacement_rms()*1e3:.2f} mm vs {stroke*1e3:.1f} mm"))
        if "shaker_rating_grms" in chk:
            ok = lvl.grms <= float(chk["shaker_rating_grms"])
            res.checks.append(Check(f"{m}: level within the shaker rating", ok,
                                    f"{lvl.grms:.2f} vs {chk['shaker_rating_grms']} grms"))
        resp = []
        for r in case.get("responses", []) or []:
            fn, q = float(r["fn_hz"]), float(r["q"])
            gm, ge = miles(lvl.psd, fn, q), sdof_grms(lvl.psd, fn, q)
            resp.append({"fn_hz": fn, "q": q, "asd_at_fn": lvl.psd.value_at(fn), "miles_grms": gm,
                         "sdof_grms": ge, "miles_error_pct": 100 * (gm / ge - 1),
                         "peak_3sigma_g": 3 * gm,
                         "rel_disp_3sigma_mm": relative_displacement_peak_m(gm, fn) * 1e3})
            _row(res.rows, f"{m} Miles response fn={fn:g} Hz Q={q:g}", gm, "grms",
                 {"psd": lvl.psd.points(), "fn": fn, "q": q},
                 f"exact SDOF integral {ge:.3f} grms ({100*(gm/ge-1):+.1f} %)")
        d["responses"] = resp
        res.data[m] = d
        table.append([m, f"{lvl.margin_db:+g}", f"{lvl.duration_s:g}", f"{lvl.grms:.2f}",
                      "yes" if lvl.workmanship_floor else "no",
                      ", ".join(f"{a:.1f}-{b:.0f}" for a, b in lvl.workmanship_bands_hz) or "-",
                      "; ".join(r.cite() for r in lvl.rules)])
        chk_txt = f"exact log-log integral; trapezoid {d['grms_numeric']:.4f}"
        if lvl.workmanship_floor:
            g_lim = g_mpe * math.sqrt(margin_factor(lvl.margin_db, case.get("three_db_as_two", True)))
            g_wm = workmanship(case.get("floor") or "gevs").grms()
            lo_b, hi_b = max(g_lim, g_wm), math.hypot(g_lim, g_wm)
            d["envelope_bounds_grms"] = [lo_b, hi_b]
            chk_txt += f"; within [{lo_b:.2f}, {hi_b:.2f}] (larger parent, RSS of parents)"
        _row(res.rows, f"{m} random test level g_rms ({std.id})", lvl.grms, "grms",
             {"psd": lvl.psd.points()}, chk_txt)
    res.tables.append(("random", ["model", "margin dB", "duration s/axis", "g_rms",
                                  "workmanship floor", "workmanship governs (Hz)", "source"], table))
    return res


# ------------------------------------------------------------------ sine
SINE_KEYS = {"environment", "sine_mpe", "standard", "models", "axes", "stroke_pp", "modes",
             "first_mode_hz", "factor", "rate_oct_per_min", "quasi_static", "checks"}


def run_sine(path: str | Path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.testlevels.sine/1", SINE_KEYS, eosat1_root)
    env = _env_for(case, base)
    smpe = case.get("sine_mpe") or (env or {}).get("sine_mpe")
    if not smpe:
        raise CaseError("give sine_mpe or an environment file with sine_mpe")
    std = load_standard(case.get("standard", "gevs"))
    raw = case["_raw"]
    stroke = None
    if "stroke_pp" in case:
        stroke = _q(case["stroke_pp"], raw.get("stroke_pp"), "length", "stroke_pp") / 2.0
    band = tuple(smpe["band_hz"])
    res = CaseResult("sine", case.get("title", "sine test levels"), {"band_hz": list(band)})
    table = []
    for m in case.get("models", ["protoflight"]):
        res.data[m] = {}
        for axis in case.get("axes", ["axial", "lateral"]):
            lim = float(smpe[f"{axis}_g"])
            s = sine_level(lim, m, std, band, axis, stroke, case.get("factor"),
                           case.get("rate_oct_per_min"))
            d = s.to_dict()
            # modes: response and notch
            modes = []
            for md in case.get("modes", []) or []:
                if md.get("axis", axis) != axis:
                    continue
                fn, q = float(md["fn_hz"]), float(md["q"])
                a_in = float(s.profile.value_at(fn)) if band[0] <= fn <= band[1] else 0.0
                from .response import peak_transmissibility_at_fn
                resp = a_in * peak_transmissibility_at_fn(q)
                entry = {"fn_hz": fn, "q": q, "input_g": a_in, "response_g": resp,
                         "halfpower_time_s": halfpower_time_s(fn, q, s.rate_oct_per_min)}
                if "response_limit_g" in md and a_in > 0:
                    entry["notch_db"] = notch_depth_db(a_in, fn, q, float(md["response_limit_g"]))
                modes.append(entry)
            d["modes"] = modes
            res.data[m][axis] = d
            table.append([m, axis, f"{lim:g}", f"{s.factor:g}", f"{s.level_g:.3f}",
                          f"{s.rate_oct_per_min:g}", f"{s.sweep_time_s/60:.2f}",
                          f"{d['displacement_at_f_lo_mm']:.1f}",
                          f"{d.get('crossover_hz', float('nan')):.2f}" if stroke else "-",
                          s.rules[0].cite()])
            _row(res.rows, f"{m} sine level {axis}", s.level_g, "g", {"limit": lim, "factor": s.factor},
                 f"{s.factor:g} x {lim:g} g")
            _row(res.rows, f"{m} sweep time {axis} {band[0]:g}-{band[1]:g} Hz", s.sweep_time_s / 60, "min",
                 {"band": band, "rate": s.rate_oct_per_min},
                 f"log2({band[1]:g}/{band[0]:g}) = {math.log2(band[1]/band[0]):.3f} oct")
            _row(res.rows, f"{m} displacement at {band[0]:g} Hz {axis}", d["displacement_at_f_lo_mm"],
                 "mm 0-pk", {"a": s.level_g, "f": band[0]},
                 f"velocity route v/omega = {velocity_m_s(s.level_g, band[0])/(2*math.pi*band[0])*1e3:.2f} mm")
            if stroke and (case.get("checks") or {}).get("full_level_at_f_lo", False):
                res.checks.append(Check(
                    f"{m} {axis}: displacement at {band[0]:g} Hz within the stroke",
                    displacement_m(s.level_g, band[0]) <= stroke * (1 + 1e-9),
                    f"{d['displacement_at_f_lo_mm']:.1f} mm 0-pk vs {stroke*1e3:.2f} mm "
                    f"(profile is displacement-limited below {d['crossover_hz']:.2f} Hz)"))
    if "first_mode_hz" in case:
        need, limf, r = sine_test_needed(float(case["first_mode_hz"]), band[1], std
                                         if std.has("sine", "sine_test_if_f1_below_factor") else "gevs")
        res.data["sine_test_needed"] = {"first_mode_hz": case["first_mode_hz"], "threshold_hz": limf,
                                        "needed": need, "source": r.cite()}
    qs = case.get("quasi_static") or (env or {}).get("quasi_static")
    if qs and std.has("quasi_static"):
        res.data["quasi_static"] = {}
        for m in case.get("models", ["protoflight"]):
            r = std.model_rule("quasi_static", m)
            res.data["quasi_static"][m] = {ax: float(r.value["factor"]) * float(qs[f"{ax}_g"])
                                           for ax in ("axial", "lateral") if f"{ax}_g" in qs}
            res.data["quasi_static"][m]["source"] = r.cite()
    res.tables.append(("sine", ["model", "axis", "limit g", "factor", "level g", "oct/min",
                                "sweep min", "disp. at f_lo mm 0-pk", "crossover Hz", "source"], table))
    return res


# ------------------------------------------------------------------ shock
SHOCK_KEYS = {"environment", "srs", "standard", "models", "margin_db", "test_srs",
              "required_margin_db", "random_equivalent"}


def run_shock(path: str | Path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.testlevels.shock/1", SHOCK_KEYS, eosat1_root)
    env = _env_for(case, base)
    specs = case.get("srs") or ([env["shock_srs"]] if env and "shock_srs" in env else [])
    if not specs:
        raise CaseError("give srs: [{breakpoints: ...}] or an environment file with shock_srs")
    curves = [as_srs(s) for s in specs]
    mefe = curves[0] if len(curves) == 1 else srs_envelope(curves, name="MEFE envelope")
    std = load_standard(case.get("standard", "nasa-std-7003"))
    res = CaseResult("shock", case.get("title", "shock test levels"),
                     {"mefe": mefe.to_dict(), "q": mefe.q})
    table = []
    for m in case.get("models", ["protoflight"]):
        lvl, r = srs_level(mefe, m, std, case.get("margin_db"))
        res.data[m] = lvl.to_dict()
        res.data[m]["source"] = r.cite() if r else "case margin_db"
        res.data[m]["pseudo_velocity_m_s"] = [[f, float(lvl.pseudo_velocity_m_s(f))]
                                              for f, _ in lvl.points()]
        table.append([m, ", ".join(f"{f:g} Hz {a:.4g} g" for f, a in lvl.points()),
                      res.data[m]["source"]])
        if "test_srs" in case:
            test = as_srs(case["test_srs"])
            mdb, f = srs_margin_db(test, lvl)
            req = float(case.get("required_margin_db", 0.0))
            res.data[m]["test_margin_db"] = {"min_db": mdb, "at_hz": f}
            res.checks.append(Check(f"{m}: test SRS covers the {m} level", mdb >= req - 1e-9,
                                    f"smallest margin {mdb:+.2f} dB at {f:g} Hz (required {req:+g} dB)"))
    re_ = case.get("random_equivalent")
    if re_:
        rcase = run_random((base / re_["random_case"]).resolve(), eosat1_root)
        model = re_.get("model", "protoflight")
        psd = as_psd(rcase.data[model]["breakpoints"])
        pts = random_equivalent_srs(psd, re_["fns_hz"], float(re_.get("q", 10)), float(re_.get("sigma", 3)))
        pts, rr = random_equivalent_limit(pts)
        res.data["random_equivalent"] = {"points": [list(p) for p in pts], "source": rr.cite(),
                                         "from": re_["random_case"], "model": model}
    res.tables.append(("shock", ["model", "SRS break points", "source"], table))
    return res


# ------------------------------------------------------------------ thermal
THERMAL_KEYS = {"route", "aft_from", "basis", "correlated", "units", "cycle", "fail_on_limits",
                "standard"}


def _range(case_val, raw_val, key) -> TempRange:
    if not (isinstance(case_val, list) and len(case_val) == 2):
        raise CaseError(f"{key}: give [low, high]")
    lo = _q(case_val[0], raw_val[0], "temperature", f"{key}[0]")
    hi = _q(case_val[1], raw_val[1], "temperature", f"{key}[1]")
    return TempRange(lo, hi)


def run_thermal(path: str | Path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.testlevels.thermal/1", THERMAL_KEYS, eosat1_root)
    raw = case["_raw"]
    routes = case.get("route", "gevs")
    routes = ["gevs", "ecss"] if routes == "both" else [routes]
    res = CaseResult("thermal", case.get("title", "thermal-vacuum test temperatures"), {"units": {}})
    table = []
    fail_on = case.get("fail_on_limits", True)
    pf_all: list[TempRange] = []
    for i, u in enumerate(case.get("units", [])):
        ru = raw["units"][i]
        allowed = {"name", "predicted", "calculated", "aft", "design", "limits", "heater_setpoint",
                   "sensor_accuracy", "governs_plateaus"}
        unknown = set(u) - allowed
        if unknown:
            raise CaseError(f"units[{i}]: unknown keys {sorted(unknown)}")
        name = u["name"]
        limits = _range(u["limits"], ru["limits"], f"{name}.limits") if "limits" in u else None
        hs = _q(u["heater_setpoint"], ru["heater_setpoint"], "temperature",
                f"{name}.heater_setpoint") if "heater_setpoint" in u else None
        sa = _q(u["sensor_accuracy"], ru["sensor_accuracy"], "temperature_difference",
                f"{name}.sensor_accuracy") if "sensor_accuracy" in u else 0.0
        out = {}
        for route in routes:
            if route == "gevs":
                aft = _range(u["aft"], ru["aft"], f"{name}.aft") if "aft" in u else None
                pred = _range(u["predicted"], ru["predicted"], f"{name}.predicted") if "predicted" in u else None
                tr = gevs_ranges(pred, aft, case.get("aft_from", "predicted"),
                                 case.get("standard", "gevs") if len(routes) == 1 else "gevs", hs, sa)
            else:
                basis = case.get("basis", "predicted")
                key = "calculated" if basis == "calculated" else "predicted"
                if key not in u and "predicted" in u:
                    key = "predicted"
                rng = _range(u[key], ru[key], f"{name}.{key}")
                des = _range(u["design"], ru["design"], f"{name}.design") if "design" in u else None
                tr = ecss_ranges(rng, basis, case.get("correlated", False), des,
                                 case.get("standard", "ecss") if len(routes) == 1 else "ecss", hs, sa)
            d = tr.to_dict(limits)
            out[route] = d
            pf = tr["protoflight"]
            if u.get("governs_plateaus", True):
                pf_all.append(pf)
            mc = margins_to(pf, limits) if limits else (float("nan"), float("nan"))
            table.append([name, route, tr["acceptance"].text(), pf.text(), tr["qualification"].text(),
                          limits.text("{:+.0f}") if limits else "-",
                          f"{mc[0]:+.1f} / {mc[1]:+.1f}" if limits else "-",
                          "; ".join(sorted({r.cite() for r in tr.rules}))])
            _row(res.rows, f"{name} protoflight TVAC range ({route})", pf.text(), "C",
                 {"unit": name, "route": route, "ranges": d["ranges_c"]},
                 "; ".join(tr.notes) or "margins added to the range below")
            if limits is not None:
                ok = mc[0] >= -1e-9 and mc[1] >= -1e-9
                if fail_on:
                    res.checks.append(Check(f"{name} ({route}): protoflight range inside limits", ok,
                                            f"cold {mc[0]:+.1f} K, hot {mc[1]:+.1f} K to {limits.text('{:+.0f}')}"))
        res.data["units"][name] = out
    cyc = case.get("cycle")
    if cyc and pf_all:
        rc = raw["cycle"]
        hot = max(r.hi for r in pf_all)
        cold = min(r.lo for r in pf_all)
        span = hot - cold
        rate = float(cyc.get("rate_K_per_min", 1.0)) / 60.0
        dwell = _q(cyc["dwell"], rc["dwell"], "time", "cycle.dwell")
        test = _q(cyc.get("test", "0 h"), rc.get("test", "0 h"), "time", "cycle.test")
        over = sum(_q(x, y, "time", "cycle.overhead") for x, y in
                   zip(cyc.get("overhead", []), rc.get("overhead", [])))
        n = cyc.get("n_cycles")
        src = "case file"
        if n is None:
            n, r = cycles(cyc.get("cycles_standard", "gevs"), cyc.get("cycles_key", "system"))
            src = r.cite()
        t_c = cycle_duration_s(span, rate, dwell, test)
        t_all = campaign_duration_s(int(n), t_c, over)
        res.data["cycle"] = {"hot_plateau_c": hot - 273.15, "cold_plateau_c": cold - 273.15,
                             "span_K": span, "rate_K_per_min": rate * 60, "dwell_h": dwell / 3600,
                             "test_h": test / 3600, "cycle_h": t_c / 3600, "n_cycles": int(n),
                             "n_cycles_source": src, "overhead_h": over / 3600,
                             "campaign_h": t_all / 3600, "campaign_d": t_all / 86400}
        _row(res.rows, "TVAC span (governing units)", span, "K", [r.c for r in pf_all], "hot - cold plateau")
        _row(res.rows, "TVAC cycle duration", t_c / 3600, "h", res.data["cycle"],
             "2 dT/rate + 2 (dwell + test)", kind="calculated")
        _row(res.rows, f"TVAC campaign, {int(n)} cycles", t_all / 3600, "h", res.data["cycle"],
             f"{t_all/86400:.1f} d")
    res.tables.append(("thermal", ["unit", "route", "acceptance", "protoflight", "qualification",
                                   "limits", "PF margin cold/hot K", "source"], table))
    return res


RUNNERS = {"random": run_random, "sine": run_sine, "shock": run_shock, "thermal": run_thermal}


def run_case(path: str | Path, eosat1_root=None) -> CaseResult:
    """Dispatch on the schema line."""
    doc = _read(Path(path))
    schema = str(doc.get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.testlevels.{kind}/"):
            return fn(path, eosat1_root)
    raise CaseError(f"{path}: schema {schema!r} is not a testlevels case")
