#!/usr/bin/env python3
"""Fig 6.1 -- first four SSSS modes of the stowed wing panel from the finite-difference eigen-solve."""
import numpy as np
from scipy.sparse import diags, identity, kron
from scipy.sparse.linalg import eigsh
from _style_ch05_08 import plt, C, data, save

w = data("ch06_plates")["wing"]
a, b, D, rh = w["a"], w["b"], w["D"], w["rho_h"]
nx = 40; ny = int(round(nx * b / a))
hx, hy = a / (nx + 1), b / (ny + 1)
d2 = lambda m, h: diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(m, m)) / h ** 2
Lp = kron(identity(ny), d2(nx, hx)) + kron(d2(ny, hy), identity(nx))
lam, vec = eigsh((Lp @ Lp).tocsc(), k=4, sigma=0, which="LM")
order = np.argsort(lam); lam, vec = lam[order], vec[:, order]
f = np.sqrt(D / rh * lam) / (2 * np.pi)
fig, axs = plt.subplots(1, 4, figsize=(8.6, 3.4))
for i, ax in enumerate(axs):
    Z = vec[:, i].reshape(ny, nx)
    Z = Z / np.abs(Z).max()
    ax.contourf(np.linspace(0, a * 1e3, nx), np.linspace(0, b * 1e3, ny), Z, levels=np.linspace(-1, 1, 21), cmap="RdBu_r")
    ax.contour(np.linspace(0, a * 1e3, nx), np.linspace(0, b * 1e3, ny), Z, levels=[0], colors="k", linewidths=0.6)
    ax.set_aspect("equal"); ax.set_xticks([0, 209]); ax.set_yticks([0, 342] if i == 0 else [])
    ax.set_title(f"mode {i+1}: {f[i]:.1f} Hz", fontsize=8.5)
    for s in ax.spines.values():
        s.set_visible(True)
axs[0].set_ylabel("y (mm)")
fig.text(0.5, 0.02, "x (mm); panel 209 x 342 mm, FR-4 1.6 mm, 7.48 kg/m$^2$, all edges simply supported", ha="center", fontsize=8)
save(fig, "fig_s1_06_1_plate_modes")
