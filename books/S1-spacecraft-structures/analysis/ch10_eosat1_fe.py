#!/usr/bin/env python3
"""S1 Ch. 10 -- WE 10.2 to 10.4: the EOSAT-1 shell model in Gmsh + CalculiX.

Model (stated idealisation, Section 10.7), following the volume's frame definition
(EXTENSION S1-X5-01, Chapter 5) and deck choice (S1-X6-01, Chapter 6): 6U box 100 x 226 x 366 mm
(geometry.yaml); four corner rails as 7075 beams of the 30 mm^2 area of the 8.5 x 8.5 x 2.0 mm
angle; four 1.0 mm 7075 side walls whose lightening windows are represented by 40 % of the solid
modulus; three 6061 decks at z = -183, 0, +183 mm (the -Z deck the 12 mm ribbed plate as a
bending-equivalent shell, the others 3 mm plates), together the 1.20 kg frame-and-rails and
0.80 kg deck-and-bracket shares of E-08; the remaining 1.20 kg of the structure node and the
0.77 kg unallocated mass smeared over the walls; body panels (tcs.yaml) smeared on their faces;
units as point masses at the E-10 centroids on rigid spiders; the stowed wings (on the +-X faces,
S1-DR-01), the imager and the propulsion module as oscillators tuned to the local frequencies used
in Chapter 8 (127.97 Hz out of plane, 384.7 Hz bracket allocation, 462.5 Hz strut frame).
Checks (ECSS-E-ST-32-03 clause 5): free-free modes, rigid-body strain energy and residual
force under enforced rigid motion, unit-g reactions (mass and CG), mass vs budget.
Analyses: fixed-base modes for two boundary conditions, effective masses, random response
at the imager by modal superposition, -Z deck stresses under the Phase B design loads.
Writes analysis/out/ch10_eosat1_fe.json and analysis/out/ch10_eosat1_mesh.npz (figures).
"""
from __future__ import annotations

import math
import sys

import gmsh
from pathlib import Path
import numpy as np

from ch09_psd import G0, envelope, grms_num, miles, save, OUT
from ch10_fe_common import (ccx_version, fmt_elems, fmt_nodes, fmt_set, ground_springs,
                            parse_el_stress, parse_energy, parse_forces, parse_frequencies,
                            parse_mode_node_disp, parse_frd_modes, run_ccx, von_mises)

