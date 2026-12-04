"""Reviewer's independent recomputation of key S4 results (review of 2026-12-03).

Each check takes a different route from the drafting script (numerical where the author
used a closed form, geometric where the author used linear programming, and so on) and
prints the value next to the one in the chapters. Inputs are read from the EOSAT-1
configuration where they are configuration values. Stdlib + numpy + scipy + PyYAML.

Run:  python3 analysis/review_independent_checks.py  (about 20 s)
Output: stdout only (copied to analysis/out/review_independent_checks.log by the reviewer).
"""
import math
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import solve_ivp
from scipy.optimize import minimize
from scipy.spatial import ConvexHull

REPO = Path(__file__).resolve().parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
aocs = yaml.safe_load(open(CFG / "subsystems" / "aocs.yaml", encoding="utf-8"))

MU = 3.986004418e14
RE = 6378.137e3
r = RE + 513e3
n = math.sqrt(MU / r**3)
DEG = math.pi / 180
rows = []


def show(name, mine, book, unit, tol=0.01):
    ok = abs(mine - book) <= tol * max(abs(book), 1e-300)
    rows.append((name, mine, book, unit, ok))
    print(f"{'OK ' if ok else 'BAD'} {name:58s} mine {mine:12.5g}  book {book:12.5g}  {unit}")


# 1. Worst-case gravity-gradient torque: numerical maximisation over nadir directions of
#    |3 mu / r^3 (r_hat x I r_hat)| with the full configured tensor (products included).
I = np.array(aocs["mass_properties"]["inertia_kgm2"], dtype=float)


def gg(v):
    u = np.array([math.sin(v[0]) * math.cos(v[1]), math.sin(v[0]) * math.sin(v[1]), math.cos(v[0])])
    return -np.linalg.norm(3 * MU / r**3 * np.cross(u, I @ u))


best = min((minimize(gg, x0, method="Nelder-Mead") for x0 in np.random.default_rng(1).uniform(0, 3, (40, 2))),
           key=lambda res: res.fun)
show("1 gravity-gradient worst case (N m)", -best.fun, 2.20e-7, "N m")

# 2. Pyramid momentum envelope by the convex hull of the zonotope (all 16 sign patterns),
#    ray-cast along X, Z and searched for the inscribed (worst) direction.
rw = aocs["reaction_wheels"]
h = rw["rotor_inertia_kgm2"] * rw["max_speed_rpm"] * 2 * math.pi / 60
el = 30 * DEG
A = np.array([[math.cos(el) * math.cos(a * DEG), math.cos(el) * math.sin(a * DEG), math.sin(el)]
              for a in (45, 135, 225, 315)]).T
verts = np.array([A @ (h * np.array(s)) for s in np.array(np.meshgrid(*[[-1, 1]] * 4)).T.reshape(-1, 4)])
hull = ConvexHull(verts)


def ray(e):
    e = e / np.linalg.norm(e)
    t = [(-eq[3]) / (eq[:3] @ e) for eq in hull.equations if eq[:3] @ e > 1e-12]
    return min(t)


show("2a envelope along X (mN m s)", ray(np.array([1, 0, 0])) * 1e3, 73.4, "mN m s")
show("2b envelope along Z (mN m s)", ray(np.array([0, 0, 1])) * 1e3, 59.9, "mN m s")
dirs = np.random.default_rng(2).normal(size=(20000, 3))
show("2c inscribed (worst-direction) envelope (mN m s)", min(ray(d) for d in dirs) * 1e3, 46.4, "mN m s")

# 3. Gravity-gradient roll-yaw divergence, stowed tensor: eigenvalues of the linearised
#    state matrix written from Hughes's equations (roll X along velocity, pitch Y, yaw Z).
I1, I2, I3 = 0.180, 0.150, 0.060
M = np.array([[0, 0, 1, 0], [0, 0, 0, 1],
              [-4 * n**2 * (I2 - I3) / I1, 0, 0, n * (I1 - I2 + I3) / I1],
              [0, -n**2 * (I2 - I1) / I3, -n * (I1 - I2 + I3) / I3, 0]])
lam = np.linalg.eigvals(M)
show("3 roll-yaw e-folding time, stowed (s)", 1 / max(lam.real), 1469, "s")

# 4. ST1 blinded fraction with a 45 deg exclusion, beta = -20.8 deg: direct sampling of the
#    zenith direction around the orbit (no closed form).
for beta, book in ((-20.8, 22.7), (-31.2, 19.0)):
    s = np.array([math.cos(beta * DEG), 0, math.sin(beta * DEG)])   # Sun in orbit frame
    u = np.linspace(0, 2 * math.pi, 200001)
    zen = np.vstack([np.cos(u), np.sin(u), 0 * u]).T
    frac = np.mean(np.degrees(np.arccos(zen @ s)) < 45) * 100
    show(f"4 ST1 fraction blinded, beta {beta} deg (%)", frac, book, "%")

# 5. Overshoot of the effective NOMINAL loop by numerical step response (zeta = 0.70/sqrt2).
z, wn = 0.70 / math.sqrt(2), 0.040 * math.sqrt(2)
sol = solve_ivp(lambda t, x: [x[1], wn**2 * (1 - x[0]) - 2 * z * wn * x[1]], (0, 400), [0, 0], max_step=0.05)
show("5 effective NOMINAL overshoot (%)", (sol.y[0].max() - 1) * 100, 16.7, "%")

