"""Power generation and stacked load profile across one orbit (illustrative)."""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from oer_style import apply_style, COLORS, save

apply_style()

T = 96
t = np.linspace(0, T, 960)
ecl_start, ecl_end = 30, 66
sun_in = (t < ecl_start) | (t > ecl_end)

P_bus_base = 6.0
P_comms_load = 8.0
P_payload_imaging = 14.0
P_thermal = 4.0
P_gen = 28.0

fig, axes = plt.subplots(2, 1, figsize=(6.0, 6.0), sharex=True,
                         gridspec_kw={"height_ratios": [1, 1.25]})
fig.subplots_adjust(hspace=0.32)

ax = axes[0]
ax.fill_between(t, 0, np.where(sun_in, P_gen, 0), color=COLORS["accent_5"], alpha=0.9,
                label="Solar-array generation", step=None)
ax.axvspan(ecl_start, ecl_end, color="#d9d9d9", alpha=0.6, lw=0, zorder=0)
ax.set_ylim(0, 32)
ax.set_xlim(0, T)
ax.set_ylabel("Generation (W)")
ax.set_title("Power generation across one orbit", fontsize=11)
ax.text((ecl_start + ecl_end) / 2, 16, "eclipse", ha="center", va="center",
        fontsize=9.5, color=COLORS["grey"], fontweight="bold")
for xc in (ecl_start / 2, (ecl_end + T) / 2):
    ax.text(xc, 14, "solar-array\ngeneration", ha="center", va="center", fontsize=9,
            color="white", fontweight="bold", linespacing=1.1)

ax = axes[1]
P_bus = np.full_like(t, P_bus_base)
P_th = np.where(~sun_in, P_thermal, P_thermal * 0.5)      # heaters work harder in eclipse
P_pay = np.where(((t > 12) & (t < 18)) | ((t > 72) & (t < 78)), P_payload_imaging, 0)  # sunlit only
P_co = np.where((t > 38) & (t < 46), P_comms_load, 1.5)   # pass falls in eclipse here

ax.stackplot(t, P_bus, P_th, P_pay, P_co,
             colors=[COLORS["grey"], COLORS["accent_3"], COLORS["accent_2"], COLORS["accent"]],
             labels=["Bus / OBC / AOCS", "Thermal heaters", "Payload imaging (sunlit only)",
                     "Comms downlink"], alpha=0.92)
ax.axvspan(ecl_start, ecl_end, color="#d9d9d9", alpha=0.4, lw=0, zorder=0)
ax.set_ylim(0, 32)
ax.set_xlabel("Time in orbit (min)")
ax.set_ylabel("Load (W)")
ax.set_title("Stacked load profile by subsystem (illustrative)", fontsize=11)
ax.text((ecl_start + ecl_end) / 2, 27, "eclipse", ha="center", va="center",
        fontsize=9.5, color=COLORS["grey"], fontweight="bold")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), fontsize=9, ncol=2,
          columnspacing=1.2, handlelength=1.5)

save(fig, Path(__file__).stem)
