"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.mmod.flux/1``  cumulative meteoroid and debris flux at chosen sizes, focusing and
  shielding factors, per-face factors, optional particle-in-a-box check
* ``c2o.mmod.ble/1``   critical diameters of single walls for chosen projectiles
* ``c2o.mmod.risk/1``  face-by-face impacts and penetrations, P_NP against wall thickness,
  thickness for a target P_NP, wing impacts, whole-spacecraft impact probabilities

Quantities are strings with units (``"505.8 km"``, ``"10 km/s"``, ``"2.8 g/cm3"``,
``"1.5 mm"``, ``"2 yr"``) or ``{eosat1: <file.yaml:key>}`` references. Bare numbers
are refused for dimensional keys. ``solar_flux_sfu``, ``year`` and probabilities are
plain numbers.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


import yaml

from . import TOOL, __version__, ble, debris, importers, meteoroid, models, risk
from ._core import YEAR_S, casefile, i18n, numbers, units
from .geometry import eosat1_surfaces

SCREEN_BASIS = "NASA-90 screening model: engineering estimate, not for closing a requirement"


class CaseError(ValueError):
    pass


def _t(key: str, lang: str | None, **kw) -> str:
    return i18n.t(key, lang, **kw)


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
    notes: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed, "notes": self.notes,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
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
    return x == "eosat1"


def _load(path, schema: str, allowed: set[str], eosat1_root=None):
    path = Path(path)
    raw = _read(path)
    cfg = None
    if _has_ref(raw):
        from c2o_core import eosat1
        cfg = eosat1.load(eosat1_root) if eosat1_root else eosat1.load()
    try:
        doc = casefile.load_case(path, schema, allowed | {"title", "note"}, eosat1=cfg)
    except casefile.CaseError as exc:
        raise CaseError(str(exc)) from exc
    doc["_raw"] = raw
    doc["_cfg"] = cfg
    return doc, path.parent


def _sub(d: dict | None, allowed: set[str], where: str) -> dict:
    d = d or {}
    if not isinstance(d, dict):
        raise CaseError(f"{where}: expected a mapping")
    unknown = set(d) - allowed - {"note"}
    if unknown:
        raise CaseError(f"{where}: unknown keys {sorted(unknown)}")
    return d


def _q(value, raw, dim: str, key: str) -> float:
    """A resolved EOSAT-1 reference (already SI) or a string with units."""
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        return float(value)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if dim == "dimensionless":
            return float(value)
        raise CaseError(f"{key}: give a unit (for example \"{value} {_HINT.get(dim, '')}\")".rstrip())
    if dim == "density":
        return parse_density(value, key)
    try:
        return units.parse(value, dim)
    except Exception as exc:
        raise CaseError(f"{key}: {exc}") from exc


_HINT = {"length": "mm", "velocity": "km/s", "density": "g/cm3", "time": "yr", "angle": "deg", "area": "m2"}


def parse_density(text, key: str = "density") -> float:
    """``"2.8 g/cm3"`` or ``"2800 kg/m3"`` -> kg/m^3. (c2o_core.units has no g/cm3.)"""
    s = str(text).strip()
    for suf in ("g/cm3", "g/cm^3", "g cm-3"):
        if s.endswith(suf):
            try:
                return float(s[: -len(suf)]) * 1e3
            except ValueError as exc:
                raise CaseError(f"{key}: cannot read {text!r}") from exc
    try:
        return units.parse(s, "density")
    except Exception as exc:
        raise CaseError(f"{key}: {exc}") from exc


def _qlist(v, raw, dim, key):
    if isinstance(v, list):
        rr = raw if isinstance(raw, list) else [None] * len(v)
        return [_q(x, y, dim, f"{key}[{i}]") for i, (x, y) in enumerate(zip(v, rr))]
    return [_q(v, raw, dim, key)]


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                  inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind, basis=basis))


ORBIT_KEYS = {"altitude", "inclination", "year", "solar_flux_sfu", "altitude_from_tle"}
DEBRIS_KEYS = {"model", "file", "speed", "density", "azimuth_half_width", "n_az", "table"}
MET_KEYS = {"speed", "density", "mass_density", "focusing", "k_motion", "angle", "shielding", "n_theta"}


