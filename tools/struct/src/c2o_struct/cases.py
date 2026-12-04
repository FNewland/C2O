"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors at every level):

* ``c2o.struct.loads/1``   limit loads, factor sets, element stresses and margins of safety
* ``c2o.struct.beam/1``    rail section, rail-box bending and shear, columns, box frequencies
* ``c2o.struct.plate/1``   panel rigidity (solid or sandwich), SSSS / CCCC frequencies
* ``c2o.struct.joint/1``   preloaded bolted joint: preload, stiffness, separation, slip, strength
* ``c2o.struct.modal/1``   stick model: modes, effective masses, Rayleigh, Dunkerley
* ``c2o.struct.random/1``  break-point spectra (enveloped), Miles and direct SDOF response
* ``c2o.struct.sine/1``    transmissibility, sweep through resonance, notches, burst frequency

Lengths, masses, forces, stresses, torques and temperatures are strings with units
(``"8.5 mm"``, ``"12.4 kg"``, ``"1.2 N m"``) or ``{eosat1: <ref>}`` references; a bare
number is refused for them. Load factors, accelerations and ASD stay in g and g^2/Hz in keys
named ``*_g`` and ``breakpoints`` (principle 5: g is never parsed from a string). A case may
list ``extensions:`` overlay files (schema ``c2o.eosat1_extensions/1``) whose keys are then
available as ``{eosat1: <key>}``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import TOOL, __version__, validation
from . import beam as B
from . import joint as J
from . import loads as Ld
from . import plate as P
from . import randvib as R
from . import sine as S
from ._core import casefile, g0, i18n, numbers, parse
from .materials import material
from .modal import StickModel
from .sections import box_from_rails, equal_angle, rectangle, tube


i18n.register(Path(__file__).resolve().parent / "i18n")


class CaseError(ValueError):
    pass


@dataclass
class Check:
    name: str
    passed: bool
    detail: str
    key: str = ""                 # i18n key of the check name (catalogue struct.check.*)
    kw: dict = field(default_factory=dict)

    def label(self, lang: str | None = None) -> str:
        return i18n.t(self.key, lang, **self.kw) if self.key else self.name


def note_text(n, lang: str | None = "en") -> str:
    """A note is plain text or (i18n key, kwargs)."""
    return i18n.t(n[0], lang, **n[1]) if isinstance(n, tuple) else str(n)


def _chk(key: str, passed: bool, detail: str, **kw) -> Check:
    return Check(i18n.t(key, "en", **kw), bool(passed), detail, key, kw)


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
    def method_status(self) -> str:
        return validation.status(self.kind)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "method_status": self.method_status, "passed": self.passed,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "notes": [note_text(n) for n in self.notes], "result": self.data}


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
        ext = [(path.parent / e).resolve() for e in raw.get("extensions", []) or []]
        cfg = eosat1.load(eosat1_root, extensions=ext) if eosat1_root else eosat1.load(extensions=ext)
    doc = casefile.load_case(path, schema, allowed | {"title", "note", "extensions"}, eosat1=cfg)
    doc["_raw"] = raw
    return doc, path.parent


class _Q:
    """Quantity reader over a resolved mapping and its raw twin (to tell references from strings)."""

    def __init__(self, resolved: dict, raw: dict, where: str):
        self.d, self.r, self.where = resolved, raw if isinstance(raw, dict) else {}, where

    def has(self, key: str) -> bool:
        return key in self.d

    def __call__(self, key: str, dim: str, default=None) -> float:
        if key not in self.d:
            if default is not None:
                return default
            raise CaseError(f"{self.where}: missing {key}")
        return _quantity(self.d[key], self.r.get(key), dim, f"{self.where}.{key}")

    def sub(self, key: str) -> "_Q":
        return _Q(self.d.get(key) or {}, self.r.get(key) or {}, f"{self.where}.{key}")

    def items(self, key: str) -> list["_Q"]:
        vals, raws = self.d.get(key) or [], self.r.get(key) or []
        return [_Q(v, raws[i] if i < len(raws) else {}, f"{self.where}.{key}[{i}]")
                for i, v in enumerate(vals)]

    def get(self, key: str, default=None):
        return self.d.get(key, default)


def _quantity(value, raw, dim: str, key: str) -> float:
    if isinstance(raw, list) and isinstance(value, list):   # a list of masses is summed
        return sum(_quantity(v, r, dim, f"{key}[{i}]") for i, (v, r) in enumerate(zip(value, raw)))
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        if isinstance(value, (list, tuple)):
            raise CaseError(f"{key}: the reference gives a list; pick an element with [i]")
        return float(value)
    try:
        return parse(value, dim)
    except Exception as exc:  # unit errors carry the key for the user
        raise CaseError(f"{key}: {exc}") from None


def _check_keys(q: _Q, allowed: set[str]) -> None:
    unknown = set(q.d) - allowed
    if unknown:
        raise CaseError(f"{q.where}: unknown keys {sorted(unknown)}")


def _row(res: CaseResult, label, value, unit, inputs, check, kind="calculated", basis=""):
    res.rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL,
                                      version=__version__, inputs_sha=numbers.inputs_sha(inputs),
                                      check=check, kind=kind, basis=basis))