X, Y, ZH = 0.100, 0.226, 0.183          # geometry.yaml bus.size_m; ZH = half of 0.366
ZL = (-ZH, 0.0, ZH)
RAIL_A = 30.0e-6                        # S1-X5-01 rail angle 8.5 x 8.5 x 2.0 mm, area m^2
RAIL = math.sqrt(RAIL_A)                # equal-area square beam section, m
ETA_WALL = 0.40                         # S1-X5-01: windowed wall keeps 40 % of solid stiffness
T_WALL = 1.0e-3                         # S1-X5-01 wall web thickness
T_WALL_EQ = 3.0e-3                      # [ASSUMPTION] bending-equivalent thickness of the windowed wall with its lands
D_RIB = 1316.0                          # S1-X6-01 12 mm ribbed -Z deck, smeared bending rigidity N m (Ch. 6)
M_DECK_MZ = 0.133                       # S1-X6-01 deck mass
AL7075 = (71.7e9, 0.33, 2810.0)         # typical values (Appendix A)
AL6061 = (68.9e9, 0.33, 2700.0)
SY_6061 = 241e6                         # [ASSUMPTION] typical minimum yield, 6061-T6; not an allowable
T_DECK = 3.0e-3                         # [ASSUMPTION] mid and +Z deck plate thickness
M_FRAME, M_DECKS = 1.20, 0.80           # E-08
M_SMEAR = 0.35 + 0.60 + 0.10 + 0.15     # E-08 fasteners, harness, hinges, balance
M_UNALLOC = 0.77                        # NUMBERS H1.6
PANELS = {"px": 0.42, "mx": 0.42, "py": 0.19, "my": 0.19, "pz": 0.12, "mz": 0.15}   # tcs.yaml
XW = X / 2
UNITS = {   # name: (mass kg, CG m, attachment points, oscillator frequencies (fx, fy, fz) Hz or None = rigid)
    # stowed wings fold over the +-X faces (S1-DR-01); local out-of-plane mode 127.97 Hz (Ch. 6, 12 points)
    "wing_py": (1.07, (0.055, 0.0, 0.0), [(XW, sy * 0.08, z) for sy in (-1, 1) for z in (-0.12, 0.0, 0.12)], (127.97, None, None)),
    "wing_my": (1.07, (-0.055, 0.0, 0.0), [(-XW, sy * 0.08, z) for sy in (-1, 1) for z in (-0.12, 0.0, 0.12)], (127.97, None, None)),
    # imager on its bracket: bracket allocation 384.7 Hz on a rigid base (Ch. 6/8); bolts on a 70 mm square (Ch. 7)
    "imager": (1.10, (0.0, 0.0, -0.095), [(sx * 0.035, sy * 0.035, -ZH) for sx in (-1, 1) for sy in (-1, 1)], (384.7, 384.7, 384.7)),
    # propulsion module on its strut frame, 462.5 Hz (Ch. 5/8)
    "prop": (1.55, (0.0, 0.0, 0.052), [(sx * 0.03, sy * 0.06, 0.0) for sx in (-1, 1) for sy in (-1, 1)], (462.5, 462.5, 462.5)),
    # side-bay units: one deck plus the adjacent side wall (an earlier version shared deck nodes
    # between two spiders, which the free-free check exposed as two extra zero-frequency modes)
    "battery": (0.60, (0.0, -0.075, -0.090), [(sx * 0.03, -0.075, -ZH) for sx in (-1, 1)] + [(sx * 0.03, -Y / 2, -0.090) for sx in (-1, 1)], None),
    "obc": (0.35, (0.0, 0.075, -0.090), [(sx * 0.03, 0.075, -ZH) for sx in (-1, 1)] + [(sx * 0.03, Y / 2, -0.090) for sx in (-1, 1)], None),
    "ttc": (0.30, (0.0, 0.075, 0.100), [(sx * 0.03, 0.075, ZH) for sx in (-1, 1)] + [(sx * 0.03, Y / 2, 0.100) for sx in (-1, 1)], None),
    "aocs": (0.90, (0.0, -0.075, 0.100), [(sx * 0.03, -0.075, ZH) for sx in (-1, 1)] + [(sx * 0.03, -Y / 2, 0.100) for sx in (-1, 1)], None),
}
K_RIGID = 1.0e10                        # stiff spring for "rigid" oscillator directions, N/m
Q = 10.0                                # E-12