def _orbit(case, raw, cfg) -> dict:
    o = _sub(case.get("orbit"), ORBIT_KEYS, "orbit")
    ro = raw.get("orbit") or {}
    out = {}
    if o.get("altitude_from_tle"):
        if cfg is None:
            from c2o_core import eosat1
            cfg = eosat1.load()
        from .altitude import mean_geodetic_altitude
        out["alt_m"] = mean_geodetic_altitude(cfg.orbit.tle1, cfg.orbit.tle2)
        out["alt_source"] = "mean WGS-84 geodetic altitude, SGP4 track 24 h from the EOSAT-1 TLE epoch, 30 s"
    elif "altitude" in o:
        out["alt_m"] = _q(o["altitude"], ro.get("altitude"), "length", "orbit.altitude")
        out["alt_source"] = "case file"
    else:
        raise CaseError("orbit: give altitude or altitude_from_tle: true")
    if "inclination" in o:
        out["i_rad"] = _q(o["inclination"], ro.get("inclination"), "angle", "orbit.inclination")
    out["year"] = float(o.get("year", 2027.0))
    if "solar_flux_sfu" in o:
        out["s_sfu"] = float(o["solar_flux_sfu"])
    return out


def _environment(case, raw, base: Path, orb: dict, lang=None) -> tuple[risk.Environment, list[str]]:
    d = _sub(case.get("debris"), DEBRIS_KEYS, "debris")
    rd = raw.get("debris") or {}
    m = _sub(case.get("meteoroids"), MET_KEYS, "meteoroids")
    rm = raw.get("meteoroids") or {}
    notes = []
    model = d.get("model", "nasa90")
    if model == "nasa90":
        if "i_rad" not in orb or "s_sfu" not in orb:
            raise CaseError("the NASA-90 model needs orbit.inclination and orbit.solar_flux_sfu")
        dm = "nasa90"
        notes.append(_t("mmod.note.screening", lang))
    elif model in ("ordem_sizeflux", "ordem_bfly", "table"):
        if "file" not in d:
            raise CaseError(f"debris.model {model} needs debris.file")
        f = (base / d["file"]).resolve()
        if model == "ordem_sizeflux":
            dm = importers.read_ordem_sizeflux(f)
        elif model == "ordem_bfly":
            dm = importers.read_ordem_bfly(f)
            notes.append(_t("mmod.note.bfly", lang))
        else:
            t = _sub(d.get("table"), {"diameter_col", "flux_col", "diameter_unit", "flux_per", "kind", "source"},
                     "debris.table")
            dm = importers.read_table(f, **t)
    else:
        raise CaseError(f"debris.model must be nasa90, ordem_sizeflux, ordem_bfly or table, not {model!r}")
    pj = models.load("projectiles")
    env = risk.Environment(
        alt_m=orb["alt_m"], i_rad=orb.get("i_rad", 0.0), year=orb["year"], s_sfu=orb.get("s_sfu", 0.0),
        debris_model=dm,
        debris_speed_m_s=_q(d["speed"], rd.get("speed"), "velocity", "debris.speed") if "speed" in d
        else pj["debris"]["speed_km_s"] * 1e3,
        debris_density_kg_m3=_q(d["density"], rd.get("density"), "density", "debris.density") if "density" in d
        else pj["debris"]["density_g_cm3"] * 1e3,
        azimuth_half_width_rad=_q(d["azimuth_half_width"], rd.get("azimuth_half_width"), "angle",
                                  "debris.azimuth_half_width") if "azimuth_half_width" in d else math.pi / 2,
        n_az=int(d.get("n_az", 3601)),
        met_speed_m_s=_q(m["speed"], rm.get("speed"), "velocity", "meteoroids.speed") if "speed" in m
        else pj["meteoroid"]["speed_km_s"] * 1e3,
        met_density_kg_m3=_q(m["density"], rm.get("density"), "density", "meteoroids.density") if "density" in m
        else pj["meteoroid"]["density_g_cm3"] * 1e3,
        met_mass_density=(parse_density(m["mass_density"]) if isinstance(m.get("mass_density"), str)
                          and "/" in m["mass_density"] else m.get("mass_density", "spenvis_piecewise")),
        focusing=m.get("focusing", "spenvis"), k_motion=m.get("k_motion"),
        shielding_method=m.get("shielding", "closed"), meteoroid_angle=m.get("angle", "joint"),
        n_theta=int(m.get("n_theta", 400)))
    for v in (env.debris_speed_m_s, env.met_speed_m_s):
        if ble.validity_notes(v):
            notes.append(_t("mmod.note.speed", lang, v=f"{v / 1e3:g}"))
    return env, notes