def _factor_set(spec: dict | None, default_label: str | None = None) -> Ld.FactorSet:
    spec = dict(spec or {"standard": "ecss"})
    unknown = set(spec) - {"standard", "verification", "model", "km", "kld", "label", "file"}
    if unknown:
        raise CaseError(f"factors: unknown keys {sorted(unknown)}")
    return Ld.factor_set(spec.get("standard", "ecss"), spec.get("verification", "test"),
                         spec.get("model", "protoflight"), spec.get("km", "early"), spec.get("kld"),
                         spec.get("label", default_label), spec.get("file", "factors"))


def _mat_note(res: CaseResult, *mats) -> None:
    for m in mats:
        note = f"{m.flag} {m.name}: {m.source}"
        if m.flag and note not in res.notes:
            res.notes.append(note)


# ------------------------------------------------------------------ loads
LOADS_KEYS = {"mass", "load_cases", "factor_sets", "elements", "checks"}


def run_loads(path, eosat1_root=None) -> CaseResult:
    case, _ = _load(path, "c2o.struct.loads/1", LOADS_KEYS, eosat1_root)
    q = _Q(case, case["_raw"], "case")
    m = q("mass", "mass")
    res = CaseResult("loads", case.get("title", "quasi-static loads and margins of safety"),
                     {"mass_kg": m, "cases": {}, "factor_sets": [], "margins": []})
    fsets = [_factor_set(s) for s in case.get("factor_sets") or [{"standard": "ecss"}]]
    res.data["factor_sets"] = [f.as_dict() for f in fsets]
    min_mos = float((case.get("checks") or {}).get("min_mos", 0.0))
    table = []
    for lc in case.get("load_cases") or []:
        if set(lc) - {"name", "axial_g", "lateral_g"}:
            raise CaseError(f"load case {lc.get('name')}: unknown keys {sorted(set(lc) - {'name', 'axial_g', 'lateral_g'})}")
        F = {d: Ld.limit_force(m, float(lc.get(f"{d}_g", 0.0))) for d in ("axial", "lateral")}
        res.data["cases"][lc["name"]] = {"axial_N": F["axial"], "lateral_N": F["lateral"]}
        _row(res, f"limit force {lc['name']} (axial, lateral)", f"{F['axial']:.1f}, {F['lateral']:.1f}", "N",
             [m, lc], f"m n g0 = {m:g} kg x n x {g0} m/s2")
        for el in q.items("elements"):
            _check_keys(el, {"name", "material", "area", "share", "directions"})
            mat = material(el.get("material"))
            _mat_note(res, mat)
            dirs = el.get("directions", ["axial", "lateral"])
            share = float(el.get("share", 1.0))
            area = el("area", "area")
            force = share * sum(abs(F[d]) for d in dirs)
            sig = force / area
            for fs in fsets:
                em = Ld.element_margins(el.get("name"), lc["name"], sig, mat.sy, mat.su, fs)
                res.data["margins"].append({"element": em.element, "case": em.case, "factors": fs.label,
                                            "force_N": force, "stress_MPa": sig / 1e6,
                                            "yield_factor": fs.yield_factor, "ultimate_factor": fs.ultimate_factor,
                                            "mos_yield": em.mos_yield, "mos_ultimate": em.mos_ultimate,
                                            "material": mat.name})
                table.append([el.get("name"), lc["name"], fs.label, f"{force:.1f}", f"{sig/1e6:.3f}",
                              f"{fs.yield_factor:.4g} / {fs.ultimate_factor:.4g}",
                              f"{em.mos_yield:+.2f}", f"{em.mos_ultimate:+.2f}"])
                _row(res, f"MoS yield / ultimate, {el.get('name')}, {lc['name']}, {fs.label}",
                     f"{em.mos_yield:+.2f} / {em.mos_ultimate:+.2f}", "-",
                     [sig, mat.sy, mat.su, fs.as_dict()],
                     f"sigma = {force:.1f} N / {area*1e6:.2f} mm2 = {sig/1e6:.3f} MPa; "
                     f"{mat.sy/1e6:g}/({fs.yield_factor:.4g} x {sig/1e6:.3f}) - 1")
                res.checks.append(_chk("struct.check.element_mos", min(em.mos_yield, em.mos_ultimate) >= min_mos,
                                        f"yield {em.mos_yield:+.2f}, ultimate {em.mos_ultimate:+.2f}",
                                       element=el.get("name"), case=lc["name"], factors=fs.label,
                                       min=f"{min_mos:g}"))
    res.tables.append(("factors", ["factor set", "DLL", "yield", "ultimate", "test", "source"],
                       [[f.label, f"{f.dll_factor:.4g}", f"{f.yield_factor:.4g}", f"{f.ultimate_factor:.4g}",
                         f"{f.test_factor:.4g}", "; ".join(f.as_dict()["sources"])] for f in fsets]))
    res.tables.append(("margins", ["element", "case", "factor set", "force N", "stress MPa",
                                   "yield / ult. factor", "MoS yield", "MoS ult."], table))
    return res


# ------------------------------------------------------------------ beam (rail box)
BEAM_KEYS = {"material", "rail", "box", "length", "mass", "lateral_g", "axial_g", "n_members",
             "factors", "columns", "frequency_bc", "local_buckling"}


