#!/usr/bin/env python3
"""S1 Ch. 10 -- WE 10.1: benchmark the Gmsh + CalculiX route before trusting it on EOSAT-1.

B1  SSSS rectangular plate = the stowed wing panel of NUMBERS H4 (209 x 342 x 1.6 mm FR-4,
    rho*h = 7.48 kg/m^2): first frequency against the closed form (Leissa, NASA SP-160) for
    S4 and S8R shells on four meshes; mesh-convergence data for Fig 10.4.
B2  Aluminium cantilever 366 x 10 x 2 mm (B32 beams and S8R shells): tip deflection under a
    1 N tip load and first two bending frequencies against Euler-Bernoulli closed forms.
Writes analysis/out/ch10_fe_benchmarks.json.
"""
from __future__ import annotations

import math

import gmsh
from pathlib import Path
import numpy as np

from ch09_psd import save
from ch10_fe_common import (ccx_version, fmt_elems, fmt_nodes, fmt_set, parse_frequencies,
                            parse_mode_node_disp, run_ccx)


def rect_mesh(a, b, nx, ny, order):
    # Gmsh's FLTK layer writes a preferences file under $HOME; keep it inside the volume (review 2026-12-03)
    import os as _os; _h = Path(__file__).resolve().parent / 'out' / 'fe_work' / 'home'; _h.mkdir(parents=True, exist_ok=True); _os.environ['HOME'] = str(_h)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("plate")
    p = [gmsh.model.geo.addPoint(*xy, 0) for xy in ((0, 0), (a, 0), (a, b), (0, b))]
    l = [gmsh.model.geo.addLine(p[i], p[(i + 1) % 4]) for i in range(4)]
    cl = gmsh.model.geo.addCurveLoop(l)
    s = gmsh.model.geo.addPlaneSurface([cl])
    gmsh.model.geo.mesh.setTransfiniteCurve(l[0], nx + 1)
    gmsh.model.geo.mesh.setTransfiniteCurve(l[2], nx + 1)
    gmsh.model.geo.mesh.setTransfiniteCurve(l[1], ny + 1)
    gmsh.model.geo.mesh.setTransfiniteCurve(l[3], ny + 1)
    gmsh.model.geo.mesh.setTransfiniteSurface(s)
    gmsh.model.geo.mesh.setRecombine(2, s)
    gmsh.model.geo.synchronize()
    gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1)
    gmsh.model.mesh.generate(2)
    if order == 2:
        gmsh.model.mesh.setOrder(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    nodes = {int(t): tuple(xyz[3 * i:3 * i + 3]) for i, t in enumerate(tags)}
    etypes, etags, enodes = gmsh.model.mesh.getElements(2, s)
    npe = 4 if order == 1 else 8
    elems = {}
    for i, e in enumerate(etags[0]):
        elems[int(e)] = [int(x) for x in enodes[0][npe * i:npe * i + npe]]
    gmsh.finalize()
    return nodes, elems


def plate_case(n_short, order):
    a, b, h = 0.209, 0.342, 1.6e-3
    E, nu = 20e9, 0.13
    rho = (0.535 / (a * b)) / h
    nx, ny = n_short, int(round(n_short * b / a))
    nodes, elems = rect_mesh(a, b, nx, ny, order)
    edge = [n for n, (x, y, z) in nodes.items() if abs(x) < 1e-9 or abs(x - a) < 1e-9 or abs(y) < 1e-9 or abs(y - b) < 1e-9]
    corner0 = [n for n, (x, y, z) in nodes.items() if abs(x) < 1e-9 and abs(y) < 1e-9][0]
    cornerx = [n for n, (x, y, z) in nodes.items() if abs(x - a) < 1e-9 and abs(y) < 1e-9][0]
    et = "S4" if order == 1 else "S8R"
    deck = (fmt_nodes(nodes) + fmt_elems(et, "EP", elems) + fmt_set("NSET", "NEDGE", edge) +
            "*MATERIAL,NAME=FR4\n*ELASTIC\n%g,%g\n*DENSITY\n%g\n" % (E, nu, rho) +
            "*SHELL SECTION,ELSET=EP,MATERIAL=FR4\n%g\n" % h +
            "*BOUNDARY\nNEDGE,3,3\n%d,1,2\n%d,2,2\n" % (corner0, cornerx) +
            "*STEP\n*FREQUENCY\n4\n*END STEP\n")
    r = run_ccx(f"plate_{et}_{n_short}", deck)
    f = parse_frequencies(r["dat"])[0]["f"]
    return {"element": et, "n_short": n_short, "n_elem": len(elems), "f1_Hz": float(f[0]), "f2_Hz": float(f[1])}


def plate_closed():
    a, b, h = 0.209, 0.342, 1.6e-3
    D = 20e9 * h**3 / (12 * (1 - 0.13**2))
    rh = 0.535 / (a * b)
    fmn = lambda m, n: (math.pi / 2) * ((m / a)**2 + (n / b)**2) * math.sqrt(D / rh)
    return {"f11": fmn(1, 1), "f12": fmn(1, 2)}


def cantilever(kind, nel):
    L, bw, t = 0.366, 0.010, 0.002
    E, nu, rho = 71.7e9, 0.33, 2810.0
    I = bw * t**3 / 12
    A = bw * t
    cf = {"tip_defl_m": 1.0 * L**3 / (3 * E * I)}
    for k, beta in ((1, 1.875104), (2, 4.694091)):
        cf[f"f{k}_Hz"] = beta**2 / (2 * math.pi) * math.sqrt(E * I / (rho * A * L**4))
    nodes, elems = {}, {}
    if kind == "B32":
        for i in range(2 * nel + 1):
            nodes[i + 1] = (i * L / (2 * nel), 0.0, 0.0)
        for e in range(nel):
            elems[e + 1] = [2 * e + 1, 2 * e + 2, 2 * e + 3]
        tip = 2 * nel + 1
        root = [1]
        sect = "*BEAM SECTION,ELSET=EB,MATERIAL=AL,SECTION=RECT\n%g,%g\n0,1,0\n" % (bw, t)
        et = "B32"
        bc = "*BOUNDARY\n1,1,6\n"
    else:
        nodes_g, elems_g = rect_mesh(L, bw, nel, 2, 2)
        nodes, elems = nodes_g, elems_g
        root = [n for n, (x, y, z) in nodes.items() if abs(x) < 1e-12]
        tips = [n for n, (x, y, z) in nodes.items() if abs(x - L) < 1e-12]
        tip = [n for n in tips if abs(nodes[n][1] - bw / 2) < 1e-9][0]
        sect = "*SHELL SECTION,ELSET=EB,MATERIAL=AL\n%g\n" % t
        et = "S8R"
        bc = fmt_set("NSET", "NROOT", root) + "*BOUNDARY\nNROOT,1,6\n"
    # tip load: B32 at the tip node; shell: distributed over tip-edge nodes (1 N total, 1:4:1 for quadratic edge)
    if kind == "B32":
        load = f"*CLOAD\n{tip},3,1.0\n"
    else:
        tips_sorted = sorted(tips, key=lambda n: nodes[n][1])
        w = [1, 4, 1, 4, 1][:len(tips_sorted)] if len(tips_sorted) == 5 else [1] * len(tips_sorted)
        w = np.array(w, float) / sum(w)
        load = "*CLOAD\n" + "".join(f"{n},3,{wi:.9g}\n" for n, wi in zip(tips_sorted, w))
    deck = (fmt_nodes(nodes) + fmt_elems(et, "EB", elems) +
            "*MATERIAL,NAME=AL\n*ELASTIC\n%g,%g\n*DENSITY\n%g\n" % (E, nu, rho) + sect + bc +
            fmt_set("NSET", "NTIP", [tip]) +
            "*STEP\n*STATIC\n" + load + "*NODE PRINT,NSET=NTIP\nU\n*END STEP\n"
            "*STEP\n*FREQUENCY\n4\n*END STEP\n")
    r = run_ccx(f"cant_{kind}_{nel}", deck)
    m = r["dat"].split("displacements (vx,vy,vz)")[1].splitlines()
    uz = [float(l.split()[3]) for l in m if l.split() and l.split()[0].isdigit()][0]
    fr = parse_frequencies(r["dat"])[0]["f"]
    # pick bending modes about the weak axis: frequencies close to the closed forms
    return {"kind": kind, "nel": nel, "tip_defl_m": uz, "f": fr.tolist(), "closed": cf,
            "err_defl_pct": 100 * (uz / cf["tip_defl_m"] - 1),
            "err_f1_pct": 100 * (fr[0] / cf["f1_Hz"] - 1),
            # mode 2 is the first in-plane (stiff-axis) bending mode, 5x the weak-axis f1 (b/t = 5)
            "f_inplane1_Hz": fr[1], "f_inplane1_closed_Hz": cf["f1_Hz"] * bw / t,
            "f_bend2_Hz": fr[2], "err_f2_pct": 100 * (fr[2] / cf["f2_Hz"] - 1)}


def main():
    res = {"ccx_version": ccx_version(), "gmsh_version": gmsh.__version__ if hasattr(gmsh, "__version__") else "4.15"}
    res["plate_closed"] = plate_closed()
    rows = []
    for order in (1, 2):
        for n in (4, 8, 16, 32):
            c = plate_case(n, order)
            c["err_pct"] = 100 * (c["f1_Hz"] / res["plate_closed"]["f11"] - 1)
            rows.append(c)
    res["plate"] = rows
    res["cantilever"] = [cantilever("B32", 10), cantilever("S8R", 20)]
    save("ch10_fe_benchmarks", res)
    return res


if __name__ == "__main__":
    r = main()
    print("ccx", r["ccx_version"], "closed", r["plate_closed"])
    for c in r["plate"]:
        print(c)
    for c in r["cantilever"]:
        print(c["kind"], c["tip_defl_m"], c["closed"], c["f"][:3], c["err_defl_pct"], c["err_f1_pct"])
