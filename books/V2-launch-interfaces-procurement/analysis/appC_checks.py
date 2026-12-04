#!/usr/bin/env python3
"""V2 Appendix C -- numerical checks of the four derivations.

C.1 Clohessy-Wiltshire: the closed-form impulse solution satisfies the CW ODEs
    (finite-difference residual) and matches a numerical integration of them.
C.2 Stored energy of a gas: isentropic formula, its vacuum limit pV/(g-1) and
    its g -> 1 limit pV ln(p/pa) (isothermal), at EOSAT-1's hot-case ullage.
C.3 grms of a log-log spectrum: closed form per segment incl. the slope -1 case,
    against a trapezoid; flat 0.04 g2/Hz over 20-2000 Hz.
C.4 Mean projected area of a convex body = A/4: Monte Carlo for a cube, the
    EOSAT-1 bus box and a one-sided flat plate.
Writes appC_results.json.
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
R = {}


def rec(k, v, unit, note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


# ---------------------------------------------------------------- C.1 CW
MU = 398600.4418e9
n = 2 * math.pi * 15.24 / 86400
dv = np.array([0.7, 1.2, -0.5])        # arbitrary impulse, m/s


def cw(t):
    s, c = math.sin(n * t), math.cos(n * t)
    x = dv[0] / n * s + 2 * dv[1] / n * (1 - c)
    y = 2 * dv[0] / n * (c - 1) + dv[1] / n * (4 * s - 3 * n * t)
    z = dv[2] / n * s
    return np.array([x, y, z])


h = 0.5
res = 0.0
for t in np.linspace(100, 5000, 50):
    p0, pm, pp = cw(t), cw(t - h), cw(t + h)
    vel = (pp - pm) / (2 * h)
    acc = (pp - 2 * p0 + pm) / h ** 2
    r1 = acc[0] - 2 * n * vel[1] - 3 * n * n * p0[0]
    r2 = acc[1] + 2 * n * vel[0]
    r3 = acc[2] + n * n * p0[2]
    res = max(res, abs(r1), abs(r2), abs(r3))
rec("C1.ode_residual_max", float(f"{res:.2e}"), "m/s^2", "finite-difference residual of the CW ODEs (should be ~0)")


def f(_, y):
    x, yy, z, vx, vy, vz = y
    return [vx, vy, vz, 2 * n * vy + 3 * n * n * x, -2 * n * vx, -n * n * z]


sol = solve_ivp(f, (0, 5000), [0, 0, 0, *dv], rtol=1e-11, atol=1e-9)
rec("C1.closed_vs_numeric", round(float(np.linalg.norm(sol.y[:3, -1] - cw(5000))), 6), "m",
    "position difference at 5000 s, closed form vs numerical CW")

# ---------------------------------------------------------------- C.2 gas energy
p, V, pa = 24.86e5, 231.6e-6, 101325.0


def e_isen(p, V, g, pa=pa):
    return p * V / (g - 1) * (1 - (pa / p) ** ((g - 1) / g))


rec("C2.E_isentropic_N2", round(e_isen(p, V, 1.40)), "J", "H2d gives 863 J from unrounded p and V")
rec("C2.E_isentropic_He", round(e_isen(p, V, 1.66)), "J", "H2d gives 628 J")
rec("C2.E_vacuum_N2", round(p * V / 0.40), "J", "pa -> 0 limit")
rec("C2.E_isen_N2_pa_1e-4", round(e_isen(p, V, 1.40, pa=1e-4)), "J", "isentropic with pa = 1e-4 Pa approaches the vacuum limit")
rec("C2.E_isothermal", round(p * V * math.log(p / pa)), "J", "g -> 1 limit")
rec("C2.E_isen_g_1.0001", round(e_isen(p, V, 1.0001)), "J", "approaches the isothermal value")

# ---------------------------------------------------------------- C.3 grms


def grms(bp):
    tot = 0.0
    for (f1, a1), (f2, a2) in zip(bp[:-1], bp[1:]):
        m = math.log(a2 / a1) / math.log(f2 / f1)
        if abs(m + 1) < 1e-9:
            tot += a1 * f1 * math.log(f2 / f1)
        else:
            tot += a1 * f1 / (m + 1) * ((f2 / f1) ** (m + 1) - 1)
    return math.sqrt(tot)


def grms_trap(bp, N=200001):
    ff = np.logspace(math.log10(bp[0][0]), math.log10(bp[-1][0]), N)
    aa = np.interp(np.log(ff), np.log([b[0] for b in bp]), np.log([b[1] for b in bp]))
    return math.sqrt(np.trapezoid(np.exp(aa), ff))


rec("C3.flat_0.04", round(grms([(20, 0.04), (2000, 0.04)]), 3), "grms", "sqrt(0.04 x 1980) = 8.899")
m1 = [(100, 0.04), (1000, 0.004)]      # slope exactly -1 (-3 dB/oct ... -10 dB/dec)
rec("C3.slope_minus1_closed", round(grms(m1), 4), "grms", "a1 f1 ln(f2/f1) branch")
rec("C3.slope_minus1_trap", round(grms_trap(m1), 4), "grms", "trapezoid on log grid")
mpe = [(20, 0.01), (50, 0.015), (700, 0.015), (800, 0.03), (925, 0.03), (2000, 0.00644)]
rec("C3.MPE_closed", round(grms(mpe), 3), "grms", "SXRPUG 5.57")
rec("C3.MPE_trap", round(grms_trap(mpe), 3), "grms", "")

# ---------------------------------------------------------------- C.4 A/4
rng = np.random.default_rng(42)
u = rng.normal(size=(400000, 3))
u /= np.linalg.norm(u, axis=1, keepdims=True)


def box_mean_proj(a, b, c):
    # projected area of a box along u: sum over the three face pairs of area*|u_i|
    return float((b * c * np.abs(u[:, 0]) + a * c * np.abs(u[:, 1]) + a * b * np.abs(u[:, 2])).mean())


for name, dims in (("unit cube", (1, 1, 1)), ("EOSAT-1 bus 0.100x0.226x0.366 m", (0.100, 0.226, 0.366))):
    A = 2 * (dims[0] * dims[1] + dims[1] * dims[2] + dims[0] * dims[2])
    mc = box_mean_proj(*dims)
    rec(f"C4.box[{name}]", round(mc / (A / 4), 4), "-", f"Monte Carlo mean projected area / (A/4); A = {A:.4f}")
plate = float(np.clip(u[:, 2], 0, None).mean())
rec("C4.one_sided_plate", round(plate, 4), "-", "mean of max(cos theta, 0) over the sphere; exact 1/4")
rec("C4.MC_std_error", round(float(np.clip(u[:, 2], 0, None).std() / math.sqrt(len(u))), 5), "-", "")

(HERE / "appC_results.json").write_text(json.dumps(R, indent=1))
for k, v in R.items():
    print(f"{k:<40} {v['value']!s:>12} {v['unit']:<8} {v['note']}")
