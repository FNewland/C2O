"""Ch09: factor by which Orrery rescales 12.741621 B* to a physical B = Cd A/m
(orrery.state.drag.bstar_density_ratio) vs perigee altitude, near-circular orbit,
for the F10.7 under which the element set was fitted. Analytic; deterministic."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orrery.state import drag

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch09_bstar_ratio.pdf"
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
h = np.linspace(250, 900, 60)
fig, ax = plt.subplots(figsize=(6.0, 3.4))
for f, col, ls, mk in ((70, "#0072B2", "-", "o"), (150, "#000000", "--", "s"), (250, "#D55E00", ":", "^")):
    r = drag.bstar_density_ratio(drag.RE + h, 0.0005, 53.0, f)
    ax.semilogy(h, r, color=col, ls=ls, lw=1.6, marker=mk, markevery=8, ms=5,
                label=rf"element set fitted at $F_{{10.7}}={f}$")
ax.axhline(1, color="0.5", lw=0.8)
ax.set_xlabel("Altitude of a near-circular orbit (km)")
ax.set_ylabel(r"$B\,/\,(12.74\,B^{*})$")
ax.grid(True, which="major", color="0.9", lw=0.5)
ax.legend(frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)