"""The 6U primary-structure shell model (S1 Ch. 10, WE 10.2 to 10.4), built from parameters.

Idealisation (S1 Section 10.7): decks and side walls as shells (S8R), corner rails as beams
(B32, an equal-area square section), units as point masses on rigid spiders at their
centroids, flexible units (stowed wings, imager on its bracket, propulsion module on its
struts) as oscillators tuned to their local frequencies, distributed masses smeared as
non-structural density. Two geometry routes give the same model:

* ``geo``: a Gmsh script with a transfinite mesh (the S1 analysis-script route);
* ``cadquery``: a STEP file of mid-surfaces from :mod:`cad`, meshed unstructured by Gmsh.

Analyses: fixed-base modes for two support conditions, unit-g static cases (reactions,
mass and CG), unit-g stresses superposed into design load cases, the ECSS-E-ST-32-03
model checks (free-free modes, rigid-body strain energy and residual forces), and the base-
excitation random response of a unit by modal superposition.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import deck as dk
from . import geo, programs, results
from ._core import g0
from .mesh import Mesh, nearest, read_msh22

WALLS = ("my", "px", "py", "mx")      # edge i of a deck runs from corner i to i + 1


@dataclass
class Shell:
    E: float
    nu: float
    t: float
    areal_kg_m2: float               # total areal mass including smeared masses

    @property
    def rho(self) -> float:
        return self.areal_kg_m2 / self.t


@dataclass
class Unit:
    name: str
    mass: float
    cg: tuple[float, float, float]
    attach: list[tuple[float, float, float]]
    f_local: tuple | None = None       # (fx, fy, fz) Hz, None entries rigid; None = rigid unit


@dataclass
class FrameModel:
    X: float
    Y: float
    levels: list[float]                # deck z levels, ascending
    deck_names: list[str]
    decks: dict[str, Shell]
    walls: dict[str, Shell]
    rail_E: float
    rail_nu: float
    rail_rho: float
    rail_area: float
    units: list[Unit]
    nx: int = 10
    order: int = 2
    k_rigid: float = 1.0e10
    k_ground: float = 1.0e12
    window_area: dict[str, float] = field(default_factory=dict)    # per wall, m2 (CadQuery route)
    notes: list[str] = field(default_factory=list)

    @property
    def rail_side(self) -> float:
        return math.sqrt(self.rail_area)

    @property
    def height(self) -> float:
        return self.levels[-1] - self.levels[0]

    def wall_area(self, name: str) -> float:
        """Net wall area (windows taken out)."""
        return (self.Y if name in ("px", "mx") else self.X) * self.height - self.window_area.get(name, 0.0)

    def mass_items(self) -> list[tuple[str, float, tuple[float, float, float]]]:
        """Mass bookkeeping of the model in Python (independent of the solver): name, kg, CG."""
        it = []
        zc = 0.5 * (self.levels[0] + self.levels[-1])
        cx = {"px": (self.X / 2, 0, zc), "mx": (-self.X / 2, 0, zc), "py": (0, self.Y / 2, zc),
              "my": (0, -self.Y / 2, zc)}
        for n in WALLS:
            it.append((f"wall {n}", self.walls[n].areal_kg_m2 * self.wall_area(n), cx[n]))
        for n, z in zip(self.deck_names, self.levels):
            it.append((f"deck {n}", self.decks[n].areal_kg_m2 * self.X * self.Y, (0, 0, z)))
        it.append(("rails", 4 * self.height * self.rail_area * self.rail_rho, (0, 0, zc)))
        for u in self.units:
            it.append((u.name, u.mass, u.cg))
        return it

    def mass(self) -> float:
        return sum(m for _, m, _ in self.mass_items())

    def cg(self) -> np.ndarray:
        it = self.mass_items()
        return sum(m * np.array(c, float) for _, m, c in it) / sum(m for _, m, _ in it)


# ------------------------------------------------------------------ meshing
def mesh_geo(model: FrameModel, wd: Path) -> Mesh:
    script, _ = geo.box6u(model.X, model.Y, model.levels, model.nx, model.order)
    raw = read_msh22(programs.run_gmsh(f"frame_nx{model.nx}", script, wd))
    m = Mesh(raw.nodes)
    names = dict(zip([f"d{k}" for k in range(len(model.levels))], model.deck_names))
    for g, elems in raw.by_physical(2).items():
        m.add(names.get(g, g), elems)
    m.add("rail", raw.by_physical(1)["rail"])
    return m


def mesh_step(model: FrameModel, step: Path, wd: Path, h: float | None = None) -> Mesh:
    """Mesh a mid-surface STEP file and sort its faces and edges into decks, walls and rails
    by their position (tolerance 0.1 mm)."""
    h = h or model.X / model.nx
    wd = Path(wd)
    raw = read_msh22(programs.run_gmsh("frame_step", geo.step_shells(step.name, h, model.order), wd,
                                       extra={step.name: step.read_bytes()}))
    tol = 1e-4
    m = Mesh(raw.nodes)
    sorted_: dict[str, list] = {}
    for ent, elems in raw.entities(2).items():
        lo, hi = raw.bbox(elems)
        if hi[2] - lo[2] < tol:
            k = int(np.argmin([abs(lo[2] - z) for z in model.levels]))
            name = model.deck_names[k]
        elif hi[0] - lo[0] < tol:
            name = "px" if lo[0] > 0 else "mx"
        elif hi[1] - lo[1] < tol:
            name = "py" if lo[1] > 0 else "my"
        else:
            raise ValueError(f"STEP face {ent} is neither a deck nor a side wall: bbox {lo} {hi}")
        sorted_.setdefault(name, []).extend(elems)
    rails = []
    for ent, elems in raw.entities(1).items():
        lo, hi = raw.bbox(elems)
        if (hi[0] - lo[0] < tol and hi[1] - lo[1] < tol and abs(abs(lo[0]) - model.X / 2) < tol
                and abs(abs(lo[1]) - model.Y / 2) < tol):
            rails.extend(elems)
    for name in list(model.deck_names) + list(WALLS):
        if name not in sorted_:
            raise ValueError(f"the STEP file has no faces for {name}")
        m.add(name, sorted_[name])
    if not rails:
        raise ValueError("the STEP file has no rail edges at the four corners")
    m.add("rail", rails)
    return m


# ------------------------------------------------------------------ deck
@dataclass
class Body:
    text: str
    refs: dict[str, int]          # unit -> spider reference node
    mnodes: dict[str, int]        # unit -> node that carries the mass
    shell_sets: list[str]
    mesh: Mesh
    nodes: dict
    snap_mm: dict = field(default_factory=dict)   # unit -> largest distance from an attachment point to its node


def shell_groups(mesh: Mesh) -> list[str]:
    return [g for g, t in mesh.types.items() if t.startswith("S")]


def body(model: FrameModel, mesh: Mesh) -> Body:
    nodes = mesh.used_nodes()
    txt = dk.nodes(nodes)
    mats = ""
    shells = shell_groups(mesh)
    for g in shells:
        base = g.split("_")[0]
        sh = model.walls.get(base) or model.decks[base]
        es = "E" + g.upper()
        txt += dk.elements(mesh.types[g], es, mesh.groups[g])
        mats += dk.material("M" + g.upper(), sh.E, sh.nu, sh.rho) + dk.shell_section(es, "M" + g.upper(), sh.t)
    rail_groups = [g for g in mesh.groups if g.startswith("rail")]
    for g in rail_groups:
        txt += dk.elements(mesh.types[g], "E" + g.upper(), mesh.groups[g])
    for part, subs in mesh.parents.items():          # parts meshed with two element types
        if subs != [part]:
            txt += dk.elset("E" + part.upper(), ["E" + g.upper() for g in subs])
    mats += dk.material("MRAIL", model.rail_E, model.rail_nu, model.rail_rho)
    mats += dk.beam_rect("ERAIL", "MRAIL", model.rail_side, model.rail_side, (1, 0, 0))
    units_txt, refs, mnodes = "", {}, {}
    rid = eid = 800001
    shell_nodes = mesh.group_nodes(shells)
    used: set[int] = set()
    snap = {}
    for u in model.units:
        near = nearest(nodes, u.attach, shell_nodes)
        snap[u.name] = 1e3 * max(float(np.linalg.norm(np.array(nodes[n]) - np.array(p)))
                                 for n, p in zip(near, u.attach))
        att = sorted(set(near))
        if used & set(att) or len(att) != len(u.attach):
            raise ValueError(f"the spider of {u.name} shares or merges nodes: refine the mesh or move "
                             "its attachment points")
        used |= set(att)
        U = u.name.upper()
        units_txt += dk.nodes({rid: u.cg}) + dk.nset("N" + U, att)
        units_txt += f"*RIGID BODY,NSET=N{U},REF NODE={rid}\n"
        mnode = rid
        if u.f_local is not None:
            mnode = rid + 1000
            units_txt += dk.nodes({mnode: u.cg})
            for d, fd in enumerate(u.f_local, start=1):
                kd = model.k_rigid if fd is None else u.mass * (2 * math.pi * fd) ** 2
                units_txt += dk.spring(eid + 500 + d, mnode, rid, d, kd, f"EK{U}{d}")
        units_txt += dk.point_mass(eid, mnode, u.mass, f"EM{U}")
        refs[u.name], mnodes[u.name] = rid, mnode
        rid += 2           # room for the rotational node ccx adds to a rigid body
        eid += 10
    sets = (dk.elset("ESHELL", ["E" + g.upper() for g in shells])
            + dk.elset("ESTRUCT", ["ESHELL", "ERAIL"])
            + dk.elset("EMASSES", ["EM" + u.name.upper() for u in model.units]))
    return Body(txt + units_txt + sets + mats, refs, mnodes, shells, mesh, nodes, snap)


def corner_nodes(model: FrameModel, nodes: dict, zsel=None) -> list[int]:
    out = []
    for n, (x, y, z) in nodes.items():
        if abs(abs(x) - model.X / 2) < 1e-9 and abs(abs(y) - model.Y / 2) < 1e-9:
            if zsel is None or any(abs(z - zz) < 1e-9 for zz in zsel):
                out.append(n)
    return out


SUPPORTS = {"A": "rail ends: the eight rail-end nodes held in translation",
            "B": "rails held laterally along their length and axially at both ends"}


def supports(model: FrameModel, nodes: dict, kind: str):
    ends = (model.levels[0], model.levels[-1])
    if kind == "A":
        sup = {n: ((1, 2, 3), nodes[n]) for n in corner_nodes(model, nodes, ends)}
    elif kind == "B":
        sup = {}
        for n in corner_nodes(model, nodes):
            z = nodes[n][2]
            sup[n] = ((1, 2, 3) if any(abs(z - e) < 1e-9 for e in ends) else (1, 2), nodes[n])
    else:
        raise ValueError("support must be A or B")
    return dk.ground_springs(sup, 900001, 900001, model.k_ground)


# ------------------------------------------------------------------ runs
def fixed_base(model: FrameModel, b: Body, bc: str, wd: Path, n_modes: int = 60,
               unitg: bool = True, stress_sets: list[str] | None = None, frd: bool = False,
               tag: str = "", runner=None) -> dict:
    """Fixed-base modes (and unit-g static steps along X, Y, Z) for support ``bc``.
    ``runner(name, deck, wd)`` runs the deck (default ``programs.run_ccx``)."""
    runner = runner or programs.run_ccx
    gnodes, gtxt, gset, _ = supports(model, b.nodes, bc)
    pr = sorted(set(b.refs.values()) | set(b.mnodes.values()))
    s = (b.text + dk.nodes(gnodes) + gtxt + dk.nset("NGROUND", gset) + dk.nset("NREFS", pr)
         + "*BOUNDARY\nNGROUND,1,3\n" + dk.frequency_step(n_modes, print_nset="NREFS", frd=frd))
    sets = list(stress_sets or [])
    if unitg or sets:
        for d in range(3):
            v = [0, 0, 0]
            v[d] = 1
            extra = "*NODE PRINT,NSET=NGROUND\nRF\n"
            extra += "".join(f"*EL PRINT,ELSET={es}\nS\n" for es in sets)
            s += dk.grav_step(g0, v, ["ESTRUCT", "EMASSES"], extra)
    name = f"frame_{tag}nx{model.nx}_o{model.order}_{bc}"
    run = runner(name, s, wd)
    dat = run.files["dat"].read_text(encoding="utf-8")
    st = results.frequencies(dat)[0]
    md = results.mode_node_disp(dat, list(b.mnodes.values()))
    out = {"bc": bc, "f": st["f"].tolist(), "meff": st["meff"].tolist(), "part": st["part"].tolist(),
           "total_mass": st["total_mass"], "mode_disp": md, "deck": str(run.files["inp"]),
           "frd": str(run.files["frd"]), "provenance": run.provenance}
    if unitg or sets:
        fs = results.forces(dat)[-3:]
        ug = []
        for fset in fs:
            F, M = np.zeros(3), np.zeros(3)
            for g, f in fset.items():
                F += f
                M += np.cross(np.array(gnodes[g]), np.array(f))
            ug.append({"F": F.tolist(), "M": M.tolist()})
        out["unitg"] = ug
    if sets:
        ss = results.element_stresses(dat)
        out["stress"] = {es: [ss[d * len(sets) + i] for d in range(3)] for i, es in enumerate(sets)}
    return out


def free_free_and_rigid(model: FrameModel, b: Body, wd: Path, theta: float = 1.0e-3, runner=None) -> dict:
    """ECSS-E-ST-32-03 checks: free-free modes (12, shift -1) and enforced rigid motions on a
    statically determinate 3-2-1 set of interior mid-deck nodes (strain energy, reactions,
    displacement of every unit reference node against the rigid motion)."""
    runner = runner or programs.run_ccx
    s = b.text + dk.frequency_step(12, shift=-1.0)
    run = runner(f"frame_ff_nx{model.nx}", s, wd)
    st = results.frequencies(run.files["dat"].read_text(encoding="utf-8"))[0]
    zm = model.levels[len(model.levels) // 2]
    pool = b.mesh.group_nodes(b.shell_sets)
    cA, cB, cC = nearest(b.nodes, [(-0.4 * model.X, -0.4 * model.Y, zm), (0.4 * model.X, -0.4 * model.Y, zm),
                                   (0.0, 0.4 * model.Y, zm)], pool)
    sup = {cA: (1, 2, 3), cB: (2, 3), cC: (3,)}
    refs = b.refs
    s = b.text + dk.nset("N321", [cA, cB, cC]) + dk.nset("NREFS", list(refs.values()))
    motions = {"Tx": lambda p: (1.0, 0.0, 0.0), "Ty": lambda p: (0.0, 1.0, 0.0),
               "Tz": lambda p: (0.0, 0.0, 1.0), "Rz": lambda p: (-theta * p[1], theta * p[0], 0.0)}
    first_ref = list(refs.values())[0]
    for name, fn in motions.items():
        s += "*STEP\n*STATIC\n*BOUNDARY,OP=NEW\n"
        for n, dofs in sup.items():
            u = fn(b.nodes[n])
            for d in dofs:
                s += f"{n},{d},{d},{u[d - 1]:.9g}\n"
        s += (f"*CLOAD,OP=NEW\n{first_ref},1,1.E-20\n*NODE PRINT,NSET=N321\nRF\n*NODE PRINT,NSET=NREFS\nU\n"
              "*EL PRINT,ELSET=ESTRUCT,TOTALS=ONLY\nELSE\n*END STEP\n")
    run2 = runner(f"frame_rb_nx{model.nx}", s, wd)
    dat = run2.files["dat"].read_text(encoding="utf-8")
    fr = results.forces(dat)
    en = results.energy_totals(dat, "ESTRUCT")
    disp = results.displacements(dat)
    cg = {refs[u.name]: u.cg for u in model.units}
    rr = {}
    for k, name in enumerate(motions):
        dev = max(float(np.abs(np.array(u) - np.array(motions[name](cg[n]))).max())
                  for n, u in disp[k].items())
        rr[name] = {"max_residual_N": float(max(abs(v) for vv in fr[k].values() for v in vv)),
                    "strain_energy_J": en[k] if k < len(en) else float("nan"), "max_ref_dev_m": dev}
    rz = rr["Rz"]
    rz["scaled_to_1rad"] = {"energy_J": rz["strain_energy_J"] / theta ** 2,
                            "residual_N": rz["max_residual_N"] / theta,
                            "ref_dev_m": rz["max_ref_dev_m"] / theta}
    return {"free_free_f": st["f"].tolist(), "free_free_total_mass": st["total_mass"], "rigid": rr,
            "decks": [str(run.files["inp"]), str(run2.files["inp"])]}


# ------------------------------------------------------------------ post-processing
def first_axis_mode(o: dict, axis: int, threshold_kg: float = 0.5) -> tuple[int, float, float]:
    """First mode with an effective mass above ``threshold_kg`` along ``axis`` (0 x, 1 y, 2 z)."""
    meff = np.array(o["meff"])
    hits = np.nonzero(meff[:, axis] > threshold_kg)[0]
    if not len(hits):
        return -1, float("nan"), float("nan")
    k = int(hits[0])
    return k, float(o["f"][k]), float(meff[k, axis])


def unitg_mass_cg(ug: list[dict]) -> dict:
    """Mass along each axis and CG from the reaction forces and moments of the unit-g cases."""
    mass = [abs(ug[d]["F"][d]) / g0 for d in range(3)]
    cg_x = -ug[2]["M"][1] / ug[2]["F"][2]
    cg_y = ug[2]["M"][0] / ug[2]["F"][2]
    cg_z = ug[0]["M"][1] / ug[0]["F"][0]
    return {"mass_kg": mass, "cg_m": [cg_x, cg_y, cg_z]}


def base_random(o: dict, node: int, axis: int, asd, q: float, f_band=(20.0, 2000.0), n: int = 8001):
    """Absolute acceleration of ``node`` along ``axis`` for a base acceleration ASD (g^2/Hz)
    along the same axis, by modal superposition with the mass-normalised modes of the
    fixed-base run: H = 1 + sum phi_k G_k w^2 / (w_k^2 - w^2 + 2 i z w_k w), z = 1/(2Q)."""
    f = np.array(o["f"])
    part = np.array(o["part"])
    phi = np.array([m[node][axis] for m in o["mode_disp"]])
    wn = 2 * np.pi * f
    z = 1 / (2 * q)
    fq = np.geomspace(f_band[0], f_band[1], n)
    om = 2 * np.pi * fq
    H = 1 + (phi[None, :] * part[None, :, axis] * om[:, None] ** 2
             / (wn[None, :] ** 2 - om[:, None] ** 2 + 2j * z * wn[None, :] * om[:, None])).sum(axis=1)
    W = np.asarray(asd.value_at(fq), float)
    resp = np.abs(H) ** 2 * W
    k = int(np.argmax(np.abs(phi * part[:, axis])))
    return {"grms": float(math.sqrt(np.trapezoid(resp, fq))), "dominant_mode": k + 1,
            "f_dominant_Hz": float(f[k]), "peak_H": float(np.abs(H).max()),
            "f_peak_H_Hz": float(fq[np.argmax(np.abs(H))]), "fq": fq[::20].tolist(),
            "H": np.abs(H)[::20].tolist()}


def limit_von_mises(S: list[np.ndarray], axial_g: float = 0.0, lateral_g: float = 0.0,
                    sweep_deg: float = 5.0) -> float:
    """Largest von Mises stress (Pa) for a quasi-static case from the unit-g stresses
    ``S`` = [S_x, S_y, S_z]: axial along Z, lateral swept in the X-Y plane; when both are
    given they act together, with the axial load in either sense."""
    angles = np.radians(np.arange(0.0, 180.0, sweep_deg)) if lateral_g else [0.0]
    signs = (1.0, -1.0) if axial_g and lateral_g else (1.0,)
    best = 0.0
    for a in angles:
        for sg in signs:
            st = sg * axial_g * S[2] + lateral_g * (math.cos(a) * S[0] + math.sin(a) * S[1])
            best = max(best, float(results.von_mises(st).max()))
    return best
