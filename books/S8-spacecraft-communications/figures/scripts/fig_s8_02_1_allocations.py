#!/usr/bin/env python3
"""Figure 2.1: simplified ITU Radio Regulations Article 5 allocations around the EOSAT-1
channels (UHF 395-445 MHz; S-band uplink 2000-2130 MHz; S-band downlink 2160-2310 MHz),
with the configured channels and their occupied bandwidths. Redrawn from the Article 5
table (ITU-R Radio Regulations, 2024 edition); services listed are a simplification
(primary space services shown; terrestrial fixed/mobile co-allocations noted)."""
import sys
from pathlib import Path
import yaml
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

ttc = yaml.safe_load(open(REPO / "sim/configs/eosat1/subsystems/ttc.yaml"))
apply_style()
fig, axs = plt.subplots(4, 1, figsize=(8.6, 8.0), gridspec_kw={"height_ratios": [1, 1, 1, 1.1]})
panels = [
    (395, 445, [(400.15, 401, "400.15–401: space op. (s-E)", COLORS["accent"]),
                (401, 403, "401–403: space op. (s-E, 401–402), EESS (E-s)", COLORS["accent_6"]),
                (430, 440, "Amateur (radiolocation primary)", COLORS["grey_light"]),
                (435, 438, "Amateur-satellite (5.282)", COLORS["accent_3"])],
     [(ttc["beacon"]["dl_freq_mhz"], "UHF beacon 437.5 MHz")], "UHF"),
    (2000, 2130, [(2010, 2025, "Fixed, mobile", COLORS["grey_light"]),
                  (2025, 2110, "Space op. / EESS / SR (E-s)(s-s)  + fixed, mobile", COLORS["accent"]),
                  (2110, 2120, "SR deep space (E-s)", COLORS["accent_4"])],
     [(ttc["ul_freq_mhz"], "TC uplink 2025.0 MHz")], "S-band Earth-to-space"),
    (2160, 2310, [(2170, 2200, "Mobile-satellite (s-E)", COLORS["grey_light"]),
                  (2200, 2290, "Space op. / EESS / SR (s-E)(s-s)  + fixed, mobile", COLORS["accent_2"]),
                  (2290, 2300, "SR deep space (s-E)", COLORS["accent_4"])],
     [(ttc["dl_freq_mhz"], "TM downlink 2200.0 MHz")], "S-band space-to-Earth"),
]
for ax, (f0, f1, bands, chans, title) in zip(axs[:3], panels):
    for i, (a, b, lab, c) in enumerate(bands):
        y = 0.15 if "Amateur-sat" not in lab else 0.55
        h = 0.35 if "Amateur-sat" not in lab else 0.3
        ax.add_patch(plt.Rectangle((a, y), b - a, h, fc=c, ec="white", alpha=0.85))
        if lab.startswith("400.15"):
            ax.text(a, 0.78, lab, ha="left", va="bottom", fontsize=6.8)
        elif lab.startswith("401"):
            ax.text(a, 0.56, lab, ha="left", va="bottom", fontsize=6.8)
        else:
            ax.text((a + b) / 2, y + h + 0.04, lab, ha="center", va="bottom", fontsize=6.8)
    for f, lab in chans:
        ax.axvline(f, color=COLORS["ink"], lw=1.4)
        ax.text(f, 1.02, lab, ha="center", va="bottom", fontsize=7.5, weight="semibold")
    ax.set_xlim(f0, f1); ax.set_ylim(0, 1.25)
    ax.set_yticks([]); ax.grid(False)
    ax.spines["left"].set_visible(False)
    ax.set_title(title, fontsize=9, loc="left")
axs[2].set_xlabel("Frequency (MHz)")
# zoom on the downlink band edge with the HIGH-rung spectrum (raised cosine, alpha 0.35)
import numpy as np
ax = axs[3]
rs = 128000 * 255 / 223 * 1115 / 1107 / 2
f = np.linspace(-150e3, 150e3, 3001)
fa = np.abs(f); f1, f2 = 0.65 * rs / 2, 1.35 * rs / 2
p = np.where(fa <= f1, 1.0, np.where(fa <= f2, 0.5 * (1 + np.cos(np.pi / (0.35 * rs) * (fa - f1))), 0.0))
ax.fill_between(f / 1e3, p, color=COLORS["accent_2"], alpha=0.5, lw=0)
ax.axvspan(-150, 0, color=COLORS["grey_light"], alpha=0.5, lw=0)
ax.axvline(0, color=COLORS["ink"], lw=1.2)
ax.text(-145, 1.05, "2170–2200 MHz: mobile-satellite (s-E)", fontsize=7, va="bottom")
ax.text(5, 1.05, "2200–2290 MHz: space services (s-E)", fontsize=7, va="bottom")
ax.set_xlim(-150, 150); ax.set_ylim(0, 1.3); ax.set_yticks([])
ax.set_xlabel("Offset from 2200.000 MHz (kHz)")
ax.set_title("Zoom: HIGH-rung spectrum centred on 2200.0 MHz, the lower edge of the allocation", fontsize=9, loc="left")
ax.spines["left"].set_visible(False); ax.grid(False)
fig.tight_layout()
out = VOL / "figures" / "out" / "fig_s8_02_1_allocations.png"
fig.savefig(out, dpi=200, bbox_inches="tight")
print("wrote", out)