def _rail(q: _Q) -> dict:
    t = q.get("type", "equal_angle")
    if t == "equal_angle":
        _check_keys(q, {"type", "leg", "t"})
        return equal_angle(q("leg", "length"), q("t", "length"))
    if t == "tube":
        _check_keys(q, {"type", "D", "t"})
        return tube(q("D", "length"), q("t", "length"))
    if t == "rectangle":
        _check_keys(q, {"type", "b", "h"})
        return rectangle(q("b", "length"), q("h", "length"))
    raise CaseError(f"{q.where}: section type {t!r} unknown (equal_angle, tube, rectangle)")


def _boxes(q: _Q, mat, rail) -> dict[str, dict]:
    bq = q.sub("box")
    _check_keys(bq, {"wall_t", "shear_eff", "widths"})
    wall = bq("wall_t", "length")
    eff = float(bq.get("shear_eff", 1.0))
    wq = bq.sub("widths")
    return {ax: box_from_rails(rail, wq(ax, "length") / 2.0, mat.E, mat.shear_modulus, wall, eff)
            | {"wall_t": wall, "shear_eff": eff} for ax in wq.d}


def run_beam(path, eosat1_root=None) -> CaseResult:
    case, _ = _load(path, "c2o.struct.beam/1", BEAM_KEYS, eosat1_root)
    q = _Q(case, case["_raw"], "case")
    mat = material(case.get("material"))
    rail = _rail(q.sub("rail"))
    L, m = q("length", "length"), q("mass", "mass")
    n_mem = int(case.get("n_members", 4))
    fs = _factor_set(case.get("factors"))
    res = CaseResult("beam", case.get("title", "beams, columns and frame frequencies"),
                     {"material": mat.name, "rail": dict(rail), "factors": fs.as_dict()})
    _mat_note(res, mat)
    _row(res, "rail area; r_min", f"{rail['A']*1e6:.2f}; {rail.get('r_min', rail.get('r', 0))*1e3:.3f}",
         "mm2; mm", res.data["rail"], "Imax + Imin = Iu + Iv" if "Imax" in rail else "closed form")
    boxes = _boxes(q, mat, rail) if q.has("box") else {}
    res.data["box"] = boxes
    tab_b, tab_f = [], []
    W = Ld.limit_force(m, float(case.get("lateral_g", 0.0)))
    for ax, bx in boxes.items():
        out = {}
        for sup in ("pinned-pinned", "fixed-fixed"):
            bm = B.bending(sup, L, bx["EI"], W=W)
            out[sup] = bm
        sig = B.bending_stress(out["pinned-pinned"]["M_max"], bx["d"], bx["I"])
        V = out["pinned-pinned"]["V_max"]
        qf = V / (2.0 * bx["web_depth"])
        tau = qf / (bx["wall_t"] * bx["shear_eff"])
        mos_y = mat.sy / (fs.yield_factor * sig) - 1
        mos_u = mat.su / (fs.ultimate_factor * sig) - 1
        mos_web = (mat.sy / math.sqrt(3)) / (fs.yield_factor * tau) - 1
        res.data.setdefault("bending", {})[ax] = {"W_N": W, "M_ss_Nm": out["pinned-pinned"]["M_max"],
                                                  "M_fixed_Nm": out["fixed-fixed"]["M_max"], "V_N": V,
                                                  "sigma_rail_MPa": sig / 1e6, "q_web_N_per_mm": qf / 1e3,
                                                  "tau_web_MPa": tau / 1e6, "mos_yield_rail": mos_y,
                                                  "mos_ultimate_rail": mos_u, "mos_yield_web": mos_web,
                                                  "deflection_ss_mm": out["pinned-pinned"]["deflection"] * 1e3}
        tab_b.append([ax, f"{bx['I']*1e12:.4g}", f"{bx['EI']:.5g}", f"{bx['GA']:.4g}", f"{W:.0f}",
                      f"{out['pinned-pinned']['M_max']:.1f}", f"{sig/1e6:.2f}", f"{tau/1e6:.2f}",
                      f"{mos_y:+.1f}", f"{mos_u:+.1f}", f"{mos_web:+.1f}"])
        _row(res, f"box {ax}: rail bending stress (SS, lateral limit)", sig / 1e6, "MPa",
             [bx["I"], bx["d"], W, L], f"M d / I = {out['pinned-pinned']['M_max']:.1f} x {bx['d']*1e3:.2f} mm / {bx['I']*1e12:.4g} mm4")
        mbar = m / L
        fr = {"shear": B.shear_frequency(bx["GA"], mbar, L)}
        for bc in case.get("frequency_bc", ["fixed", "pinned"]):
            fb = B.bending_frequency(bx["EI"], mbar, L, bc)
            fr[bc] = {"bending": fb, "combined": B.dunkerley(fb, fr["shear"])}
            tab_f.append([ax, bc, f"{fb:.1f}", f"{fr['shear']:.1f}", f"{fr[bc]['combined']:.1f}"])
            _row(res, f"box {ax} first lateral mode, {bc}, bending + shear (Dunkerley)", fr[bc]["combined"], "Hz",
                 [bx["EI"], bx["GA"], mbar, L, bc],
                 f"bending {fb:.1f} Hz, shear {fr['shear']:.1f} Hz; c2o-struct modal gives the beam FE value")
        res.data.setdefault("frequencies", {})[ax] = fr
    # columns
    P_ax = Ld.limit_force(m, float(case.get("axial_g", 0.0))) / n_mem
    sig_ax = P_ax / rail["A"]
    r_min = rail.get("r_min", rail.get("r"))
    tab_c = []
    res.data["axial"] = {"P_member_N": P_ax, "sigma_MPa": sig_ax / 1e6,
                         "mos_yield": mat.sy / (fs.yield_factor * sig_ax) - 1 if sig_ax else None,
                         "P_required_ultimate_N": fs.ultimate_factor * P_ax}
    for c in q.items("columns"):
        _check_keys(c, {"name", "length", "end", "K"})
        col = B.column(mat.E, mat.sy, rail["A"], r_min, c("length", "length"), c.get("end", "pinned"),
                       c.get("K"))
        col["mos_buckling"] = col["sigma_cr"] / (fs.ultimate_factor * sig_ax) - 1
        res.data.setdefault("columns", {})[c.get("name")] = col
        tab_c.append([c.get("name"), f"{col['Le']*1e3:.0f}", f"{col['slenderness']:.1f}", col["governing"],
                      f"{col['sigma_cr']/1e6:.1f}", f"{col['P_cr']:.0f}", f"{col['mos_buckling']:+.2f}"])
        _row(res, f"column {c.get('name')}: P_cr; MoS (ultimate)", f"{col['P_cr']:.0f}; {col['mos_buckling']:+.2f}",
             "N; -", [c.d, rail["A"], r_min, mat.E, mat.sy],
             f"slenderness {col['slenderness']:.1f} vs transition {col['transition']:.1f}: {col['governing']}")
        res.checks.append(_chk("struct.check.column", col["mos_buckling"] >= 0,
                                f"{col['mos_buckling']:+.2f} at {fs.ultimate_factor:.4g} x {P_ax:.0f} N",
                               column=c.get("name")))
    lb = case.get("local_buckling")
    if lb is not None and "leg" in (case["_raw"].get("rail") or {}):
        rq = q.sub("rail")
        bt = (rq("leg", "length") - rq("t", "length") / 2) / rq("t", "length")
        s_loc = B.plate_buckling_stress(mat.E, mat.nu, bt, float((lb or {}).get("k", 0.43)))
        res.data["local_buckling"] = {"b_over_t": bt, "sigma_MPa": s_loc / 1e6,
                                      "above_yield": s_loc > mat.sy}
        _row(res, "rail flange local buckling stress (k 0.43)", s_loc / 1e6, "MPa", [bt, mat.E, mat.nu],
             "above yield: crippling capped at yield" if s_loc > mat.sy else "below yield")
    res.tables.append(("box", ["axis", "I mm4", "EI N m2", "GA N", "W N", "M_ss N m", "rail MPa",
                               "web tau MPa", "MoS y", "MoS u", "MoS web y"], tab_b))
    res.tables.append(("columns", ["column", "Le mm", "slenderness", "regime", "sigma_cr MPa",
                                   "P_cr N", "MoS"], tab_c))
    res.tables.append(("frequencies", ["axis", "bc", "bending Hz", "shear Hz", "combined Hz"], tab_f))
    return res


