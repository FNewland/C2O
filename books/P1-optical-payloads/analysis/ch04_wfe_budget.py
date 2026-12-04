#!/usr/bin/env python3
"""P1 Chapter 4 -- wavefront-error budget behind assumption A-01 (WE 4.1).

Method
  The OTF at normalised frequency x = nu lambda N is the overlap integral of
  the complex pupil function P = exp(i 2 pi W) with itself shifted by 2x pupil
  radii, divided by the pupil area.  W is a sum of Noll-normalised Zernike terms
  Z4..Z11 (defocus, astigmatism, coma, trefoil, spherical) whose coefficients
  are drawn at random and scaled to a given rms; for each rms the aberrated/
  diffraction MTF ratio at the detector Nyquist frequency is averaged over 120
  random mixes and over the two directions (x, y).  P and its shifted copy are
  evaluated analytically on a 360 x 360 grid, so the shift need not be an
  integer number of samples.
Results
  * sigma (waves and nm) at which the ratio falls to 0.75 (A-01) and to 0.5
    (Problem 1) in each band;
  * the RSS allocation design / fabrication / alignment / environment that
    holds the ratio at or above 0.75 in all bands, and its Strehl ratio by the
    Marechal approximation exp(-(2 pi sigma)^2) and by direct computation.
Independent checks: sigma = 0 reproduces the closed-form diffraction MTF to
grid accuracy; the computed Strehl of a pure-defocus wavefront agrees with the
Marechal value at small sigma.
Run: python3 books/P1-optical-payloads/analysis/ch04_wfe_budget.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
P = 5.5e-6
N = 2.8
NYQ = 1 / (2 * P)
BANDS = [443, 560, 665, 865]
NG = 360
rng = np.random.default_rng(4)


def zern(j, x, y):
    r = np.sqrt(x * x + y * y)
    t = np.arctan2(y, x)
    return {
        4: math.sqrt(3) * (2 * r ** 2 - 1),
        5: math.sqrt(6) * r ** 2 * np.sin(2 * t),
        6: math.sqrt(6) * r ** 2 * np.cos(2 * t),
        7: math.sqrt(8) * (3 * r ** 3 - 2 * r) * np.sin(t),
        8: math.sqrt(8) * (3 * r ** 3 - 2 * r) * np.cos(t),
        9: math.sqrt(8) * r ** 3 * np.sin(3 * t),
        10: math.sqrt(8) * r ** 3 * np.cos(3 * t),
        11: math.sqrt(5) * (6 * r ** 4 - 6 * r ** 2 + 1),
    }[j]


g = np.linspace(-1, 1, NG)
X, Y = np.meshgrid(g, g)
IN = X * X + Y * Y <= 1.0


def W_of(coeffs, x, y):
    w = np.zeros_like(x)
    for j, c in coeffs.items():
        w = w + c * zern(j, x, y)
    return w


def mtf_ratio(coeffs, xn, direction="x"):
    """|OTF| of the aberrated pupil / diffraction OTF at normalised frequency xn."""
    s = 2 * xn
    if direction == "x":
        xs, ys = X - s, Y
    else:
        xs, ys = X, Y - s
    inside = IN & (xs * xs + ys * ys <= 1.0)
    w1 = W_of(coeffs, X[inside], Y[inside])
    w2 = W_of(coeffs, xs[inside], ys[inside])
    otf = np.abs(np.sum(np.exp(1j * 2 * math.pi * (w1 - w2)))) / IN.sum()
    diff = inside.sum() / IN.sum()
    return otf / diff, diff


def random_mix(sigma):
    c = rng.normal(size=8)
    c = c / np.sqrt(np.sum(c * c)) * sigma          # Noll-normalised: rms = sqrt(sum c^2)
    return {j: float(v) for j, v in zip(range(4, 12), c)}


MIXES = [random_mix(1.0) for _ in range(120)]       # unit-rms mixes, scaled below
CM = np.array([[m[j] for j in range(4, 12)] for m in MIXES])   # (n_mix, 8)
_CACHE = {}


def _zdiff(xn, direction):
    key = (round(xn, 12), direction)
    if key not in _CACHE:
        s = 2 * xn
        xs, ys = (X - s, Y) if direction == "x" else (X, Y - s)
        inside = IN & (xs * xs + ys * ys <= 1.0)
        Z1 = np.array([zern(j, X[inside], Y[inside]) for j in range(4, 12)])
        Z2 = np.array([zern(j, xs[inside], ys[inside]) for j in range(4, 12)])
        _CACHE[key] = (Z1 - Z2, inside.sum())
    return _CACHE[key]


def mean_ratio(sigma_waves, xn):
    vals = 0.0
    for direction in ("x", "y"):
        dZ, n_in = _zdiff(xn, direction)
        ph = np.exp(1j * 2 * math.pi * sigma_waves * (CM @ dZ))
        vals = vals + np.abs(ph.sum(axis=1)) / n_in / 2
    return float(np.mean(vals)), float(np.min(vals))


def solve_sigma(target, xn, lo=0.0, hi=0.4):
    for _ in range(22):
        mid = 0.5 * (lo + hi)
        if mean_ratio(mid, xn)[0] > target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


R = {"bands": {}}
rows = []
# check sigma = 0
for b in BANDS:
    xn = NYQ * b * 1e-9 * N
    _, diff = mtf_ratio({4: 0.0}, xn)
    closed = 2 / math.pi * (math.acos(xn) - xn * math.sqrt(1 - xn * xn))
    s75 = solve_sigma(0.75, xn)
    s50 = solve_sigma(0.50, xn)
    R["bands"][b] = dict(x_nyq=xn, grid_diffraction=diff, closed=closed,
                         sigma75_waves=s75, sigma75_nm=s75 * b, sigma50_waves=s50, sigma50_nm=s50 * b,
                         strehl75_marechal=math.exp(-(2 * math.pi * s75) ** 2))
    rows.append((b, xn, diff, closed, s75, s75 * b, s50, s50 * b, math.exp(-(2 * math.pi * s75) ** 2)))

# allocation (nm rms) -- design residual, fabrication, alignment, environment
ALLOC = {"Design residual (field average)": 30.0, "Fabrication (surface figure, index, centring)": 35.0,
         "Assembly and alignment": 30.0, "Environment (launch shift, thermal, gravity release)": 25.0}
tot = math.sqrt(sum(v * v for v in ALLOC.values()))
R["allocation_nm"] = ALLOC
R["allocation_total_nm"] = tot
R["allocation_check"] = {}
for b in BANDS:
    xn = NYQ * b * 1e-9 * N
    mr, mn = mean_ratio(tot / b, xn)
    s_m = math.exp(-(2 * math.pi * tot / b) ** 2)
    R["allocation_check"][b] = dict(sigma_waves=tot / b, mean_ratio=mr, worst_ratio=mn, strehl_marechal=s_m)
# Strehl check: direct |mean exp(i2piW)|^2 for pure defocus vs Marechal
sig = 0.05
w = zern(4, X[IN], Y[IN]) * sig
strehl_direct = float(np.abs(np.mean(np.exp(1j * 2 * math.pi * w))) ** 2)
R["strehl_check"] = dict(sigma=sig, direct=strehl_direct, marechal=math.exp(-(2 * math.pi * sig) ** 2))

with open(HERE / "ch04_wfe_budget.json", "w", encoding="utf-8") as f:
    json.dump(R, f, indent=2, default=float)
print("| Band (nm) | x = nu/nu_c at Nyquist | grid diffraction MTF | closed form | sigma for ratio 0.75 (waves) | (nm) | sigma for ratio 0.5 (waves) | (nm) | Strehl at sigma_0.75 (Marechal) |")
print("|---|---|---|---|---|---|---|---|---|")
for r_ in rows:
    print("| " + " | ".join(f"{v:.4g}" if isinstance(v, float) else str(v) for v in r_) + " |")
print()
print("| Allocation term | nm rms |")
print("|---|---|")
for k, v in ALLOC.items():
    print(f"| {k} | {v:.0f} |")
print(f"| RSS total | {tot:.1f} |")
print()
for b, d in R["allocation_check"].items():
    print(f"allocation at {b} nm: sigma {d['sigma_waves']:.4f} waves, mean ratio {d['mean_ratio']:.3f}, worst of 120 mixes {d['worst_ratio']:.3f}, Strehl (Marechal) {d['strehl_marechal']:.3f}")
print(f"Strehl check (defocus, 0.05 waves rms): direct {strehl_direct:.4f}, Marechal {R['strehl_check']['marechal']:.4f}")
