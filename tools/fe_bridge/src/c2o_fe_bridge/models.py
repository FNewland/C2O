"""Scripted benchmark models: rectangular plate, cantilever (beam, shell strip, solid bar).

Each function meshes with Gmsh, writes a CalculiX deck, runs ``ccx`` and returns the parsed
results beside the closed form of :mod:`closed_form`. These are the cases of S1 WE 10.1 and
the CalculiX manual cantilever.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import numpy as np

from . import closed_form as cf
from . import deck as dk
from . import geo, programs, results
from .mesh import Mesh, read_msh22


def workdir(path=None, prefix: str = "c2o_fe_") -> Path:
    p = Path(path) if path else Path(tempfile.mkdtemp(prefix=prefix))
    p.mkdir(parents=True, exist_ok=True)
    return p


def _mesh(name: str, script: str, wd: Path, dim: int = 2) -> Mesh:
    raw = read_msh22(programs.run_gmsh(name, script, wd, dim))
    m = Mesh(raw.nodes)
    for gname, elems in raw.by_physical(dim).items():
        m.add(gname, elems)
    return m


def _on(nodes, ids, axis, value, tol=1e-9):
    return [n for n in ids if abs(nodes[n][axis] - value) < tol]


# ------------------------------------------------------------------ plate
def plate(a: float, b: float, t: float, E: float, nu: float, rho: float, n_short: int,
          element: str = "S8R", bc: str = "SSSS", n_modes: int = 4, wd=None) -> dict:
    """Rectangular plate modes. ``n_short`` elements across the shorter side."""
    wd = workdir(wd)
    order = {"S8R": 2, "S4": 1}[element]
    short, long_ = (a, b) if a <= b else (b, a)
    nx = n_short if a <= b else int(round(n_short * a / b))
    ny = int(round(n_short * b / a)) if a <= b else n_short
    m = _mesh(f"plate_{element}_{bc}_{n_short}", geo.rect_plate(a, b, nx, ny, order), wd)
    nodes = m.used_nodes()
    ids = list(nodes)
    edge = sorted({n for n in ids if abs(nodes[n][0]) < 1e-9 or abs(nodes[n][0] - a) < 1e-9
                   or abs(nodes[n][1]) < 1e-9 or abs(nodes[n][1] - b) < 1e-9})
    s = (dk.nodes(nodes) + dk.elements(element, "EP", m.groups["plate"]) + dk.nset("NEDGE", edge)
         + dk.material("PLATE", E, nu, rho) + dk.shell_section("EP", "PLATE", t))
    if bc == "SSSS":
        c0 = [n for n in edge if abs(nodes[n][0]) < 1e-9 and abs(nodes[n][1]) < 1e-9][0]
        cx = [n for n in edge if abs(nodes[n][0] - a) < 1e-9 and abs(nodes[n][1]) < 1e-9][0]
        s += f"*BOUNDARY\nNEDGE,3,3\n{c0},1,2\n{cx},2,2\n"
    elif bc == "CCCC":
        s += "*BOUNDARY\nNEDGE,1,6\n"
    else:
        raise ValueError("plate bc must be SSSS or CCCC")
    s += dk.frequency_step(n_modes)
    run = programs.run_ccx(f"plate_{element}_{bc}_{n_short}", s, wd)
    f = results.frequencies(run.files["dat"].read_text(encoding="utf-8"))[0]["f"]
    return {"element": element, "bc": bc, "n_short": n_short, "n_elem": m.n_elements(),
            "f_Hz": f.tolist(), "deck": str(run.files["inp"]), "provenance": run.provenance}


def plate_reference(a, b, t, E, nu, rho, bc="SSSS") -> dict:
    rho_h = rho * t
    if bc == "SSSS":
        return {"f1_Hz": cf.ssss_plate(a, b, E, t, nu, rho_h),
                "f2_Hz": sorted(cf.ssss_plate(a, b, E, t, nu, rho_h, m, n)
                                for m, n in ((1, 2), (2, 1)))[0],
                "route": "Navier closed form (Leissa NASA SP-160 Eq. 4.20), via c2o_struct.plate"}
    return {"f1_Hz": cf.cccc_plate_fd(a, b, E, t, nu, rho_h),
            "route": "finite differences 20/40/80 + Richardson, c2o_struct.plate.fd_study"}


# ------------------------------------------------------------------ cantilever
def cantilever(kind: str, L: float, b: float, t: float, E: float, nu: float, rho: float,
               n_el: int, P: float = 1.0, n_modes: int = 4, wd=None) -> dict:
    """Cantilever of a b x t rectangle along x, tip load P across t (z), then *FREQUENCY.

    ``kind``: ``B32`` (Gmsh line3 beams), ``S8R`` (strip of n_el x 2 shells in the x-y plane)
    or ``C3D20R`` (solid, n_el along the length, 2 x 2 across)."""
    wd = workdir(wd)
    name = f"cant_{kind}_{n_el}"
    if kind == "B32":
        m = _mesh(name, geo.line_beam(L, n_el, 2), wd, 1)
        nodes = m.used_nodes()
        root = _on(nodes, nodes, 0, 0.0)
        tip = _on(nodes, nodes, 0, L)
        sect = dk.beam_rect("EB", "MAT", b, t, (0, 1, 0))
        load = f"*CLOAD\n{tip[0]},3,{P:.9g}\n"
        body = dk.elements("B32", "EB", m.groups["beam"])
        bc = f"*BOUNDARY\n{root[0]},1,6\n"
        tip_node = tip[0]
        stress = ""
    elif kind == "S8R":
        m = _mesh(name, geo.rect_plate(L, b, n_el, 2, 2), wd)
        nodes = m.used_nodes()
        root = _on(nodes, nodes, 0, 0.0)
        tips = sorted(_on(nodes, nodes, 0, L), key=lambda n: nodes[n][1])
        w = np.array([1, 4, 2, 4, 1], float) / 12.0      # consistent loads of two quadratic edges
        load = "*CLOAD\n" + "".join(f"{n},3,{P * wi:.9g}\n" for n, wi in zip(tips, w))
        sect = dk.shell_section("EB", "MAT", t)
        body = dk.elements("S8R", "EB", m.groups["plate"])
        bc = dk.nset("NROOT", root) + "*BOUNDARY\nNROOT,1,6\n"
        tip_node = [n for n in tips if abs(nodes[n][1] - b / 2) < 1e-9][0]
        root_el = [e for e, c in m.groups["plate"].items() if min(nodes[k][0] for k in c) < 1e-12]
        stress = dk.elset("EROOT", root_el) + ""
    elif kind == "C3D20R":
        m = _mesh(name, geo.solid_bar(t, b, L, 2, 2, n_el, 2), wd, 3)
        # rotate the bar (axis z) about y so that its axis is x and its thin side is z
        nodes = {i: (z, y, -x) for i, (x, y, z) in m.used_nodes().items()}
        root = _on(nodes, nodes, 0, 0.0)
        tips = _on(nodes, nodes, 0, L)
        load = "*CLOAD\n" + "".join(f"{n},3,{P / len(tips):.9g}\n" for n in tips)
        sect = dk.solid_section("EB", "MAT")
        body = dk.elements("C3D20R", "EB", m.groups["solid"])
        bc = dk.nset("NROOT", root) + "*BOUNDARY\nNROOT,1,3\n"
        cen = np.array([L, b / 2, -t / 2])
        tip_node = min(tips, key=lambda n: np.linalg.norm(np.array(nodes[n]) - cen))
        stress = ""
    else:
        raise ValueError("kind must be B32, S8R or C3D20R")
    deck = (dk.nodes(nodes) + body + dk.material("MAT", E, nu, rho) + sect + bc + stress
            + dk.nset("NTIP", [tip_node]) + "*STEP\n*STATIC\n" + load
            + "*NODE PRINT,NSET=NTIP\nU\n" + ("*EL PRINT,ELSET=EROOT\nS\n" if kind == "S8R" else "")
            + "*END STEP\n" + dk.frequency_step(n_modes))
    run = programs.run_ccx(name, deck, wd)
    dat = run.files["dat"].read_text(encoding="utf-8")
    uz = results.displacements(dat)[0][tip_node][2]
    fr = results.frequencies(dat)[0]["f"]
    ref = cf.cantilever(L, b, t, E, rho, P)
    out = {"kind": kind, "n_el": n_el, "tip_defl_m": uz, "f_Hz": fr.tolist(), "closed": ref,
           "err_defl_pct": 100 * (uz / ref["tip_defl_m"] - 1),
           "err_f1_pct": 100 * (fr[0] / ref["f1_Hz"] - 1),
           # mode 2 is the first stiff-axis bending mode when b/t > 4.69/1.875 (S1 WE 10.1)
           "f_stiff1_Hz": float(fr[1]), "f_bend2_Hz": float(fr[2]),
           "err_f2_pct": 100 * (fr[2] / ref["f2_Hz"] - 1),
           "deck": str(run.files["inp"]), "provenance": run.provenance}
    if kind == "S8R":
        s = results.element_stresses(dat)[0]
        out["root_sxx_max_Pa"] = float(np.abs(s[:, 0]).max())
        out["root_sxx_closed_Pa"] = cf.cantilever_root_stress_ip(L, b, t, P, n_el)
    return out


def bar_modes(a: float, b: float, L: float, E: float, nu: float, rho: float, n: tuple = (2, 2, 16),
              n_modes: int = 4, wd=None) -> dict:
    """Free vibration of a bar a x b x L (C3D20R), fixed at z = 0: the CalculiX manual
    cantilever (1 x 1.5 x 8)."""
    wd = workdir(wd)
    m = _mesh("bar", geo.solid_bar(a, b, L, n[0], n[1], n[2], 2), wd, 3)
    nodes = m.used_nodes()
    root = _on(nodes, nodes, 2, 0.0)
    deck = (dk.nodes(nodes) + dk.elements("C3D20R", "EB", m.groups["solid"])
            + dk.material("MAT", E, nu, rho) + dk.solid_section("EB", "MAT")
            + dk.nset("NROOT", root) + "*BOUNDARY\nNROOT,1,3\n" + dk.frequency_step(n_modes))
    run = programs.run_ccx("bar", deck, wd)
    f = results.frequencies(run.files["dat"].read_text(encoding="utf-8"))[0]["f"]
    return {"f_Hz": f.tolist(), "n_elem": m.n_elements(), "provenance": run.provenance}


def bar_buckling(a: float, b: float, L: float, E: float, nu: float, P: float = 1.0,
                 n: tuple = (2, 2, 16), wd=None) -> dict:
    """Buckling load of the bar a x b x L (C3D20R) fixed at z = 0 under an axial compressive
    tip load P spread over the tip nodes (*BUCKLE): the CalculiX manual cantilever."""
    wd = workdir(wd)
    m = _mesh("bar_buckle", geo.solid_bar(a, b, L, n[0], n[1], n[2], 2), wd, 3)
    nodes = m.used_nodes()
    root = _on(nodes, nodes, 2, 0.0)
    tip = _on(nodes, nodes, 2, L)
    deck = (dk.nodes(nodes) + dk.elements("C3D20R", "EB", m.groups["solid"])
            + dk.material("MAT", E, nu, 1.0) + dk.solid_section("EB", "MAT")
            + dk.nset("NROOT", root) + "*BOUNDARY\nNROOT,1,3\n*STEP\n*BUCKLE\n2\n*CLOAD\n"
            + "".join(f"{k},3,{-P / len(tip):.9g}\n" for k in tip) + "*END STEP\n")
    run = programs.run_ccx("bar_buckle", deck, wd)
    bf = results.buckling_factors(run.files["dat"].read_text(encoding="utf-8"))
    return {"factors": bf, "P_cr": bf[0] * P, "provenance": run.provenance}