# ------------------------------------------------------------------ plate
PLATE_KEYS = {"panels"}


def run_plate(path, eosat1_root=None) -> CaseResult:
    case, _ = _load(path, "c2o.struct.plate/1", PLATE_KEYS, eosat1_root)
    q = _Q(case, case["_raw"], "case")
    res = CaseResult("plate", case.get("title", "plate frequencies"), {"panels": {}})
    tab = []
    for p in q.items("panels"):
        _check_keys(p, {"name", "a", "b", "mass", "mass_share", "areal_density", "material", "thickness",
                        "sandwich", "bc", "fd", "requirement", "grids"})
        a, b = p("a", "length"), p("b", "length")
        if p.has("mass"):
            rho_h = p("mass", "mass") * float(p.get("mass_share", 1.0)) / (a * b)
        else:
            rho_h = p("areal_density", "areal_density")
        if p.has("sandwich"):
            sq = p.sub("sandwich")
            _check_keys(sq, {"face_material", "face_t", "core_t", "core_shear_modulus"})
            fm = material(sq.get("face_material"))
            _mat_note(res, fm)
            D = P.sandwich_rigidity(fm.E, fm.nu, sq("face_t", "length"), sq("core_t", "length"))
            S_core = (P.sandwich_shear_stiffness(sq("core_shear_modulus", "pressure"), sq("face_t", "length"),
                                                 sq("core_t", "length")) if sq.has("core_shear_modulus") else None)
            if S_core is None:
                res.notes.append(("struct.note.core_shear", {"panel": p.get("name")}))
        else:
            mt = material(p.get("material"))
            _mat_note(res, mt)
            D = P.rigidity(mt.E, p("thickness", "length"), mt.nu)
        bc = p.get("bc", "SSSS")
        out = {"a_m": a, "b_m": b, "D_Nm": D, "rho_h_kg_m2": rho_h, "bc": bc}
        S_c = S_core if p.has("sandwich") else None
        f_cf = None
        if bc == "SSSS":
            f_cf = P.ssss_frequency(a, b, D, rho_h) if S_c is None else P.ssss_frequency_with_shear(a, b, D, S_c, rho_h)
            if S_c is not None:
                out["S_core_N_per_m"] = S_c
                out["f_bending_only_hz"] = P.ssss_frequency(a, b, D, rho_h)
        if f_cf is not None:
            out["f_closed_form_hz"] = f_cf
        if p.get("fd", bc != "SSSS") and S_c is None:
            st = P.fd_study(a, b, D, rho_h, bc, tuple(p.get("grids", (20, 40, 80))))
            out["fd"] = st
        f1 = f_cf if f_cf is not None else out["fd"]["richardson"]
        out["f1_hz"] = f1
        chk = (f"FD {', '.join(f'{x:.2f}' for x in out['fd']['f'])} Hz, Richardson {out['fd']['richardson']:.3f} Hz"
               if "fd" in out else "closed form")
        _row(res, f"{p.get('name')}: first mode ({bc})", f1, "Hz", out, chk)
        if p.has("requirement"):
            req = p("requirement", "frequency")
            out["requirement_hz"], out["margin_pct"] = req, 100 * (f1 / req - 1)
            res.checks.append(_chk("struct.check.panel_frequency", f1 >= req,
                                    f"{f1:.2f} Hz ({out['margin_pct']:+.0f} %)",
                                   panel=p.get("name"), req=f"{req:g}"))
        res.data["panels"][p.get("name")] = out
        tab.append([p.get("name"), bc, f"{a*1e3:.0f} x {b*1e3:.0f}", f"{D:.4g}", f"{rho_h:.3g}",
                    f"{f1:.2f}", out["fd"]["richardson"] if "fd" in out else "-"])
    res.tables.append(("plates", ["panel", "edges", "a x b mm", "D N m", "rho h kg/m2", "f1 Hz",
                                  "FD Richardson Hz"], tab))
    return res


