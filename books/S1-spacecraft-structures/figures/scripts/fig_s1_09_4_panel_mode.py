"""Fig 9.4 -- first mode of the stowed wing panel (free FR-4 plate) on four corner points (E-06) and
on the twelve-point grid of Chapter 6, from the Ritz model of ch09_random_response (WE 9.2)."""
import sys
from pathlib import Path

import numpy as np
from _style import plt, save

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "analysis"))
from ch09_random_response import RitzPanel, grid_points  # noqa: E402

pa, pb, nu = 0.209, 0.342, 0.13
D = 20e9 * 1.6e-3**3 / (12 * (1 - nu**2))
rp = RitzPanel(pa, pb, D, nu, 0.535 / (pa * pb), N=14)
xs, ys = np.linspace(0, pa, 43), np.linspace(0, pb, 69)
Phi = np.array([[rp.phi(x, y) for x in xs] for y in ys])
fig, axs = plt.subplots(1, 2, figsize=(6.4, 4.4))
for ax, (nx, ny, title) in zip(axs, ((2, 2, "Four corner points (E-06)"), (3, 4, "Twelve points, 3 × 4 grid"))):
    pts = grid_points(pa, pb, nx, ny, 0.010)
    wn, V, Ph, K = rp.modes(pts, 1.0e8)
    w = Phi @ V[:, 0]
    w = w / np.abs(w).max()
    cs = ax.contourf(xs * 1e3, ys * 1e3, w, levels=np.linspace(-1, 1, 21), cmap="RdBu_r")
    ax.contour(xs * 1e3, ys * 1e3, w, levels=[0.0], colors="k", linewidths=0.6)
    for x, y in pts:
        ax.plot(x * 1e3, y * 1e3, "k^", ms=6)
    ax.set_aspect("equal")
    ax.set_title(f"{title}\n$f_1$ = {wn[0] / 2 / np.pi:.2f} Hz", fontsize=8.5)
    ax.set_xlabel("x from hinge edge (mm)")
    if nx == 2:
        ax.set_ylabel("y (mm)")
fig.colorbar(cs, ax=axs, shrink=0.7, label="Normalised displacement (–)")
save(fig, "fig_s1_09_4_panel_mode")
