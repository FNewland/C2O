#!/usr/bin/env python3
"""S1 Appendix C -- numerical checks of the derivations collected in the appendix.

C.1 Miles' equation vs exact integral of |T|^2 over a flat PSD (closed form with the (1 + 4 zeta^2) term).
C.2 Log-log PSD segment integral vs trapezoid on a fine log grid (SpaceX MPE, RPUG Table 4-6).
C.3 SSSS plate frequency closed form vs FD (reads 00_baseline_check.json, H4).
C.4 Effective masses of a 2-DOF base-excited system sum to the total mass.
C.5 Joint load-introduction: bolt share n*Phi of an external load; limiting cases.
C.6 Motorisation rule arithmetic (ECSS-E-ST-33-01 Table 4-2 factors) for an illustrative torque set.
C.7 Rayleigh quotient upper bound: uniform cantilever with a tip mass, static-deflection shape vs eigen-solve.
Writes analysis/out/chApp_C.json.
"""
from __future__ import annotations
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.linalg import eigh

HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
r = {}
# C.1
fn, Q, P = 300.0, 10.0, 0.04
z = 1 / (2 * Q)
T2 = lambda f: (1 + (2 * z * f / fn) ** 2) / ((1 - (f / fn) ** 2) ** 2 + (2 * z * f / fn) ** 2)
I_num = quad(T2, 0, 50 * fn, limit=500, points=[fn])[0] + quad(T2, 50 * fn, np.inf, limit=200)[0]
I_closed = math.pi * fn / (4 * z) * (1 + 4 * z**2)
miles = math.sqrt(math.pi / 2 * fn * Q * P)
r["C1"] = {"I_numeric": I_num, "I_closed": I_closed, "rel_err": I_num / I_closed - 1,
           "grms_exact_flat_infinite": math.sqrt(P * I_closed), "grms_miles": miles,
           "ratio_exact_over_miles": math.sqrt(1 + 4 * z**2)}
# C.2
f = [20, 50, 700, 800, 925, 2000]; p = [0.01, 0.015, 0.015, 0.03, 0.03, 0.00644]
tot = 0
for (f1, p1), (f2, p2) in zip(zip(f, p), zip(f[1:], p[1:])):
    n = math.log(p2 / p1) / math.log(f2 / f1)
    tot += p1 * f1 * math.log(f2 / f1) if abs(n + 1) < 1e-12 else p1 * f1 / (n + 1) * ((f2 / f1) ** (n + 1) - 1)
fq = np.geomspace(20, 2000, 200001)
num = np.trapezoid(np.exp(np.interp(np.log(fq), np.log(f), np.log(p))), fq)
r["C2"] = {"grms_exact": math.sqrt(tot), "grms_trapz": math.sqrt(num), "published": 5.57}
# C.3
bj = OUT / "00_baseline_check.json"
if not bj.exists():
    subprocess.run([sys.executable, str(HERE / "00_baseline_check.py")], check=True, capture_output=True)
h4 = json.loads(bj.read_text())["H"]["H4"]
r["C3"] = {"closed": h4["f11_closed_form_Hz"], "fd_richardson": h4["f11_fd_richardson_Hz"]}
# C.4
m1, m2, k1, k2 = 10.0, 1.1, 4.0e7, 3.9e6
M = np.diag([m1, m2]); K = np.array([[k1 + k2, -k2], [-k2, k2]])
w2, phi = eigh(K, M)
one = np.ones(2)
meff = [(phi[:, i] @ M @ one) ** 2 / (phi[:, i] @ M @ phi[:, i]) for i in range(2)]
r["C4"] = {"f_Hz": (np.sqrt(w2) / 2 / math.pi).tolist(), "meff": meff, "sum": sum(meff), "total": m1 + m2}
# C.5
def bolt_share(kb, kc, n):
    phi_ = kb / (kb + kc); return n * phi_
r["C5"] = {"typical": bolt_share(1.0, 4.0, 0.5), "rigid_members_limit": bolt_share(1.0, 1e9, 0.5),
           "soft_members_limit": bolt_share(1.0, 1e-9, 1.0)}
# C.6 illustrative torques (N m): spring 0, friction 0.010, hysteresis 0.002, harness 0.005, adhesion 0.001
S, FR, HY, HA, AD = 0.0, 0.010, 0.002, 0.005, 0.001
Tmin = 2 * (1.2 * S + 3 * FR + 3 * HY + 3 * HA + 3 * AD)
r["C6"] = {"T_min_Nm": Tmin, "inputs": [S, FR, HY, HA, AD]}
# C.7 cantilever EI, mbar, L with tip mass Mt
EI, mbar, L, Mt = 2.0e4, 10.0, 0.366, 1.0
n = 200; le = L / n
Kc = np.zeros((2 * n + 2, 2 * n + 2)); Mc = np.zeros_like(Kc)
ke = EI / le**3 * np.array([[12, 6 * le, -12, 6 * le], [6 * le, 4 * le**2, -6 * le, 2 * le**2],
                            [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le**2, -6 * le, 4 * le**2]])
me = mbar * le / 420 * np.array([[156, 22 * le, 54, -13 * le], [22 * le, 4 * le**2, 13 * le, -3 * le**2],
                                 [54, 13 * le, 156, -22 * le], [-13 * le, -3 * le**2, -22 * le, 4 * le**2]])
for e in range(n):
    i = slice(2 * e, 2 * e + 4); Kc[i, i] += ke; Mc[i, i] += me
Mc[-2, -2] += Mt
Kr, Mr = Kc[2:, 2:], Mc[2:, 2:]
f_exact = math.sqrt(eigh(Kr, Mr, eigvals_only=True)[0]) / (2 * math.pi)
# Rayleigh with static deflection under self weight + tip mass weight (gravity along deflection)
x = np.linspace(0, L, 2001)
# deflection shape due to uniform load q = mbar g and tip load P = Mt g (closed forms)
g = 9.80665; q = mbar * g; Pt = Mt * g
v = q * x**2 * (6 * L**2 - 4 * L * x + x**2) / (24 * EI) + Pt * x**2 * (3 * L - x) / (6 * EI)
num_ = np.trapezoid(mbar * g * v, x) + Mt * g * v[-1]
den_ = np.trapezoid(mbar * v**2, x) + Mt * v[-1] ** 2
f_ray = math.sqrt(num_ / den_) / (2 * math.pi)
# Rayleigh with a poor (quadratic) shape
vq = (x / L) ** 2
U = np.trapezoid(EI * np.gradient(np.gradient(vq, x), x) ** 2, x) / 2
T_ = (np.trapezoid(mbar * vq**2, x) + Mt * vq[-1] ** 2) / 2
f_ray_q = math.sqrt(U / T_) / (2 * math.pi)
r["C7"] = {"f_exact": f_exact, "f_rayleigh_static": f_ray, "f_rayleigh_quadratic": f_ray_q,
           "err_static_pct": 100 * (f_ray / f_exact - 1), "err_quad_pct": 100 * (f_ray_q / f_exact - 1)}
OUT.joinpath("chApp_C.json").write_text(json.dumps(r, indent=2, default=float))
print(json.dumps(r, indent=1, default=float))