def _geometry(case, raw, cfg):
    g = case.get("geometry", "eosat1")
    if g == "eosat1":
        if cfg is None:
            from c2o_core import eosat1
            cfg = eosat1.load()
        faces, wings, prov = eosat1_surfaces(cfg)
        return faces, wings, {"from": "EOSAT-1 geometry.yaml (NOMINAL attitude: +X ram, -Z nadir)", **prov}
    g = _sub(g, {"faces", "wings"}, "geometry")
    rg = raw.get("geometry") or {}
    faces = []
    for i, f in enumerate(g.get("faces", [])):
        _sub(f, {"name", "area", "normal"}, f"geometry.faces[{i}]")
        faces.append(risk.Surface(str(f["name"]), _q(f["area"], rg["faces"][i].get("area"), "area",
                                                     f"geometry.faces[{i}].area"),
                                  tuple(float(x) for x in f["normal"])))
    wings = None
    if g.get("wings"):
        w = _sub(g["wings"], {"area", "axis"}, "geometry.wings")
        wings = risk.Wings(_q(w["area"], rg["wings"].get("area"), "area", "geometry.wings.area"),
                           tuple(float(x) for x in w.get("axis", [0, 1, 0])))
    return faces, wings, {"from": "case file"}


def _wall(case, raw) -> tuple[ble.Wall, list[float]]:
    w = _sub(case.get("wall"), {"material", "thickness", "density", "bhn", "sound_speed"}, "wall")
    rw = raw.get("wall") or {}
    if "thickness" not in w:
        raise CaseError("wall.thickness is required")
    ts = _qlist(w["thickness"], rw.get("thickness"), "length", "wall.thickness")
    base = ble.Wall.of(w.get("material", "al6061-t6"), ts[0])
    kw = {}
    if "density" in w:
        kw["density_kg_m3"] = _q(w["density"], rw.get("density"), "density", "wall.density")
    if "bhn" in w:
        kw["bhn"] = float(w["bhn"])
    if "sound_speed" in w:
        kw["sound_speed_m_s"] = _q(w["sound_speed"], rw.get("sound_speed"), "velocity", "wall.sound_speed")
    if kw:
        from dataclasses import replace
        base = replace(base, material=base.material + " (modified)", **kw)
    return base, ts


def _mm(x):
    return x * 1e3


def _per_yr(f):
    return f * YEAR_S


# ------------------------------------------------------------------ flux
FLUX_KEYS = {"orbit", "sizes", "debris", "meteoroids", "geometry", "particle_in_box", "checks"}


