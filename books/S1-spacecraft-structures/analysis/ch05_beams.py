#!/usr/bin/env python3
"""S1 Chapter 5 -- beams, columns and frames on the EOSAT-1 primary load path.

Computes every number of Chapter 5 and writes analysis/out/ch05_beams.json.

  5A  Section properties: corner rail (equal angle), channel, tube, box
  5B  WE 5.2 global bending and shear of the 6U box under 17 g lateral (rails as flanges)
  5C  WE 5.3 corner rail as a column under 10 g axial: Euler, Johnson, local flange buckling
  5D  WE 5.4 first lateral and torsional modes of the stowed box, fixed at the rail ends:
      closed form (bending, shear, combined), Timoshenko FE with uniform and E-10 masses,
      Rayleigh quotient
  5E  WE 5.1 propulsion-module struts: direct-stiffness portal frame vs hand formula,
      strut stresses and module lateral frequency
  5F  Problem answers
Inputs: ch05_common (configs, E-10 layout, frame definition S1-X5-01, typical materials).
"""
from __future__ import annotations

import json
import math

import numpy as np
from scipy.linalg import eigh

import ch05_common as C

R = {}

# ---------------------------------------------------------------------------- 5A
mat = C.MAT[C.FRAME["material"]]
E, G, sy, su = mat["E"], mat["G"], mat["sy"], mat["su"]
rail = C.angle_props(C.FRAME["rail_leg"], C.FRAME["rail_t"])
R["rail"] = {k: v for k, v in rail.items()}
R["rail"]["mass_per_m_kg"] = rail["A"] * mat["rho"]


def channel_shear_centre(h, b, t):
    """Thin channel, centreline dims: web h_c = h - t, flange b_c = b - t/2; e from web centreline."""
    hc, bc = h - t, b - t / 2
    e = 3 * bc ** 2 / (hc + 6 * bc)
    I = t * hc ** 3 / 12 + 2 * bc * t * (hc / 2) ** 2
    e_check = bc ** 2 * hc ** 2 * t / (4 * I)     # second route: e = b^2 h^2 t / (4 I)
    return dict(hc=hc, bc=bc, e=e, e_check=e_check, I=I)


R["channel_20x10x1.5"] = channel_shear_centre(20e-3, 10e-3, 1.5e-3)


def tube(D, t):
    ro, ri = D / 2, D / 2 - t
    A = math.pi * (ro ** 2 - ri ** 2)
    I = math.pi / 4 * (ro ** 4 - ri ** 4)
    rm = (ro + ri) / 2
    return dict(A=A, I=I, r=math.sqrt(I / A), J_closed=2 * I, J_thin=2 * math.pi * rm ** 3 * t,
                J_slit=2 * math.pi * rm * t ** 3 / 3, rm=rm)


tb = tube(8e-3, 1e-3)
R["tube_8x1"] = tb
R["tube_8x1"]["closed_over_slit"] = tb["J_closed"] / tb["J_slit"]

box_x, box_y = C.box_props("x"), C.box_props("y")
R["box_x"] = {k: box_x[k] for k in ("I", "EI", "GA", "d", "web_depth")}
R["box_y"] = {k: box_y[k] for k in ("I", "EI", "GA", "d", "web_depth")}

# ---------------------------------------------------------------------------- 5B WE 5.2
L = C.L_BUS
W_lat = C.M_WET * C.N_LAT * C.G0               # total lateral limit load, N
w = W_lat / L                                  # uniform line load, N/m (smeared mass)
cases = {}
for ax, bx in (("x", box_x), ("y", box_y)):
    M_ss = w * L ** 2 / 8                      # simply supported at rail ends (bounding case)
    M_ff = w * L ** 2 / 12                     # fixed at rail ends (end moment)
    V = w * L / 2
    sig = M_ss * bx["d"] / bx["I"]             # flange (rail) stress, rails only
    q = V / (2 * bx["web_depth"])              # shear flow per web, idealised box
    t_eff = C.FRAME["wall_t"] * C.FRAME["wall_shear_eff"]
    tau = q / t_eff
    tau_y = sy / math.sqrt(3)
    cases[ax] = dict(M_ss=M_ss, M_ff=M_ff, V=V, sigma_rail=sig, q_web=q, tau_web_eff=tau,
                     MoS_y_rail=sy / (C.J_Y * sig) - 1, MoS_u_rail=su / (C.J_U * sig) - 1,
                     MoS_y_web=tau_y / (C.J_Y * tau) - 1)
