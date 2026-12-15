"""YAML case files -> results, NUMBERS.md rows, checks and the compliance evidence table.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.compliance.lifetime/1``  orbital lifetime for several orbits and activity cases, the
  probabilistic lifetime of ESSB-ST-U-007 6.2, the disposal delta-v
* ``c2o.compliance.casualty/1``  casualty area and expectation from surviving fragments,
  with SpaceCDF's material-rule screen beside it
* ``c2o.compliance.collision/1`` collision exposure phases (flux x area x time)
* ``c2o.compliance.report/1``    the evidence table: the three analyses above, declared
  values and imported DAS/DRAMA results judged against rule sets (ISED, ESA, IADC, FCC),
  with SpaceCDF's ``assess_disposal`` checks beside them
* ``c2o.compliance.evidence/1``  an imported result of a standard tool (see :mod:`.rules`)

Quantities with a dimension are strings with units (``"513 km"``, ``"77.9 kg/m^2"``,
``"2 yr"``) or ``{eosat1: <file.yaml:key>}`` references; a bare number is refused. Fluxes and
number densities have no unit in c2o_core yet: they are numbers in keys named
``flux_per_m2_yr``, ``spatial_density_per_km3``, ``per_km2``. Every case may hold
``reproduce: [{path, value, abs | rel}]``: published numbers the result must reproduce (a
dotted path into the result); a miss is a failed check and exit status 1.
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from . import TOOL, __version__
from ._core import casefile, units
from ._core import result as _result
from . import atmosphere as atm
from . import casualty as cas
from . import collision as col
from . import disposal as dsp
from . import lifetime as lt
from . import rules as rl
from . import spacecdf
from .methods import status_text
from .text import Join, Text, verdict, yes_no

CaseError = casefile.CaseError


def _res(kind: str, title, method: str) -> _result.CaseResult:
    return _result.CaseResult(kind, title, {}, tool=TOOL, version=__version__,
                              method_status=status_text(method))


def _read(path: str | Path) -> dict:
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    return doc


def _cfg(raw: dict, eosat1_root):
    if not casefile.has_ref(raw):
        return None
    from c2o_core import eosat1
    return eosat1.load(eosat1_root) if eosat1_root else eosat1.load()


def _case(path, schema, allowed, eosat1_root) -> casefile.Case:
    raw = _read(path)
    return casefile.read_case(path, schema, allowed | {"title", "note", "reproduce"},
                              eosat1=_cfg(raw, eosat1_root))


def _walk(data: dict, path: str) -> Any:
    cur: Any = data
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            raise CaseError(f"reproduce: no result at {path!r} (stopped at {part!r})")
    return cur


def _reproduce(res: _result.CaseResult, case: casefile.Case) -> None:
    for i, r in enumerate(case.get("reproduce") or []):
        bad = set(r) - {"path", "value", "abs", "rel", "source"}
        if bad:
            raise CaseError(f"reproduce[{i}]: unknown keys {sorted(bad)}")
        got = float(_walk(res.data, r["path"]))
        exp = float(r["value"])
        tol = float(r["abs"]) if "abs" in r else float(r.get("rel", 1e-3)) * abs(exp)
        ok = abs(got - exp) <= tol + 1e-15
        src = f"; {r['source']}" if r.get("source") else ""
        res.check(f"reproduces {r['path']} = {exp:g}", ok, f"{got:.6g} vs {exp:g} (tolerance {tol:.3g}{src})",
                  key="compliance.check.reproduce", kw={"path": r["path"], "value": f"{exp:g}"})


def _stat(s) -> Any:
    return Text(f"compliance.stat.{s}") if s in ("worst", "p50", "p90", "value") else s


def _yr(x: float) -> float:
    return round(float(x), 6)


# ============================================================================ lifetime
LIFETIME_KEYS = {"ballistic_coefficient", "mass", "drag_coefficient", "drag_area", "orbits",
                 "reentry_altitude", "activity", "probabilistic", "second_route", "disposal_dv"}
ORBIT_KEYS = {"name", "altitude", "apogee", "perigee"}
ACTIVITY_KEYS = {"name", "model", "scale", "f107", "scenario", "start_year"}
PROB_KEYS = {"orbits", "models", "phases", "b_multipliers", "cycle", "limit"}


def _ballistic(rd: casefile.QuantityReader) -> tuple[float, str]:
    if rd.has("ballistic_coefficient"):
        return rd("ballistic_coefficient", "areal_density"), "given"
    m = rd("mass", "mass")
    cd = rd("drag_coefficient", "dimensionless")
    a = rd("drag_area", "area")
    return m / (cd * a), f"m / (C_D A) = {m:g} / ({cd:g} x {a:g})"


def _orbits(rd: casefile.QuantityReader) -> list[dict]:
    out = []
    for o in rd.items("orbits"):
        bad = o.unknown(ORBIT_KEYS)
        if bad:
            raise CaseError(f"{o.where}: unknown keys {bad}")
        name = str(o.get("name"))
        if o.has("altitude"):
            ha = hp = o("altitude", "length")
        else:
            ha, hp = o("apogee", "length"), o("perigee", "length")
        if hp > ha:
            raise CaseError(f"{o.where}: perigee above apogee")
        out.append({"name": name, "ha": ha, "hp": hp})
    if not out:
        raise CaseError("lifetime: give at least one orbit")
    return out


def _activities(rd: casefile.QuantityReader) -> list[dict]:
    out = []
    for a in rd.items("activity"):
        bad = a.unknown(ACTIVITY_KEYS)
        if bad:
            raise CaseError(f"{a.where}: unknown keys {bad}")
        model = a.get("model", "cira72")
        if model not in atm.MODELS:
            raise CaseError(f"{a.where}: model must be one of {atm.MODELS}")
        out.append({"name": str(a.get("name", model)), "model": model, "scale": a.get("scale"),
                    "f107": a.get("f107"), "scenario": a.get("scenario", "nominal"),
                    "start_year": a.get("start_year")})
    return out or [{"name": "mean", "model": "cira72", "scale": 1.0, "f107": None,
                    "scenario": "nominal", "start_year": None}]


def run_lifetime(path: str | Path, eosat1_root=None) -> _result.CaseResult:
    return _run_lifetime_cached(str(Path(path).resolve()), str(eosat1_root) if eosat1_root else "")


@lru_cache(maxsize=16)
def _run_lifetime_cached(path: str, eosat1_root: str) -> _result.CaseResult:
    case = _case(path, "c2o.compliance.lifetime/1", LIFETIME_KEYS, eosat1_root or None)
    rd = case.reader()
    B, b_basis = _ballistic(rd)
    h_stop = rd("reentry_altitude", "length", 120e3)
    orbits = _orbits(rd)
    acts = _activities(rd)
    res = _res("lifetime", case.get("title") or Text("compliance.title.lifetime"), "lifetime")
    res.data = {"ballistic_coefficient_kg_m2": B, "ballistic_basis": b_basis,
                "reentry_altitude_km": h_stop / 1e3, "lifetime_yr": {}, "orbits": {}}
    table = []
    for o in orbits:
        e = lt.eccentricity(o["ha"], o["hp"])
        res.data["orbits"][o["name"]] = {"apogee_km": o["ha"] / 1e3, "perigee_km": o["hp"] / 1e3,
                                         "eccentricity": e}
        res.data["lifetime_yr"][o["name"]] = {}
        for a in acts:
            dens = lt.density_fn(a["model"], scale=a["scale"], f107=a["f107"], scenario=a["scenario"],
                                 start_year=a["start_year"])
            t = lt.lifetime(o["ha"], o["hp"], B, dens, h_stop)
            res.data["lifetime_yr"][o["name"]][a["name"]] = _yr(t)
            # altitude against time, for the web view's decay curve (additive)
            res.data.setdefault("history", {}).setdefault(o["name"], {})[a["name"]] = \
                lt.decay_history(o["ha"], o["hp"], B, dens, h_stop) if math.isfinite(t) else []
            check = ""
            if case.get("second_route", True) and a["model"] == "cira72":
                if o["ha"] == o["hp"]:
                    q = lt.lifetime_quadrature(o["ha"], B, dens, h_stop)
                    t0 = lt.lifetime_eccentric(o["ha"], o["hp"], B, dens, h_stop)
                    res.data.setdefault("second_route", {})[f"{o['name']}.{a['name']}"] = {
                        "quadrature_yr": _yr(q), "orbit_averaged_e0_yr": _yr(t0)}
                    check = f"quadrature {q:.2f} yr; orbit-averaged solver at e = 0 {t0:.2f} yr"
                else:
                    lo = lt.lifetime_circular(o["hp"], B, dens, h_stop)
                    hi = lt.lifetime_circular(0.5 * (o["ha"] + o["hp"]), B, dens, h_stop)
                    res.data.setdefault("second_route", {})[f"{o['name']}.{a['name']}"] = {
                        "bracket_circular_perigee_yr": _yr(lo), "bracket_circular_mean_yr": _yr(hi)}
                    check = f"bracket: circular at perigee {lo:.2f} yr < {t:.2f} < circular at mean altitude {hi:.2f} yr"
                    res.check(f"{o['name']} {a['name']}: eccentric lifetime inside its circular brackets",
                              lo <= t <= hi, check, key="compliance.check.bracket",
                              kw={"orbit": o["name"], "case": a["name"]})
            table.append([o["name"], f"{o['ha']/1e3:g} x {o['hp']/1e3:g}", f"{e:.4f}", a["name"],
                          a["model"], f"{t:.2f}"])
            res.number(f"Lifetime {o['name']}, {a['name']}", round(t, 2), "yr",
                       {"orbit": o, "B": B, "activity": a, "h_stop": h_stop}, check)
    res.table("lifetime", ["orbit", "orbit_km", "e", "activity", "model", "lifetime_yr"], table)

    pr = case.get("probabilistic")
    if pr:
        bad = set(pr) - PROB_KEYS
        if bad:
            raise CaseError(f"probabilistic: unknown keys {sorted(bad)}")
        prd = rd.sub("probabilistic")
        cyc = prd.sub("cycle")
        cycle = lt.SolarCycle(float(cyc.get("mean", 135.0)), float(cyc.get("amplitude", 65.0)),
                              cyc("period", "time", 11 * lt.YEAR) / lt.YEAR)
        limit = prd("limit", "time", 5 * lt.YEAR) / lt.YEAR
        phases = pr.get("phases", 11)
        phases = list(range(int(phases))) if isinstance(phases, int) else [float(p) for p in phases]
        models = pr.get("models", ["cira72_f107", "nrlmsis_table"])
        res.data["probabilistic"] = {}
        ptab = []
        for name in pr.get("orbits", [o["name"] for o in orbits]):
            o = next((x for x in orbits if x["name"] == name), None)
            if o is None:
                raise CaseError(f"probabilistic.orbits: no orbit named {name!r}")
            p = lt.probabilistic_lifetime(o["ha"], o["hp"], B, models, phases,
                                          pr.get("b_multipliers", [1.0]), cycle, limit, h_stop)
            d = {k: (_yr(v) if isinstance(v, float) else v) for k, v in p.percentiles.items()}
            d["members_yr"] = {k: [_yr(x) for x in v] for k, v in p.members.items()}
            d["verdict_p50"] = "pass" if p.percentiles["p50_yr"] < limit else "FAIL"
            res.data["probabilistic"][name] = d
            ptab.append([name, len(p.core), f"{d['p50_yr']:.2f}", f"{d['p90_yr']:.2f}",
                         f"{d['min_yr']:.2f}-{d['max_yr']:.2f}", f"{d['share_over_limit']:.2f}"])
            res.number(f"Lifetime {name}, p50 over a solar cycle", round(d["p50_yr"], 2), "yr",
                       {"orbit": o, "B": B, "models": models, "phases": phases},
                       f"sorted-sample interpolation {d['p50_check_sorted_yr']:.2f} yr; "
                       f"p90 {d['p90_yr']:.2f} yr; e = {d['eccentricity']:.3f} (< 0.3: p50 rule)")
            res.check(f"{name}: percentile computed two ways agrees",
                      abs(d["p50_yr"] - d["p50_check_sorted_yr"]) < 1e-9,
                      f"{d['p50_yr']:.4f} vs {d['p50_check_sorted_yr']:.4f}", key="compliance.check.percentile",
                      kw={"orbit": name})
        res.data["probabilistic_inputs"] = {"models": models, "phases_yr": phases,
                                            "cycle": {"mean": cycle.mean, "amplitude": cycle.amplitude,
                                                      "period_yr": cycle.period_yr}, "limit_yr": limit}
        res.table("probabilistic", ["orbit", "members", "p50_yr", "p90_yr", "range_yr", "share_over"], ptab)

    if case.get("disposal_dv", True):
        dv = {}
        for o in orbits:
            if o["ha"] != o["hp"]:
                v = dsp.perigee_lowering_dv(o["ha"], o["hp"])
                v_lin = dsp.perigee_lowering_dv_linear(o["ha"], o["hp"])
                dv[o["name"]] = {"dv_m_s": round(v, 6), "linearised_m_s": round(v_lin, 6),
                                 "perigee_sensitivity_km_per_m_s": round((o["ha"] - o["hp"]) / 1e3 / v, 6)}
                res.number(f"Disposal delta-v to {o['name']} ({o['ha']/1e3:g} -> {o['hp']/1e3:g} km perigee)",
                           round(v, 2), "m/s", o, f"linearised v dr/(4r) = {v_lin:.2f} m/s")
        if dv:
            res.data["disposal_dv"] = dv
    _reproduce(res, case)
    return res


# ============================================================================ casualty
CASUALTY_KEYS = {"inclination", "population", "ke_threshold", "human_area", "fragments",
                 "spacecdf_components"}
FRAGMENT_KEYS = {"name", "n", "mass", "material_density", "shape", "radius", "length", "edges",
                 "area", "drag_coefficient", "impact_energy"}


def _fragment(f: casefile.QuantityReader) -> cas.Fragment:
    bad = f.unknown(FRAGMENT_KEYS)
    if bad:
        raise CaseError(f"{f.where}: unknown keys {bad}")
    m = f("mass", "mass")
    geo = {}
    if f.has("area"):
        area = f("area", "area")
    else:
        shape = f.get("shape")
        if not shape:
            raise CaseError(f"{f.where}: give area or shape")
        kw = {"mass": m}
        if f.has("material_density"):
            kw["density"] = f("material_density", "density")
        if f.has("radius"):
            kw["radius"] = f("radius", "length")
        if f.has("length"):
            kw["length"] = f("length", "length")
        if f.has("edges"):
            kw["edges"] = tuple(units.parse(x, "length") for x in f.get("edges"))
        try:
            area, geo = cas.mean_projected_area(shape, **kw)
        except TypeError as exc:
            raise CaseError(f"{f.where}: shape {shape!r} needs more data ({exc})") from None
        geo["shape"] = shape
    ke = f("impact_energy", "energy") if f.has("impact_energy") else None
    return cas.Fragment(str(f.get("name", "fragment")), m, area, int(f.get("n", 1)),
                        float(f.get("drag_coefficient", 1.0)), ke, geo)


def run_casualty(path: str | Path, eosat1_root=None) -> _result.CaseResult:
    case = _case(path, "c2o.compliance.casualty/1", CASUALTY_KEYS, eosat1_root)
    rd = case.reader()
    inc = units.to(rd("inclination", "angle"), "deg") if rd.has("inclination") else None
    pop = case.get("population") or {"model": "world_mean"}
    model = pop.get("value_per_km2", pop.get("model", "world_mean"))
    dens, basis = cas.population_density(model, inc)
    ke_t = rd("ke_threshold", "energy", cas.KE_THRESHOLD_J)
    human = rd("human_area", "area", cas.HUMAN_AREA_M2)
    frags = [_fragment(f) for f in rd.items("fragments")]
    dca, rows = cas.casualty_area(frags, ke_t, human)
    ec = cas.casualty_expectation(dca, dens)
    res = _res("casualty", case.get("title") or Text("compliance.title.casualty"), "casualty")
    res.data = {"casualty_area_m2": dca, "population_density_km2": dens, "population_basis": basis,
                "casualty_expectation": ec, "one_in": round(1 / ec) if ec > 0 else None,
                "ke_threshold_j": ke_t, "human_area_m2": human, "inclination_deg": inc,
                "fragments": {r["name"]: r for r in rows}}
    res.table("fragments", ["fragment", "n", "mass_kg", "area_m2", "speed_m_s", "energy_j", "counted",
                            "casualty_area_m2"],
              [[r["name"], r["n"], f"{r['mass_kg']:.4g}", f"{r['area_m2']:.4g}", f"{r['impact_speed_m_s']:.3g}",
                f"{r['impact_energy_j']:.3g}", yes_no(r["counted"]), f"{r['casualty_area_m2']:.4g}"] for r in rows])
    hand = sum(r["n"] * (math.sqrt(human) + math.sqrt(r["area_m2"])) ** 2 for r in rows if r["counted"])
    res.number("Casualty area", round(dca, 4), "m2", rows,
               f"term by term {hand:.4f} m2; each fragment >= {math.sqrt(human):.2f}^2 = {human:g} m2")
    res.number("Casualty expectation", float(f"{ec:.3g}"), "-", {"dca": dca, "density": dens},
               f"{dca:.4g} m2 x {dens:.4g} /km2 x 1e-6 ({basis})")
    comps = case.get("spacecdf_components")
    if comps:
        if inc is None:
            raise CaseError("spacecdf_components: give the inclination")
        try:
            sc = cas.spacecdf_screen(comps, inc)
            res.data["spacecdf_screen"] = sc
            res.note(("compliance.note.spacecdf_casualty", {"dca": f"{sc['dca_m2']:.4g}",
                                                             "ec": f"{sc['casualty_expectation']:.3g}"}))
        except spacecdf.SpaceCDFUnavailable as exc:
            res.note(str(exc))
    _reproduce(res, case)
    return res


# ============================================================================ collision
COLLISION_KEYS = {"phases"}
PHASE_KEYS = {"name", "measure", "flux_per_m2_yr", "spatial_density_per_km3", "relative_speed",
              "flux_from_reference", "spacecdf_altitude", "area", "areas", "hbr", "duration",
              "duration_from"}


def _duration(p: casefile.QuantityReader, base: Path, eosat1_root) -> tuple[float, str]:
    if p.has("duration"):
        return p("duration", "time") / lt.YEAR, "given"
    ref = p.get("duration_from")
    if not ref:
        raise CaseError(f"{p.where}: give duration or duration_from")
    bad = set(ref) - {"case", "orbit", "activity"}
    if bad:
        raise CaseError(f"{p.where}.duration_from: unknown keys {sorted(bad)}")
    lres = run_lifetime((base / ref["case"]).resolve(), eosat1_root)
    try:
        t = lres.data["lifetime_yr"][ref["orbit"]][ref["activity"]]
    except KeyError:
        raise CaseError(f"{p.where}.duration_from: no lifetime for {ref['orbit']!r}/{ref['activity']!r}") from None
    return float(t), f"lifetime {ref['orbit']}, {ref['activity']} ({ref['case']})"


def _flux(p: casefile.QuantityReader) -> tuple[float, str]:
    if p.has("flux_per_m2_yr"):
        return float(p.get("flux_per_m2_yr")), "given"
    if p.has("spatial_density_per_km3"):
        s = float(p.get("spatial_density_per_km3"))
        v = p("relative_speed", "velocity")
        return col.flux_from_spatial_density(s, v), f"S v = {s:g} /km3 x {v/1e3:g} km/s"
    if p.has("flux_from_reference"):
        r = p.sub("flux_from_reference")
        pr = float(r.get("probability"))
        a = r("area", "area")
        t = r("duration", "time") / lt.YEAR
        src = r.get("source", "")
        return col.flux_from_reference(pr, a, t), f"-ln(1 - {pr:g}) / ({a:.4g} m2 x {t:.3g} yr) {src}".strip()
    if p.has("spacecdf_altitude"):
        h = p("spacecdf_altitude", "length")
        return col.spacecdf_flux_large(h), f"SpaceCDF screening flux at {h/1e3:g} km"
    raise CaseError(f"{p.where}: give flux_per_m2_yr, spatial_density_per_km3, flux_from_reference "
                    "or spacecdf_altitude")


def _area(p: casefile.QuantityReader) -> tuple[float, str]:
    if p.has("hbr"):
        r = p("hbr", "length")
        return col.hard_body_area(r), f"pi HBR^2, HBR {r:g} m"
    if p.has("areas"):
        a = [units.parse(x, "area") for x in p.get("areas")]
        if len(a) != 2:
            raise CaseError(f"{p.where}.areas: give two areas")
        return col.cross_section(*a), f"(sqrt {a[0]:g} + sqrt {a[1]:g})^2"
    return p("area", "area"), "given"


def run_collision(path: str | Path, eosat1_root=None) -> _result.CaseResult:
    case = _case(path, "c2o.compliance.collision/1", COLLISION_KEYS, eosat1_root)
    base = Path(path).resolve().parent
    rd = case.reader()
    res = _res("collision", case.get("title") or Text("compliance.title.collision"), "collision")
    res.data = {"phases": {}, "measures": {}}
    table = []
    for p in rd.items("phases"):
        bad = p.unknown(PHASE_KEYS)
        if bad:
            raise CaseError(f"{p.where}: unknown keys {bad}")
        measure = p.get("measure", "")
        if measure and measure not in rl.MEASURES:
            raise CaseError(f"{p.where}.measure: unknown measure {measure!r}")
        flux, fsrc = _flux(p)
        area, asrc = _area(p)
        years, tsrc = _duration(p, base, eosat1_root)
        ph = col.Phase(str(p.get("name")), flux, area, years, measure)
        d = ph.evaluate()
        d.update({"flux_basis": fsrc, "area_basis": asrc, "duration_basis": tsrc})
        res.data["phases"][ph.name] = d
        if measure:
            prev = res.data["measures"].get(measure)
            if prev is None or d["probability"] > prev["probability"]:
                res.data["measures"][measure] = {"probability": d["probability"], "phase": ph.name}
        table.append([ph.name, measure or "-", f"{flux:.3g}", f"{area:.4g}", f"{years:.3g}",
                      f"{d['expected_impacts']:.3g}", f"{d['probability']:.3g}"])
        res.number(f"Collision probability, {ph.name}", float(f"{d['probability']:.3g}"), "-",
                   {"flux": flux, "area": area, "years": years},
                   f"N = F A t = {d['expected_impacts']:.4g}; 1 - exp(-N) vs N differ by "
                   f"{100 * (1 - d['probability'] / d['expected_impacts']) if d['expected_impacts'] else 0:.3f} %")
    res.table("collision", ["phase", "measure", "flux_m2_yr", "area_m2", "years", "expected", "probability"], table)
    _reproduce(res, case)
    return res


# ============================================================================ report
REPORT_KEYS = {"mission", "rule_sets", "lifetime", "casualty", "collision", "declared", "evidence",
               "spacecdf"}
MISSION_KEYS = {"name", "apogee", "operations"}


def _measures_from_lifetime(lres, cfg: dict) -> dict[str, rl.Evidence]:
    ev = {}
    for measure, key in (("lifetime_post_mission", "orbit"), ("lifetime_natural", "natural_orbit")):
        name = cfg.get(key)
        if not name:
            continue
        vals = {k: v * lt.YEAR for k, v in lres.data["lifetime_yr"].get(name, {}).items()}
        if not vals:
            raise CaseError(f"report.lifetime.{key}: no orbit named {name!r} in the lifetime case")
        prob = (lres.data.get("probabilistic") or {}).get(name)
        if prob:
            vals["p50"] = prob["p50_yr"] * lt.YEAR
            vals["p90"] = prob["p90_yr"] * lt.YEAR
        ev[measure] = rl.Evidence(measure, vals, Text(
            "compliance.method.lifetime_ensemble" if prob else "compliance.method.lifetime", {"orbit": name}))
    return ev


def run_report(path: str | Path, eosat1_root=None) -> _result.CaseResult:
    case = _case(path, "c2o.compliance.report/1", REPORT_KEYS, eosat1_root)
    base = Path(path).resolve().parent
    rd = case.reader()
    mission = case.get("mission") or {}
    bad = set(mission) - MISSION_KEYS
    if bad:
        raise CaseError(f"mission: unknown keys {sorted(bad)}")
    res = _res("report", case.get("title") or Text("compliance.title.report"), "report")
    evidence: dict[str, rl.Evidence] = {}
    sub_status = {}

    if rd.sub("mission").has("apogee"):
        evidence["apogee"] = rl.Evidence("apogee", {"value": rd.sub("mission")("apogee", "length")},
                                         Text("compliance.method.mission"), "declared")
    lcfg = case.get("lifetime")
    if lcfg:
        lres = run_lifetime((base / lcfg["case"]).resolve(), eosat1_root)
        evidence.update(_measures_from_lifetime(lres, lcfg))
        sub_status["lifetime"] = lres.passed
    ccfg = case.get("casualty")
    if ccfg:
        cres = run_casualty((base / ccfg["case"]).resolve(), eosat1_root)
        evidence["casualty_expectation"] = rl.Evidence(
            "casualty_expectation", {"value": cres.data["casualty_expectation"]},
            Text("compliance.method.casualty", {"dca": f"{cres.data['casualty_area_m2']:.3g}",
                                                "density": f"{cres.data['population_density_km2']:.3g}"}))
        sub_status["casualty"] = cres.passed
    kcfg = case.get("collision")
    if kcfg:
        kres = run_collision((base / kcfg["case"]).resolve(), eosat1_root)
        for m, d in kres.data["measures"].items():
            evidence[m] = rl.Evidence(m, {"value": d["probability"]},
                                      Text("compliance.method.collision", {"phase": d["phase"]}))
        sub_status["collision"] = kres.passed
    dec = rd.sub("declared")
    for m in (case.get("declared") or {}):
        item = dec.sub(m)
        if m not in rl.MEASURES:
            raise CaseError(f"declared: unknown measure {m!r}")
        bad = item.unknown({"value", "source"})
        if bad:
            raise CaseError(f"declared.{m}: unknown keys {bad}")
        raw_v = item.r.get("value")
        if casefile.is_ref(raw_v):
            v = float(item.d["value"])
        else:
            v = rl.parse_value(m, item.d["value"], f"declared.{m}")
        if m in evidence:
            raise CaseError(f"declared.{m}: the measure is already computed by an analysis")
        evidence[m] = rl.Evidence(m, {"value": v}, Text("compliance.method.declared",
                                                        {"source": item.get("source", "-")}), "declared")

    imported = [rl.load_evidence((base / p).resolve()) for p in (case.get("evidence") or [])]

    sets = [rl.load_rules(s if s in rl.SHIPPED else (base / s).resolve())
            for s in (case.get("rule_sets") or ["ised", "esa", "iadc", "fcc"])]
    rows = []
    table = []
    for rs in sets:
        for rule in rs.rules:
            row = rl.evaluate(rule, evidence)
            beside = []
            for imp in imported:
                vals = imp.values.get(rule.measure)
                if not vals:
                    continue
                v = vals.get(rule.statistic, vals.get("value", next(iter(vals.values()))))
                ok = rule.passes(v)
                beside.append({"tool": imp.tool, "version": imp.version, "value": v,
                               "value_text": rl.display(rule.measure, v), "verdict": rl.PASS if ok else rl.FAIL})
            row["imported"] = beside
            rows.append(row)
            status = rule.status if rule.status == "V" else "[TO CONFIRM]"
            table.append([rule.id, rule.clause, Text(en=rule.requirement, fr=rule.requirement_fr),
                          row["limit"], row["value_text"],
                          _stat(row["statistic"]), row["method"] or "-",
                          Join([Join([f"{b['tool']} {b['version']}: {b['value_text']} (", verdict(b["verdict"]), ")"])
                                for b in beside], "; ") if beside else "-",
                          verdict(row["verdict"]), status])
            if rule.note:
                res.note(Join([rule.id, ": ", Text(en=rule.note, fr=rule.note_fr)]))
            if row["verdict"] in (rl.PASS, rl.FAIL):
                res.check(f"{rule.id}: {rule.measure} {row['limit']}", row["verdict"] == rl.PASS,
                          f"{row['value_text']} ({rule.statistic})", key="compliance.check.rule",
                          kw={"rule": rule.id, "measure": rule.measure, "limit": row["limit"]})
            for b in beside:
                if b["verdict"] != row["verdict"] and row["verdict"] in (rl.PASS, rl.FAIL):
                    res.note(("compliance.note.disagree", {"rule": rule.id, "tool": b["tool"]}))
    res.table("evidence", ["rule", "clause", "requirement", "limit", "value", "statistic", "method",
                           "imported", "verdict", "status"], table)
    res.data["rules"] = rows
    res.data["rule_sets"] = {rs.id: {"document": rs.document, "url": rs.url, "note": rs.note} for rs in sets}
    res.data["imported"] = [{"tool": i.tool, "version": i.version, "date": i.date, "file": i.file,
                             "note": i.note} for i in imported]
    res.data["analyses_passed"] = sub_status
    res.data["summary"] = {v: sum(1 for r in rows if r["verdict"] == v)
                           for v in (rl.PASS, rl.FAIL, rl.OPEN, rl.NA, rl.INFO)}
    for k, ok in sub_status.items():
        res.check(f"{k} analysis checks pass", ok, "", key="compliance.check.analysis", kw={"analysis": k})

    sc = case.get("spacecdf")
    if sc:
        res.data["spacecdf_assess_disposal"] = _spacecdf_assess(rd.sub("spacecdf"))
        res.note(("compliance.note.spacecdf_beside", {}))
    for imp in imported:
        res.note(("compliance.note.imported", {"tool": imp.tool, "version": imp.version, "date": imp.date}))
    _reproduce(res, case)
    return res


SPACECDF_KEYS = {"altitude", "eccentricity", "mass", "launch_year", "operations", "has_propulsion",
                 "bus_area", "smallest_dimension", "sail_area", "scenarios"}


def _spacecdf_assess(sc: casefile.QuantityReader) -> dict:
    bad = sc.unknown(SPACECDF_KEYS)
    if bad:
        raise CaseError(f"spacecdf: unknown keys {bad}")
    d = spacecdf.disposal()
    dev = None
    if sc.has("sail_area"):
        dev = d.DragDevice(deployed_area_m2=sc("sail_area", "area"))
    out = d.assess_disposal(
        altitude_km=sc("altitude", "length") / 1e3, eccentricity=float(sc.get("eccentricity", 0.0)),
        mass_kg=sc("mass", "mass"), launch_year=float(sc.get("launch_year", 2030.5)),
        operations_years=sc("operations", "time", 3 * lt.YEAR) / lt.YEAR, device=dev,
        has_propulsion=bool(sc.get("has_propulsion", False)),
        bus_area_m2=sc("bus_area", "area") if sc.has("bus_area") else None,
        smallest_dimension_cm=units.to(sc("smallest_dimension", "length"), "cm") if sc.has("smallest_dimension") else None,
        scenarios=tuple(sc.get("scenarios", ["strong", "nominal", "weak"])))
    return out.as_dict()


# ============================================================================ dispatch
RUNNERS = {"lifetime": run_lifetime, "casualty": run_casualty, "collision": run_collision,
           "report": run_report}


def run_case(path: str | Path, eosat1_root=None) -> _result.CaseResult:
    """Dispatch on the schema line."""
    schema = str(_read(path).get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.compliance.{kind}/"):
            return fn(path, eosat1_root)
    raise CaseError(f"{path}: schema {schema!r} is not a compliance case")
