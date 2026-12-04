#!/usr/bin/env python3
"""Figure 14.1: field non-uniformity of a 1.15 m square Helmholtz pair in the
plane containing the coil axis, with the EOSAT-1 6U envelope drawn in its worst
orientation (data: analysis/ch14_helmholtz.py routines)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = HERE.parents[3]
sys.path.insert(0, str(REPO/"tools/c2o_core/src")); sys.path.insert(0, str(VOL/"analysis"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
import numpy as np
from ch14_helmholtz import pair_field

apply_style()
a = 1.15
x = np.linspace(-0.4, 0.4, 121); z = np.linspace(-0.4, 0.4, 121)
X, Z = np.meshgrid(x, z)
P = np.c_[X.ravel(), np.zeros(X.size), Z.ravel()]
B = pair_field(P, a, "square"); B0 = pair_field(np.zeros((1, 3)), a, "square")[0]
dev = 100*np.linalg.norm(B - B0, axis=1)/np.linalg.norm(B0)
fig, ax = plt.subplots(figsize=(5.4, 4.4))
lv = [0.1, 0.25, 0.5, 1.0, 2.0, 5.0]
cs = ax.contour(X, Z, dev.reshape(X.shape), levels=lv, colors=[COLORS["accent"]]*len(lv), linewidths=1.1)
ax.clabel(cs, fmt="%.2g %%", fontsize=7)
ax.contourf(X, Z, dev.reshape(X.shape), levels=[0, 1.0], colors=[COLORS["band"]])
for (w, h), lab, col in (((0.226, 0.366), "6U, long axis on coil axis", COLORS["accent_2"]),
                         ((0.366, 0.226), "6U, long axis across", COLORS["accent_3"])):
    ax.add_patch(plt.Rectangle((-w/2, -h/2), w, h, fill=False, ec=col, lw=1.4, label=lab))
ax.set_aspect("equal"); ax.set_xlabel("x, across the coil axis (m)"); ax.set_ylabel("z, along the coil axis (m)")
ax.legend(loc="upper right", fontsize=7.5)
fig.tight_layout()
out = VOL/"figures/out/fig_S4_14_1_helmholtz.png"; fig.savefig(out, dpi=200); print(out)