R["WE5.1"] = dict(W_lat=W_lat, w=w, cases=cases)
# minimum rail wall for MoS_u >= 0 in the weak (x) direction, rails only (problem 7)
def rail_stress_for_t(t):
    a = C.angle_props(C.FRAME["rail_leg"], t)
    d = C.BUS[0] / 2 - a["uc"]
    I = 4 * (a["Iu"] + a["A"] * d ** 2)
    return (w * L ** 2 / 8) * d / I
lo, hi = 1e-5, 2e-3
for _ in range(80):
    mid = (lo + hi) / 2
    if su / (C.J_U * rail_stress_for_t(mid)) - 1 >= 0:
        hi = mid
    else:
        lo = mid
R["P5.7_t_min_mm"] = hi * 1e3

# ---------------------------------------------------------------------------- 5C WE 5.3
P_ax = C.M_WET * C.N_AX * C.G0                 # 1216 N
P_rail = P_ax / 4
sig_ax = P_rail / rail["A"]
r_min = rail["r_min"]
lam_tr = math.sqrt(2 * math.pi ** 2 * E / sy)  # Johnson-Euler transition slenderness
col = {}
for label, Le in (("rib_pitch_122mm", C.FRAME["rib_pitch"]), ("unbraced_366mm", L)):
    lam = Le / r_min
    s_eu = math.pi ** 2 * E / lam ** 2
    s_jo = sy - (sy ** 2 / (4 * math.pi ** 2 * E)) * lam ** 2
    s_cr = s_eu if lam >= lam_tr else s_jo
    col[label] = dict(Le=Le, slenderness=lam, sigma_euler=s_eu, sigma_johnson=s_jo,
                      governing="Euler" if lam >= lam_tr else "Johnson", sigma_cr=s_cr,
                      P_cr=s_cr * rail["A"], MoS_buckling=s_cr / (C.J_U * sig_ax) - 1)
# local buckling of an outstanding flange, simply supported on one edge, free on the other (k = 0.43)
bt = (C.FRAME["rail_leg"] - C.FRAME["rail_t"] / 2) / C.FRAME["rail_t"]
s_loc = 0.43 * math.pi ** 2 * E / (12 * (1 - mat["nu"] ** 2)) / bt ** 2
# formed sheet angle for comparison: 0.8 mm, same 8.5 mm legs
bt_sheet = (C.FRAME["rail_leg"] - 0.8e-3 / 2) / 0.8e-3
s_loc_sheet = 0.43 * math.pi ** 2 * E / (12 * (1 - mat["nu"] ** 2)) / bt_sheet ** 2
R["WE5.2_sheet"] = dict(b_over_t=bt_sheet, sigma_local=s_loc_sheet)
R["WE5.2"] = dict(P_required_ult=C.J_U * P_rail, P_ax=P_ax, P_rail=P_rail, sigma_axial=sig_ax, lambda_transition=lam_tr,
                  columns=col, flange_b_over_t=bt, sigma_local_flange=s_loc,
                  MoS_y_axial=sy / (C.J_Y * sig_ax) - 1)

# ---------------------------------------------------------------------------- 5D WE 5.4
def timo_k(EI, GA, Le):
    phi = 12 * EI / (GA * Le ** 2)
    c = EI / ((1 + phi) * Le ** 3)
    return c * np.array([[12, 6 * Le, -12, 6 * Le],
                         [6 * Le, (4 + phi) * Le ** 2, -6 * Le, (2 - phi) * Le ** 2],
                         [-12, -6 * Le, 12, -6 * Le],
                         [6 * Le, (2 - phi) * Le ** 2, -6 * Le, (4 + phi) * Le ** 2]])


