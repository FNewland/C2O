"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.radenv.spectra/1`` orbit-average trapped spectra, mission fluences,
  solar-proton fluence and geomagnetic transmission
* ``c2o.radenv.dose/1``    dose-depth (solid sphere, slab), TID with a margin
* ``c2o.radenv.sector/1``  sector dose at a point of a box model
* ``c2o.radenv.see/1``     SEE rates for a device, SEL probability, EDAC scrubbing
* ``c2o.radenv.ddd/1``     solar-cell DDD and remaining factor, detector DDEF

Quantities with units are strings (``"2.5 mm Al"``, ``"3 yr"``, ``"20 krad"``,
``"10 MeV"``) or ``{eosat1: <file.yaml:key>}`` references; see ``runits``.
Every result states the validation status of the method that produced it
(TOOL_MAP principle 6): ``validated`` (a published benchmark passes) or
``engineering estimate``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from . import TOOL, __version__
from . import ddd as _ddd
from . import dose as _dose
from . import runits as ru
from . import sector as _sector
from . import see as _see
from . import solar as _solar
from ._core import casefile, i18n, numbers
from .spectra import Spectrum, eosat1_trapped

#: Validation status of each method (README "Validation"; VALIDATION.md section 2).
METHOD_STATUS = {
    "range_energy": ("validated", "NIST PSTAR/ESTAR published tables (benchmarks nist_*)"),
    "let_charge": ("validated", "ECSS-E-HB-10-12A eq. 15, 22.5 MeV/pC"),
    "trapped_spectra": ("engineering estimate",
                        "AP-8/AE-8 model output through IRBEM; SPENVIS comparison (D3 Appendix C R2) open"),
    "esp": ("validated", "ECSS-E-ST-10-04C Rev.1 Table I-4"),
    "cutoff": ("validated", "ECSS-E-ST-10-04C Rev.1 eq. B-14 and the SPENVIS rigidity formula"),
    "dose_csda_protons": ("validated", "SHIELDOSE-2 v2.10 run on the same spectra, within 10 %"),
    "dose_csda_total": ("engineering estimate",
                        "electron term conservative: CSDA total 1.35 x SHIELDOSE-2 at 2.5 mm Al (VALIDATION.md)"),
    "dose_shieldose2": ("reference code", "SHIELDOSE-2 v2.10 (Seltzer 1994) through IRBEM; no published numerical case"),
    "sector": ("engineering estimate", "limiting cases only (solid angles, uniform shell, ray-count convergence)"),
    "see": ("engineering estimate", "closed-form step cross section and Monte Carlo only; CREME96/OMERE case (D3 R13) open"),
    "ddd": ("engineering estimate", "NIEL tables reproduced; OMERE solar-cell case (D3 R15) open"),
}


class CaseError(ValueError):
    pass


@dataclass
class Check:
    """A pass/fail check; its text comes from the i18n catalogue
    (``radenv.check.<key>`` and ``radenv.check.<key>.detail``) with ``kw``."""
    key: str
    passed: bool
    kw: dict = field(default_factory=dict)

    def name(self, lang: str | None = None) -> str:
        return i18n.t(f"radenv.check.{self.key}", lang, **self.kw)

    def detail(self, lang: str | None = None) -> str:
        return i18n.t(f"radenv.check.{self.key}.detail", lang, **self.kw)


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    methods: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def status(self, lang: str | None = None) -> dict[str, dict]:
        return {m: {"status": i18n.t(f"radenv.status.{METHOD_STATUS[m][0]}", lang),
                    "basis": i18n.t(f"radenv.basis.{m}", lang)} for m in self.methods}

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed, "methods": self.status(),
                "checks": [{"name": c.name(), "passed": c.passed, "detail": c.detail()} for c in self.checks],
                "result": _plain(self.data)}

    def get(self, path: str):
        """Value by a ``/``-separated path in ``data`` (benchmarks and tests use it),
        e.g. ``3yr_0.95/sector_dose_rad``."""
        x: Any = self.data
        for part in path.split("/"):
            x = x[int(part)] if isinstance(x, list) else x[part]
        return x


def _plain(x):
    if isinstance(x, dict):
        return {str(k): _plain(v) for k, v in x.items() if not str(k).startswith("_")}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    return x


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


