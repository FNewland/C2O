#!/usr/bin/env python3
"""S1 Chapter 8 -- structural dynamics of EOSAT-1: modes, effective mass, frequency allocation.

Writes analysis/out/ch08_dynamics.json.

  8A  SDOF base-excitation transmissibility: peak value and frequency for Q = 5, 10, 25
  8B  WE 8.1 lumped modal models of the stowed spacecraft fixed at the rail ends
      X model: Timoshenko box beam (Ch. 5 properties), 1U nodes, + oscillators for the two
      stowed wings, the imager and the propulsion module (14 DOF, rotations condensed -> 9)
      Y model: same beam in its stiff plane, wings rigid in-plane (12 DOF -> 7)
      Eigen-solution with scipy.linalg.eigh; participation factors and effective masses
  8C  WE 8.2 Dunkerley and Rayleigh estimates against the eigen-solution
  8D  WE 8.3 frequency allocation table data
  8E  WE 8.4 deployed wing on its hinges: two rigid panels with hinge-line stiffness;
      stiffness for 1 Hz
  8F  Problem answers (2-DOF effective masses, Dunkerley beam, propellant spent)
"""
from __future__ import annotations

import json
import math

import numpy as np
from scipy.linalg import eigh

import ch05_common as C

R: dict = {}
TWO_PI = 2 * math.pi
L = C.L_BUS
c5 = json.load(open(C.OUT / "ch05_beams.json"))
c6 = json.load(open(C.OUT / "ch06_plates.json"))