def beam_model(EI, GA, n_el, masses, bc="fixed"):
    """Beam along z in [-L/2, L/2]; lumped translational masses; returns K, M (rotations condensed).

    masses: list of (mass, z, kind) with kind 'dist' or 'point'.
    """
    z = np.linspace(-L / 2, L / 2, n_el + 1)
    Le = L / n_el
    ndof = 2 * (n_el + 1)
    K = np.zeros((ndof, ndof))
    for e in range(n_el):
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        K[np.ix_(idx, idx)] += timo_k(EI, GA, Le)
    m = np.zeros(n_el + 1)
    for mass, zz, kind in masses:
        if kind == "dist":
            m += mass / n_el * np.r_[0.5, np.ones(n_el - 1), 0.5]
        else:
            s = (zz + L / 2) / Le
            i = min(int(math.floor(s)), n_el - 1)
            fr = s - i
            m[i] += mass * (1 - fr)
            m[i + 1] += mass * fr
    fixed = [0, ndof - 2] + ([1, ndof - 1] if bc == "fixed" else [])
    free = [i for i in range(ndof) if i not in fixed]
    Kf = K[np.ix_(free, free)]
    tr = [k for k, i in enumerate(free) if i % 2 == 0]    # translations
    ro = [k for k, i in enumerate(free) if i % 2 == 1]
    Ktt, Ktr, Krr = Kf[np.ix_(tr, tr)], Kf[np.ix_(tr, ro)], Kf[np.ix_(ro, ro)]
    Kc = Ktt - Ktr @ np.linalg.solve(Krr, Ktr.T)          # exact: rotations carry no mass
    mt = np.array([m[i // 2] for i in free if i % 2 == 0])
    m_support = m[0] + m[-1]
    return Kc, np.diag(mt), z[1:-1], m_support


def modes(K, M, n=3):
    lam, phi = eigh(K, M)
    return np.sqrt(lam[:n]) / (2 * math.pi), phi


def rayleigh(K, M):
    load = np.diag(M) * C.G0
    u = np.linalg.solve(K, load)
    w2 = C.G0 * np.sum(np.diag(M) * u) / np.sum(np.diag(M) * u ** 2)
    return math.sqrt(w2) / (2 * math.pi), u


uni = [(C.M_WET, 0.0, "dist")]
lay = [(m_, z_, k_) for _, m_, z_, k_ in C.LAYOUT]
mbar = C.M_WET / L
we53 = {}
for ax, bx in (("x", box_x), ("y", box_y)):
    EI, GA = bx["EI"], bx["GA"]
    f_b_ff = 22.3733 / (2 * math.pi) * math.sqrt(EI / (mbar * L ** 4))
    f_b_pp = math.pi / 2 * math.sqrt(EI / (mbar * L ** 4))
    f_s = 1 / (2 * L) * math.sqrt(GA / mbar)               # shear beam (string analogue), any end fixity
    f_c_ff = 1 / math.sqrt(1 / f_b_ff ** 2 + 1 / f_s ** 2)
    f_c_pp = 1 / math.sqrt(1 / f_b_pp ** 2 + 1 / f_s ** 2)
    res = dict(f_bending_ff=f_b_ff, f_bending_pp=f_b_pp, f_shear=f_s,
               f_combined_ff=f_c_ff, f_combined_pp=f_c_pp)
    for tag, masses in (("uniform", uni), ("layout", lay)):
        for bc in ("fixed", "pinned"):
            K, M, zf, msup = beam_model(EI, GA, 122, masses, bc)
            f, _ = modes(K, M, 3)
            fr, _ = rayleigh(K, M)
            res[f"fe_{tag}_{bc}"] = dict(f1=f[0], f2=f[1], f3=f[2], rayleigh=fr, m_support=msup)
    # bending only (GA -> large) check against the closed form
    K, M, _, _ = beam_model(EI, GA * 1e6, 122, uni, "fixed")
    res["fe_uniform_fixed_bending_only"] = modes(K, M, 1)[0][0]
    K, M, _, _ = beam_model(EI * 1e6, GA, 122, uni, "fixed")
    res["fe_uniform_fixed_shear_only"] = modes(K, M, 1)[0][0]
    # mesh convergence of the layout model
    res["fe_layout_fixed_mesh"] = {n: modes(*beam_model(EI, GA, n, lay, "fixed")[:2], 1)[0][0]
                                   for n in (6, 12, 24, 61, 122)}
    we53[ax] = res

# torsion of the closed box (Bredt), fixed-fixed torsional mode
dx, dy = 2 * box_x["d"], 2 * box_y["d"]
A_enc = dx * dy
t_eff = C.FRAME["wall_t"] * C.FRAME["wall_shear_eff"]
J_box = 4 * A_enc ** 2 / (2 * (dx + dy) / t_eff)
Izz = C.M_WET * (C.BUS[0] ** 2 + C.BUS[1] ** 2) / 12
f_tor = 1 / (2 * L) * math.sqrt(G * J_box / (Izz / L))
J_open = 4 * rail["J"] + 2 * (dx + dy) * t_eff ** 3 / 3   # if the box were slit (no closed cell)
f_tor_open = 1 / (2 * L) * math.sqrt(G * J_open / (Izz / L))
we53["torsion"] = dict(A_enc=A_enc, J_box=J_box, GJ=G * J_box, Izz=Izz, f_torsion_ff=f_tor,
                       J_open=J_open, f_torsion_open=f_tor_open)
we53["E07_goal_Hz"], we53["RPUG_min_Hz"] = 100.0, 40.0
R["WE5.3"] = we53

# ---------------------------------------------------------------------------- 5E WE 5.1
m6 = C.MAT["Al6061-T6"]
strut = tube(8e-3, 1e-3)
L_s = 0.030           # strut length, m [ASSUMPTION, S1-X5-02]
s_pat = 0.070         # strut spacing (square pattern), m [ASSUMPTION]
h_cg = 0.050          # module CG above the strut tops, m [ASSUMPTION]
m_mod = 1.15 + C.M_PROP


def frame2d(nodes, elems, fixed, loads):
    """2-D frame, 3 DOF/node (u, w, th). elems: (i, j, E, A, I). Returns displacements, end forces."""
    n = len(nodes)
    K = np.zeros((3 * n, 3 * n))
    T_all = []
    for (i, j, Ee, A, I) in elems:
        xi, yi = nodes[i]; xj, yj = nodes[j]
        Le = math.hypot(xj - xi, yj - yi)
        c, s = (xj - xi) / Le, (yj - yi) / Le
        a, b1, b2, b3 = Ee * A / Le, 12 * Ee * I / Le ** 3, 6 * Ee * I / Le ** 2, Ee * I / Le
        kl = np.array([[a, 0, 0, -a, 0, 0],
                       [0, b1, b2, 0, -b1, b2],
                       [0, b2, 4 * b3, 0, -b2, 2 * b3],
                       [-a, 0, 0, a, 0, 0],
                       [0, -b1, -b2, 0, b1, -b2],
                       [0, b2, 2 * b3, 0, -b2, 4 * b3]])
        T = np.zeros((6, 6))
        rot = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        T[:3, :3] = rot; T[3:, 3:] = rot
        idx = [3 * i, 3 * i + 1, 3 * i + 2, 3 * j, 3 * j + 1, 3 * j + 2]
        K[np.ix_(idx, idx)] += T.T @ kl @ T
        T_all.append((idx, T, kl))
    F = np.zeros(3 * n)
    for dof, val in loads.items():
        F[dof] = val
    free = [d for d in range(3 * n) if d not in fixed]
    u = np.zeros(3 * n)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    forces = [kl @ (T @ u[idx]) for idx, T, kl in T_all]
    return u, forces


# plane of two struts (the other two are identical and in parallel): base nodes 0,1; tops 2,3; CG node 4
Eb = m6["E"]
nodes = [(-s_pat / 2, 0.0), (s_pat / 2, 0.0), (-s_pat / 2, L_s), (s_pat / 2, L_s), (0.0, L_s + h_cg)]
big = 1e4
elems = [(0, 2, Eb, strut["A"], strut["I"]), (1, 3, Eb, strut["A"], strut["I"]),
         (2, 3, Eb, strut["A"] * big, strut["I"] * big),              # module plate (rigid)
         (2, 4, Eb, strut["A"] * big, strut["I"] * big), (3, 4, Eb, strut["A"] * big, strut["I"] * big)]
F_lat_plane = m_mod * C.N_LAT * C.G0 / 2       # half the module on this pair of struts
u, forces = frame2d(nodes, elems, fixed=[0, 1, 2, 3, 4, 5], loads={12: F_lat_plane})
k_plane_ds = F_lat_plane / u[6]                # top-of-strut sway stiffness from the DS model
k_hand = 2 * 12 * Eb * strut["I"] / L_s ** 3   # two guided-fixed struts, rigid top, no axial strain
# no-rotation check: load at the plate level only
u0, f0 = frame2d(nodes, elems, fixed=[0, 1, 2, 3, 4, 5], loads={6: F_lat_plane})
k_plane_ds_plate = F_lat_plane / u0[6]
# strut end forces from the DS model (local: N, V, M at node i)
fs = forces[0]
N_s, V_s, M_s = abs(fs[0]), abs(fs[1]), max(abs(fs[2]), abs(fs[5]))
fs2 = forces[1]
N_s = max(N_s, abs(fs2[0]))
M_s = max(M_s, abs(fs2[2]), abs(fs2[5]))
c_out = 4e-3
sig_b = M_s * c_out / strut["I"]
sig_N = N_s / strut["A"]
sig_tot = sig_b + sig_N
k_total = 4 * 12 * Eb * strut["I"] / L_s ** 3     # four struts, sway in one direction (hand)
k_cg = 2 * F_lat_plane / u[12]                    # lateral stiffness at the module CG, DS model, both planes
f_mod = math.sqrt(k_cg / m_mod) / (2 * math.pi)
f_mod_hand = math.sqrt(k_total / m_mod) / (2 * math.pi)
# axial case
F_ax_strut = m_mod * C.N_AX * C.G0 / 4
Pcr_strut = math.pi ** 2 * Eb * strut["I"] / (0.5 * L_s) ** 2 * 1.0   # fixed-fixed, Le = L/2
R["WE5.4"] = dict(L_s=L_s, s_pat=s_pat, h_cg=h_cg, m_mod=m_mod, strut=strut,
                  F_lat_plane=F_lat_plane, k_plane_ds=k_plane_ds, k_plane_ds_plate=k_plane_ds_plate,
                  k_plane_hand=k_hand, sway_u=u[6], rot_plate=u[8],
                  strut_N=N_s, strut_V=V_s, strut_M=M_s, sigma_bend=sig_b, sigma_axial=sig_N,
                  sigma_total=sig_tot, MoS_y=m6["sy"] / (C.J_Y * sig_tot) - 1,
                  MoS_u=m6["su"] / (C.J_U * sig_tot) - 1, k_total=k_total, k_cg=k_cg, u_cg=u[12],
                  f_lateral=f_mod, f_lateral_hand=f_mod_hand,
                  F_ax_strut=F_ax_strut, Pcr_strut=Pcr_strut,
                  MoS_buckling_axial=Pcr_strut / (C.J_U * F_ax_strut) - 1)

# P5.8: struts lengthened to 45 mm
L45 = 0.045
nodes45 = [(-s_pat / 2, 0.0), (s_pat / 2, 0.0), (-s_pat / 2, L45), (s_pat / 2, L45), (0.0, L45 + h_cg)]
u45, _ = frame2d(nodes45, elems, fixed=[0, 1, 2, 3, 4, 5], loads={12: F_lat_plane})
k45 = 2 * F_lat_plane / u45[12]
R["P5.8"] = dict(f_hand=math.sqrt(4 * 12 * Eb * strut["I"] / L45 ** 3 / m_mod) / (2 * math.pi),
                 f_ds=math.sqrt(k45 / m_mod) / (2 * math.pi))
R["WE5.3"]["x"]["margin_pinned_on_100Hz"] = R["WE5.3"]["x"]["fe_layout_pinned"]["f1"] / 100 - 1

# ---------------------------------------------------------------------------- 5F problems
# P5.3: 300 mm 6061 tube 8 x 1 mm, pinned-pinned
lam = 0.300 / strut["r"]
lam_tr6 = math.sqrt(2 * math.pi ** 2 * m6["E"] / m6["sy"])
s_eu = math.pi ** 2 * m6["E"] / lam ** 2
R["P5.3"] = dict(slenderness=lam, transition=lam_tr6, sigma_euler=s_eu, P_cr=s_eu * strut["A"],
                 regime="Euler" if lam > lam_tr6 else "Johnson")
# P5.4: two-bar pin-jointed truss, stiffness method vs statics
# node 0 at (0,0) pinned, node 1 at (0, -0.1) pinned, free node 2 at (0.1, 0); load 100 N downward at node 2
def truss2():
    nodes_ = np.array([[0.0, 0.0], [0.0, -0.10], [0.10, 0.0]])
    els = [(0, 2), (1, 2)]
    A_, E_ = 10e-6, 70e9
    K = np.zeros((6, 6))
    for i, j in els:
        d = nodes_[j] - nodes_[i]; Le = np.linalg.norm(d); c, s = d / Le
        k = E_ * A_ / Le * np.outer([-c, -s, c, s], [-c, -s, c, s])
        idx = [2 * i, 2 * i + 1, 2 * j, 2 * j + 1]
        K[np.ix_(idx, idx)] += k
    F = np.zeros(6); F[5] = -100.0
    free = [4, 5]
    uu = np.zeros(6); uu[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    N = []
    for i, j in els:
        d = nodes_[j] - nodes_[i]; Le = np.linalg.norm(d); c, s = d / Le
        N.append(E_ * A_ / Le * (c * (uu[2 * j] - uu[2 * i]) + s * (uu[2 * j + 1] - uu[2 * i + 1])))
    # statics at node 2: bar 1-2 (45 deg) carries the vertical load in compression,
    # bar 0-2 (horizontal) balances its horizontal component in tension
    N12 = -100 / math.sin(math.pi / 4); N02 = -N12 * math.cos(math.pi / 4)
    return dict(N_stiffness=N, N_statics=[N02, N12], u_node=uu[4:].tolist())
R["P5.4"] = truss2()
# P5.5: pinned rails -> from WE 5.4 'pinned'
R["P5.5"] = dict(f_fixed=we53["x"]["fe_layout_fixed"]["f1"], f_pinned=we53["x"]["fe_layout_pinned"]["f1"])
# P5.6: SP-8007 knock-down for R/t = 200 (axial compression, unpressurised)
Rt = 200.0
phi = math.sqrt(Rt) / 16
gamma = 1 - 0.901 * (1 - math.exp(-phi))
R["P5.6"] = dict(R_over_t=Rt, phi=phi, gamma=gamma,
                 sigma_cl_over_E=0.605 / Rt, sigma_design_over_E=gamma * 0.605 / Rt)
# P5.1 and P5.2 already above (channel, tube)

if __name__ == "__main__":
    C.OUT.mkdir(exist_ok=True)
    with open(C.OUT / "ch05_beams.json", "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=1, default=float)
    print(json.dumps(R, indent=1, default=lambda o: float(o)))
