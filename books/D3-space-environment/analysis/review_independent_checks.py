"""D3 review: independent recomputation of key results by a route different from the chapter scripts.

Written by the reviewer (2026-12). Each check states the route, recomputes the value and compares it with the
value in the chapter script output. Run: python3 analysis/review_independent_checks.py
Writes analysis/review_independent_checks.out.json. stdlib + numpy (+ pymsis for check 2).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
J = lambda name: json.loads((HERE / name).read_text(encoding="utf-8"))

MU = 398600.4418          # km^3/s^2
RE = 6378.137             # km
out = {}


def rec(key, mine, theirs, route, tol):
    rel = abs(mine - theirs) / abs(theirs)
    out[key] = dict(reviewer=mine, chapter=theirs, rel_diff=rel, route=route, pass_=rel <= tol, tol=tol)
    print(f"{key:38s} reviewer {mine:12.5g}  chapter {theirs:12.5g}  diff {100*rel:6.2f} %  "
          f"{'PASS' if rel <= tol else 'CHECK'}  ({route})")


# 1. Orbit: semi-major axis and period from the TLE mean motion (Kepler, no SGP4)
n = 15.24 * 2 * math.pi / 86400
a = (MU / n**2) ** (1 / 3)
rec("H1 semi-major axis km", a, 6871.9, "Kepler from n", 1e-4)
rec("H1 period min", 2 * math.pi / n / 60, 94.49, "2 pi / n", 1e-4)

# 2. Bethe-Bloch proton range in Al (numerical integration of the Bethe formula, no PSTAR table):
#    energy needed to cross 0.675 g/cm2 (Ch. 5: 21.9 MeV) and residual energy of 50 MeV (Ch. 5: 43.16 MeV)
K, me, mp = 0.307075, 0.510999, 938.272   # MeV cm2/mol, MeV, MeV
Z, A, I = 13, 26.98, 166e-6               # Al, I = 166 eV


def S_bethe(T):
    g = 1 + T / mp
    b2 = 1 - 1 / g**2
    Wmax = 2 * me * b2 * g**2 / (1 + 2 * g * me / mp + (me / mp) ** 2)
    return K * Z / A / b2 * (0.5 * math.log(2 * me * b2 * g**2 * Wmax / I**2) - b2)   # MeV cm2/g


def range_g(T, T0=0.5):
    Es = np.linspace(T0, T, 4000)
    return float(np.trapezoid(1 / np.array([S_bethe(e) for e in Es]), Es))


R_low = 0.0  # range below 0.5 MeV neglected (about 0.0008 g/cm2 in PSTAR)
lo, hi = 10.0, 40.0
for _ in range(60):
    mid = 0.5 * (lo + hi)
    lo, hi = (mid, hi) if range_g(mid) < 0.675 else (lo, mid)
rec("Ch5 proton threshold 2.5 mm Al MeV", mid, J("ch05_range_energy.out.json")["Ep_min_MeV"],
    "Bethe integral without shell correction", 0.03)
T = 50.0
x = 0.0
dx = 1e-4
while x < 0.675:
    T -= S_bethe(T) * dx
    x += dx
rec("Ch5 residual of 50 MeV proton MeV", T, 43.16, "Bethe stepping", 0.01)

# 3. Electron penetration energy: log-log interpolation of the NIST ESTAR CSDA table stored for Ch. 9
#    (a separate file and parser from the Ch. 5 script), with the Katz-Penfold practical range as information
rows = []
for ln in (HERE / "data" / "ch09_estar_aluminium.txt").read_text(encoding="utf-8").splitlines():
    q = ln.split()
    try:
        rows.append((float(q[0]), float(q[4])))
    except (ValueError, IndexError):
        pass
E_t, R_t = np.array(rows).T
Ee = float(np.exp(np.interp(math.log(0.675), np.log(R_t), np.log(E_t))))
rec("Ch5 electron threshold 2.5 mm Al MeV", Ee, J("ch05_range_energy.out.json")["Ee_min_MeV"],
    "ESTAR CSDA table, separate file and parser", 0.01)
lo, hi = 0.3, 3.0
for _ in range(60):
    mid = 0.5 * (lo + hi)
    R = 0.412 * mid ** (1.265 - 0.0954 * math.log(mid))
    lo, hi = (mid, hi) if R < 0.675 else (lo, mid)
out["info_katz_penfold_practical_range_threshold_MeV"] = mid   # higher than CSDA value, as expected

# 4. Debye length (Problem 9.1a/b), SI form from first principles
eps0, e = 8.8541878128e-12, 1.602176634e-19
lam = lambda n_cm3, Te_eV: math.sqrt(eps0 * Te_eV / (n_cm3 * 1e6 * e))
p9 = J("ch09_problems.out.json")
rec("P9.1a Debye length mm", 1e3 * lam(1e4, 0.1), 23.5, "SI first principles", 0.005)
rec("P9.1b Debye length mm", 1e3 * lam(1e6, 0.2), 3.3, "SI first principles", 0.02)

# 5. Stationary sphere floating potential in H+ plasma, Te = Ti (Problem 9.3), thin sheath
#    (lambda_D = 23.5 mm << body): electron thermal flux exp(e phi/kTe) = ion thermal flux, solved by bisection
f = lambda p: math.sqrt(1 / 9.1094e-31) * math.exp(p / 0.2) - math.sqrt(1 / 1.6726e-27)
lo, hi = -3.0, 0.0
for _ in range(80):
    mid = 0.5 * (lo + hi)
    lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
rec("P9.3 floating potential V", mid, p9["P9.3_phi_H_sphere_V"], "flux balance by bisection", 0.01)

# 6. Uncorrectable SEC words, 24 h scrub, simulator rate (H5 / Table 7.4): (lambda T)^2 / (2 W) per scrub
lam_day, W = 12.96, 2**26
rec("Ch7 uncorrectable/yr, 24 h, simulator", lam_day**2 / (2 * W) * 365.25, 4.57e-4,
    "pair-in-codeword Poisson, closed form", 0.01)

# 7. Natural lifetime, closed form tau = H B / (rho sqrt(mu a)) at F10.7 = 140 from 505.8 km,
#    with the chapter's density and scale height (limiting-case route to the numerical integration)
l14 = J("ch14_lifetime.out.json")
rho = l14["rho_gm_140_at_505p8"]
H = l14["scale_height_505p8_F140_km"] * 1e3
B = l14["B_cfg"]
a_m = (RE + 505.8) * 1e3
tau = H * B / (rho * math.sqrt(MU * 1e9 * a_m)) / (365.25 * 86400)
rec("Ch14 lifetime F140 closed form yr", tau, l14["closed_form_F140_yr"], "reviewer closed form", 0.02)
rec("Ch14 closed form vs integration", tau, l14["life_F140_h505p8_B77p9"], "closed form vs numerical (expect <10 %)", 0.10)

# 8. Drag make-up dV per year at F10.7 = 140: rho v^2 / (2 B) x 1 yr
v = 7685.0
dv = l14["rho_track_F140"] * v**2 / (2 * B) * 365.25 * 86400
rec("Ch14 make-up dV/yr F140 m/s", dv, l14["dv_per_yr_F140_B77p9"], "a_D x t closed form", 0.02)

# 9. AO ram fluence at F10.7 = 140: global-mean n_O of Table 10.1 x the epoch-day orbit/global ratio of
#    Ch. 14 (0.759) x v_rel x 2 yr (cross-chapter route to the Ch. 10 track integration)
nO = J("ch10_ao_fluence.out.json")["10a_profiles"]["F140"]["505.8"]["nO_m3"]
F_ram = nO * 0.759 * v * 1e-4 * 2 * 365.25 * 86400
rec("Ch10 ram AO fluence F140, 2 yr", F_ram, J("ch10_ao_fluence.out.json")["10e_check_baseline_H4_F140_coldbeam_fluence"],
    "global mean x Ch14 epoch-day ratio x v t", 0.03)

# 10. Solar flux at perihelion/aphelion (Ch. 1 and Ch. 12 must agree)
rec("Ch1/12 solar flux perihelion", 1361 / 0.98329**2, J("ch12_thermal_env.out.json")["12a_solar_flux_extremes"]["perihelion_W_m2"], "inverse square", 1e-6)
rec("Ch1 vs Ch12 perihelion", J("ch01_activity_cases.out.json")["S_perihelion"], 1361 / 0.98329**2, "cross-chapter consistency", 1e-4)

# 11. Magnetorquer torque at 30 uT and residual-dipole torque bound
m13 = J("ch13_mtq_authority.out.json")
rec("Ch13 MTQ torque at 30 uT N m", 1.6 * 30e-6, m13["mtq_torque_at_30uT_Nm"], "m B", 1e-6)
mres = math.sqrt(0.008**2 + 0.005**2 + 0.006**2)
rec("Ch13 residual torque bound N m", mres * m13["B_max_uT"] * 1e-6, m13["res_torque_bound_max_Nm"], "|m||B|max", 1e-3)

# 12. Stormer: dipole constant C = mu0 M c / (4 pi RE^2) / 4 in GV from the 2026 dipole moment
c4 = J("ch04_cutoff_transmission.out.json")
B0 = 29.71e-6                        # T at 6371.2 km (Ch. 4 text)
C = B0 * 6371.2e3 * 2.99792458e8 / 4 / 1e9
rec("Ch4 Stormer constant GV", C, c4["stormer_C_2026_GV"], "B0 R c / 4", 0.005)

# 13. Eclipse length at beta = -20.8 deg, cylindrical shadow (Ch. 12: 35.1 min)
beta = math.radians(20.8)
r = a
half = math.acos(math.sqrt(1 - (RE / r) ** 2) / math.cos(beta))
T_orb = 2 * math.pi / n / 60
rec("Ch12 eclipse at beta 20.8 min", T_orb * half / math.pi, 35.1, "cylindrical shadow, spherical Earth", 0.03)

# 14. Poisson PNP: P = exp(-N) consistency for the 1.88 mm body wall (Ch. 15: 0.965)
m15 = J("ch15_mmod.out.json")
bt = m15["by_thickness"]
row = bt.get("1.88") if isinstance(bt, dict) else None
if row is None and isinstance(bt, dict):
    row = next(v for k, v in bt.items() if k.startswith("1.88"))
Ntot = next(v for k, v in row.items() if k.lower().startswith("n") and "total" in k.lower()) if isinstance(row, dict) else None
if Ntot is not None:
    rec("Ch15 PNP from N, 1.88 mm", math.exp(-Ntot), 0.965, "exp(-N)", 0.002)

(HERE / "review_independent_checks.out.json").write_text(json.dumps(out, indent=2, default=bool), encoding="utf-8")
chk = [v for v in out.values() if isinstance(v, dict)]
print(f"{sum(v['pass_'] for v in chk)}/{len(chk)} within tolerance")