# ---------------------------------------------------------------------------- 8A
def transmissibility(r, Q):
    z = 1 / (2 * Q)
    return np.sqrt((1 + (2 * z * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2))


tr = {}
r = np.linspace(0.5, 1.5, 2000001)
for Q in (5, 10, 25):
    T = transmissibility(r, Q)
    i = int(np.argmax(T))
    z = 1 / (2 * Q)
    r_pk = math.sqrt(math.sqrt(1 + 8 * z ** 2) - 1) / (2 * z)     # closed form of the peak location
    tr[Q] = dict(T_peak=float(T[i]), r_peak=float(r[i]), r_peak_closed=r_pk,
                 T_at_r1=float(transmissibility(np.array([1.0]), Q)[0]),
                 r_isolation=math.sqrt(2.0))
R["8A"] = tr
R["8A_extra"] = dict(T_r2_Q10=float(transmissibility(np.array([2.0]), 10)[0]),
                     T_r2_Q25=float(transmissibility(np.array([2.0]), 25)[0]),
                     T_r08_Q10=float(transmissibility(np.array([0.8]), 10)[0]),
                     T_r12_Q10=float(transmissibility(np.array([1.2]), 10)[0]),
                     damped_shift_zeta005=1 - math.sqrt(1 - 0.05 ** 2))


# ---------------------------------------------------------------------------- 8B
def timo_k(EI, GA, Le):
    phi = 12 * EI / (GA * Le ** 2)
    c = EI / ((1 + phi) * Le ** 3)
    return c * np.array([[12, 6 * Le, -12, 6 * Le],
                         [6 * Le, (4 + phi) * Le ** 2, -6 * Le, (2 - phi) * Le ** 2],
                         [-12, -6 * Le, 12, -6 * Le],
                         [6 * Le, (2 - phi) * Le ** 2, -6 * Le, (4 + phi) * Le ** 2]])


def build(axis, oscillators, beam_masses, n_el=6, EI=None, GA=None):
    """Return condensed K, M, DOF labels, translational influence vector, support mass.

    oscillators: list of (name, mass, f_local_Hz, z_attach)
    beam_masses: list of (name, mass, z, kind)
    """
    bx = c5[f"box_{axis}"]
    EI = EI or bx["EI"]; GA = GA or bx["GA"]
    Le = L / n_el
    nn = n_el + 1
    zn = np.linspace(-L / 2, L / 2, nn)
    nb = 2 * nn
    no = len(oscillators)
    N = nb + no
    K = np.zeros((N, N))
    for e in range(n_el):
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        K[np.ix_(idx, idx)] += timo_k(EI, GA, Le)
    m_node = np.zeros(nn)
    for _, mass, z, kind in beam_masses:
        if kind == "dist":
            m_node += mass / n_el * np.r_[0.5, np.ones(n_el - 1), 0.5]
        else:
            s = (z + L / 2) / Le
            i = min(int(math.floor(s)), n_el - 1); fr = s - i
            m_node[i] += mass * (1 - fr); m_node[i + 1] += mass * fr
    M = np.zeros(N)
    M[0:nb:2] = m_node
    labels = [f"beam_w@{z*1000:+.0f}mm" if k % 2 == 0 else f"beam_th@{z*1000:+.0f}mm"
              for z in zn for k in range(2)]
    for j, (name, mass, f_loc, z_att) in enumerate(oscillators):
        k_loc = mass * (TWO_PI * f_loc) ** 2
        s = (z_att + L / 2) / Le
        i = min(int(math.floor(s)), n_el - 1); fr = s - i
        t = np.zeros(N); t[2 * i] = 1 - fr; t[2 * i + 2] = fr; t[nb + j] = -1.0
        K += k_loc * np.outer(t, t)
        M[nb + j] = mass
        labels.append(name)
    fixed = [0, 1, nb - 2, nb - 1]                       # w and theta at both rail ends
    free = [i for i in range(N) if i not in fixed]
    Kf, Mf = K[np.ix_(free, free)], M[free]
    lab = [labels[i] for i in free]
    rot = [k for k, i in enumerate(free) if i < nb and i % 2 == 1]
    tra = [k for k in range(len(free)) if k not in rot]
    Ktt, Ktr, Krr = Kf[np.ix_(tra, tra)], Kf[np.ix_(tra, rot)], Kf[np.ix_(rot, rot)]
    Kc = Ktt - Ktr @ np.linalg.solve(Krr, Ktr.T)
    Mc = np.diag(Mf[tra])
    labc = [lab[k] for k in tra]
    m_support = float(M[0] + M[nb - 2])
    return Kc, Mc, labc, np.ones(len(tra)), m_support, len(free)


def modal(K, M, rvec, n=None):
    lam, phi = eigh(K, M)
    f = np.sqrt(np.clip(lam, 0, None)) / TWO_PI
    Lfac = phi.T @ M @ rvec                 # phi mass-normalised by eigh: phi^T M phi = I
    meff = Lfac ** 2
    return f, phi, Lfac, meff


# local frequencies of the attached items
f_wing = c6["WE6.2"]["configs"]["12_3x4"]["f1"]                  # stowed wing, 12-point hold-down (Ch. 6)
f_wing_hc6 = c6["WE6.2"]["sandwich_0.3_5_f"]["6_2x3"]            # alternative: honeycomb panel on 6 points
f_imager = 300.0                                                  # E-13 design target
f_prop = c5["WE5.4"]["f_lateral"]                                 # Ch. 5 struts
m_prop_wet = 1.15 + C.M_PROP


def eosat_model(axis, prop_mass=m_prop_wet, wing_f=f_wing):
    beam = [(n, m, z, k) for (n, m, z, k) in C.LAYOUT
            if n not in ("imager", "prop_module_wet") and not (axis == "x" and n == "wings")]
    oscs = [("imager", C.M_IMAGER, f_imager, -0.095), ("prop_module", prop_mass, f_prop, +0.052)]
    if axis == "x":
        oscs = [("wing_+X", C.M_WING, wing_f, 0.0), ("wing_-X", C.M_WING, wing_f, 0.0)] + oscs
    return build(axis, oscs, beam)


models = {}
for axis in ("x", "y"):
    K, M, lab, rv, msup, Nfull = eosat_model(axis)
    f, phi, Lf, meff = modal(K, M, rv)
    tot = float(np.trace(M))
    modes = []
    for i in range(len(f)):
        v = phi[:, i] / np.max(np.abs(phi[:, i]))
        modes.append(dict(f=float(f[i]), meff=float(meff[i]), meff_frac=float(meff[i] / C.M_WET),
                          shape={lab[j]: float(v[j]) for j in range(len(lab))}))
    # Rayleigh with the 1 g static deflection
    load = np.diag(M) * C.G0
    u = np.linalg.solve(K, load)
    f_ray = math.sqrt(C.G0 * np.sum(np.diag(M) * u) / np.sum(np.diag(M) * u ** 2)) / TWO_PI
    # Dunkerley: each mass alone on the massless structure
    inv = 0.0
    dunk_terms = []
    for j in range(len(lab)):
        Mj = np.zeros_like(M); Mj[j, j] = M[j, j]
        if M[j, j] == 0:
            continue
        flex = np.linalg.inv(K)
        fj = 1 / (TWO_PI * math.sqrt(flex[j, j] * M[j, j]))
        inv += 1 / fj ** 2
        dunk_terms.append((lab[j], float(M[j, j]), fj))
    f_dunk = 1 / math.sqrt(inv)
    models[axis] = dict(n_dof_free=Nfull, n_dof_condensed=len(lab), labels=lab, mass_free=tot,
                        mass_support=msup, sum_meff=float(np.sum(meff)), modes=modes,
                        rayleigh=f_ray, dunkerley=f_dunk, dunkerley_terms=dunk_terms,
                        cum_meff=[float(x) for x in np.cumsum(meff)])
R["WE8.1"] = dict(f_wing=f_wing, f_imager=f_imager, f_prop=f_prop, models=models,
                  bare_box_x=c5["WE5.3"]["x"]["fe_layout_fixed"]["f1"],
                  bare_box_y=c5["WE5.3"]["y"]["fe_layout_fixed"]["f1"])
m1x = R["WE8.1"]["models"]["x"]["modes"][0]
R["WE8.1"]["modal_stiffness_mode1_x"] = m1x["meff"] * (TWO_PI * m1x["f"]) ** 2
R["WE8.1"]["modal_stiffness_bare_box_x"] = C.M_WET * (TWO_PI * R["WE8.1"]["bare_box_x"]) ** 2
# sensitivity: alternative wing (honeycomb, six points) and the E-06 four-point FR-4 wing
alt = {}
for tag, fw in (("wing_honeycomb_6pt", f_wing_hc6), ("wing_E06_4pt_FR4", c6["WE6.2"]["configs"]["4_corners"]["f1"])):
    K, M, lab, rv, _, _ = eosat_model("x", wing_f=fw)
    f, phi, Lf, meff = modal(K, M, rv)
    alt[tag] = dict(f_wing_local=fw, f=[float(x) for x in f[:4]], meff=[float(x) for x in meff[:4]])
R["WE8.1"]["sensitivity"] = alt

# ---------------------------------------------------------------------------- 8D WE 8.3 data
R["WE8.3"] = dict(system_goal=100.0, system_min=40.0, box_x=R["WE8.1"]["bare_box_x"], box_y=R["WE8.1"]["bare_box_y"],
                  wing=f_wing, imager=f_imager, prop=f_prop, pcb=c6["WE6.4"]["cases"]["4_standoffs"]["f1"],
                  deck_lowest=c6["WE6.3"]["designs"]["ribbed_1.5+10.5"]["f_lowest_deck"],
                  octave_above_goal=200.0)

# ---------------------------------------------------------------------------- 8E WE 8.4
def deployed_wing(k_root, k_mid, m_p=C.M_WING / 2, Lp=C.PANEL[0]):
    """Two rigid panels in a chain from the body (cantilever), out-of-plane rotation angles q1, q2."""
    I0 = m_p * Lp ** 2 / 3                 # panel about its own hinge
    # kinetic energy: panel 1 about root: I0 q1'^2/2; panel 2: translation of its hinge Lp q1 plus rotation
    Mm = np.array([[I0 + m_p * Lp ** 2, m_p * Lp * Lp / 2],
                   [m_p * Lp * Lp / 2, I0]])
    Kk = np.array([[k_root + k_mid, -k_mid], [-k_mid, k_mid]])
    lam = eigh(Kk, Mm, eigvals_only=True)
    return np.sqrt(lam) / TWO_PI


k_hinge = 5.0          # N m/rad per hinge line, latched [ASSUMPTION]
f_dep = deployed_wing(k_hinge, k_hinge)
lo, hi = 1e-3, 100.0
for _ in range(100):
    mid = math.sqrt(lo * hi)
    if deployed_wing(mid, mid)[0] < 1.0:
        lo = mid
    else:
        hi = mid
k_1Hz = hi
# single rigid panel check (k_mid -> infinity gives one rigid 0.418 m wing on the root spring)
m_w, Lw = C.M_WING, 2 * C.PANEL[0]
f_rigid = math.sqrt(k_hinge / (m_w * Lw ** 2 / 3)) / TWO_PI
f_rigid_model = deployed_wing(k_hinge, 1e9)[0]
R["WE8.4"] = dict(k_hinge=k_hinge, f=[float(x) for x in f_dep], k_for_1Hz=k_1Hz,
                  f_rigid_wing_closed=f_rigid, f_rigid_wing_model=float(f_rigid_model),
                  aocs_wn_rad_s=0.08, aocs_fn_Hz=0.08 / TWO_PI, goal=1.0,
                  ratio_to_aocs=float(f_dep[0]) / (0.08 / TWO_PI),
                  I_root_panel1=C.M_WING / 2 * C.PANEL[0] ** 2 / 3)

# ---------------------------------------------------------------------------- 8F problems
# P8.1: peak transmissibility Q = 10 already in 8A
# P8.2: two masses, two springs (chain from ground): m1 = 2 kg, m2 = 1 kg, k1 = k2 = 1e5 N/m
m1, m2, k1, k2 = 2.0, 1.0, 1.0e5, 1.0e5
K2 = np.array([[k1 + k2, -k2], [-k2, k2]]); M2 = np.diag([m1, m2])
f2, phi2, L2, me2 = modal(K2, M2, np.ones(2))
R["P8.2"] = dict(f=[float(x) for x in f2], meff=[float(x) for x in me2], sum=float(np.sum(me2)))
# P8.3: simply supported steel-free aluminium beam with three point masses (Dunkerley vs eigen)
EIb, Lb = 500.0, 0.6
ms = [0.5, 1.0, 0.5]; zs = [0.15, 0.30, 0.45]


def ss_flex(a_, b_, EI_, L_):
    """Flexibility of a simply supported beam: deflection at a due to unit load at b (a <= b sorted)."""
    x, s = min(a_, b_), max(a_, b_)
    bb = L_ - s
    return bb * x * (L_ ** 2 - bb ** 2 - x ** 2) / (6 * EI_ * L_)


Fm = np.array([[ss_flex(zi, zj, EIb, Lb) for zj in zs] for zi in zs])
Kb = np.linalg.inv(Fm)
fb = np.sqrt(eigh(Kb, np.diag(ms), eigvals_only=True)) / TWO_PI
fd = 1 / (TWO_PI * math.sqrt(sum(Fm[i, i] * ms[i] for i in range(3))))
R["P8.3"] = dict(f_eigen=[float(x) for x in fb], f_dunkerley=fd)
# P8.6: propellant spent
K, M, lab, rv, _, _ = eosat_model("x", prop_mass=1.15)
f, phi, Lf, meff = modal(K, M, rv)
R["P8.6"] = dict(f=[float(x) for x in f[:5]], meff=[float(x) for x in meff[:5]], sum=float(np.sum(meff)))
# P8.7 -> k_for_1Hz

if __name__ == "__main__":
    with open(C.OUT / "ch08_dynamics.json", "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=1, default=float)
    for ax in ("x", "y"):
        mdl = R["WE8.1"]["models"][ax]
        print(ax, mdl["n_dof_free"], "->", mdl["n_dof_condensed"], "free mass", round(mdl["mass_free"], 3),
              "support", round(mdl["mass_support"], 3), "sum meff", round(mdl["sum_meff"], 4))
        for md in mdl["modes"]:
            print(f"   {md['f']:8.1f} Hz  meff {md['meff']:.3f} kg ({100*md['meff_frac']:.1f} %)")
        print("   Rayleigh", round(mdl["rayleigh"], 1), "Dunkerley", round(mdl["dunkerley"], 1))
    print(json.dumps({k: v for k, v in R.items() if k != "WE8.1"}, indent=1, default=float))
    print(json.dumps(R["WE8.1"]["sensitivity"], indent=1))
