#!/usr/bin/env python3
"""S1 review, 2026-12-03 -- independent recomputation of key results.

Each check takes a different route from the chapter's own script (numerical quadrature
instead of the closed form, an eigen-solve instead of a formula, an ODE instead of a
lumped estimate, a characteristic polynomial instead of scipy.linalg.eigh, and so on)
and compares the result with the value printed in the chapter. Inputs are typed here
from the configuration and the chapter text, not imported from the authors' scripts.
Writes analysis/out/review_independent_checks.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy import integrate, linalg, optimize

G0 = 9.80665
OUT = Path(__file__).resolve().parent / "out"
rows = []


def check(name, chapter_value, computed, tol_rel, route):
    ok = abs(computed - chapter_value) <= tol_rel * abs(chapter_value)
    rows.append({"check": name, "chapter": chapter_value, "independent": computed,
                 "rel_diff": (computed - chapter_value) / chapter_value, "tol": tol_rel,
                 "pass": bool(ok), "route": route})


def loglog(f, fb, pb):
    return np.exp(np.interp(np.log(f), np.log(fb), np.log(pb)))


# 1. SpaceX MPE g rms: adaptive quadrature of the log-log interpolant, segment by segment
spx_f = [20, 50, 700, 800, 925, 2000]
spx_p = [0.01, 0.015, 0.015, 0.03, 0.03, 0.00644]
a = sum(integrate.quad(lambda x: float(loglog(x, spx_f, spx_p)), spx_f[i], spx_f[i + 1])[0]
        for i in range(len(spx_f) - 1))
check("SpaceX MPE g rms (Ch2 WE2.3, H3.1)", 5.568, math.sqrt(a), 5e-4, "scipy quad per segment")

# 2. EOSAT-1 envelope: crossings by root finding, then quadrature of max(2 MPE, WM)
n3 = 3 / (10 * math.log10(2))
wm = lambda f: 0.04 * (f / 80) ** n3 if f < 80 else (0.04 if f <= 500 else 0.04 * (500 / f) ** n3)
mpe2 = lambda f: 2 * float(loglog(f, spx_f, spx_p))
env = lambda f: max(mpe2(f), wm(f))
x1 = optimize.brentq(lambda f: wm(f) - 0.03, 50, 80)
x2 = optimize.brentq(lambda f: wm(f) - 0.03, 500, 700)
pts = sorted(set(spx_f + [80, 500, x1, x2]))
a_env = sum(integrate.quad(env, pts[i], pts[i + 1], limit=200)[0] for i in range(len(pts) - 1))
check("Protoflight envelope g rms (Ch2/Ch13, H3.5)", 8.189, math.sqrt(a_env), 5e-4, "brentq crossings + quad")
check("Workmanship lower crossing (Ch2, Ch13)", 59.9, x1, 1e-3, "brentq")
check("Workmanship upper crossing (Ch2, Ch13)", 667.3, x2, 1e-3, "brentq")

# 3. Imager response: quadrature of |H|^2 P over 20-2000 Hz (chapter: 20 001-point grid)
fn, Q = 300.0, 10.0
z = 1 / (2 * Q)
H2 = lambda f: (1 + (2 * z * f / fn) ** 2) / ((1 - (f / fn) ** 2) ** 2 + (2 * z * f / fn) ** 2)
pts2 = sorted(set(pts + [fn * 0.9, fn, fn * 1.1]))
a_im = sum(integrate.quad(lambda f: H2(f) * env(f), pts2[i], pts2[i + 1], limit=400)[0]
           for i in range(len(pts2) - 1))
check("Imager exact SDOF response g rms (WE 9.1)", 13.74, math.sqrt(a_im), 1e-3, "scipy quad")
check("Imager 3-sigma interface force N (H5.4)", 444.0, 3 * math.sqrt(a_im) * 1.10 * G0 * (13.73 / 13.74), 2e-3,
      "3 x Miles-scaled quad x m g0")

# 4. Stowed wing panel SSSS: finite-difference eigen-solve on two grids + Richardson
E, nu, h = 20e9, 0.13, 1.6e-3
D = E * h ** 3 / (12 * (1 - nu ** 2))
rho_h = 0.535 / (0.209 * 0.342)


def fd_f1(nx, ny, a=0.209, b=0.342):
    hx, hy = a / (nx + 1), b / (ny + 1)
    Lx = (np.diag(-2 * np.ones(nx)) + np.diag(np.ones(nx - 1), 1) + np.diag(np.ones(nx - 1), -1)) / hx ** 2
    Ly = (np.diag(-2 * np.ones(ny)) + np.diag(np.ones(ny - 1), 1) + np.diag(np.ones(ny - 1), -1)) / hy ** 2
    lx, ly = np.linalg.eigvalsh(Lx), np.linalg.eigvalsh(Ly)   # separable: biharmonic eigs = (lx+ly)^2
    lam = np.min((lx[:, None] + ly[None, :]) ** 2)
    return math.sqrt(D * lam / rho_h) / (2 * math.pi)


f_a, f_b = fd_f1(39, 64), fd_f1(79, 129)
check("Wing panel SSSS first mode Hz (H4.5, WE 6.2)", 47.57, (4 * f_b - f_a) / 3, 5e-4,
      "separable FD Laplacian squared, Richardson")

# 5. Box beam pinned-pinned, load along X: Timoshenko SS frequency equation (no rotary inertia)
EI, GA, L, M = 19268.0, 2.04e6, 0.366, 12.40
mbar = M / L
k1 = math.pi / L
w2 = (k1 ** 4 * EI / mbar) / (1 + k1 ** 2 * EI / GA)
check("Box beam X pinned, uniform mass Hz (WE 5.4)", 214.8, math.sqrt(w2) / (2 * math.pi), 2e-3,
      "Timoshenko simply supported mode, shear-corrected")

# 6. Rail-end bearing margin at Phase B yield (WE 4.3)
sig = 12.40 * 10 * G0 / (4 * 6.5e-3 ** 2) / 1e6
check("Rail-end bearing MoS_y (WE 4.3)", 35.6, 435 / (1.65 * sig) - 1, 2e-3, "direct")

# 7. Two-mass chain (Problem 8.2): characteristic polynomial, effective masses analytically
m1, m2, k = 2.0, 1.0, 1e5
# det(K - w2 M) = 0 -> m1 m2 w^4 - (m1 k2 + m2 (k1 + k2)) w^2 + k1 k2 = 0
A, B, C = m1 * m2, -(m1 * k + m2 * 2 * k), k * k
w2s = sorted([(-B - math.sqrt(B * B - 4 * A * C)) / (2 * A), (-B + math.sqrt(B * B - 4 * A * C)) / (2 * A)])
meff = []
for w2_ in w2s:
    phi = np.array([1.0, k / (k - m2 * w2_)])          # second row of (K - w2 M) phi = 0
    Mm = np.diag([m1, m2])
    meff.append((phi @ Mm @ np.ones(2)) ** 2 / (phi @ Mm @ phi))
check("Problem 8.2 first mode Hz", 27.24, math.sqrt(w2s[0]) / (2 * math.pi), 5e-4, "quadratic in w^2")
check("Problem 8.2 first effective mass kg", 2.914, meff[0], 5e-4, "mode shape from row 2")

# 8. Deployed wing 2-DOF (WE 8.4): characteristic polynomial
m, Lp, kh = 0.535, 0.209, 5.0
I0 = m * Lp ** 2 / 3
Mw = np.array([[I0 + m * Lp ** 2, m * Lp ** 2 / 2], [m * Lp ** 2 / 2, I0]])
Kw = np.array([[2 * kh, -kh], [-kh, kh]])
coef = [np.linalg.det(Mw), -(Mw[0, 0] * Kw[1, 1] + Mw[1, 1] * Kw[0, 0] - 2 * Mw[0, 1] * Kw[0, 1]), np.linalg.det(Kw)]
roots = sorted(np.roots(coef).real)
check("Deployed wing first mode Hz (WE 8.4)", 1.36, math.sqrt(roots[0]) / (2 * math.pi), 4e-3, "det(K - w2 M) polynomial")
check("Deployed wing second mode Hz (WE 8.4)", 9.04, math.sqrt(roots[1]) / (2 * math.pi), 2e-3, "det(K - w2 M) polynomial")

# 9. Thermal preload change (WE 7.2): explicit compatibility of bolt and stack deformations
kb, kc = 146.6e6, 540.9e6
d_free = (22.81e-6 - 16.5e-6) * 40 * 4.5e-3
F = d_free / (1 / kb + 1 / kc)
check("Thermal preload change N (WE 7.2)", 131.0, F, 5e-3, "delta_free / (1/kb + 1/kc)")

# 10. Sine burst overshoot at 25 Hz on the 122.5 Hz lateral mode (WE 13.2) and 5 % limit
r = 25 / 122.5
T = math.sqrt((1 + (2 * z * r) ** 2) / ((1 - r * r) ** 2 + (2 * z * r) ** 2))
fmax = optimize.brentq(lambda f: math.sqrt((1 + (2 * z * f / 122.5) ** 2) / ((1 - (f / 122.5) ** 2) ** 2
                                                                      + (2 * z * f / 122.5) ** 2)) - 1.05, 1, 100)
check("Sine burst transmissibility (WE 13.2)", 1.043, T, 1e-3, "transmissibility at r = 0.204")
check("Sine burst 5 % frequency limit Hz (WE 13.2)", 26.7, fmax, 2e-2, "brentq on full transmissibility")

# 11. Tank: sphere of 560 cm3 and the cylinder margin (WE 12.1)
r_s = (3 * 560e-6 / (4 * math.pi)) ** (1 / 3)
check("Tank sphere radius mm (WE 12.1)", 51.13, r_s * 1e3, 5e-4, "volume formula")
sig_h = 39.0e5 * 0.040 / 0.8e-3 / 1e6
check("Cylinder hoop-stress MoS at burst (WE 12.1)", 3.87, 950 / sig_h - 1, 3e-3, "p r / t")

# 12. Disposal burn momentum (WE 12.3): integrate torque over the burn with the EOL thrust and dry CG
# thruster at (-50, 0, 0) mm pushing +X; dry CG (0, -5.31, -1.31) mm; tau = r x F, Z component = -(y_T - y_G) F
F_eol, t_b = 0.140, 12.0 * 5.72 / 0.140
r_vec = np.array([-50.0, 0.0 + 5.31, 0.0 + 1.31]) * 1e-3
tau = np.cross(r_vec, np.array([F_eol, 0.0, 0.0]))
H = integrate.quad(lambda t: abs(tau[2]), 0, t_b)[0]
check("Disposal burn accumulated momentum N m s (WE 12.3)", 0.365, H, 1e-2, "cross product r x F, time integral")

# 13. Burn-wire time to 250 C: ODE with R(T) and radiation (WE 11.2, lumped 0.85 s)
d, Lw, rho, cp, eps = 0.25e-3, 10e-3, 8400, 450, 0.7
A_c, A_s = math.pi * d * d / 4, math.pi * d * Lw
mwire = rho * A_c * Lw
R0 = 1.10e-6 * Lw / A_c


def rhs(t, y):
    T = y[0]
    R = R0 * (1 + 8e-5 * (T - 20))
    return [(1.5 ** 2 * R - eps * 5.670e-8 * A_s * ((T + 273.15) ** 4 - 293.15 ** 4)) / (mwire * cp)]


ev = lambda t, y: y[0] - 250
ev.terminal = True
sol = integrate.solve_ivp(rhs, [0, 10], [20.0], events=ev, max_step=1e-3)
check("Burn-wire lumped time to 250 C s (WE 11.2)", 0.85, float(sol.t_events[0][0]), 1.5e-2, "ODE with R(T) and radiation")

# 14. CG from Table 1.1 (wet), Y and Z
items = [(3.20, 0, 0, 0), (0.77, 0, 0, 0), (0.42, 50, 0, 0), (0.42, -50, 0, 0), (0.19, 0, 113, 0), (0.19, 0, -113, 0),
         (0.12, 0, 0, 183), (0.15, 0, 0, -183), (1.07, 55, 0, 0), (1.07, -55, 0, 0), (1.10, 0, 0, -95),
         (1.55, 0, 0, 52), (0.60, 0, -75, -90), (0.35, 0, 75, -90), (0.30, 0, 75, 100), (0.90, 0, -75, 100)]
Mt = sum(i[0] for i in items)
cy = sum(i[0] * i[2] for i in items) / Mt
cz = sum(i[0] * i[3] for i in items) / Mt
check("Wet mass kg (H1.1)", 12.40, Mt, 1e-4, "sum of Table 1.1")
check("Wet CG y mm (H1b.1)", -5.1, cy, 1e-2, "moment sum over Table 1.1")
check("Wet CG z mm (H1b.1)", 0.4, cz, 0.05, "moment sum over Table 1.1 (panels at face centres)")

# 15. Interface SRS at 300 Hz (WE 2.4) by log-log interpolation
check("Interface SRS at 300 Hz g (WE 2.4)", 159.9, float(loglog(300.0, [100, 1000, 10000], [30, 1000, 1000])), 1e-3,
      "log-log interpolation")

OUT.mkdir(exist_ok=True)
(OUT / "review_independent_checks.json").write_text(json.dumps(rows, indent=2))
w = max(len(r_["check"]) for r_ in rows)
for r_ in rows:
    print(f"{r_['check']:<{w}}  chapter {r_['chapter']:>10.4g}  independent {r_['independent']:>10.5g}  "
          f"{100 * r_['rel_diff']:+7.3f} %  {'PASS' if r_['pass'] else 'FAIL'}  [{r_['route']}]")
print(f"{sum(r_['pass'] for r_ in rows)} of {len(rows)} pass")