# ------------------------------------------------------------------ joint
JOINT_KEYS = {"thread", "bolt_material", "member_material", "torque", "nut_factor", "preload_variation",
              "relaxation", "relaxation_model", "n_bolts_slip", "grip", "layers", "bearing_diameter",
              "hole_diameter", "cone_half_angle_deg", "load_introduction", "friction",
              "shear_allowable_fraction", "temperatures", "factors", "loads", "cases",
              "thread_engagement", "insert_diameter", "thread_friction"}


def run_joint(path, eosat1_root=None) -> CaseResult:
    case, _ = _load(path, "c2o.struct.joint/1", JOINT_KEYS, eosat1_root)
    q = _Q(case, case["_raw"], "case")
    tq = q.sub("thread")
    th = J.thread(tq("d", "length"), tq("p", "length"))
    mb, mm = material(case.get("bolt_material")), material(case.get("member_material"))
    _mat_note(res := CaseResult("joint", case.get("title", "preloaded bolted joint"), {}), mb, mm)
    pre = J.preload(q("torque", "torque"), float(case["nut_factor"]), th["d"],
                    float(case.get("preload_variation", 0.35)), float(case.get("relaxation", 0.05)),
                    int(case.get("n_bolts_slip", 1)), case.get("relaxation_model", "factor"))
    grip = q("grip", "length")
    kb, Leff = J.bolt_stiffness(mb.E, th["As"], grip, th["d"])
    kc = J.cone_stiffness(mm.E, grip, q("bearing_diameter", "length"), q("hole_diameter", "length"),
                          float(case.get("cone_half_angle_deg", 30.0)))
    phi = kb / (kb + kc)
    n = float(case.get("load_introduction", 0.5))
    dP_cold = dP_hot = 0.0
    if q.has("temperatures") and q.has("layers"):
        tq2 = q.sub("temperatures")
        T0 = tq2("assembly", "temperature")
        rng = [_quantity(v, r, "temperature", "temperatures.range") for v, r in
               zip(tq2.get("range"), (tq2.r.get("range") or [None, None]))]
        layers = []
        for lyr in q.items("layers"):
            _check_keys(lyr, {"t", "material"})
            layers.append((lyr("t", "length"), material(lyr.get("material")).alpha))
        dps = [J.thermal_preload_change(mb.alpha, layers, T - T0, kb, kc) for T in rng]
        dP_cold, dP_hot = min(0.0, *dps), max(0.0, *dps)
        res.data["thermal"] = {"dP_N": dps, "range_C": [t - 273.15 for t in rng], "assembly_C": T0 - 273.15,
                               "alpha_members": sum(t * a for t, a in layers) / sum(t for t, _ in layers)}
    fs = _factor_set(case.get("factors"))
    f_gap = f_y = fs.yield_factor
    f_u = fs.ultimate_factor
    P_u, P_y = th["As"] * mb.su, th["As"] * mb.sy
    V_u = float(case.get("shear_allowable_fraction", 0.6)) * mb.su * th["A_minor"]
    mu = float(case.get("friction", 0.1))
    loads: dict[str, tuple[float, float]] = {}
    if q.has("loads"):
        lq = q.sub("loads")
        _check_keys(lq, {"force", "n_bolts", "square_side", "cg_height"})
        loads = J.pattern_loads(lq("force", "force"), int(lq.get("n_bolts", 4)), lq("square_side", "length"),
                                lq("cg_height", "length"))
    for c in q.items("cases"):
        _check_keys(c, {"name", "T", "V"})
        loads[c.get("name")] = (c("T", "force", 0.0) if c.has("T") else 0.0, c("V", "force") if c.has("V") else 0.0)
    res.data.update({"thread": th, "preload": pre.as_dict(), "k_bolt_N_per_m": kb, "L_eff_m": Leff,
                     "k_member_N_per_m": kc, "phi": phi, "n": n, "n_phi": n * phi,
                     "P_min_sep_N": pre.P_min_sep + dP_cold, "P_min_slip_N": pre.P_min_slip + dP_cold,
                     "P_max_N": pre.P_max + dP_hot, "factors": {"gap": f_gap, "yield": f_y, "ultimate": f_u,
                                                                "set": fs.as_dict()},
                     "bolt_Pu_N": P_u, "bolt_Py_N": P_y, "bolt_Vu_N": V_u, "friction": mu, "cases": {}})
    _row(res, "preload nominal / max / min (separation) / min (slip)",
         f"{pre.P_nom:.1f} / {pre.P_max:.1f} / {pre.P_min_sep:.1f} / {pre.P_min_slip:.1f}", "N",
         pre.as_dict(), f"T/(K d) = {pre.torque:g}/({pre.nut_factor:g} x {th['d']*1e3:g} mm); "
         f"variation {pre.variation:g}, relaxation {pre.relaxation:g} ({pre.relaxation_model})")
    _row(res, "k_b; k_c; phi; n phi", f"{kb/1e6:.1f}; {kc/1e6:.1f}; {phi:.3f}; {n*phi:.3f}", "kN/mm; kN/mm; -; -",
         [kb, kc, n], f"phi = 1/(1 + k_c/k_b) = 1/(1 + {kc/kb:.3f})")
    tab = []
    for name, (T, V) in loads.items():
        jc = J.joint_case(name, T, V, pre, phi, n, f_gap, f_y, f_u, P_u, P_y, V_u, mu, dP_cold, dP_hot)
        res.data["cases"][name] = jc.as_dict()
        tab.append([name, f"{T:.1f}", f"{V:.1f}",
                    f"{jc.mos_separation:+.2f}" if jc.mos_separation is not None else "-",
                    f"{jc.mos_slip:+.2f}" if jc.mos_slip is not None else "-",
                    f"{jc.bolt_load_ultimate:.0f}", f"{jc.mos_tension_ultimate:+.2f}", f"{jc.mos_yield:+.2f}",
                    f"{jc.mos_interaction:+.2f}"])
        _row(res, f"{name}: MoS separation / slip / tension ult. / yield / interaction",
             " / ".join("-" if v is None else f"{v:+.2f}" for v in
                        (jc.mos_separation, jc.mos_slip, jc.mos_tension_ultimate, jc.mos_yield, jc.mos_interaction)),
             "-", [T, V, res.data["P_min_sep_N"], phi, n, f_gap, f_u],
             f"separated at ultimate: {jc.separated_at_ultimate}; T_sep = {jc.T_separation:.0f} N")
        for label, v in (("separation", jc.mos_separation), ("slip", jc.mos_slip),
                         ("tension at ultimate", jc.mos_tension_ultimate), ("yield", jc.mos_yield),
                         ("tension-shear interaction", jc.mos_interaction)):
            if v is not None:
                res.checks.append(_chk(f"struct.check.joint.{label}", v >= 0, f"{v:+.2f}", case=name))
    tight = J.tightening_stress(res.data["P_max_N"], th, float(case.get("thread_friction", 0.15)))
    res.data["tightening"] = tight | {"yield_usage": tight["sigma_vm"] / mb.sy}
    if q.has("thread_engagement"):
        Le = q("thread_engagement", "length")
        A_p = J.thread_strip_area(th["d"], th["d2"], th["p"], Le)
        out = {"Le_m": Le, "A_parent_m2": A_p, "strip_parent_N": A_p * 0.6 * mm.su}
        if q.has("insert_diameter"):
            di = q("insert_diameter", "length")
            A_i = J.thread_strip_area(di, di - (th["d"] - th["d2"]), th["p"], Le)
            out |= {"A_insert_m2": A_i, "strip_insert_N": A_i * 0.6 * mm.su}
        out["ratio_parent_to_Pu"] = out["strip_parent_N"] / P_u
        res.data["thread_strip"] = out
    res.tables.append(("joint", ["case", "T N", "V N", "MoS sep.", "MoS slip", "P_b ult. N", "MoS tension u",
                                 "MoS yield", "MoS interaction"], tab))
    return res