def run_flux(path, eosat1_root=None, lang=None) -> CaseResult:
    case, base = _load(path, "c2o.mmod.flux/1", FLUX_KEYS, eosat1_root)
    raw, cfg = case["_raw"], case["_cfg"]
    orb = _orbit(case, raw, cfg)
    env, notes = _environment(case, raw, base, orb, lang)
    res = CaseResult("flux", case.get("title", _t("mmod.title.flux", lang)), {}, notes=notes)
    eta = env.eta
    G = env.met_enhancement()
    xi = env.xi_mean
    res.data["orbit"] = {"altitude_km": orb["alt_m"] / 1e3, "altitude_source": orb["alt_source"],
                         "inclination_deg": math.degrees(env.i_rad), "year": env.year, "S_sfu": env.s_sfu}
    res.data["meteoroid_factors"] = {"focusing": env.focusing, "G": G, "xi_mean": xi, "eta_deg": math.degrees(eta),
                                     "xi_mean_sphere_grid": meteoroid.sphere_visible_fraction(eta)}
    if env.focusing == "spenvis":
        res.data["meteoroid_factors"]["ecss_table_j6"] = meteoroid.ecss_table_factors(env.alt_m)
    inp = {"orbit": res.data["orbit"]}
    _row(res.rows, _t("mmod.row.G", lang), G, "-", inp, f"ECSS Table J-6 G_bar "
         f"{meteoroid.ecss_table_factors(env.alt_m)['G_bar']:.3f} (velocity-weighted)")
    _row(res.rows, _t("mmod.row.xi", lang), xi, "-", inp,
         f"sphere-average grid {res.data['meteoroid_factors']['xi_mean_sphere_grid']:.6f}")
    sizes = _qlist(case.get("sizes", ["0.1 mm", "1 mm", "1 cm", "10 cm"]), raw.get("sizes"), "length", "sizes")
    table = []
    res.data["sizes"] = []
    for d in sizes:
        fd = float(env.debris_stream_normal(d))
        fm = float(env.met_flux(d))
        row = {"d_mm": _mm(d), "debris_stream_normal_per_m2_yr": _per_yr(fd),
               "debris_tumbling_per_m2_yr": _per_yr(fd) / 4.0,
               "grun_plate_per_m2_yr": _per_yr(fm), "met_corrected_per_m2_yr": _per_yr(fm) * G * xi}
        res.data["sizes"].append(row)
        table.append([f"{_mm(d):g}", f"{row['debris_tumbling_per_m2_yr']:.4g}",
                      f"{row['debris_stream_normal_per_m2_yr']:.4g}", f"{row['grun_plate_per_m2_yr']:.4g}",
                      f"{row['met_corrected_per_m2_yr']:.4g}"])
        _row(res.rows, _t("mmod.row.debris_flux", lang, d=f"{_mm(d):g}"), row["debris_tumbling_per_m2_yr"],
             "m^-2 yr^-1", {"d": d, **inp}, "stream-normal / 4",
             kind="estimated" if env.screening else "calculated", basis=SCREEN_BASIS if env.screening else "")
        _row(res.rows, _t("mmod.row.grun_flux", lang, d=f"{_mm(d):g}"), row["grun_plate_per_m2_yr"],
             "m^-2 yr^-1", {"d": d, "density": str(env.met_mass_density)}, "ECSS Table J-5 reproduced (benchmarks)")
    res.tables.append((_t("mmod.table.flux", lang), [_t(k, lang) for k in (
        "mmod.col.d_mm", "mmod.col.debris_tumbling", "mmod.col.debris_normal", "mmod.col.grun_plate",
        "mmod.col.grun_corrected")], table))
    if "geometry" in case:
        faces, wings, gprov = _geometry(case, raw, cfg)
        ft = []
        res.data["faces"] = {}
        for s in faces:
            ub = meteoroid.unblocked_fraction(s.normal, eta, "closed")
            ubg = meteoroid.unblocked_fraction(s.normal, eta, "grid")
            df = risk.debris_face_factor(s.normal, env.azimuth_half_width_rad, env.n_az)
            dfc = risk.debris_face_factor_closed(s.normal, env.azimuth_half_width_rad)
            res.data["faces"][s.name] = {"area_m2": s.area_m2, "unblocked": ub, "unblocked_grid": ubg,
                                         "debris_factor": df, "debris_factor_closed": dfc}
            ft.append([s.name, f"{s.area_m2:.4f}", f"{ub:.4f}", f"{df:.4f}"])
        if wings:
            res.data["wings"] = {"area_m2": wings.area_m2,
                                 "debris_factor": risk.wing_debris_factor(env.azimuth_half_width_rad),
                                 "debris_factor_grid": risk.wing_debris_factor_grid(env.azimuth_half_width_rad)}
        res.data["geometry"] = gprov
        res.tables.append((_t("mmod.table.faces", lang), [_t(k, lang) for k in (
            "mmod.col.face", "mmod.col.area_m2", "mmod.col.unblocked", "mmod.col.debris_factor")], ft))
    pib = case.get("particle_in_box")
    if pib:
        p = _sub(pib, {"objects", "shell", "speed", "min_size", "source"}, "particle_in_box")
        rp = raw["particle_in_box"]
        lo, hi = _qlist(p["shell"], rp["shell"], "length", "particle_in_box.shell")
        v = _q(p.get("speed", "10 km/s"), rp.get("speed", "10 km/s"), "velocity", "particle_in_box.speed")
        dmin = _q(p["min_size"], rp["min_size"], "length", "particle_in_box.min_size")
        r_e = 6378.137e3
        fp = debris.particle_in_box_flux(float(p["objects"]), r_e + lo, r_e + hi, v)
        fm = float(env.debris_stream_normal(dmin))
        res.data["particle_in_box"] = {"objects": p["objects"], "source": p.get("source", ""),
                                       "flux_per_m2_yr": _per_yr(fp), "model_per_m2_yr": _per_yr(fm),
                                       "ratio": fp / fm}
        _row(res.rows, _t("mmod.row.pib", lang, d=f"{_mm(dmin):g}"), _per_yr(fp), "m^-2 yr^-1",
             p, f"model {_per_yr(fm):.3g}; ratio {fp/fm:.2f}")
        res.checks.append(Check(_t("mmod.check.pib", lang),
                                1 / 3 <= fp / fm <= 3, f"ratio {fp/fm:.2f}"))
    return res