def _load(path, schema: str, allowed: set[str], eosat1_root=None) -> tuple[dict, Path]:
    path = Path(path)
    raw = _read(path)
    cfg = None
    if _has_ref(raw):
        from c2o_core import eosat1
        cfg = eosat1.load(eosat1_root) if eosat1_root else eosat1.load()
    doc = casefile.load_case(path, schema, allowed | {"title", "note"}, eosat1=cfg)
    doc["_raw"] = raw
    return doc, path.parent


def _check_keys(d: dict, allowed: set[str], where: str) -> None:
    unknown = set(d or {}) - allowed
    if unknown:
        raise CaseError(f"{where}: unknown keys {sorted(unknown)}")


def _ref(raw) -> bool:
    return isinstance(raw, dict) and set(raw) == {"eosat1"}


def _years(v, raw) -> float:
    """Duration in years: an EOSAT-1 reference (SI seconds) or a string with units."""
    if _ref(raw):
        return float(v) / ru.YEAR_S
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        raise CaseError(f"duration {v!r}: give a unit (for example \"{v} yr\")")
    return ru.years(v)


def _areal(v) -> float:
    return ru.areal_g_cm2(v)


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                  inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind,
                                  basis=basis))


ENV_KEYS = {"years", "confidence", "t0_year", "proton_model", "electron_model", "storm", "cycle",
            "trapped_p_file", "trapped_e_file", "lshell_file"}


def _environment(spec: dict, raw: dict, base: Path, years=None, confidence=None) -> dict:
    """Build the integral-spectrum environment from an ``environment:`` block."""
    spec = spec or {}
    raw = raw or {}
    _check_keys(spec, ENV_KEYS, "environment")
    yrs = years if years is not None else _years(spec.get("years", "3 yr"), raw.get("years"))
    cl = confidence if confidence is not None else float(spec.get("confidence", 0.95))
    tp = te = L = None
    if "trapped_p_file" in spec:
        tp = Spectrum.from_csv(base / spec["trapped_p_file"], "p")
    if "trapped_e_file" in spec:
        te = Spectrum.from_csv(base / spec["trapped_e_file"], "e")
    if "lshell_file" in spec:
        L = np.loadtxt(base / spec["lshell_file"], comments="#", delimiter=",", ndmin=2)[:, 0]
    return _dose.environment(yrs, cl, float(spec.get("t0_year", _dose.EOSAT1_T0_YEAR)),
                             spec.get("proton_model", "AP8MIN"), spec.get("electron_model", "AE8MAX"),
                             L, bool(spec.get("storm", False)), int(spec.get("cycle", 25)), tp, te)


def _cases(spec: dict, raw: dict) -> list[tuple[float, float]]:
    """(years, confidence) pairs: ``cases: [{years: "3 yr", confidence: 0.95}, ...]``."""
    if spec.get("cases"):
        items, raws = spec["cases"], raw.get("cases")
    else:
        env = spec.get("environment") or {}
        items = [{"years": env.get("years", "3 yr"), "confidence": env.get("confidence", 0.95)}]
        raws = [raw.get("environment") or {}]
    out = []
    for i, (c, rc) in enumerate(zip(items, raws)):
        _check_keys(c, {"years", "confidence"}, f"cases[{i}]")
        out.append((_years(c.get("years", "3 yr"), rc.get("years")), float(c.get("confidence", 0.95))))
    return out


def _case_key(years: float, cl: float) -> str:
    return f"{years:g}yr_{cl:g}"


# ------------------------------------------------------------------ spectra
SPECTRA_KEYS = {"environment", "cases", "models", "report_energies_p", "report_energies_e",
                "report_energies_solar", "checks"}