# ------------------------------------------------------------------ modal
MODAL_KEYS = {"length", "EI", "GA", "beam", "n_el", "bc", "origin", "masses", "oscillators", "n_modes",
              "first_mode_min"}


def run_modal(path, eosat1_root=None) -> CaseResult:
    case, _ = _load(path, "c2o.struct.modal/1", MODAL_KEYS, eosat1_root)
    q = _Q(case, case["_raw"], "case")
    L = q("length", "length")
    res = CaseResult("modal", case.get("title", "stick-model modes"), {})
    if q.has("beam"):
        bq = q.sub("beam")
        _check_keys(bq, {"material", "rail", "box", "axis"})
        mat = material(bq.get("material"))
        _mat_note(res, mat)
        bx = _boxes(bq, mat, _rail(bq.sub("rail")))[bq.get("axis", "x")]
        EI, GA = bx["EI"], bx["GA"]
    else:
        EI = q("EI", "flexural_rigidity")
        GA = q("GA", "force") if q.has("GA") else None
    off = L / 2.0 if case.get("origin", "end") == "centre" else 0.0
    sm = StickModel(L, EI, GA, int(case.get("n_el", 20)), case.get("bc", "fixed"))
    for mq in q.items("masses"):
        _check_keys(mq, {"name", "mass", "z", "kind"})
        sm.add_mass(mq.get("name"), mq("mass", "mass"), mq("z", "length", 0.0) + off if mq.has("z") else off,
                    mq.get("kind", "point"))
    for oq in q.items("oscillators"):
        _check_keys(oq, {"name", "mass", "f_local", "z"})
        sm.add_oscillator(oq.get("name"), oq("mass", "mass"), oq("f_local", "frequency"),
                          oq("z", "length") + off)
    r = sm.solve()
    nm = int(case.get("n_modes", 5))
    tab = r.table(nm)
    res.data = {"EI_Nm2": EI, "GA_N": GA, "bc": sm.bc, "n_el": sm.n_el, "modes": tab,
                "mass_free_kg": r.mass_free, "mass_support_kg": r.mass_support,
                "sum_meff_kg": float(r.meff.sum()), "rayleigh_hz": r.rayleigh, "dunkerley_hz": r.dunkerley,
                "dunkerley_terms": [{"dof": a, "mass_kg": b, "f_hz": c} for a, b, c in r.dunkerley_terms
                                    if not a.startswith("w@")] or None}
    f1 = float(r.f[0])
    _row(res, "first mode", f1, "Hz", res.data | {"modes": None},
         f"Dunkerley {r.dunkerley:.1f} <= f1 <= Rayleigh {r.rayleigh:.1f} Hz; "
         f"sum m_eff {r.meff.sum():.3f} kg = free mass {r.mass_free:.3f} kg")
    for row in tab:
        _row(res, f"mode {row['mode']}: f; m_eff", f"{row['f_hz']:.1f}; {row['meff_kg']:.3f}", "Hz; kg",
             [EI, GA, row["mode"]], f"{row['meff_pct_total']:.1f} % of total mass")
    res.checks.append(_chk("struct.check.bounds", r.dunkerley <= f1 * (1 + 1e-9) <= r.rayleigh * (1 + 2e-9),
                            f"{r.dunkerley:.1f} <= {f1:.1f} <= {r.rayleigh:.1f} Hz"))
    res.checks.append(_chk("struct.check.meff_sum", abs(r.meff.sum() - r.mass_free) < 1e-6 * r.mass_free,
                            f"{r.meff.sum():.4f} vs {r.mass_free:.4f} kg"))
    if q.has("first_mode_min"):
        req = q("first_mode_min", "frequency")
        res.checks.append(_chk("struct.check.first_mode", f1 >= req, f"{f1:.1f} Hz", req=f"{req:g}"))
    res.tables.append(("modes", ["mode", "f Hz", "m_eff kg", "% total", "cumulative kg"],
                       [[t["mode"], f"{t['f_hz']:.1f}", f"{t['meff_kg']:.3f}", f"{t['meff_pct_total']:.1f}",
                         f"{t['cum_meff_kg']:.3f}"] for t in tab]))
    res.tables.append(("bounds", ["route", "f1 Hz"], [["eigen", f"{f1:.1f}"], ["Rayleigh (1 g static shape)", f"{r.rayleigh:.1f}"],
                                                       ["Dunkerley", f"{r.dunkerley:.1f}"]]))
    return res