# ------------------------------------------------------------------ ble
BLE_KEYS = {"wall", "projectiles", "modes", "checks"}


def run_ble(path, eosat1_root=None, lang=None) -> CaseResult:
    case, base = _load(path, "c2o.mmod.ble/1", BLE_KEYS, eosat1_root)
    raw = case["_raw"]
    wall, ts = _wall(case, raw)
    modes = case.get("modes", ["perforation"])
    projs = []
    for i, pj in enumerate(case.get("projectiles") or []):
        _sub(pj, {"name", "density", "speed", "angle"}, f"projectiles[{i}]")
        rp = raw["projectiles"][i]
        ang = _q(pj.get("angle", "0 deg"), rp.get("angle", "0 deg"), "angle", f"projectiles[{i}].angle")
        projs.append((str(pj["name"]), _q(pj["density"], rp["density"], "density", f"projectiles[{i}].density"),
                      _q(pj["speed"], rp["speed"], "velocity", f"projectiles[{i}].speed"), ang))
    if not projs:
        raise CaseError("give projectiles: [{name, density, speed, angle}]")
    res = CaseResult("ble", case.get("title", _t("mmod.title.ble", lang)),
                     {"wall": {"material": wall.material, "density_kg_m3": wall.density_kg_m3, "bhn": wall.bhn,
                               "sound_speed_m_s": wall.sound_speed_m_s}, "critical_diameter_mm": {}})
    head = [_t("mmod.col.wall_mm", lang)] + [_t("mmod.col.dc_proj", lang, name=n, mode=_t(f"mmod.mode.{m}", lang))
                                             for n, *_ in projs for m in modes]
    table = []
    for t in ts:
        w = ble.Wall(t, wall.density_kg_m3, wall.bhn, wall.sound_speed_m_s, wall.material)
        row = [f"{_mm(t):g}"]
        res.data["critical_diameter_mm"][f"{_mm(t):g}"] = {}
        for name, rho, v, ang in projs:
            for mode in modes:
                dc = ble.critical_diameter(w, rho, v, math.cos(ang), mode)
                back = ble.thickness_for(dc, rho, v, math.cos(ang), w, mode)
                res.data["critical_diameter_mm"][f"{_mm(t):g}"][f"{name}/{mode}"] = _mm(dc)
                row.append(f"{_mm(dc):.3f}")
                _row(res.rows, _t("mmod.row.dcrit", lang, mode=_t(f"mmod.mode.{mode}", lang), name=name,
                                  t=f"{_mm(t):g}", material=wall.material), _mm(dc), "mm",
                     {"t": t, "rho": rho, "v": v, "angle": ang, "wall": wall.__dict__},
                     f"k P_inf(d_c) = {_mm(back):.6g} mm (round trip)")
        table.append(row)
    for name, rho, v, ang in projs:
        if ble.validity_notes(v):
            res.notes.append(f"{name}: " + _t("mmod.note.speed", lang, v=f"{v / 1e3:g}"))
        if math.degrees(ang) > 45.0:
            res.notes.append(f"{name}: " + _t("mmod.note.angle", lang))
    res.tables.append((_t("mmod.table.ble", lang), head, table))
    return res


# ------------------------------------------------------------------ risk
RISK_KEYS = {"orbit", "exposure", "geometry", "wall", "debris", "meteoroids", "outputs", "checks", "damage"}