def run_spectra(path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.radenv.spectra/1", SPECTRA_KEYS, eosat1_root)
    raw = case["_raw"]
    res = CaseResult("spectra", case.get("title", "radiation environment spectra"), {},
                     methods=["trapped_spectra", "esp", "cutoff"])
    Ep = [ru.energy_mev(e) for e in case.get("report_energies_p", ["1 MeV", "10 MeV", "30 MeV", "100 MeV"])]
    Ee = [ru.energy_mev(e) for e in case.get("report_energies_e", ["0.5 MeV", "1 MeV", "2 MeV"])]
    Es = [ru.energy_mev(e) for e in case.get("report_energies_solar", ["10 MeV", "30 MeV", "100 MeV"])]
    env0 = case.get("environment", {}) or {}
    _check_keys(env0, ENV_KEYS, "environment")
    models = case.get("models", ["AP8MIN", "AP8MAX", "AE8MIN", "AE8MAX"])
    table = []
    res.data["orbit_average"] = {}
    for m in models:
        sp = eosat1_trapped(m)
        E = Ep if sp.particle == "p" else Ee
        vals = sp.at(E)
        res.data["orbit_average"][m] = {f"{e:g}": float(v) for e, v in zip(E, vals)}
        table.append([m, "cm^-2 s^-1"] + [f"{e:g} MeV: {v:.4g}" for e, v in zip(E, vals)])
        for e, v in zip(E, vals):
            _row(res.rows, f"{m} orbit-average flux > {e:g} MeV", float(v), "cm^-2 s^-1",
                 {"model": m, "E": e}, "IRBEM AE-8/AP-8, EOSAT-1 TLE 7 d; second run identical (D3 Ch. 3)",
                 kind="estimated", basis="AP-8/AE-8 model output")
    L = _solar.eosat1_L()
    res.data["transmission"] = {f"{e:g}": float(t) for e, t in zip(Es, _solar.transmission(Es, L))}
    res.data["transmission_storm"] = {f"{e:g}": float(t) for e, t in zip(Es, _solar.transmission(Es, L, True))}
    res.data["fraction_L_gt_5"] = float(np.mean(L > 5))
    for yrs, cl in _cases(case, raw):
        env = _dose.environment(yrs, cl, float(env0.get("t0_year", _dose.EOSAT1_T0_YEAR)),
                                env0.get("proton_model", "AP8MIN"), env0.get("electron_model", "AE8MAX"),
                                L, bool(env0.get("storm", False)), int(env0.get("cycle", 25)))
        k = _case_key(yrs, cl)
        ay = env["active_years"]
        esp_raw = {f"{e:g}": _solar.esp_fluence(e, ay, cl) for e in Es}
        d = {"years": yrs, "confidence": cl, "active_years": ay,
             "trapped_p_fluence": {f"{e:g}": float(v) for e, v in zip(Ep, env["p"].at(Ep))},
             "trapped_e_fluence": {f"{e:g}": float(v) for e, v in zip(Ee, env["e"].at(Ee))},
             "esp_fluence": esp_raw,
             "esp_transmitted": {f"{e:g}": float(v) for e, v in zip(Es, env["s"].at(Es))}}
        res.data[k] = d
        _row(res.rows, f"Years of high solar activity in {yrs:g} yr from {env['t0_year']:g}", ay, "yr",
             {"t0": env["t0_year"], "years": yrs}, "ECSS-E-ST-10-04C Rev.1 eq. B-1 arithmetic")
        for e in Es:
            _row(res.rows, f"ESP fluence > {e:g} MeV, {cl:.0%}, {ay:.3g} active yr", esp_raw[f'{e:g}'], "cm^-2",
                 {"E": e, "ay": ay, "cl": cl}, "model reproduces ECSS Table I-4 within 0.3 %")
        table.append([f"{k}", f"T_act = {ay:.3g} yr"] +
                     [f"ESP>{e:g}: {esp_raw[f'{e:g}']:.3g} (tr. {d['esp_transmitted'][f'{e:g}']:.3g})" for e in Es])
    res.data["table_i4"] = _solar.table_i4_check()
    worst = max(abs(r["error_pct"]) for r in res.data["table_i4"])
    tol = float((case.get("checks") or {}).get("table_i4_tol_pct", 1.0))
    res.checks.append(Check("esp_i4", worst <= tol, {"err": f"{worst:.2f}", "tol": f"{tol:g}"}))
    res.tables.append(("spectra", ["case", "basis", "values"], [r[:2] + ["; ".join(r[2:])] for r in table]))
    return res


# ------------------------------------------------------------------ dose
DOSE_KEYS = {"environment", "cases", "depths", "method", "report_depth", "tid", "checks"}


def _tid(res: CaseResult, spec: dict, dose_rad: float, what: str) -> None:
    if not spec:
        return
    _check_keys(spec, {"rating", "rdm_required"}, "tid")
    rdm_req = float(spec.get("rdm_required", 2.0))
    rating = ru.dose_rad(spec["rating"]) if "rating" in spec else None
    t = _dose.tid_check(dose_rad, rating, rdm_req)
    res.data.setdefault("tid", {})[what] = t
    _row(res.rows, f"Required part rating for RDM {rdm_req:g} ({what})", t["rating_required_rad"] / 1e3, "krad(Si)",
         {"dose": dose_rad, "rdm": rdm_req}, f"{rdm_req:g} x {dose_rad:.0f} rad")
    if rating is not None:
        res.checks.append(Check("rdm", t["passed"], {"rdm_req": f"{rdm_req:g}", "rating_krad": f"{rating/1e3:g}",
                                                     "what": what, "rdm": f"{t['rdm']:.2f}",
                                                     "rating": f"{rating:.0f}", "dose": f"{dose_rad:.0f}"}))


def run_dose(path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.radenv.dose/1", DOSE_KEYS, eosat1_root)
    raw = case["_raw"]
    depths = [round(ru.mm_al(_areal(x)), 9) for x in case.get("depths", [f"{m} mm Al" for m in _dose.DEPTHS_MM])]
    method = case.get("method", "csda")
    methods = ["csda", "shieldose2"] if method == "both" else [method]
    rep = round(ru.mm_al(_areal(case.get("report_depth", "2.5 mm Al"))), 9)
    if not any(abs(rep - d) < 1e-6 for d in depths):
        depths = sorted(depths + [rep])
    res = CaseResult("dose", case.get("title", "dose-depth"), {"depths_mm": depths},
                     methods=["range_energy", "trapped_spectra", "esp", "cutoff"] +
                     (["dose_csda_protons", "dose_csda_total"] if "csda" in methods else []) +
                     (["dose_shieldose2"] if "shieldose2" in methods else []))
    table = []
    for yrs, cl in _cases(case, raw):
        env = _environment(case.get("environment"), raw.get("environment"), base, yrs, cl)
        k = _case_key(yrs, cl)
        res.data[k] = {}
        for m in methods:
            dd = _dose.dose_depth(env, depths, m)
            res.data[k][m] = dd.to_dict()
            h = dd.at_mm(rep)
            res.data[k][m]["at_report_depth"] = h
            table.append([k, m, f"{rep:g}", f"{h['p']:.0f}", f"{h['e']:.0f}", f"{h['s']:.0f}",
                          f"{h['brem']:.1f}", f"{h['total']:.0f}", f"{h['slab_semi']:.0f}"])
            status = "estimated" if m == "csda" else "calculated"
            _row(res.rows, f"Solid-sphere TID behind {rep:g} mm Al, {yrs:g} yr, ESP {cl:.0%} ({m})",
                 h["total"], "rad(Si)", {"env": k, "depth_mm": rep, "method": m},
                 "proton term vs SHIELDOSE-2 within 10 %; penetrating-fluence route" if m == "csda"
                 else "SHIELDOSE-2 v2.10 via IRBEM",
                 kind=status, basis="CSDA electrons are an upper bound (engineering estimate)" if m == "csda" else "")
            if m == methods[0]:
                _tid(res, case.get("tid"), h["total"], f"{k}, {rep:g} mm Al")
            if m == "csda":
                res.data[k]["proton_check"] = _dose.penetrating_check(env, ru.g_cm2_al(rep))
    res.tables.append(("dose", ["case", "method", "depth_mm", "trapped_p_rad", "trapped_e_rad",
                                "solar_p_rad", "brems_rad", "sphere_total_rad", "slab_rad"], table))
    return res


# ------------------------------------------------------------------ sector
SECTOR_KEYS = {"environment", "cases", "bus_size", "panels", "face_areal_density", "boxes", "point",
               "n_rays", "threshold", "enclosure", "tid", "method"}


def _model(case: dict) -> _sector.BoxModel:
    size = [float(x) for x in case["bus_size"]] if not isinstance(case["bus_size"], str) else None
    if size is None or len(size) != 3:
        raise CaseError("bus_size: give [x, y, z] in m or an eosat1 reference to geometry.yaml:bus.size_m")
    boxes = []
    for i, b in enumerate(case.get("boxes", []) or []):
        _check_keys(b, {"name", "mass_kg", "x", "y", "z"}, f"boxes[{i}]")
        boxes.append(_sector.Box(b["name"], float(b["mass_kg"]), (b["x"][0], b["y"][0], b["z"][0]),
                                 (b["x"][1], b["y"][1], b["z"][1])))
    if "panels" in case:
        masses = {f: float(case["panels"][f]) for f in _sector.FACES}
        return _sector.BoxModel.from_panel_masses(size, masses, boxes)
    if "face_areal_density" in case:
        face = {f: _areal(case["face_areal_density"][f]) for f in _sector.FACES}
        return _sector.BoxModel((size[0] / 2, size[1] / 2, size[2] / 2), face, boxes)
    raise CaseError("give panels {px: mass_kg, ...} or face_areal_density {px: '0.5 g/cm2', ...}")


def run_sector(path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.radenv.sector/1", SECTOR_KEYS, eosat1_root)
    raw = case["_raw"]
    model = _model(case)
    thr = _areal(case.get("threshold", "2.5 mm Al"))
    n = int(case.get("n_rays", 10000))
    point = tuple(float(x) for x in case.get("point", [0, 0, 0]))
    res = CaseResult("sector", case.get("title", "sector dose"),
                     {"face_g_cm2": model.face_g_cm2, "face_mm_al": {f: ru.mm_al(v) for f, v in model.face_g_cm2.items()},
                      "box_density_g_cm3": {b.name: b.density_g_cm3 for b in model.boxes},
                      "modelled_mass_kg": model.modelled_mass_kg, "six_face_fractions": _sector.six_face_fractions(model.half_m)},
                     methods=["range_energy", "trapped_spectra", "esp", "dose_csda_total", "sector"])
    table = []
    first = None
    for yrs, cl in _cases(case, raw):
        env = _environment(case.get("environment"), raw.get("environment"), base, yrs, cl)
        dd = _dose.dose_depth(env, _dose.DEPTHS_MM, case.get("method", "csda"))
        r = _sector.analyse(model, dd.sphere, point, n, thr)
        k = _case_key(yrs, cl)
        sig = r.pop("_sigma")
        r.pop("_names")
        r["sphere_at_threshold_check_rad"] = float(dd.sphere(np.array([thr]))[0])
        r["converge_1800_rays_rad"] = _sector.analyse(model, dd.sphere, point, 1800, thr)["sector_dose_rad"]
        if case.get("enclosure"):
            e = case["enclosure"]
            _check_keys(e, {"extra", "size_m", "to_threshold"}, "enclosure")
            extra = thr - float(sig.min()) if e.get("to_threshold") else _areal(e["extra"])
            r["enclosure"] = _sector.enclosure(sig, dd.sphere, extra, e["size_m"])
        res.data[k] = r
        if first is None:
            first = (k, sig)
        six = sum(fr * float(dd.sphere(np.array([model.face_g_cm2[f]]))[0])
                  for f, fr in res.data["six_face_fractions"].items())
        r["six_face_hand_rad"] = six
        table.append([k, f"{r['sector_dose_rad']:.0f}", f"{r['walls_only_rad']:.0f}",
                      f"{r['sphere_at_min_rad']:.0f}", f"{ru.mm_al(r['sigma_min_g_cm2']):.2f}",
                      f"{100*r['frac_rays_below_threshold']:.1f} / {100*r['dose_share_below_threshold']:.1f}",
                      f"{r['converge_1800_rays_rad']:.0f}"])
        _row(res.rows, f"Sector dose at the dose point, {yrs:g} yr, ESP {cl:.0%}", r["sector_dose_rad"], "rad(Si)",
             {"env": k, "model": res.data["face_g_cm2"], "n": n},
             f"<= solid sphere at the minimum wall {r['sphere_at_min_rad']:.0f} rad; 1800 rays "
             f"{r['converge_1800_rays_rad']:.0f} rad", kind="estimated", basis="engineering estimate (sector method)")
        res.checks.append(Check("sector_bound", r["sector_dose_rad"] <= r["sphere_at_min_rad"],
                                {"case": k, "sector": f"{r['sector_dose_rad']:.0f}",
                                 "bound": f"{r['sphere_at_min_rad']:.0f}"}))
        res.checks.append(Check("sector_rays", abs(r["converge_1800_rays_rad"] / r["sector_dose_rad"] - 1) < 0.01,
                                {"case": k, "n": n, "d1800": f"{r['converge_1800_rays_rad']:.0f}",
                                 "dn": f"{r['sector_dose_rad']:.0f}"}))
        if first[0] == k:
            _tid(res, case.get("tid"), r["sector_dose_rad"], k)
    res.data["_sigma"] = first[1] if first else None
    res.tables.append(("sector", ["case", "sector_rad", "walls_rad", "sphere_min_rad", "min_path_mm",
                                  "rays_below", "rays_1800_rad"], table))
    return res


# ------------------------------------------------------------------ SEE
SEE_KEYS = {"device", "let_spectra", "protons", "durations", "edac", "compare", "seed"}


def run_see(path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.radenv.see/1", SEE_KEYS, eosat1_root)
    raw = case["_raw"]
    dev = case["device"]
    _check_keys(dev, {"name", "bits", "devices", "heavy_ion", "proton", "sel", "source"}, "device")
    bits = float(dev.get("bits", 1))
    ndev = float(dev.get("devices", 1))
    hi = _see.Weibull.from_dict(dev["heavy_ion"]) if "heavy_ion" in dev else None
    pr = _see.Weibull.from_dict(dev["proton"]) if "proton" in dev else None
    sel = _see.Weibull.from_dict(dev["sel"]) if "sel" in dev else None
    seed = int(case.get("seed", 7))
    res = CaseResult("see", case.get("title", "single-event effect rates"),
                     {"device": {k: v for k, v in dev.items()}, "seed": seed},
                     methods=["see", "range_energy", "trapped_spectra"])
    DAY = _see.DAY_S
    table = []
    # protons
    trapped = 0.0
    if pr and case.get("protons"):
        p = case["protons"]
        _check_keys(p, {"model", "shield", "sector_case", "n_rays"}, "protons")
        sp = eosat1_trapped(p.get("model", "AP8MIN"))
        if "sector_case" in p:
            sc = run_sector((base / p["sector_case"]).resolve(), eosat1_root)
            rays = _see.sample_rays(sc.data["_sigma"], int(p.get("n_rays", 300)), seed)
            shield_txt = f"{len(rays)} sector rays (seed {seed}), mean {np.mean(rays):.3g} g/cm2"
        else:
            rays = np.array([_areal(p.get("shield", "2.5 mm Al"))])
            shield_txt = f"{rays[0]:.3g} g/cm2"
        trapped = _see.proton_rate(sp, pr, rays)
        res.data["trapped_proton"] = {"rate_per_bit_day": trapped * DAY, "shield": shield_txt,
                                      "upsets_per_day": trapped * DAY * bits}
        table.append(["p (AP-8)", sp.label, f"{trapped*DAY:.3g}", f"{trapped*DAY*bits:.3g}"])
        _row(res.rows, "Trapped-proton upset rate per bit", trapped * DAY, "bit^-1 day^-1",
             {"model": p.get("model", "AP8MIN"), "weibull": dev["proton"], "shield": shield_txt},
             "1-day along-track mean within 2 % (D3 7-4)", kind="estimated", basis="engineering estimate (SEE)")
    # heavy ions
    res.data["heavy_ion"] = {}
    for i, ls in enumerate(case.get("let_spectra", []) or []):
        _check_keys(ls, {"file", "label", "column", "assign"}, f"let_spectra[{i}]")
        a = np.loadtxt(base / ls["file"], delimiter=",", comments="#", ndmin=2)
        let = _see.LetSpectrum.from_integral(a[:, 0], a[:, int(ls.get("column", 1))], ls.get("assign", "mid"),
                                             ls.get("label", Path(ls["file"]).stem))
        r_hi = _see.heavy_ion_rate(let, hi) if hi else 0.0
        d = {"rate_per_bit_day": r_hi * DAY, "flux_LET_gt_1": let.integral(1.0),
             "flux_LET_gt_10": let.integral(10.0), "flux_LET_gt_30": let.integral(30.0),
             "total_per_bit_day": (r_hi + trapped) * DAY, "upsets_per_day": (r_hi + trapped) * DAY * bits}
        if sel:
            r_sel = _see.heavy_ion_rate(let, sel) * ndev
            d["sel_rate_per_day"] = r_sel * DAY
            for dur, rdur in zip(case.get("durations", []) or [], raw.get("durations", []) or []):
                yrs = _years(dur, rdur)
                d.setdefault("sel_p_at_least_one", {})[f"{yrs:g} yr"] = _see.p_at_least_one(r_sel, yrs * ru.YEAR_S)
        res.data["heavy_ion"][let.label] = d
        table.append(["ions + p", let.label, f"{(r_hi+trapped)*DAY:.3g}", f"{d['upsets_per_day']:.3g}"])
        _row(res.rows, f"Heavy-ion upset rate per bit ({let.label})", r_hi * DAY, "bit^-1 day^-1",
             {"file": ls["file"], "weibull": dev.get("heavy_ion")}, "step cross section reproduces the closed form",
             kind="estimated", basis="engineering estimate (SEE)")
        _row(res.rows, f"Upsets per day, {bits:.4g} bits ({let.label} + trapped)", d["upsets_per_day"], "day^-1",
             {"file": ls["file"]}, "sum of the two terms", kind="estimated", basis="engineering estimate (SEE)")
    # comparison and EDAC
    cmp_ = case.get("compare") or {}
    _check_keys(cmp_, {"upsets_per_day", "label", "ratio_band"}, "compare")
    if cmp_ and res.data["heavy_ion"]:
        ref = float(cmp_["upsets_per_day"])
        for lab, d in res.data["heavy_ion"].items():
            ratio = ref / d["upsets_per_day"]
            d["ratio_reference_over_this"] = ratio
            if "ratio_band" in cmp_:
                lo, hi_ = cmp_["ratio_band"]
                res.checks.append(Check("ratio_band", lo <= ratio <= hi_,
                                        {"ref": cmp_.get("label", "reference"), "this": lab, "lo": lo, "hi": hi_,
                                         "ref_v": f"{ref:g}", "v": f"{d['upsets_per_day']:.3g}",
                                         "ratio": f"{ratio:.2f}"}))
    ed = case.get("edac")
    if ed:
        _check_keys(ed, {"words", "scrub_periods", "target_per_year", "rates"}, "edac")
        W = int(ed["words"])
        periods = {p: _years(p, p) * ru.YEAR_S for p in ed.get("scrub_periods", ["1 h", "24 h", "7 d", "30 d"])}
        rates = {lab: d["upsets_per_day"] / DAY for lab, d in res.data["heavy_ion"].items()}
        if cmp_:
            rates[cmp_.get("label", "reference")] = float(cmp_["upsets_per_day"]) / DAY
        out = {}
        for lab, lam in rates.items():
            o = {p: _see.uncorrectable_per_year(lam, T, W) for p, T in periods.items()}
            o["no_scrub_2yr"] = _see.uncorrectable_no_scrub(lam, 2 * ru.YEAR_S, W)
            o["scrub_h_for_target"] = _see.scrub_period_for(float(ed.get("target_per_year", 1e-3)), lam, W) / 3600
            out[lab] = o
        res.data["edac"] = {"words": W, "per_year": out}
    res.tables.append(("see", ["term", "spectrum", "rate_bit_day", "upsets_day"], table))
    return res


# ------------------------------------------------------------------ DDD
DDD_KEYS = {"environment", "cases", "cell", "detector", "compare"}


def run_ddd(path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.radenv.ddd/1", DDD_KEYS, eosat1_root)
    raw = case["_raw"]
    res = CaseResult("ddd", case.get("title", "displacement damage"), {},
                     methods=["ddd", "range_energy", "trapped_spectra", "esp"])
    cell = case.get("cell") or {}
    _check_keys(cell, {"name", "material", "coverglass", "rear", "datasheet", "source"}, "cell")
    det = case.get("detector") or {}
    _check_keys(det, {"material", "depths", "reference_energies"}, "detector")
    cmp_ = case.get("compare") or {}
    _check_keys(cmp_, {"annual_degradation", "label"}, "compare")
    deg = None
    if "datasheet" in cell:
        ds = cell["datasheet"]
        _check_keys(ds, {"fluence_cm2", "vmp", "imp", "pmax_ratio"}, "cell.datasheet")
        deg = (_ddd.CellDegradation.from_vmp_imp(ds["fluence_cm2"], ds["vmp"], ds["imp"]) if "vmp" in ds
               else _ddd.CellDegradation(ds["fluence_cm2"], ds["pmax_ratio"]))
        C, px, resid = deg.fit_log()
        res.data["datasheet_fit"] = {"C": C, "phi_x": px, "max_residual": resid}
    table = []
    for yrs, cl in _cases(case, raw):
        env = _environment(case.get("environment"), raw.get("environment"), base, yrs, cl)
        k = _case_key(yrs, cl)
        res.data[k] = {}
        if cell:
            mat = cell.get("material", "GaAs")
            front = _areal(cell.get("coverglass", "100 um Pyrex"))
            fmat = cell.get("coverglass", "100 um Pyrex").split()[-1] if isinstance(cell.get("coverglass"), str) else "Pyrex"
            fmat = fmat if fmat in ru.DENSITY_G_CM3 else "Pyrex"
            rear = _areal(cell.get("rear", "0.625 g/cm2"))
            r = _ddd.cell_ddd(env, front, rear, fmat, "Al", mat)
            if deg:
                r["remaining_factor"] = deg.remaining(r["phi_1MeV_eq_cm2"])
                r["remaining_factor_logfit"] = 1 - res.data["datasheet_fit"]["C"] * np.log10(
                    1 + r["phi_1MeV_eq_cm2"] / res.data["datasheet_fit"]["phi_x"])
                if cmp_:
                    r["configured_factor"] = 1 - float(cmp_["annual_degradation"]) * yrs
            res.data[k]["cell"] = r
            table.append([k, mat, f"{r['DDD_MeV_g']:.3g}", f"{r['phi_1MeV_eq_cm2']:.3g}",
                          f"{r.get('remaining_factor', float('nan')):.4f}",
                          f"{r.get('configured_factor', float('nan')):.4f}"])
            _row(res.rows, f"Equivalent 1 MeV electron fluence, {mat} cell, {yrs:g} yr, ESP {cl:.0%}",
                 r["phi_1MeV_eq_cm2"], "cm^-2", {"env": k, "front": front, "rear": rear},
                 "DDD / NIEL_e(1 MeV); input to T7 powerbal", kind="estimated", basis="engineering estimate (DDD)")
            if deg:
                _row(res.rows, f"Cell remaining power factor, {yrs:g} yr, ESP {cl:.0%}", r["remaining_factor"], "-",
                     {"env": k}, f"log fit {r['remaining_factor_logfit']:.4f}", kind="estimated",
                     basis="engineering estimate (DDD)")
        if det:
            mat = det.get("material", "Si")
            dres = {}
            for x in det.get("depths", ["2.5 mm Al"]):
                t = _ddd.sphere_tnid(env, _areal(x), mat)
                dres[x] = {"TNID_MeV_g": t, **{f"DDEF_{int(e)}MeV_p_cm2": _ddd.ddef(t, e, mat)
                                              for e in det.get("reference_energies", [10.0, 50.0])}}
                table.append([k, f"{mat}, {x}", f"{t:.3g}", "-", "-", "-"])
            res.data[k]["detector"] = dres
    res.tables.append(("ddd", ["case", "item", "ddd_mev_g", "phi_1mev", "remaining", "configured"], table))
    return res


RUNNERS = {"spectra": run_spectra, "dose": run_dose, "sector": run_sector, "see": run_see, "ddd": run_ddd}


def run_case(path, eosat1_root=None) -> CaseResult:
    """Dispatch on the schema line."""
    doc = _read(Path(path))
    schema = str(doc.get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.radenv.{kind}/"):
            return fn(path, eosat1_root)
    raise CaseError(f"{path}: schema {schema!r} is not a radenv case")