def build_mesh(nx: int, order: int = 2):
    ny = int(round(nx * Y / X))
    nz = int(round(nx * ZH / X))
    # Gmsh's FLTK layer writes a preferences file under $HOME; keep it inside the volume (review 2026-12-03)
    import os as _os; _h = Path(__file__).resolve().parent / 'out' / 'fe_work' / 'home'; _h.mkdir(parents=True, exist_ok=True); _os.environ['HOME'] = str(_h)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("eosat1")
    geo = gmsh.model.geo
    P = {}
    for k, z in enumerate(ZL):
        for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            P[(k, i)] = geo.addPoint(sx * X / 2, sy * Y / 2, z)
    Lh, Lv = {}, {}
    for k in range(3):
        for i in range(4):
            Lh[(k, i)] = geo.addLine(P[(k, i)], P[(k, (i + 1) % 4)])
    for k in range(2):
        for i in range(4):
            Lv[(k, i)] = geo.addLine(P[(k, i)], P[(k + 1, i)])
    for (k, i), l in Lh.items():
        geo.mesh.setTransfiniteCurve(l, (nx if i in (0, 2) else ny) + 1)
    for l in Lv.values():
        geo.mesh.setTransfiniteCurve(l, nz + 1)
    surf = {}
    for k in range(3):
        cl = geo.addCurveLoop([Lh[(k, i)] for i in range(4)])
        surf[("deck", k)] = geo.addPlaneSurface([cl])
    wall_name = {0: "my", 1: "px", 2: "py", 3: "mx"}     # edge i runs from corner i to i+1
    for k in range(2):
        for i in range(4):
            cl = geo.addCurveLoop([Lh[(k, i)], Lv[(k, (i + 1) % 4)], -Lh[(k + 1, i)], -Lv[(k, i)]])
            surf[(wall_name[i], k)] = geo.addPlaneSurface([cl])
    for s in surf.values():
        geo.mesh.setTransfiniteSurface(s)
        geo.mesh.setRecombine(2, s)
    geo.synchronize()
    gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1)
    gmsh.model.mesh.generate(2)
    if order == 2:
        gmsh.model.mesh.setOrder(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    nodes = {int(t): tuple(float(v) for v in xyz[3 * i:3 * i + 3]) for i, t in enumerate(tags)}
    npe = 4 if order == 1 else 8
    groups = {}
    for key, s in surf.items():
        name = "d" + "m0p"[key[1]] if key[0] == "deck" else key[0]
        _, et, en = gmsh.model.mesh.getElements(2, s)
        g = groups.setdefault(name, {})
        for j, e in enumerate(et[0]):
            g[int(e)] = [int(x) for x in en[0][npe * j:npe * j + npe]]
    rails = {}
    npl = 2 if order == 1 else 3
    for l in Lv.values():
        _, et, en = gmsh.model.mesh.getElements(1, l)
        for j, e in enumerate(et[0]):
            c = [int(x) for x in en[0][npl * j:npl * j + npl]]
            rails[int(e)] = c if order == 1 else [c[0], c[2], c[1]]   # gmsh (end, end, mid) -> ccx B32
    gmsh.finalize()
    return nodes, groups, rails


def nearest(nodes, pts, pool=None):
    ids = np.array(list(nodes.keys()) if pool is None else list(pool))
    xyz = np.array([nodes[i] for i in ids])
    out = []
    for p in pts:
        out.append(int(ids[np.argmin(np.linalg.norm(xyz - np.array(p), axis=1))]))
    return out


def deck_text(nodes, groups, rails, order):
    """Nodes, elements, materials, sections, units; returns text and bookkeeping."""
    et = "S4" if order == 1 else "S8R"
    bt = "B31" if order == 1 else "B32"
    A = {"px": Y * 2 * ZH, "mx": Y * 2 * ZH, "py": X * 2 * ZH, "my": X * 2 * ZH}
    A_walls = sum(A.values())
    m_rails = 4 * 2 * ZH * RAIL_A * AL7075[2]
    t_wall = T_WALL_EQ
    E_wall = ETA_WALL * AL7075[0] * T_WALL / T_WALL_EQ    # keeps the membrane stiffness of S1-X5-01
    A_deck = X * Y
    m_decks_other = (M_DECKS - M_DECK_MZ) / 2
    t_mz = (12 * D_RIB * (1 - AL6061[1]**2) / AL6061[0])**(1 / 3)     # bending-equivalent thickness
    txt = fmt_nodes(nodes)
    mats = ""
    for name, g in groups.items():
        txt += fmt_elems(et, "E" + name.upper(), g)
        if name in A:
            areal = (M_FRAME - m_rails) / A_walls + (M_SMEAR + M_UNALLOC) / A_walls + PANELS[name] / A[name]
            E, nu = E_wall, AL7075[1]
            rho, t = areal / t_wall, t_wall
        else:
            k = name[1]
            m_d = M_DECK_MZ if k == "m" else m_decks_other
            t = t_mz if k == "m" else T_DECK
            areal = m_d / A_deck + {"m": PANELS["mz"], "p": PANELS["pz"], "0": 0.0}[k] / A_deck
            E, nu, _ = AL6061
            rho = areal / t
        mats += f"*MATERIAL,NAME=M{name.upper()}\n*ELASTIC\n{E:g},{nu:g}\n*DENSITY\n{rho:.6g}\n"
        mats += f"*SHELL SECTION,ELSET=E{name.upper()},MATERIAL=M{name.upper()}\n{t:.6g}\n"
    txt += fmt_elems(bt, "ERAIL", rails)
    mats += "*MATERIAL,NAME=MRAIL\n*ELASTIC\n%g,%g\n*DENSITY\n%g\n" % AL7075
    mats += "*BEAM SECTION,ELSET=ERAIL,MATERIAL=MRAIL,SECTION=RECT\n%g,%g\n1,0,0\n" % (RAIL, RAIL)
    # units: spider reference node at the CG; mass on the reference node (rigid units) or on a
    # coincident mass node joined to it by SPRING2 elements tuned to the unit's local frequency
    units_txt, refs, mnodes = "", {}, {}
    rid, eid = 800001, 800001
    shell_nodes = set(n for g in groups.values() for c in g.values() for n in c)
    used = set()
    for name, (m, cg, pts, osc) in UNITS.items():
        att = sorted(set(nearest(nodes, pts, shell_nodes)))
        if used & set(att) or len(att) != len(pts):
            raise ValueError(f"spider of {name} shares or merges nodes: refine the mesh or move the points")
        used |= set(att)
        U = name.upper()
        units_txt += f"*NODE\n{rid},{cg[0]:.9g},{cg[1]:.9g},{cg[2]:.9g}\n"
        units_txt += fmt_set("NSET", "N" + U, att)
        units_txt += f"*RIGID BODY,NSET=N{U},REF NODE={rid}\n"
        mnode = rid
        if osc is not None:
            mnode = rid + 1000
            units_txt += f"*NODE\n{mnode},{cg[0]:.9g},{cg[1]:.9g},{cg[2]:.9g}\n"
            for d, fd in enumerate(osc, start=1):
                kd = K_RIGID if fd is None else m * (2 * math.pi * fd)**2
                units_txt += (f"*ELEMENT,TYPE=SPRING2,ELSET=EK{U}{d}\n{eid + 500 + d},{mnode},{rid}\n"
                              f"*SPRING,ELSET=EK{U}{d}\n{d},{d}\n{kd:.6E},\n")
        units_txt += f"*ELEMENT,TYPE=MASS,ELSET=EM{U}\n{eid},{mnode}\n*MASS,ELSET=EM{U}\n{m:g}\n"
        refs[name] = rid
        mnodes[name] = mnode
        rid += 2      # leave room for the rotational node ccx creates
        eid += 10
    allshell = "*ELSET,ELSET=ESHELL\n" + ",".join("E" + n.upper() for n in groups) + "\n"
    eall = "*ELSET,ELSET=ESTRUCT\nESHELL,ERAIL\n"
    em = "*ELSET,ELSET=EMASSES\n" + ",".join("EM" + n.upper() for n in UNITS) + "\n"
    book = {"t_wall_m": t_wall, "m_rails_kg": m_rails, "t_mz_equiv_m": t_mz, "refs": refs, "mnodes": mnodes,
            "E_wall_Pa": E_wall, "m_decks_other_kg": m_decks_other}
    return txt + units_txt + allshell + eall + em + mats, book


def corner_nodes(nodes, zsel=None):
    out = []
    for n, (x, y, z) in nodes.items():
        if abs(abs(x) - X / 2) < 1e-9 and abs(abs(y) - Y / 2) < 1e-9:
            if zsel is None or any(abs(z - zz) < 1e-9 for zz in zsel):
                out.append(n)
    return out


def support_springs(nodes, kind):
    if kind == "A":     # rail ends: 8 corner nodes, translations fixed
        sup = {n: ((1, 2, 3), nodes[n]) for n in corner_nodes(nodes, (-ZH, ZH))}
    else:               # rails held laterally along their length, axially at both ends
        sup = {}
        for n in corner_nodes(nodes):
            z = nodes[n][2]
            sup[n] = ((1, 2, 3) if abs(abs(z) - ZH) < 1e-9 else (1, 2), nodes[n])
    return ground_springs(sup, 900001, 900001)


def grav_step(d):
    v = [0, 0, 0]
    v[d] = 1
    return ("*STEP\n*STATIC\n*DLOAD,OP=NEW\nESTRUCT,GRAV,%g,%d,%d,%d\nEMASSES,GRAV,%g,%d,%d,%d\n"
            "*NODE PRINT,NSET=NGROUND\nRF\n" % (G0, *v, G0, *v))


def run_model(nx, order=2, tag="", do_checks=True, do_stress=True, nmodes=60, frd=True):
    nodes, groups, rails = build_mesh(nx, order)
    body, book = deck_text(nodes, groups, rails, order)
    res = {"nx": nx, "order": order, "n_nodes": len(nodes),
           "n_shell": sum(len(g) for g in groups.values()), "n_beam": len(rails), "book": book}
    refs = book["mnodes"]
    ref_set = fmt_set("NSET", "NREFS", sorted(set(book["refs"].values()) | set(refs.values())))
    out = {}
    for bc in ("A", "B"):
        gnodes, gtxt, gset, _ = support_springs(nodes, bc)
        deck = body + fmt_nodes(gnodes) + gtxt + fmt_set("NSET", "NGROUND", gset) + ref_set
        deck += "*BOUNDARY\nNGROUND,1,3\n"
        deck += "*STEP\n*FREQUENCY\n%d\n*NODE PRINT,NSET=NREFS\nU\n%s*END STEP\n" % (nmodes, "*NODE FILE\nU\n" if frd else "")
        if do_checks and bc == "A":
            for d in range(3):
                deck += grav_step(d) + "*END STEP\n"
        if do_stress and bc == "B":
            for d in range(3):
                deck += grav_step(d) + "*EL PRINT,ELSET=EDM\nS\n*EL PRINT,ELSET=ED0\nS\n*END STEP\n"
        r = run_ccx(f"eosat1_{tag}nx{nx}_o{order}_{bc}", deck)
        st = parse_frequencies(r["dat"])[0]
        md = parse_mode_node_disp(r["dat"], list(refs.values()))
        o = {"f": st["f"].tolist(), "meff": st["meff"].tolist(), "part": st["part"].tolist(),
             "total_mass": st["total_mass"], "ref_modes": [{str(k): v for k, v in m.items()} for m in md],
             "frd": str(r["frd"])}
        if do_checks and bc == "A":
            forces = parse_forces(r["dat"])[-3:]
            chk = []
            for d, fset in enumerate(forces):
                F = np.zeros(3)
                Mo = np.zeros(3)
                for g, f in fset.items():
                    F += f
                    Mo += np.cross(np.array(gnodes[g]), np.array(f))
                chk.append({"F": F.tolist(), "M": Mo.tolist()})
            o["unitg"] = chk
        if do_stress and bc == "B":
            ss = parse_el_stress(r["dat"])
            o["stress_dm"] = [s.tolist() for s in ss[0::2]]
            o["stress_d0"] = [s.tolist() for s in ss[1::2]]
        out[bc] = o
    res["bc"] = out
    res["nodes"] = nodes
    res["groups"] = groups
    res["rails"] = rails
    return res


def free_free_and_rigid(nx, order=2):
    """Free-free modes and rigid-body strain energy / residual-force checks."""
    nodes, groups, rails = build_mesh(nx, order)
    body, book = deck_text(nodes, groups, rails, order)
    # free-free: no supports
    deck = body + "*STEP\n*FREQUENCY\n12,-1.\n*END STEP\n"
    r = run_ccx(f"eosat1_ff_nx{nx}", deck)
    st = parse_frequencies(r["dat"])[0]
    # rigid motion enforced directly on a statically determinate 3-2-1 set of interior deck nodes
    # (shell-only nodes, away from rails and spiders); outputs: total strain energy, reactions at
    # the three nodes, and the displacement of every unit reference node against the rigid motion
    cA = nearest(nodes, [(-0.04, -0.09, 0.0)])[0]
    cB = nearest(nodes, [(0.04, -0.09, 0.0)])[0]
    cC = nearest(nodes, [(0.0, 0.09, 0.0)])[0]
    sup = {cA: (1, 2, 3), cB: (2, 3), cC: (3,)}
    refs = book["refs"]
    deck = body + fmt_set("NSET", "N321", [cA, cB, cC]) + fmt_set("NSET", "NREFS", list(refs.values()))
    th = 1.0e-3
    motions = {"Tx": lambda p: (1.0, 0.0, 0.0), "Ty": lambda p: (0.0, 1.0, 0.0), "Tz": lambda p: (0.0, 0.0, 1.0),
               "Rz": lambda p: (-th * p[1], th * p[0], 0.0)}
    for name, fn in motions.items():
        deck += "*STEP\n*STATIC\n*BOUNDARY,OP=NEW\n"
        for n, dofs in sup.items():
            u = fn(nodes[n])
            for d in dofs:
                deck += f"{n},{d},{d},{u[d - 1]:.9g}\n"
        deck += ("*CLOAD,OP=NEW\n%d,1,1.E-20\n*NODE PRINT,NSET=N321\nRF\n*NODE PRINT,NSET=NREFS\nU\n"
                 "*EL PRINT,ELSET=ESTRUCT,TOTALS=ONLY\nELSE\n*END STEP\n" % list(refs.values())[0])
    r2 = run_ccx(f"eosat1_rb_nx{nx}", deck)
    forces = parse_forces(r2["dat"])
    ener = []
    for blk in r2["dat"].split("total internal energy for set ESTRUCT")[1:]:
        t = [l.split() for l in blk.splitlines()[1:] if l.split()]
        ener.append(float(t[0][0]))
    disp = r2["dat"].split("displacements (vx,vy,vz) for set NREFS")[1:]
    rr = {}
    ref_xyz = {rid: UNITS[k][1] for k, rid in refs.items()}
    for k, name in enumerate(motions):
        f = forces[k]
        dev = 0.0
        for ln in disp[k].splitlines()[1:]:
            t = ln.split()
            if len(t) == 4 and t[0].isdigit():
                u = np.array([float(x) for x in t[1:]])
                dev = max(dev, float(np.abs(u - np.array(motions[name](ref_xyz[int(t[0])]))).max()))
            elif t and not t[0].isdigit():
                break
        rr[name] = {"max_residual_N": float(max(abs(v) for vv in f.values() for v in vv)),
                    "strain_energy_J": ener[k] if k < len(ener) else None, "max_ref_dev_m": dev}
    rr["Rz"]["scaled_to_1rad"] = {"energy_J": (rr["Rz"]["strain_energy_J"] or 0) / th**2,
                                  "residual_N": rr["Rz"]["max_residual_N"] / th,
                                  "ref_dev_m": rr["Rz"]["max_ref_dev_m"] / th}
    return {"free_free_f": st["f"].tolist(), "free_free_total_mass": st["total_mass"], "rigid": rr}


def random_at_imager(o, refs, axis):
    f = np.array(o["f"])
    part = np.array(o["part"])
    phi = np.array([m[str(refs["imager"])][axis] for m in o["ref_modes"]])
    wn = 2 * np.pi * f
    z = 1 / (2 * Q)
    fq = np.geomspace(20, 2000, 8001)
    om = 2 * np.pi * fq
    H = 1 + (phi[None, :] * part[None, :, axis] * om[:, None]**2 /
             (wn[None, :]**2 - om[:, None]**2 + 2j * z * wn[None, :] * om[:, None])).sum(axis=1)
    resp = np.abs(H)**2 * envelope(fq)
    k = int(np.argmax(np.abs(phi * part[:, axis])))
    return {"grms": grms_num(fq, resp), "dominant_mode": k + 1, "f_dominant": float(f[k]),
            "peak_H": float(np.abs(H).max()), "f_peakH": float(fq[np.argmax(np.abs(H))]),
            "fq": fq[::20].tolist(), "H": np.abs(H)[::20].tolist()}


def rib_recovery():
    """Stress recovery for the bending-equivalent -Z deck shell: S1-X6-01 ribbed plate, 1.5 mm skin,
    ribs 1.5 mm wide and 10.5 mm tall on a 30 mm grid (Chapter 6). Per 30 mm strip: neutral axis,
    second moment, rib-tip distance. sigma_rib = sigma_shell_surface * t_eq^2 * c / (6 I_w)."""
    s_w, t_s, b_r, h_r = 30.0, 1.5, 1.5, 10.5           # mm
    A1, y1 = s_w * t_s, t_s / 2
    A2, y2 = b_r * h_r, t_s + h_r / 2
    yb = (A1 * y1 + A2 * y2) / (A1 + A2)
    I = s_w * t_s**3 / 12 + A1 * (y1 - yb)**2 + b_r * h_r**3 / 12 + A2 * (y2 - yb)**2
    c = t_s + h_r - yb
    Iw = I / s_w                                          # mm^4 per mm
    t_eq = (12 * D_RIB * (1 - AL6061[1]**2) / AL6061[0])**(1 / 3) * 1e3
    return {"yb_mm": yb, "I_strip_mm4": I, "c_mm": c, "Iw_mm3": Iw, "t_eq_mm": t_eq,
            "factor": t_eq**2 * c / (6 * Iw), "D_check_Nm": AL6061[0] * Iw * 1e-9 / (1 - AL6061[1]**2)}


def deck_stress(o):
    """Von Mises under the Phase B design yield loads (1.65 x limit; 10 g axial, 17 g lateral RSS)."""
    out = {}
    rr = rib_recovery()
    for key in ("stress_dm", "stress_d0"):
        S = [np.array(s) for s in o[key]]     # unit g in x, y, z (separate load cases, OP=NEW)
        vm_ax = von_mises(10 * S[2]).max()
        vm_lat = 0.0
        for ang in np.radians(np.arange(0, 180, 5)):
            vm_lat = max(vm_lat, von_mises(17 * (math.cos(ang) * S[0] + math.sin(ang) * S[1])).max())
        lim = max(vm_ax, vm_lat)
        f = rr["factor"] if key == "stress_dm" else 1.0
        out[key] = {"vm_limit_axial_MPa": vm_ax / 1e6, "vm_limit_lateral_MPa": vm_lat / 1e6,
                    "recovery_factor": f, "vm_design_yield_MPa": 1.65 * f * lim / 1e6,
                    "MoS_y": SY_6061 / (1.65 * f * lim) - 1}
    out["rib_recovery"] = rr
    return out


def main(argv):
    fine = 15 if "--quick" not in argv else 5
    res = {"ccx_version": ccx_version(), "assumptions": {"t_deck_m": T_DECK, "sy_6061_Pa": SY_6061, "Q": Q}}
    # mesh convergence (nx = elements across the 100 mm face)
    conv = {}
    for nx in (5, 10, fine):
        m = run_model(nx, 2, do_checks=(nx == 10), do_stress=(nx == 10), nmodes=60 if nx == 10 else 12, frd=(nx == 10))
        conv[nx] = m
    base = conv[10]
    refs = base["book"]["mnodes"]
    res["book"] = {k: v for k, v in base["book"].items()}
    def first_axis(o, ax, thr=0.5):
        meff = np.array(o["meff"])
        k = int(np.argmax(meff[:, ax] > thr))
        return k, float(o["f"][k]), float(meff[k, ax])
    res["mesh"] = {}
    for nx, m in conv.items():
        oA = m["bc"]["A"]
        e = {"n_nodes": m["n_nodes"], "n_shell": m["n_shell"], "n_beam": m["n_beam"],
             "fA": oA["f"][:8], "fB": m["bc"]["B"]["f"][:8], "meffA": np.array(oA["meff"])[:12, :3].tolist()}
        for ax, nm in enumerate("xyz"):
            k, f, me = first_axis(oA, ax)
            e[f"f_{nm}1"], e[f"k_{nm}1"], e[f"meff_{nm}1"] = f, k, me
        res["mesh"][str(nx)] = e
    for bc in ("A", "B"):
        o = base["bc"][bc]
        meff = np.array(o["meff"])
        res[f"modal_{bc}"] = {"f": o["f"][:12], "meff_first12": meff[:12, :3].tolist(),
                              "meff_sum_60": meff[:, :3].sum(axis=0).tolist(),
                              "total_mass": o["total_mass"], "f_60": o["f"][-1]}
        res[f"random_{bc}"] = {ax: random_at_imager(o, refs, i) for i, ax in enumerate("xyz")}
    # unit-g check (BC A)
    ug = base["bc"]["A"]["unitg"]
    m_tot = sum(u[0] for u in UNITS.values()) + M_FRAME + M_DECKS + M_SMEAR + M_UNALLOC + sum(PANELS.values())
    Fz = ug[2]["F"]
    Mz = ug[2]["M"]
    W = -Fz[2]
    # reactions balance the weight: CG_x = -M_y/W ... with gravity along +z the load is +z, reactions -z
    cg_x = -ug[2]["M"][1] / ug[2]["F"][2]
    cg_y = ug[2]["M"][0] / ug[2]["F"][2]
    cg_z = -ug[0]["M"][1] / (-ug[0]["F"][0]) if False else ug[0]["M"][1] / ug[0]["F"][0]
    res["unitg"] = {"reactions": ug, "budget_mass_kg": m_tot,
                    "mass_from_reactions_kg": [abs(ug[d]["F"][d]) / G0 for d in range(3)],
                    "cg_from_reactions_mm": [1e3 * cg_x, 1e3 * cg_y, 1e3 * cg_z]}
    res["stress"] = deck_stress(base["bc"]["B"])
    res["checks"] = free_free_and_rigid(10)
    # hand comparison: SDOF imager of WE 9.1 and the 300 Hz target
    # envelope plateau at 300 Hz: GEVS workmanship 0.04 g2/Hz (review 2026-12-03; was 0.0399 from the tilted plateau)
    res["we91_ref"] = {"grms_miles_300Hz": miles(300.0, Q, 0.04)}
    # modes for Fig 10.3: first X, first Y and first Z mode with > 0.5 kg effective mass (BC A, nx 10)
    m10 = res["mesh"]["10"]
    res["fig_modes"] = [[m10["k_x1"], "first X mode"], [m10["k_y1"], "first Y mode"], [m10["k_z1"], "first Z mode"]]
    # check table (ECSS-E-ST-32-03 clause 5 typical thresholds, SOURCES ECSS-E-ST-32-03)
    ch = res["checks"]
    ff = ch["free_free_f"]
    n0 = sum(1 for f in ff if f < 1e-2 * ff[6])
    rb = ch["rigid"]
    emax = max(rb[k]["strain_energy_J"] for k in ("Tx", "Ty", "Tz"))
    fmax = max(rb[k]["max_residual_N"] for k in ("Tx", "Ty", "Tz"))
    ug = res["unitg"]
    H1b = (0.0, -5.1, 0.4)
    dcg = max(abs(a - b) for a, b in zip(ug["cg_from_reactions_mm"], H1b))
    dm = max(abs(x - ug["budget_mass_kg"]) for x in ug["mass_from_reactions_kg"])
    res["check_table"] = [
        {"check": "Free-free modes", "criterion": "six rigid-body modes near 0 Hz", "result": f"{n0} below {1e-2 * ff[6]:.2f} Hz; first elastic {ff[6]:.1f} Hz", "pass": n0 == 6},
        {"check": "Rigid-body strain energy (unit translation)", "criterion": "<= 1E-3 J", "result": f"max {emax:.1e} J", "pass": emax <= 1e-3},
        {"check": "Residual force (unit translation)", "criterion": "<= 0.1 N", "result": f"max {fmax:.1e} N", "pass": fmax <= 0.1},
        {"check": "Rigid rotation (scaled to 1 rad)", "criterion": "<= 1E-3 J, <= 0.1 N", "result": f"{rb['Rz']['scaled_to_1rad']['energy_J']:.1e} J, {rb['Rz']['scaled_to_1rad']['residual_N']:.1e} N", "pass": rb["Rz"]["scaled_to_1rad"]["energy_J"] <= 1e-3 and rb["Rz"]["scaled_to_1rad"]["residual_N"] <= 0.1},
        {"check": "Unit-g reactions = mass x g0", "criterion": "12.40 kg each axis", "result": "{:.4f} / {:.4f} / {:.4f} kg".format(*ug["mass_from_reactions_kg"]), "pass": dm < 1e-3 * ug["budget_mass_kg"]},
        {"check": "CG from reactions vs NUMBERS H1b", "criterion": "within 1 mm [project tolerance]", "result": "({:.2f}, {:.2f}, {:.2f}) mm".format(*ug["cg_from_reactions_mm"]), "pass": dcg <= 1.0},
        {"check": "Model mass from free-free run", "criterion": "12.40 kg", "result": "{:.4f} kg".format(ch["free_free_total_mass"][0]), "pass": abs(ch["free_free_total_mass"][0] - 12.40) < 0.0124},
    ]
    save("ch10_eosat1_fe", res)
    # mesh and first mode shapes for the figures
    nodes = base["nodes"]
    ids = np.array(sorted(nodes))
    xyz = np.array([nodes[i] for i in ids])
    quads = []
    for name, g in base["groups"].items():
        for c in g.values():
            quads.append(c[:4])
    modesB = parse_frd_modes(base["bc"]["B"]["frd"], None, 12)
    modesA = parse_frd_modes(base["bc"]["A"]["frd"], None, 12)
    def arr(ms):
        return np.array([[m.get(int(i), (0.0, 0.0, 0.0)) for i in ids] for m in ms])
    np.savez_compressed(OUT / "ch10_eosat1_mesh.npz", ids=ids, xyz=xyz, quads=np.array(quads),
                        modesA=arr(modesA), modesB=arr(modesB), fA=np.array(base["bc"]["A"]["f"][:12]),
                        fB=np.array(base["bc"]["B"]["f"][:12]),
                        refs=np.array([[refs[k], *UNITS[k][1]] for k in UNITS]))
    return res


if __name__ == "__main__":
    r = main(sys.argv)
    print("ccx", r["ccx_version"], "t_wall", r["book"]["t_wall_m"], "m_rails", r["book"]["m_rails_kg"])
    for k, v in r["mesh"].items():
        print("mesh", k, v)
    for bc in ("A", "B"):
        m = r[f"modal_{bc}"]
        print(bc, [round(x, 1) for x in m["f"][:8]], "sum60", [round(x, 3) for x in m["meff_sum_60"]], "tot", m["total_mass"], "f60", m["f_60"])
        for row, f in zip(m["meff_first12"][:8], m["f"][:8]):
            print("   ", round(f, 1), [round(x, 3) for x in row])
        for ax, rr in r[f"random_{bc}"].items():
            print("   random", ax, round(rr["grms"], 2), rr["dominant_mode"], round(rr["f_dominant"], 1), round(rr["peak_H"], 1), round(rr["f_peakH"], 1))
    print("unitg", r["unitg"]["mass_from_reactions_kg"], r["unitg"]["budget_mass_kg"], r["unitg"]["cg_from_reactions_mm"])
    print("stress", r["stress"])
    print("checks", r["checks"])