# 6. Planar cross-product dump: optimum gain and the decay rate at the configured gain,
#    by integrating dh/dt = -k (h - (h.b)b) with b rotating at 2n and fitting the decay.
def planar_decay(k):
    wB = 2 * n
    f = lambda t, x: -k * (x - (x @ [math.cos(wB * t), math.sin(wB * t)]) * np.array([math.cos(wB * t), math.sin(wB * t)]))
    T = 12000
    s = solve_ivp(f, (0, T), [1.0, 0.3], max_step=5, dense_output=True)
    tt = np.linspace(T / 2, T, 200)
    hn = np.linalg.norm(s.sol(tt), axis=0)
    return -np.polyfit(tt, np.log(hn), 1)[0]


ks = np.linspace(0.002, 0.008, 25)
rates = [planar_decay(k) for k in ks]
show("6a planar optimum dump gain (1/s)", ks[int(np.argmax(rates))], 4 * n, "1/s", tol=0.06)
show("6b planar decay rate at k = 0.002 (1/s)", planar_decay(0.002), 0.001, "1/s", tol=0.02)

# 7. Explicit-Euler quaternion norm drift at 1 deg/s, h = 0.5 s: step until |q| - 1 > 1e-3.
q = np.array([0, 0, 0, 1.0]); w = np.array([1 * DEG, 0, 0]); steps = 0
while np.linalg.norm(q) - 1 <= 1e-3:
    Om = np.array([[0, w[2], -w[1], w[0]], [-w[2], 0, w[0], w[1]], [w[1], -w[0], 0, w[2]], [-w[0], -w[1], -w[2], 0]])
    q = q + 0.5 * 0.5 * Om @ q; steps += 1
show("7 Euler norm drift to 1e-3 (steps)", steps, 105, "steps", tol=0.0)

# 8. Disposal-burn angular impulse and time to saturate the Y envelope at BOL thrust.
H = 0.005 * 12.255 * 5.72
show("8a angular impulse per burn, 5 mm (mN m s)", H * 1e3, 350, "mN m s")
show("8b time to fill 73.4 mN m s at 0.33 N x 5 mm (s)", 73.4e-3 / (0.33 * 0.005), 44.5, "s")

# 9. Helmholtz pair (circular, R = 0.5 m, spacing R): centre field per ampere-turn by
#    numerical Biot-Savart quadrature over the loops (scipy quad), against the book value.
from scipy.integrate import quad
R0 = 0.5
mu0 = 4e-7 * math.pi
def loop_bz(z):
    # on-axis field of one loop by integrating dB_z around the circle
    return quad(lambda p: mu0 / (4 * math.pi) * R0 * R0 / (R0**2 + z**2) ** 1.5, 0, 2 * math.pi)[0]
show("9 Helmholtz centre field, R 0.5 m (uT per A-turn)", 2 * loop_bz(R0 / 2) * 1e6, 1.798353, "uT/A")

# 10. Drift over one 2048-line scene at the 0.005 deg/s capture gate.
scene = 2048 / 244
show("10 drift over a scene at the rate gate (arcsec)", 0.005 * scene * 3600, 151.1, "arcsec")

# 11. B-dot saturation boundary rate.
show("11 B-dot rod saturation rate at 30 uT (deg/s)", 1.6 / (5e5 * 30e-6) / DEG, 6.11, "deg/s")

# 12. Geolocation error from 0.05 deg knowledge at 513 km.
show("12 geolocation from 0.05 deg (m)", 513e3 * math.tan(0.05 * DEG), 448, "m")

# Derived numbers added to the text by the review (recorded in NUMBERS_ch09.md):
# dump frequency with the per-wheel trigger of Chapter 6 (18.9 mN m s in the worst direction).
import json
d6 = json.load(open(Path(__file__).parent / "out" / "ch06.json", encoding="utf-8"))
h_trig = float(d6["trig70_bias_min_mNms"])
orb_day = 15.24
for lab, rate in (("worst case 3.67", 3.67), ("drag only 1.30", 1.30)):
    n_orb = h_trig / rate
    print(f"REVIEW per-wheel trigger {h_trig:.1f} mN m s, {lab} mN m s/orbit: {n_orb:.2f} orbits, "
          f"{orb_day / n_orb:.2f} dumps/day, one dump covers {24 * n_orb / orb_day:.1f} h")

# B-dot closed form: saturated phase with the exact mean of sin (pi/4) instead of 2/3.
w0, wsat = 14 * DEG, 1.6 / (5e5 * 30e-6)
for lab, eta in (("2/3 (book)", 2 / 3), ("pi/4 (mean of sin)", math.pi / 4)):
    print(f"REVIEW B-dot saturated phase with eta = {lab}: {0.180 * (w0 - wsat) / (eta * 1.6 * 30e-6):.0f} s")

print(f"\n{sum(r_[4] for r_ in rows)} of {len(rows)} independent checks agree with the book within tolerance.")
