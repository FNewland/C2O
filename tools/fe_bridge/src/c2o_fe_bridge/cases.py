"""YAML case files -> FE runs -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors at every level):

* ``c2o.fe_bridge.plate/1``    rectangular plate modes on a mesh series, against Navier
  (SSSS) or the T3 finite-difference route (CCCC)
* ``c2o.fe_bridge.beam/1``     cantilever, B32 / S8R / C3D20R: tip deflection, frequencies
  (and the root stress for S8R) against Euler-Bernoulli
* ``c2o.fe_bridge.frame6u/1``  the 6U primary-structure shell model: modes, effective
  masses, ECSS-E-ST-32-03 checks, unit random response, quasi-static stresses and margins
  of safety through the T3 factor sets (``c2o_struct.loads``); geometry by a Gmsh script
  (``route: geo``) or by CadQuery and STEP (``route: cadquery``)

Lengths, masses, moduli and frequencies are strings with units (``"8.5 mm"``, ``"72 GPa"``)
or ``{eosat1: <ref>}``; a bare number is refused for them. Load factors stay in g in keys
named ``*_g`` (principle 5). A list of masses is summed.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from . import TOOL, __version__
from . import closed_form as cf
from . import frame as fr
from . import models, programs
from ._core import casefile, i18n, numbers, parse

i18n.register(Path(__file__).resolve().parent / "i18n")


class CaseError(ValueError):
    pass


@dataclass
class Check:
    name: str
    passed: bool
    detail: str
    key: str = ""
    kw: dict = field(default_factory=dict)

    def label(self, lang: str | None = None) -> str:
        return i18n.t(self.key, lang, **self.kw) if self.key else self.name


def _check(key: str, passed: bool, detail: str, **kw) -> Check:
    """A check whose name comes from the message catalogue (English name kept for JSON)."""
    return Check(i18n.t(f"fe_bridge.check.{key}", "en", **kw), bool(passed), detail,
                 f"fe_bridge.check.{key}", kw)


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

    @property
    def method_status(self) -> str:
        from .validation import status
        return status(self.kind)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "method_status": self.method_status, "passed": self.passed,
                "programs": programs.versions(),
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "notes": [note_text(n) for n in self.notes], "result": _plain(self.data)}


def note_text(n, lang: str | None = "en") -> str:
    """A note is plain text (from a data file) or (catalogue key, placeholders)."""
    return i18n.t(n[0], lang, **n[1]) if isinstance(n, tuple) else str(n)


def _plain(x):
    if isinstance(x, dict):
        return {str(k): _plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    if isinstance(x, np.ndarray):
        return _plain(x.tolist())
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
        ext = [(path.parent / e).resolve() for e in raw.get("extensions", []) or []]
        cfg = eosat1.load(eosat1_root, extensions=ext) if eosat1_root else eosat1.load(extensions=ext)
    try:
        doc = casefile.load_case(path, schema, allowed | {"title", "note", "extensions"}, eosat1=cfg)
    except casefile.CaseError as exc:
        raise CaseError(str(exc)) from None
    doc["_raw"] = raw
    return doc, path.parent


class _Q:
    """Quantity reader over a resolved mapping and its raw twin (to tell references from strings)."""

    def __init__(self, resolved, raw, where: str):
        self.d = resolved if isinstance(resolved, dict) else {}
        self.r = raw if isinstance(raw, dict) else {}
        self.where = where

    def has(self, key: str) -> bool:
        return key in self.d

    def __call__(self, key: str, dim: str, default=None) -> float:
        if key not in self.d:
            if default is not None:
                return default
            raise CaseError(f"{self.where}: missing {key}")
        return _quantity(self.d[key], self.r.get(key), dim, f"{self.where}.{key}")

    def qlist(self, key: str, dim: str) -> list:
        vals, raws = self.d.get(key) or [], self.r.get(key) or []
        return [None if v is None else _quantity(v, raws[i] if i < len(raws) else v, dim,
                                                 f"{self.where}.{key}[{i}]")
                for i, v in enumerate(vals)]

    def sub(self, key: str) -> "_Q":
        return _Q(self.d.get(key) or {}, self.r.get(key) or {}, f"{self.where}.{key}")

    def items(self, key: str) -> list["_Q"]:
        vals, raws = self.d.get(key) or [], self.r.get(key) or []
        return [_Q(v, raws[i] if i < len(raws) else {}, f"{self.where}.{key}[{i}]")
                for i, v in enumerate(vals)]

    def get(self, key: str, default=None):
        return self.d.get(key, default)

    def keys(self, allowed: set[str]) -> "_Q":
        unknown = set(self.d) - allowed
        if unknown:
            raise CaseError(f"{self.where}: unknown keys {sorted(unknown)}")
        return self


def _quantity(value, raw, dim: str, key: str) -> float:
    if isinstance(raw, list) and isinstance(value, list):
        return sum(_quantity(v, r, dim, f"{key}[{i}]") for i, (v, r) in enumerate(zip(value, raw)))
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        if isinstance(value, (list, tuple)):
            raise CaseError(f"{key}: the reference gives a list; pick an element with [i]")
        return float(value)
    try:
        return parse(value, dim)
    except Exception as exc:
        raise CaseError(f"{key}: {exc}") from None


def _material(spec):
    from c2o_struct.materials import material
    try:
        return material(spec)
    except (KeyError, ValueError, TypeError) as exc:
        raise CaseError(f"material: {exc}") from None


def _row(res: CaseResult, label, value, unit, inputs, check, kind="calculated", basis="", family=None):
    from .validation import status
    if status(family or res.kind) == "engineering estimate" and kind == "calculated":
        kind, basis = "estimated", basis or "engineering estimate: no passing benchmark for this method"
    res.rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL,
                                      version=__version__, inputs_sha=numbers.inputs_sha(inputs),
                                      check=check, kind=kind, basis=basis))


def _need_fe():
    if not programs.have_fe():
        raise CaseError("this case needs Gmsh and CalculiX (ccx) on PATH; found "
                        f"gmsh {programs.version('gmsh')}, ccx {programs.version('ccx')}")


def _mat_notes(res: CaseResult, *mats) -> None:
    for m in mats:
        note = f"{m.flag} {m.name}: {m.source}".strip()
        if m.flag and note not in res.notes:
            res.notes.append(note)


# ------------------------------------------------------------------ plate
PLATE_KEYS = {"a", "b", "thickness", "material", "mass", "bc", "element", "meshes", "n_modes", "checks"}


def run_plate(path, eosat1_root=None, workdir=None) -> CaseResult:
    case, _ = _load(path, "c2o.fe_bridge.plate/1", PLATE_KEYS, eosat1_root)
    _need_fe()
    q = _Q(case, case["_raw"], "case")
    a, b, t = q("a", "length"), q("b", "length"), q("thickness", "length")
    mat = _material(case["material"])
    rho = q("mass", "mass") / (a * b * t) if q.has("mass") else mat.rho
    bc, el = case.get("bc", "SSSS"), case.get("element", "S8R")
    ref = models.plate_reference(a, b, t, mat.E, mat.nu, rho, bc)
    res = CaseResult("plate", case.get("title", f"{bc} plate modes"),
                     {"a_m": a, "b_m": b, "t_m": t, "E_Pa": mat.E, "nu": mat.nu, "rho_kg_m3": rho,
                      "bc": bc, "element": el, "reference": ref, "meshes": []})
    _mat_notes(res, mat)
    wd = models.workdir(workdir)
    table = []
    tol = float((case.get("checks") or {}).get("tol_pct", 1.0))
    for n in case.get("meshes", [8, 16]):
        r = models.plate(a, b, t, mat.E, mat.nu, rho, int(n), el, bc, int(case.get("n_modes", 4)), wd)
        r["err_pct"] = 100 * (r["f_Hz"][0] / ref["f1_Hz"] - 1)
        res.data["meshes"].append(r)
        table.append([el, n, r["n_elem"], f"{r['f_Hz'][0]:.4f}", f"{r['err_pct']:+.3f}"])
    fin = res.data["meshes"][-1]
    res.checks.append(_check("plate_f1", abs(fin["err_pct"]) <= tol,
                             f"{fin['f_Hz'][0]:.3f} Hz vs {ref['f1_Hz']:.3f} Hz ({fin['err_pct']:+.3f} %)",
                             tol=f"{tol:g}"))
    _row(res, f"{bc} plate f1, {el} {fin['n_short']} across", fin["f_Hz"][0], "Hz",
         {"a": a, "b": b, "t": t, "E": mat.E, "rho": rho, "el": el}, f"{ref['route']}: {ref['f1_Hz']:.4f} Hz",
         family="modal")
    res.tables.append(("plate", ["element", "across short side", "elements", "f1 Hz", "error %"], table))
    return res


# ------------------------------------------------------------------ beam
BEAM_KEYS = {"length", "width", "thickness", "material", "elements", "tip_load", "n_modes", "checks"}


def run_beam(path, eosat1_root=None, workdir=None) -> CaseResult:
    case, _ = _load(path, "c2o.fe_bridge.beam/1", BEAM_KEYS, eosat1_root)
    _need_fe()
    q = _Q(case, case["_raw"], "case")
    L, bw, t = q("length", "length"), q("width", "length"), q("thickness", "length")
    P = q("tip_load", "force", 1.0) if q.has("tip_load") else 1.0
    mat = _material(case["material"])
    ref = cf.cantilever(L, bw, t, mat.E, mat.rho, P)
    res = CaseResult("beam", case.get("title", "cantilever"), {"closed": ref, "runs": []})
    _mat_notes(res, mat)
    wd = models.workdir(workdir)
    tol = case.get("checks") or {}
    table = []
    for spec in case.get("elements", [{"type": "B32", "n": 10}]):
        kind, n = spec["type"], int(spec["n"])
        r = models.cantilever(kind, L, bw, t, mat.E, mat.nu, mat.rho, n, P, int(case.get("n_modes", 4)), wd)
        res.data["runs"].append(r)
        table.append([kind, n, f"{r['tip_defl_m']*1e3:.3f}", f"{r['err_defl_pct']:+.2f}",
                      f"{r['f_Hz'][0]:.3f}", f"{r['err_f1_pct']:+.2f}", f"{r['f_bend2_Hz']:.2f}",
                      f"{r['err_f2_pct']:+.2f}", f"{r['f_stiff1_Hz']:.2f}"])
        lim = float(tol.get(f"{kind}_tol_pct", tol.get("tol_pct", 5.0)))
        res.checks.append(_check("beam", abs(r["err_f1_pct"]) <= lim and abs(r["err_defl_pct"]) <= lim,
                                 f"f1 {r['err_f1_pct']:+.2f} %, deflection {r['err_defl_pct']:+.2f} %",
                                 kind=kind, tol=f"{lim:g}"))
        _row(res, f"cantilever {kind} ({n} el.) f1", r["f_Hz"][0], "Hz", {"L": L, "b": bw, "t": t, "kind": kind},
             f"Euler-Bernoulli {ref['f1_Hz']:.4f} Hz ({r['err_f1_pct']:+.2f} %)", family="modal")
        _row(res, f"cantilever {kind} ({n} el.) tip deflection", r["tip_defl_m"] * 1e3, "mm",
             {"L": L, "b": bw, "t": t, "P": P, "kind": kind},
             f"P L^3 / 3EI = {ref['tip_defl_m']*1e3:.3f} mm ({r['err_defl_pct']:+.2f} %)")
        if "root_sxx_max_Pa" in r:
            e = 100 * (r["root_sxx_max_Pa"] / r["root_sxx_closed_Pa"] - 1)
            r["err_root_stress_pct"] = e
            res.checks.append(_check("root_stress", abs(e) <= 3.0, f"{r['root_sxx_max_Pa']/1e6:.3f} vs "
                                    f"{r['root_sxx_closed_Pa']/1e6:.3f} MPa ({e:+.2f} %)", kind=kind))
    res.tables.append(("beam", ["element", "n", "tip mm", "err %", "f1 Hz", "err %", "f2 Hz", "err %",
                                "stiff-axis f1 Hz"], table))
    return res


# ------------------------------------------------------------------ frame6u
FRAME_KEYS = {"geometry", "mesh", "rails", "walls", "decks", "units", "analysis", "requirements",
              "compare"}


def _points(q: _Q, key: str) -> list[tuple[float, float, float]]:
    pts = []
    raws = q.r.get(key) or []
    for i, item in enumerate(q.d.get(key) or []):
        raw = raws[i] if i < len(raws) else item
        where = f"{q.where}.{key}[{i}]"
        if isinstance(item, dict):
            g = _Q(item, raw, where).keys({"x", "y", "z"})
            axes = [g.qlist(c, "length") for c in "xyz"]
            pts += [tuple(p) for p in itertools.product(*axes)]
        elif isinstance(item, list) and len(item) == 3:
            pts.append(tuple(_quantity(v, r, "length", where) for v, r in zip(item, raw)))
        else:
            raise CaseError(f"{where}: give [x, y, z] or {{x: [...], y: [...], z: [...]}}")
    return pts


def build_frame(case: dict) -> tuple[fr.FrameModel, dict]:
    """FrameModel (SI) from a resolved ``frame6u`` case, plus the bookkeeping the book prints."""
    q = _Q(case, case["_raw"], "case")
    g = q.sub("geometry").keys({"route", "size", "windows", "rail_leg", "rail_t"})
    X, Y, Z = g.qlist("size", "length")
    m = q.sub("mesh").keys({"nx", "order", "h"})
    rails = q.sub("rails").keys({"area", "material"})
    rmat = _material(rails.get("material", "Al7075-T6"))
    r_area = rails("area", "area")
    w = q.sub("walls").keys({"material", "web_thickness", "stiffness_fraction", "bending_thickness",
                             "frame_mass", "smeared_mass", "face_mass"})
    wmat = _material(w.get("material", "Al7075-T6"))
    decks = q.items("decks")
    if len(decks) < 2:
        raise CaseError("decks: give at least the two end decks")
    levels = [d("z", "length") for d in decks]
    if any(b <= a for a, b in zip(levels, levels[1:])):
        raise CaseError("decks: give the decks in ascending z")
    H = levels[-1] - levels[0]
    if abs(H - Z) > 1e-6:
        raise CaseError(f"decks span {H*1e3:.1f} mm but geometry.size Z is {Z*1e3:.1f} mm")
    m_rails = 4 * H * r_area * rmat.rho
    win_area = {}
    if g.has("windows"):
        from .cad import FrameGeometry
        for name, (s0, s1), (w0, w1) in FrameGeometry(X, Y, levels, g("windows", "length")).windows():
            win_area[name] = win_area.get(name, 0.0) + (s1 - s0) * (w1 - w0)
    A = {"px": Y * H, "mx": Y * H, "py": X * H, "my": X * H}
    A = {k: v - win_area.get(k, 0.0) for k, v in A.items()}
    A_walls = sum(A.values())
    frame_mass = w("frame_mass", "mass", 0.0) if w.has("frame_mass") else 0.0
    smeared = w("smeared_mass", "mass") if w.has("smeared_mass") else 0.0
    fm = w.sub("face_mass").keys(set(fr.WALLS))
    web_t = w("web_thickness", "length")
    t_b = w("bending_thickness", "length") if w.has("bending_thickness") else web_t
    frac = float(w.get("stiffness_fraction", 1.0))
    windows = g.has("windows")
    if windows and g.get("route", "geo") != "cadquery":
        raise CaseError("geometry.windows needs route: cadquery")
    E_wall = frac * wmat.E * web_t / t_b
    walls = {}
    for n in fr.WALLS:
        areal = ((frame_mass - m_rails) + smeared) / A_walls + (fm(n, "mass") if fm.has(n) else 0.0) / A[n]
        walls[n] = fr.Shell(E_wall, wmat.nu, t_b, areal)
    dk_models, names, book_decks, mats = {}, [], {}, [rmat, wmat]
    for d in decks:
        d.keys({"name", "z", "material", "thickness", "rigidity", "mass", "face_mass"})
        name = d.get("name")
        dm = _material(d.get("material", "Al6061-T6"))
        mats.append(dm)
        if d.has("rigidity"):
            t = cf.bending_equivalent_thickness(d("rigidity", "flexural_rigidity_per_width"), dm.E, dm.nu)
        else:
            t = d("thickness", "length")
        areal = (d("mass", "mass", 0.0) + (d("face_mass", "mass") if d.has("face_mass") else 0.0)) / (X * Y)
        if not d.has("mass"):
            areal += dm.rho * t
        dk_models[name] = fr.Shell(dm.E, dm.nu, t, areal)
        names.append(name)
        book_decks[name] = {"t_m": t, "areal_kg_m2": areal}
    units = []
    for u in q.items("units"):
        u.keys({"name", "mass", "cg", "attach", "f_local"})
        cg = tuple(u.qlist("cg", "length"))
        fl = u.get("f_local")
        f_local = tuple(u.qlist("f_local", "frequency")) if fl is not None else None
        units.append(fr.Unit(u.get("name"), u("mass", "mass"), cg, _points(u, "attach"), f_local))
    model = fr.FrameModel(X, Y, levels, names, dk_models, walls, rmat.E, rmat.nu, rmat.rho, r_area,
                          units, int(m.get("nx", 10)), int(m.get("order", 2)), window_area=win_area)
    book = {"rail_side_m": model.rail_side, "rails_kg": m_rails, "wall_t_m": t_b, "wall_E_Pa": E_wall,
            "walls_areal_kg_m2": {n: s.areal_kg_m2 for n, s in walls.items()}, "decks": book_decks,
            "window_area_m2": win_area,
            "oscillator_k_N_per_m": {u.name: [None if f is None else u.mass * (2 * math.pi * f) ** 2
                                              for f in u.f_local] for u in units if u.f_local},
            "materials": {mm.name: mm.source for mm in mats}}
    return model, {"book": book, "mats": mats, "route": g.get("route", "geo"),
                   "windows": g("windows", "length") if windows else None, "h": m("h", "length", 0.0)}


def _spectrum(q: _Q):
    from c2o_struct.randvib import Envelope, PSD
    psds = []
    for s in q.items("spectra"):
        s.keys({"name", "breakpoints", "factor", "scale_db", "source"})
        psds.append(PSD.from_points(s.get("breakpoints"), s.get("name", ""),
                                    scale_db=float(s.get("scale_db", 0.0)), factor=s.get("factor")))
    if not psds:
        raise CaseError("analysis.random: give spectra")
    return psds[0] if len(psds) == 1 else Envelope(psds)


def run_frame(path, eosat1_root=None, workdir=None, nx: int | None = None, quick: bool = False,
              n_modes: int | None = None, runner=None) -> CaseResult:
    """Run a ``frame6u`` case. ``nx`` and ``n_modes`` override the case; ``quick`` skips the
    free-free and rigid-body model checks. ``runner(name, deck, workdir)`` runs a deck (default
    ``programs.run_ccx``; ``replay.S1Replay`` reads the S1 volume's cached results instead)."""
    case, base = _load(path, "c2o.fe_bridge.frame6u/1", FRAME_KEYS, eosat1_root)
    if runner is None or not getattr(runner, "replay", False):
        _need_fe()
    elif not programs.available("gmsh"):
        raise CaseError("replaying cached results still needs Gmsh for the mesh")
    model, extra = build_frame(case)
    if nx:
        model.nx = int(nx)
    q = _Q(case, case["_raw"], "case")
    an = q.sub("analysis").keys({"supports", "n_modes", "model_checks", "random", "static"})
    req = q.sub("requirements").keys({"first_mode_min", "mass", "cg", "cg_tol"})
    wd = models.workdir(workdir)
    res = CaseResult("frame6u", case.get("title", "6U shell model"), {})
    _mat_notes(res, *extra["mats"])
    # -- geometry and mesh
    route = extra["route"]
    if route == "cadquery":
        from . import cad
        if not cad.available():
            raise CaseError("route: cadquery needs CadQuery (pip install c2o-fe_bridge[cad])")
        gd = cad.FrameGeometry(model.X, model.Y, model.levels, extra["windows"],
                               deck_t=[model.decks[n].t for n in model.deck_names])
        mid = cad.midsurface_step(gd, wd / "frame_midsurface.step")
        solid = cad.solid_step(gd, wd / "frame_solid.step")
        mesh = fr.mesh_step(model, mid, wd, extra["h"] or None)
        res.data["cad"] = {"cadquery": cad.version(), "midsurface_step": str(mid), "solid_step": str(solid),
                           "windows_margin_m": extra["windows"]}
        if extra["windows"]:
            res.notes.append(("fe_bridge.note.windows", {}))
    elif route == "geo":
        mesh = fr.mesh_geo(model, wd)
    else:
        raise CaseError("geometry.route must be geo or cadquery")
    b = fr.body(model, mesh)
    shells = b.shell_sets
    rails = [g for g in mesh.groups if g.startswith("rail")]
    res.data["model"] = extra["book"]
    res.data["mesh"] = {"route": route, "nx": model.nx, "order": model.order, "n_nodes": len(b.nodes),
                        "n_shell": mesh.n_elements(shells), "n_beam": mesh.n_elements(rails),
                        "spider_snap_mm": b.snap_mm}
    m_py, cg_py = model.mass(), model.cg()
    res.data["mass_python_kg"] = m_py
    res.data["cg_python_mm"] = (cg_py * 1e3).tolist()
    # -- static set-up
    st = an.sub("static").keys({"support", "load_cases", "factors", "parts"}) if an.has("static") else None
    parts = st.items("parts") if st else []
    part_sets = []
    for p in parts:
        p.keys({"name", "material", "ribs", "recovery_factor"})
        if p.get("name") not in mesh.parents:
            raise CaseError(f"analysis.static.parts: no part {p.get('name')!r}; parts: {sorted(mesh.parents)}")
        part_sets.append("E" + p.get("name").upper())
    st_bc = st.get("support", "B") if st else None
    # -- fixed-base runs
    supports = an.get("supports", ["A", "B"])
    n_modes = int(n_modes or an.get("n_modes", 60))
    runs = {}
    for i, bc in enumerate(supports):
        runs[bc] = fr.fixed_base(model, b, bc, wd, n_modes, unitg=(i == 0),
                                 stress_sets=part_sets if bc == st_bc else None, runner=runner)
    if st_bc and st_bc not in runs:
        runs[st_bc] = fr.fixed_base(model, b, st_bc, wd, n_modes, unitg=False, stress_sets=part_sets,
                                    runner=runner)
    table = []
    for bc, o in runs.items():
        meff = np.array(o["meff"])
        d = {"f_Hz": o["f"][:12], "meff_first12_kg": meff[:12, :3].tolist(),
             "meff_sum_kg": meff[:, :3].sum(axis=0).tolist(), "f_last_Hz": o["f"][-1],
             "n_modes": len(o["f"]), "deck": o["deck"], "solver": o["provenance"]}
        for ax, nm in enumerate("xyz"):
            k, f, me = fr.first_axis_mode(o, ax)
            d[f"first_{nm}"] = {"mode": k + 1, "f_Hz": f, "meff_kg": me}
        res.data[f"modal_{bc}"] = d
        for k in range(min(8, len(o["f"]))):
            table.append([bc, k + 1, f"{o['f'][k]:.2f}"] + [f"{x:.3f}" for x in meff[k, :3]])
        _row(res, f"first mode, support {bc} ({fr.SUPPORTS[bc]})", o["f"][0], "Hz",
             {"case": str(path), "nx": model.nx, "bc": bc},
             f"first X mode {d['first_x']['f_Hz']:.2f} Hz, m_eff {d['first_x']['meff_kg']:.3f} kg")
    res.tables.append(("modes", ["support", "mode", "f Hz", "m_eff X kg", "m_eff Y kg", "m_eff Z kg"], table))
    first = runs[supports[0]]
    if req.has("first_mode_min"):
        fmin = req("first_mode_min", "frequency")
        res.checks.append(_check("first_mode", first["f"][0] >= fmin, f"{first['f'][0]:.2f} Hz",
                                 fmin=f"{fmin:g}", bc=supports[0]))
    # -- unit g: mass and CG (solver) against the Python bookkeeping
    if "unitg" in first:
        ug = fr.unitg_mass_cg(first["unitg"])
        res.data["unitg"] = {"mass_kg": ug["mass_kg"], "cg_mm": [1e3 * c for c in ug["cg_m"]],
                             "reactions": first["unitg"]}
        dm = max(abs(x - m_py) for x in ug["mass_kg"])
        res.checks.append(_check("unitg_mass", dm <= 1e-3 * m_py,
                                "{:.4f} / {:.4f} / {:.4f} kg vs {:.4f} kg".format(*ug["mass_kg"], m_py)))
        dcg = float(np.abs(np.array(ug["cg_m"]) - cg_py).max())
        res.checks.append(_check("unitg_cg", dcg <= 1e-4,
                                "({:.2f}, {:.2f}, {:.2f}) mm vs ({:.2f}, {:.2f}, {:.2f}) mm".format(
                                    *[1e3 * c for c in ug["cg_m"]], *(cg_py * 1e3))))
        _row(res, "model mass from unit-g reactions", ug["mass_kg"][2], "kg", {"nx": model.nx},
             f"Python sum of the model masses {m_py:.4f} kg", family="static")
        _row(res, "model CG from reactions (x, y, z)", ", ".join(f"{1e3*c:.2f}" for c in ug["cg_m"]), "mm",
             {"nx": model.nx}, "Python CG ({:.2f}, {:.2f}, {:.2f}) mm".format(*(cg_py * 1e3)), family="static")
        if req.has("mass"):
            mb = req("mass", "mass")
            res.checks.append(_check("mass_budget", abs(m_py - mb) <= 1e-3 * mb,
                                    f"{m_py:.4f} kg vs {mb:.4f} kg"))
        if req.has("cg"):
            cgb = np.array(req.qlist("cg", "length"))
            res.data["cg_vs_budget_mm"] = ((np.array(ug["cg_m"]) - cgb) * 1e3).tolist()
            res.notes.append(("fe_bridge.note.cg_budget", {"d": "({:+.2f}, {:+.2f}, {:+.2f})".format(
                *res.data["cg_vs_budget_mm"])}))
    # -- ECSS-E-ST-32-03 model checks
    if an.get("model_checks", True) and not quick:
        ch = fr.free_free_and_rigid(model, b, wd, runner=runner)
        res.data["model_checks"] = ch
        ff = ch["free_free_f"]
        n0 = sum(1 for f in ff if f < 1e-2 * ff[6])
        rb = ch["rigid"]
        emax = max(rb[k]["strain_energy_J"] for k in ("Tx", "Ty", "Tz"))
        fmax = max(rb[k]["max_residual_N"] for k in ("Tx", "Ty", "Tz"))
        rz = rb["Rz"]["scaled_to_1rad"]
        res.checks += [
            _check("free_free", n0 == 6,
                  f"{n0} below {1e-2*ff[6]:.2f} Hz; first elastic {ff[6]:.1f} Hz"),
            _check("rb_energy", emax <= 1e-3,
                  f"max {emax:.1e} J"),
            _check("rb_residual", fmax <= 0.1, f"max {fmax:.1e} N"),
            _check("rb_rotation",
                  rz["energy_J"] <= 1e-3 and rz["residual_N"] <= 0.1,
                  f"{rz['energy_J']:.1e} J, {rz['residual_N']:.1e} N"),
            _check("ff_mass",
                  abs(ch["free_free_total_mass"][0] - m_py) <= 1e-3 * m_py,
                  f"{ch['free_free_total_mass'][0]:.4f} kg vs {m_py:.4f} kg")]
    # -- random response of a unit
    if an.has("random"):
        rq = an.sub("random").keys({"unit", "q", "spectra", "axes", "supports"})
        spec = _spectrum(rq)
        unit = rq.get("unit")
        qv = rq("q", "dimensionless", 10.0) if rq.has("q") else 10.0
        res.data["random"] = {"unit": unit, "q": qv, "input_grms": spec.grms()}
        rt = []
        for bc in rq.get("supports", list(runs)):
            o = runs[bc]
            node = b.mnodes[unit]
            out = {}
            for ax, nm in enumerate(rq.get("axes", ["x", "y", "z"])):
                r = fr.base_random(o, node, "xyz".index(nm), spec, qv)
                out[nm] = r
                rt.append([bc, nm, f"{r['grms']:.2f}", r["dominant_mode"], f"{r['f_dominant_Hz']:.1f}",
                           f"{r['peak_H']:.2f}", f"{r['f_peak_H_Hz']:.1f}"])
                from c2o_struct.randvib import miles
                ms = miles(spec, r["f_dominant_Hz"], qv)
                r["miles_at_dominant_grms"] = ms
                _row(res, f"{unit} random response {nm}, support {bc}", r["grms"], "g rms",
                     {"bc": bc, "axis": nm, "q": qv, "nx": model.nx},
                     f"Miles at the dominant mode {r['f_dominant_Hz']:.1f} Hz: {ms:.2f} g rms "
                     f"({100*(r['grms']/ms-1):+.1f} %)", family="random")
            res.data["random"][bc] = out
        res.tables.append(("random", ["support", "axis", "g rms", "dominant mode", "f Hz", "peak |H|",
                                      "at Hz"], rt))
    # -- quasi-static stresses -> T3 margins
    if st:
        from c2o_struct.loads import element_margins, factor_set
        fspec = st.sub("factors").keys({"standard", "verification", "model", "km", "kld", "label", "file"}).d
        fs = factor_set(fspec.get("standard", "ecss"), fspec.get("verification", "test"),
                        fspec.get("model", "protoflight"), fspec.get("km", "early"), fspec.get("kld"),
                        fspec.get("label"), fspec.get("file", "factors"))
        cases_ = []
        for lc in st.items("load_cases"):
            lc.keys({"name", "axial_g", "lateral_g", "sweep_deg"})
            cases_.append((lc.get("name"), float(lc.get("axial_g", 0.0)), float(lc.get("lateral_g", 0.0)),
                           float(lc.get("sweep_deg", 5.0))))
        o = runs[st_bc]
        mt, sd = [], {"support": st_bc, "factors": fs.as_dict(), "parts": {}}
        for p, es in zip(parts, part_sets):
            mat = _material(p.get("material"))
            _mat_notes(res, mat)
            S = o["stress"][es]
            rec, rib = 1.0, None
            if p.has("ribs"):
                rbq = p.sub("ribs").keys({"pitch", "skin", "width", "height"})
                sh = model.decks.get(p.get("name")) or model.walls.get(p.get("name"))
                rib = cf.ribbed_plate(rbq("pitch", "length"), rbq("skin", "length"), rbq("width", "length"),
                                      rbq("height", "length"), mat.E, mat.nu, sh.t)
                rec = rib["factor"]
            elif p.has("recovery_factor"):
                rec = float(p.get("recovery_factor"))
            lims = {c[0]: fr.limit_von_mises(S, c[1], c[2], c[3]) for c in cases_}
            gov = max(lims, key=lims.get)
            em = element_margins(p.get("name"), gov, rec * lims[gov], mat.sy, mat.su, fs)
            sd["parts"][p.get("name")] = {"limit_vm_MPa": {k: v / 1e6 for k, v in lims.items()},
                                          "recovery_factor": rec, "ribs": rib, "governing_case": gov,
                                          "applied_limit_MPa": em.applied / 1e6,
                                          "design_yield_MPa": em.applied * fs.yield_factor / 1e6,
                                          "design_ultimate_MPa": em.applied * fs.ultimate_factor / 1e6,
                                          "mos_yield": em.mos_yield, "mos_ultimate": em.mos_ultimate,
                                          "material": mat.name}
            mt.append([p.get("name"), gov, f"{lims[gov]/1e6:.2f}", f"{rec:.3f}", f"{em.applied/1e6:.2f}",
                       f"{fs.yield_factor:g} / {fs.ultimate_factor:g}", f"{em.mos_yield:+.2f}",
                       f"{em.mos_ultimate:+.2f}", mat.name])
            res.checks.append(_check("mos", em.passed, f"yield {em.mos_yield:+.2f}, ultimate {em.mos_ultimate:+.2f}",
                                     part=p.get("name"), factors=fs.label))
            _row(res, f"{p.get('name')} MoS yield ({gov}, {fs.label})", em.mos_yield, "-",
                 {"part": p.get("name"), "limit": lims, "rec": rec, "fs": fs.as_dict()},
                 f"sy / (FoS x sigma) - 1 = {mat.sy/1e6:.0f} / ({fs.yield_factor:g} x {em.applied/1e6:.2f}) - 1",
                 family="static")
        res.data["static"] = sd
        res.tables.append(("margins", ["part", "governing case", "limit vM MPa", "recovery", "applied MPa",
                                       "FoS yield / ult.", "MoS yield", "MoS ult.", "material"], mt))
    # -- comparison with the T3 hand model
    if q.has("compare"):
        cq_ = q.sub("compare").keys({"struct_case", "axis", "tol_pct"})
        from c2o_struct.cases import run_case as struct_run
        sp = (base / cq_.get("struct_case")).resolve()
        hand = struct_run(sp, eosat1_root)
        f_hand = hand.data["modes"][0]["f_hz"]
        ax = cq_.get("axis", "x")
        f_fe = res.data[f"modal_{supports[0]}"][f"first_{ax}"]["f_Hz"]
        tol = float(cq_.get("tol_pct", 5.0))
        diff = 100 * (f_fe / f_hand - 1)
        res.data["compare"] = {"struct_case": str(sp), "f_hand_Hz": f_hand,
                               "meff_hand_kg": hand.data["modes"][0]["meff_kg"], "f_fe_Hz": f_fe,
                               "diff_pct": diff, "rayleigh_hand_Hz": hand.data.get("rayleigh_hz")}
        res.checks.append(_check("t3", abs(diff) <= tol, f"FE {f_fe:.2f} Hz vs c2o_struct {f_hand:.2f} Hz ({diff:+.2f} %)",
                                 axis=ax.upper(), tol=f"{tol:g}"))
    res.data["programs"] = programs.versions()
    res.data["workdir"] = str(wd)
    return res


RUNNERS = {"plate": run_plate, "beam": run_beam, "frame6u": run_frame}


def run_case(path, eosat1_root=None, workdir=None, **kw) -> CaseResult:
    """Dispatch on the schema line."""
    doc = _read(Path(path))
    schema = str(doc.get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.fe_bridge.{kind}/"):
            if kind == "frame6u":
                return fn(path, eosat1_root, workdir, **kw)
            return fn(path, eosat1_root, workdir)
    raise CaseError(f"{path}: schema {schema!r} is not an fe_bridge case")
