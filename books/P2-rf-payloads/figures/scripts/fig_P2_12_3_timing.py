"""Fig 12.2 -- timing (zebra) diagram for the ICEYE-class what-if SAR at 513 km:
PRF versus incidence angle, with transmit-blocked and nadir-echo regions, the
azimuth PRF floor and the 30 km swath at the selected PRF (ch12_sar.py)."""
from figstyle_ch09_12 import apply_style, save, load_json, C, GREY, INK
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np

apply_style()
d = load_json("ch12_sar.json"); tm = d["timing"]; r = d["results"]
Z = np.array(tm["Z"]); zp = np.array(tm["zp"]); zi = np.array(tm["zi"])
fig, ax = plt.subplots(figsize=(6.6, 3.8))
cmap = ListedColormap(["white", "#9fb3c8", "#e3a77a"])
ax.pcolormesh(zp / 1e3, zi, Z, cmap=cmap, vmin=0, vmax=2, shading="nearest")
ax.axvline(r["PRF_min_Hz"] / 1e3, color=C[2], lw=1.0, ls="--")
ax.text(r["PRF_min_Hz"] / 1e3 + 0.05, 47.5, "azimuth floor\n1.15 $B_D$", fontsize=7, color=C[2], va="top")
lo, hi = tm["inc_30km"]
ax.plot([tm["prf_sel"] / 1e3] * 2, [lo, hi], color=INK, lw=3)
ax.annotate(f"30 km swath at {tm['prf_sel']:.0f} Hz", (tm["prf_sel"] / 1e3, hi), xytext=(6.4, 38),
            fontsize=7.5, arrowprops=dict(arrowstyle="-", color=INK, lw=0.7))
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color="#9fb3c8", label="echo during transmission"),
                   Patch(color="#e3a77a", label="nadir echo")], fontsize=7, loc="lower right")
ax.set_xlabel("PRF (kHz)"); ax.set_ylabel("Incidence angle (deg)")
save(fig, "fig_P2_12_3_timing")