def run_risk(path, eosat1_root=None, lang=None) -> CaseResult:
    case, base = _load(path, "c2o.mmod.risk/1", RISK_KEYS, eosat1_root)
    raw, cfg = case["_raw"], case["_cfg"]
    orb = _orbit(case, raw, cfg)
    env, notes = _environment(case, raw, base, orb, lang)
    faces, wings, gprov = _geometry(case, raw, cfg)
    wall, ts = _wall(case, raw)
    T = _q(case.get("exposure", "2 yr"), raw.get("exposure", "2 yr"), "time", "exposure")
    mode = case.get("damage", "perforation")
    out = _sub(case.get("outputs"), {"pnp_target", "wing_thresholds", "impact_thresholds"}, "outputs")
    rout = raw.get("outputs") or {}
    kind = "estimated" if env.screening else "calculated"
    basis = SCREEN_BASIS if env.screening else ""
    res = CaseResult("risk", case.get("title", _t("mmod.title.risk", lang)), {}, notes=notes)
    res.data["inputs"] = {"altitude_km": orb["alt_m"] / 1e3, "altitude_source": orb["alt_source"],
                          "inclination_deg": math.degrees(env.i_rad), "year": env.year, "S_sfu": env.s_sfu,
                          "exposure_yr": T / YEAR_S, "debris_model": getattr(env.debris_model, "source", env.debris_model),
                          "debris_speed_km_s": env.debris_speed_m_s / 1e3,
                          "debris_density_g_cm3": env.debris_density_kg_m3 / 1e3,
                          "meteoroid_speed_km_s": env.met_speed_m_s / 1e3,
                          "meteoroid_density_g_cm3": env.met_density_kg_m3 / 1e3,
                          "meteoroid_angle": env.meteoroid_angle, "focusing": env.focusing,
                          "wall": {"material": wall.material, "density_kg_m3": wall.density_kg_m3, "bhn": wall.bhn,
                                   "sound_speed_m_s": wall.sound_speed_m_s}, "damage": mode, "geometry": gprov}
    res.data["factors"] = {"G": env.met_enhancement(), "xi_mean": env.xi_mean, "eta_deg": math.degrees(env.eta)}
    inputs = res.data["inputs"]
    by_t = {}
    table = []
    for t in ts:
        w = ble.Wall(t, wall.density_kg_m3, wall.bhn, wall.sound_speed_m_s, wall.material)
        r = risk.body_risk(faces, w, env, T, mode)
        by_t[f"{_mm(t):g}"] = {"faces": r.faces, "N_total": r.n_total, "N_debris": r.n_debris, "N_met": r.n_met,
                               "PNP": r.pnp, "dcrit_debris_normal_mm": _mm(r.dcrit_debris_normal_m),
                               "dcrit_met_normal_mm": _mm(r.dcrit_met_normal_m)}
        table.append([f"{_mm(t):g}", f"{_mm(r.dcrit_debris_normal_m):.3f}", f"{_mm(r.dcrit_met_normal_m):.3f}",
                      f"{r.n_debris:.4g}", f"{r.n_met:.4g}", f"{r.n_total:.4g}", f"{r.pnp:.4f}"])
        _row(res.rows, _t("mmod.row.n", lang, mode=_t(f"mmod.mode.{mode}", lang), t=f"{_mm(t):g}"), r.n_total, "-", {"t": t, **inputs},
             f"sum of faces; debris share {r.n_debris / r.n_total:.3f}", kind, basis)
        _row(res.rows, _t("mmod.row.pnp", lang, t=f"{_mm(t):g}"), r.pnp, "-", {"t": t, **inputs}, f"exp(-{r.n_total:.4g})",
             kind, basis)
    res.data["by_thickness"] = by_t
    res.tables.append((_t("mmod.table.risk", lang), [_t(k, lang) for k in (
        "mmod.col.wall_mm", "mmod.col.dc_debris", "mmod.col.dc_met", "mmod.col.n_debris", "mmod.col.n_met",
        "mmod.col.n_total", "mmod.col.pnp")], table))
    ft = []
    for t_key, v in by_t.items():
        for f, x in v["faces"].items():
            ft.append([t_key, f, f"{x['debris']:.4g}", f"{x['met']:.4g}"])
    res.tables.append((_t("mmod.table.risk_faces", lang), [_t(k, lang) for k in (
        "mmod.col.wall_mm", "mmod.col.face", "mmod.col.n_debris", "mmod.col.n_met")], ft))
    if "pnp_target" in out:
        target = float(out["pnp_target"])
        tt = risk.thickness_for_pnp(faces, wall, env, T, target, mode=mode)
        res.data["thickness_for_pnp_mm"] = {f"{target:g}": _mm(tt)}
        chk = risk.body_risk(faces, ble.Wall(tt, wall.density_kg_m3, wall.bhn, wall.sound_speed_m_s), env, T, mode)
        _row(res.rows, _t("mmod.row.t_pnp", lang, p=f"{target:g}"), _mm(tt), "mm", {"pnp": target, **inputs},
             f"P_NP at that thickness {chk.pnp:.6f}", kind, basis)
    if wings is not None:
        res.data["wings"] = {"area_m2": wings.area_m2, "debris_factor": risk.wing_debris_factor(env.azimuth_half_width_rad)}
        for d in _qlist(out.get("wing_thresholds", ["0.1 mm", "1 mm"]), rout.get("wing_thresholds"), "length",
                        "outputs.wing_thresholds"):
            wi = risk.wing_impacts(wings, d, env, T)
            res.data["wings"][f"impacts_ge_{_mm(d):g}mm"] = wi
            _row(res.rows, _t("mmod.row.wing", lang, d=f"{_mm(d):g}"), wi["total"], "-",
                 {"d": d, **inputs}, f"debris {wi['debris']:.4g} + meteoroid {wi['met']:.4g}", kind, basis)
    a_eff = risk.effective_debris_area(faces, wings, env)
    res.data["A_eff_debris_m2"] = a_eff
    res.data["p_impact_debris"] = {}
    for d in _qlist(out.get("impact_thresholds", ["1 mm", "1 cm", "10 cm"]), rout.get("impact_thresholds"),
                    "length", "outputs.impact_thresholds"):
        p = risk.p_impact_debris(d, a_eff, env, T)
        res.data["p_impact_debris"][f"ge_{_mm(d):g}mm"] = p
        _row(res.rows, _t("mmod.row.p_impact", lang, d=f"{_mm(d):g}"), p, "-", {"d": d, "A": a_eff, **inputs},
             f"1 - exp(-F A_eff T), A_eff {a_eff:.4f} m2", kind, basis)
    chk = _sub(case.get("checks"), {"pnp_min", "p_impact_max"}, "checks")
    rchk = raw.get("checks") or {}
    if "pnp_min" in chk:
        c = _sub(chk["pnp_min"], {"value", "thickness"}, "checks.pnp_min")
        t = _q(c["thickness"], rchk["pnp_min"]["thickness"], "length", "checks.pnp_min.thickness")
        r = risk.body_risk(faces, ble.Wall(t, wall.density_kg_m3, wall.bhn, wall.sound_speed_m_s), env, T, mode)
        res.checks.append(Check(_t("mmod.check.pnp_min", lang, t=f"{_mm(t):g}", value=c["value"]), r.pnp >= float(c["value"]),
                                f"P_NP {r.pnp:.4f}"))
    if "p_impact_max" in chk:
        c = _sub(chk["p_impact_max"], {"value", "min_size", "source"}, "checks.p_impact_max")
        d = _q(c["min_size"], rchk["p_impact_max"]["min_size"], "length", "checks.p_impact_max.min_size")
        p = risk.p_impact_debris(d, a_eff, env, T)
        res.checks.append(Check(_t("mmod.check.p_impact_max", lang, d=f"{_mm(d):g}", value=c["value"])
                                + (f" ({c['source']})" if c.get("source") else ""), p <= float(c["value"]),
                                f"{p:.4f}"))
    return res


RUNNERS = {"flux": run_flux, "ble": run_ble, "risk": run_risk}


def run_case(path, eosat1_root=None, lang=None) -> CaseResult:
    """Dispatch on the schema line."""
    schema = str(_read(Path(path)).get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.mmod.{kind}/"):
            return fn(path, eosat1_root, lang)
    raise CaseError(f"{path}: schema {schema!r} is not an mmod case")
