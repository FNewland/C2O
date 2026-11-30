"""Ch09: storm Drag Stress Index DSI_storm(h) = rho(h, F, Ap) / rho(h, F, 4) from
orrery.risk.spaceweather.dsi for the Feb 2022 (Ap 32) and May 2024 (Ap 271) daily Ap,
with the NRLMSIS 2.1 reference ratios quoted in Orrery's method card sw.dsi_storm. Deterministic."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orrery.risk.spaceweather import dsi

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch09_dsi.pdf"
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
h = np.linspace(200, 1000, 200)
fig, ax = plt.subplots(figsize=(6.0, 3.4))
ax.plot(h, dsi.dsi_storm(h, 130.0, 32.0), color="#0072B2", lw=1.6, label=r"Orrery model, $A_p=32$ (4 Feb 2022)")
ax.plot(h, dsi.dsi_storm(h, 180.0, 271.0), color="#D55E00", lw=1.6, ls="--", label=r"Orrery model, $A_p=271$ (11 May 2024)")
ax.plot([400, 550], [2.79, 4.32], ls="none", marker="s", ms=7, mfc="white", mec="#D55E00", mew=1.5,
        label="NRLMSIS 2.1 daily mean, 11 May 2024")
ax.plot([210], [1.14], ls="none", marker="o", ms=7, mfc="white", mec="#0072B2", mew=1.5,
        label="NRLMSIS 2.1 daily mean, 4 Feb 2022")
ax.plot([210], [1.5], ls="none", marker="*", ms=10, color="#009E73", label="SpaceX: 'up to 50 %' more drag")
ax.axhline(1, color="0.5", lw=0.8)
ax.set_xlabel("Altitude (km)")
ax.set_ylabel(r"DSI$_{\mathrm{storm}}$ (density ratio to $A_p=4$)")
ax.set_ylim(0.8, 5.6)
ax.grid(True, color="0.9", lw=0.5)
ax.legend(frameon=False, fontsize=8.5, loc="center right")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)