#!/usr/bin/env python3
"""Figure 1.1 -- science traceability matrix for EOSAT-1 (table-figure).

Content is the STM of Chapter 1, Table 1.2 (objective -> measurement ->
instrument requirement -> mission requirement); numbers from
analysis/ch01_requirements.json and 00_baseline_check.json.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

r1 = json.load(open(VOL / "analysis" / "ch01_requirements.json"))
gsd = r1["gsd_m"]
cols = ["Science objective", "Measurement", "Instrument requirement", "Mission requirement"]
rows = [
    ["SO-1  Map current\nboundaries and fronts\nin shelf and coastal seas",
     "Spatial pattern of\nwater-leaving radiance\nand chlorophyll proxy",
     f"GSD ≤ 35 m (achieved {gsd:.1f} m)\nSwath ≥ 240 km\nMTF(Nyquist) ≥ 0.2",
     "SSO 513 km, LTAN ~10:00\nNadir imaging, FINE_POINT"],
    ["SO-2  Track chlorophyll\nand sediment change\nover days to weeks",
     "Radiance at 443, 560,\n665 nm; band ratios",
     "Bands 443/560/665 nm\nSNR(1 km) ≥ 1000 at Ltyp\nAbs. accuracy ≤ 5 %",
     "Mean equatorial revisit\n~9.4 d (nadir); repeat 25 d"],
    ["SO-3  Remove the\natmosphere and mask land",
     "Radiance at 865 nm\n(aerosol, land-sea)",
     "Band 865 nm\nSNR(1 km) ≥ 600 at Ltyp\nRegistration ≤ 0.2 px",
     "Solar elevation ≥ 10°\nSun-glint avoidance"],
    ["SO-4  Place products\non the map",
     "Pixel location on\nthe ground",
     "Geolocation ≤ 2 GSD (1σ)\nwithout ground control",
     "Attitude knowledge, orbit\nknowledge, time tagging"],
]
fig, ax = plt.subplots(figsize=(10.5, 6.2))
ax.set_axis_off()
ax.set_xlim(0, 4)
ax.set_ylim(0, len(rows) + 0.6)
fills = [cp.COLORS["band"], "#eef5ee", cp.COLORS["band_2"], "#f3eef7"]
for j, c in enumerate(cols):
    ax.text(j + 0.5, len(rows) + 0.3, c, ha="center", va="center", fontsize=10.5, fontweight="bold",
            color=cp.COLORS["accent"])
for i, rr in enumerate(rows):
    y = len(rows) - 1 - i
    for j, t in enumerate(rr):
        ax.add_patch(FancyBboxPatch((j + 0.04, y + 0.06), 0.92, 0.88, boxstyle="round,pad=0.0,rounding_size=0.04",
                                    facecolor=fills[j], edgecolor=cp.COLORS["grey_light"], linewidth=0.8))
        ax.text(j + 0.5, y + 0.5, t, ha="center", va="center", fontsize=8.6)
        if j < 3:
            ax.annotate("", xy=(j + 1.05, y + 0.5), xytext=(j + 0.95, y + 0.5),
                        arrowprops=dict(arrowstyle="-|>", color=cp.COLORS["grey"], lw=1.0))
cp.save(fig, "fig_P1_01_1_stm", VOL / "figures" / "out")