# ------------------------------------------------------------------ random
RANDOM_KEYS = {"spectra", "responses", "sigma"}


def run_random(path, eosat1_root=None) -> CaseResult:
    case, _ = _load(path, "c2o.struct.random/1", RANDOM_KEYS, eosat1_root)
    q = _Q(case, case["_raw"], "case")
    psds = []
    for s in case.get("spectra") or []:
        if set(s) - {"name", "breakpoints", "scale_db", "factor", "source"}:
            raise CaseError(f"spectra: unknown keys {sorted(set(s) - {'name', 'breakpoints', 'scale_db', 'factor', 'source'})}")
        psds.append(R.PSD.from_points(s["breakpoints"], s.get("name", ""), float(s.get("scale_db", 0.0)),
                                      s.get("factor")))
    if not psds:
        raise CaseError("give spectra: [{breakpoints: [[f, asd], ...]}]")
    spec = psds[0] if len(psds) == 1 else R.Envelope(psds)
    sigma = float(case.get("sigma", 3.0))
    res = CaseResult("random", case.get("title", "random response"),
                     {"spectra": [{"name": p.name, "grms": p.grms()} for p in psds], "input_grms": spec.grms(),
                      "responses": {}})
    _row(res, "input g_rms" + (" (envelope)" if len(psds) > 1 else ""), spec.grms(), "grms",
         [p.f + p.w for p in psds], "dense log grid trapezoid" if len(psds) > 1 else "exact log-log segments")
    tab = []
    for r_ in q.items("responses"):
        _check_keys(r_, {"name", "fn_hz", "q", "mass"})
        mass = r_("mass", "mass") if r_.has("mass") else None
        out = R.response(spec, float(r_.get("fn_hz")), float(r_.get("q")), mass, sigma)
        res.data["responses"][r_.get("name")] = out
        tab.append([r_.get("name"), f"{out['fn_hz']:g}", f"{out['q']:g}", f"{out['asd_at_fn']:.4g}",
                    f"{out['miles_grms']:.2f}", f"{out['direct_grms']:.2f}", f"{out['miles_error_pct']:+.2f}",
                    f"{out['peak_g']:.1f}", f"{out.get('force_N', float('nan')):.0f}" if mass else "-"])
        _row(res, f"{r_.get('name')}: Miles response", out["miles_grms"], "grms",
             [out["fn_hz"], out["q"], out["asd_at_fn"]],
             f"direct SDOF integral {out['direct_grms']:.3f} grms ({out['miles_error_pct']:+.2f} %)")
        if mass:
            _row(res, f"{r_.get('name')}: {sigma:g}-sigma interface force", out["force_N"], "N",
                 [mass, out["miles_grms"], sigma], f"{mass:g} kg x {out['peak_g']:.2f} g x g0")
    res.tables.append(("random", ["item", "fn Hz", "Q", "ASD at fn g2/Hz", "Miles grms", "direct grms",
                                  "Miles error %", f"{sigma:g}-sigma g", "force N"], tab))
    return res


