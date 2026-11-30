"""Ch09: Orrery thermosphere density model (orrery.state.drag.density) vs altitude
for solar minimum / mean / maximum F10.7 and quiet / storm Ap. Analytic; deterministic."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orrery.state import drag

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch09_density.pdf"
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
h = np.linspace(150, 1000, 400)
fig, ax = plt.subplots(figsize=(6.0, 3.6))
cases = [(70, 4, "#0072B2", "-", r"$F_{10.7}=70$, $A_p=4$ (solar minimum)"),
         (150, 15, "#000000", "-", r"$F_{10.7}=150$, $A_p=15$ (table reference)"),
         (250, 4, "#D55E00", "-", r"$F_{10.7}=250$, $A_p=4$ (solar maximum)"),
         (150, 271, "#009E73", "--", r"$F_{10.7}=150$, $A_p=271$ (storm, May 2024 level)")]
for f, ap, col, ls, lab in cases:
    ax.semilogx(drag.density(h, f, ap), h, color=col, ls=ls, lw=1.6, label=lab)
ax.set_xlabel(r"Mass density $\rho$ (kg m$^{-3}$)")
ax.set_ylabel("Altitude (km)")
ax.grid(True, which="major", color="0.9", lw=0.5)
ax.legend(frameon=False, fontsize=9, loc="upper right")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)