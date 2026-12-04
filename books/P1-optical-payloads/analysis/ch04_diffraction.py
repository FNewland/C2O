#!/usr/bin/env python3
"""P1 Chapter 4 -- diffraction PSF/MTF, central obscuration and sampling (WE 4.2).

* Diffraction MTF of a clear circular pupil at the detector Nyquist frequency
  per band: closed form (2/pi)(acos x - x sqrt(1-x^2)), x = nu lambda N, and the
  numerical pupil autocorrelation from 00_baseline_check.json (H4).
* Annular pupil (obscuration ratio eps): MTF from the exact circle-overlap
  decomposition of the annulus autocorrelation, checked against a numerical
  grid autocorrelation and against the eps = 0 closed form.
* Sampling: Q = lambda N / p, optics cutoff vs detector Nyquist, the optics MTF
  at the sampling frequency 1/p (aliasing content), first Airy zero.
Run: python3 books/P1-optical-payloads/analysis/ch04_diffraction.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
base = json.load(open(HERE / "00_baseline_check.json", encoding="utf-8"))
P = 5.5e-6
N = 2.8
BANDS = [443, 560, 665, 865]
NYQ = 1 / (2 * P)
rows, R = [], {}


def row(name, value, unit, inputs="", check=""):
    rows.append((name, value, unit, inputs, check))


def mtf_clear(x):
    x = np.clip(np.asarray(x, dtype=float), 0, 1)
    return 2 / np.pi * (np.arccos(x) - x * np.sqrt(1 - x * x))


def overlap(r1, r2, d):
    """Area of intersection of two circles of radii r1, r2 with centre distance d."""
    if d >= r1 + r2:
        return 0.0
    if d <= abs(r1 - r2):
        return math.pi * min(r1, r2) ** 2
    a1 = r1 * r1 * math.acos((d * d + r1 * r1 - r2 * r2) / (2 * d * r1))
    a2 = r2 * r2 * math.acos((d * d + r2 * r2 - r1 * r1) / (2 * d * r2))
    a3 = 0.5 * math.sqrt((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))
    return a1 + a2 - a3


def mtf_annulus(x, eps):
    """x = nu/nu_c (0..1); pupil radius 1, shift d = 2x."""
    d = 2 * x
    if d == 0:
        return 1.0
    a = overlap(1, 1, d) - 2 * overlap(1, eps, d) + overlap(eps, eps, d)
    return a / (math.pi * (1 - eps * eps))


def mtf_annulus_grid(x, eps, n=1500):
    y, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r2 = xx * xx + y * y
    p = (r2 <= 1) & (r2 >= eps * eps)
    xs = xx - 2 * x
    r2s = xs * xs + y * y
    q = (r2s <= 1) & (r2s >= eps * eps)
    return float((p & q).sum() / p.sum())


for b in BANDS:
    lam = b * 1e-9
    x = NYQ * lam * N
    mc = float(mtf_clear(x))
    mn = base["H4"]["bands"][str(b)]["mtf_diffraction_numeric"]
    xs = (1 / P) * lam * N
    R[b] = dict(cutoff_cy_mm=1 / (lam * N) / 1e3, x_nyq=x, mtf_closed=mc, mtf_numeric=mn,
                Q=lam * N / P, airy_first_zero_um=1.22 * lam * N * 1e6,
                mtf_at_sampling=float(mtf_clear(xs)), cutoff_over_nyq=1 / (lam * N) / NYQ)
    row(f"{b} nm: cutoff 1/(lambda N)", f"{1/(lam*N)/1e3:.0f}", "cy/mm", "N 2.8", f"Nyquist {NYQ/1e3:.2f} cy/mm; ratio {1/(lam*N)/NYQ:.2f}")
    row(f"{b} nm: diffraction MTF at Nyquist closed / numeric", f"{mc:.4f} / {mn:.4f}", "", "H4", f"diff {abs(mc-mn):.1e}")
    row(f"{b} nm: Q = lambda N / p", f"{lam*N/P:.2f}", "", "", "")
    row(f"{b} nm: optics MTF at the sampling frequency 1/p", f"{float(mtf_clear(xs)):.3f}", "", "", "energy that can alias")
    row(f"{b} nm: first Airy dark ring radius 1.22 lambda N", f"{1.22*lam*N*1e6:.2f}", "um", "", "pixel half-width 2.75 um")

# Annulus checks and Problem 2 (eps = 0.3 at x = 0.5)
ann = {}
for eps in (0.0, 0.3, 0.4, 0.5):
    vals = {xx: mtf_annulus(xx, eps) for xx in (0.1, 0.25, 0.5, 0.75)}
    ann[eps] = vals
R["annulus"] = ann
m0 = mtf_annulus(0.5, 0.0)
m3 = mtf_annulus(0.5, 0.3)
m3g = mtf_annulus_grid(0.5, 0.3)
row("Annulus formula, eps 0 at x 0.5 vs clear closed form", f"{m0:.4f} / {float(mtf_clear(0.5)):.4f}", "", "", "identical")
row("P2: MTF at x = 0.5, eps = 0.3: overlap formula / grid", f"{m3:.4f} / {m3g:.4f}", "", "1500 x 1500 grid", f"clear {m0:.4f}; ratio {m3/m0:.3f}")
for eps in (0.3, 0.5):
    row(f"Annulus eps {eps}: MTF at x 0.1 / 0.25 / 0.75", f"{ann[eps][0.1]:.3f} / {ann[eps][0.25]:.3f} / {ann[eps][0.75]:.3f}", "",
        "", f"clear {float(mtf_clear(0.1)):.3f} / {float(mtf_clear(0.25)):.3f} / {float(mtf_clear(0.75)):.3f}")
# EOSAT-1 Nyquist with a hypothetical eps = 0.4 obscured design at 443 / 865
for b in (443, 865):
    x = NYQ * b * 1e-9 * N
    R[f"obsc04_{b}"] = mtf_annulus(x, 0.4)
    row(f"Obscured eps 0.4 at Nyquist, {b} nm", f"{mtf_annulus(x, 0.4):.3f}", "", "", f"clear {float(mtf_clear(x)):.3f}")

# Rayleigh resolution projected to the ground at 513 km (illustrative)
for b in (443, 865):
    th = 1.22 * b * 1e-9 / (0.0845 / N)
    R[f"rayleigh_ground_{b}"] = th * 513e3
    row(f"Rayleigh angle 1.22 lambda/D projected to ground, {b} nm", f"{th*513e3:.1f}", "m", "D 30.2 mm, 513 km", "vs GSD 33.39 m")

# Profiles for Figure 4.2: PSF (Airy) and MTF
from scipy.special import j1  # noqa: E402
rr = np.linspace(1e-9, 12e-6, 400)
psf = {}
for b in (443, 865):
    v = math.pi * rr / (b * 1e-9 * N)
    psf[b] = ((2 * j1(v) / v) ** 2).tolist()
R["psf_r_um"] = (rr * 1e6).tolist()
R["psf"] = psf
nu = np.linspace(0, 1 / (443e-9 * N), 400)
R["mtf_nu_cymm"] = (nu / 1e3).tolist()
R["mtf_curves"] = {b: mtf_clear(nu * b * 1e-9 * N).tolist() for b in BANDS}
R["mtf_det"] = np.abs(np.sinc(nu * P)).tolist()
# encircled energy within one pixel (square 5.5 um approximated by equal-area circle) -- numeric
for b in BANDS:
    rr2 = np.linspace(1e-9, 40e-6, 20000)
    v = math.pi * rr2 / (b * 1e-9 * N)
    I = (2 * j1(v) / v) ** 2
    cum = np.cumsum(I * rr2) / np.sum(I * rr2) * (1 - 0)  # truncated normalisation
    # closed-form encircled energy 1 - J0^2 - J1^2
    from scipy.special import j0  # noqa: E402
    req = P / math.sqrt(math.pi)
    vv = math.pi * req / (b * 1e-9 * N)
    ee = 1 - j0(vv) ** 2 - j1(vv) ** 2
    R[f"ee_equal_area_{b}"] = float(ee)
    row(f"{b} nm: encircled energy in a circle of the pixel's area", f"{ee:.3f}", "", "1 - J0^2 - J1^2", "")

# Maximum transverse ray error for 1 wave of each Seidel term at 665 nm, F/2.8: eps = 2 N lambda |grad W|max
lam665 = 0.665
for name, g in (("spherical W040 (max dW/drho = 4)", 4), ("coma W131 (max 3)", 3), ("astigmatism W222 (max 2)", 2),
                ("field curvature W220 (max 2)", 2), ("distortion W311 (1)", 1)):
    R[f"seidel_{name.split()[0]}_um"] = 2 * N * lam665 * g
    row(f"1 wave of {name}: max transverse error at 665 nm", f"{2*N*lam665*g:.2f}", "um", "eps = 2 N lambda dW/drho", "pixel 5.5 um")

# Problem 4.4 and Section 4.4.4: f-number for Q = 2
for b in (443, 665):
    nq = 2 * P / (b * 1e-9)
    R[f"N_Q2_{b}"] = nq
    row(f"N for Q = 2 at {b} nm; aperture; signal vs F/2.8", f"{nq:.1f} / {84.5/nq:.1f} mm / {(N/nq)**2:.4f}", "", "N = 2p/lambda", "")

with open(HERE / "ch04_diffraction.json", "w", encoding="utf-8") as f:
    json.dump(R, f, indent=2, default=float)
print("| Quantity | Value | Unit | Inputs | Check |")
print("|---|---|---|---|---|")
for r_ in rows:
    print("| " + " | ".join(str(x) for x in r_) + " |")