# ------------------------------------------------------------------ sine
SINE_KEYS = {"modes", "bursts"}


def run_sine(path, eosat1_root=None) -> CaseResult:
    case, _ = _load(path, "c2o.struct.sine/1", SINE_KEYS, eosat1_root)
    q = _Q(case, case["_raw"], "case")
    res = CaseResult("sine", case.get("title", "sine response"), {"modes": {}, "bursts": {}})
    tab = []
    for mq in q.items("modes"):
        _check_keys(mq, {"name", "fn_hz", "q", "input_g", "rate_oct_per_min", "response_limit_g", "m_eff",
                         "force_limit", "at_hz"})
        fn, Q = float(mq.get("fn_hz")), float(mq.get("q"))
        a = float(mq.get("input_g", 1.0))
        Hpk, rpk = S.peak(Q)
        out = {"fn_hz": fn, "q": Q, "input_g": a, "H_at_fn": S.transmissibility(1.0, Q), "H_peak": Hpk,
               "r_peak": rpk, "steady_response_g": a * S.transmissibility(1.0, Q)}
        if mq.get("at_hz") is not None:
            H = S.transmissibility(float(mq.get("at_hz")) / fn, Q)
            out |= {"at_hz": float(mq.get("at_hz")), "H_at": H, "response_at_g": a * H}
        if mq.get("rate_oct_per_min") is not None:
            out |= S.sweep_through(fn, Q, float(mq.get("rate_oct_per_min")))
        if mq.get("response_limit_g") is not None:
            out["notch_response"] = S.notch_for_response(a, fn, Q, float(mq.get("response_limit_g")))
        if mq.has("force_limit"):
            out["notch_force"] = S.notch_for_force(a, Q, mq("m_eff", "mass"), mq("force_limit", "force"))
        res.data["modes"][mq.get("name")] = out
        tab.append([mq.get("name"), f"{fn:g}", f"{Q:g}", f"{a:g}", f"{out['H_at_fn']:.3f}",
                    f"{out['steady_response_g']:.2f}", f"{out.get('response_at_g', float('nan')):.3f}" if "at_hz" in out else "-",
                    f"{out['eta']:.3f}" if "eta" in out else "-",
                    f"{out['cycles_halfpower']:.0f}" if "eta" in out else "-",
                    f"{out['notch_response']['depth_db']:.2f}" if "notch_response" in out else
                    (f"{out['notch_force']['depth_db']:.2f}" if "notch_force" in out else "-")])
        _row(res, f"{mq.get('name')}: steady response at fn", out["steady_response_g"], "g", [fn, Q, a],
             f"|H(1)| = sqrt(1 + 1/Q^2) Q = {out['H_at_fn']:.4f}; peak {Hpk:.4f} at r = {rpk:.4f}")
        if "eta" in out:
            res.notes.append(("struct.note.eta_small" if out["eta"] < 0.1 else "struct.note.eta_large",
                              {"mode": mq.get("name"), "eta": f"{out['eta']:.3f}"}))
    for bq in q.items("bursts"):
        _check_keys(bq, {"name", "f1_hz", "q", "overshoot", "freq_hz"})
        f1 = float(bq.get("f1_hz"))
        out = {"f1_hz": f1, "f_max_hz": S.burst_max_frequency(f1, float(bq.get("overshoot", 0.05)))}
        if bq.get("freq_hz") is not None:
            out["H_at_burst"] = S.transmissibility(float(bq.get("freq_hz")) / f1, float(bq.get("q", 10.0)))
        res.data["bursts"][bq.get("name")] = out
        _row(res, f"{bq.get('name')}: highest burst frequency", out["f_max_hz"], "Hz", out,
             f"f1 sqrt(1 - 1/(1 + overshoot)), overshoot {bq.get('overshoot', 0.05)}")
    res.tables.append(("sine", ["mode", "fn Hz", "Q", "input g", "|H(fn)|", "steady g", "response at f g",
                                "eta", "cycles in half-power band", "notch dB"], tab))
    return res


RUNNERS = {"loads": run_loads, "beam": run_beam, "plate": run_plate, "joint": run_joint,
           "modal": run_modal, "random": run_random, "sine": run_sine}


def run_case(path, eosat1_root=None) -> CaseResult:
    """Dispatch on the schema line."""
    schema = str(_read(Path(path)).get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.struct.{kind}/"):
            return fn(path, eosat1_root)
    raise CaseError(f"{path}: schema {schema!r} is not a c2o.struct case")
