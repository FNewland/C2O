#!/usr/bin/env python3
"""Figure 4.1 -- spot patterns of the five Seidel aberrations and defocus.

Transverse ray errors from the wave aberration W(rho, theta; h) (in waves):
eps = -2 N lambda grad_rho W, for an F/2.8 beam at 665 nm, each term with a
peak coefficient of 1 wave at full field (h = 1). Rays on a polar pupil grid.
Distortion (W311) moves the whole spot, shown as an offset of a compact spot.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402

N, lam = 2.8, 0.665
rho = np.sqrt(np.linspace(0.02, 1, 14))
th = np.linspace(0, 2 * np.pi, 48, endpoint=False)
R_, T_ = np.meshgrid(rho, th)
x, y = R_ * np.cos(T_), R_ * np.sin(T_)          # pupil coords; field along y
terms = {
    "Spherical  W040 rho^4": lambda x, y: (x * x + y * y) ** 2,
    "Coma  W131 rho^3 cos": lambda x, y: (x * x + y * y) * y,
    "Astigmatism  W222 rho^2 cos^2": lambda x, y: y * y,
    "Field curvature  W220 rho^2": lambda x, y: x * x + y * y,
    "Distortion  W311 rho cos": lambda x, y: y,
    "Defocus  W020 rho^2 (ref.)": lambda x, y: 0.5 * (x * x + y * y),
}
fig, axs = plt.subplots(2, 3, figsize=(9.5, 6.4))
h = 1e-5
for ax, (name, W) in zip(axs.ravel(), terms.items()):
    gx = (W(x + h, y) - W(x - h, y)) / (2 * h)
    gy = (W(x, y + h) - W(x, y - h)) / (2 * h)
    ex, ey = -2 * N * lam * gx, -2 * N * lam * gy
    ax.scatter(ex, ey, s=2, color=cp.COLORS["accent"])
    ax.set_aspect("equal")
    lim = 7.5
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_title(name.replace("rho", "ρ").replace("^4", "⁴").replace("^3", "³").replace("^2", "²").replace("cos²", "cos²θ").replace(" cos", " cosθ"), fontsize=8.5)
    ax.add_patch(plt.Rectangle((-2.75, -2.75), 5.5, 5.5, fill=False, ec=cp.COLORS["accent_2"], lw=0.8))
    ax.tick_params(labelsize=7)
for ax in axs[1]:
    ax.set_xlabel("x (µm)", fontsize=8)
for ax in axs[:, 0]:
    ax.set_ylabel("y (µm), field direction", fontsize=8)
fig.suptitle("1 wave of each term at 665 nm, F/2.8; square = one 5.5 µm pixel", fontsize=9.5)
fig.tight_layout()
cp.save(fig, "fig_P1_04_1_seidel_spots", VOL / "figures" / "out")
