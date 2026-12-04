#!/usr/bin/env python3
"""Figure 1.3 -- payload-to-platform requirement flow (block diagram).

Numbers from analysis/ch01_requirements.json, ch02_geometry.json and the
configs (eps.yaml, payload.yaml, aocs.yaml).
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
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.set_axis_off()
ax.set_xlim(0, 10)
ax.set_ylim(-0.1, 6.2)


def box(x, y, w, h, title, body, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", facecolor=fc,
                                edgecolor=cp.COLORS["grey"], lw=0.9))
    ax.text(x + w / 2, y + h - 0.22, title, ha="center", va="top", fontsize=9.5, fontweight="bold", color=cp.COLORS["ink"])
    ax.text(x + w / 2, y + h - 0.55, body, ha="center", va="top", fontsize=8.0)


box(3.6, 2.2, 2.8, 1.7, "Imager requirements",
    f"GSD {r1['gsd_m']:.1f} m, swath ≥ 240 km\n4 bands, SNR at Ltyp\nMTF(Nyquist) ≥ 0.2\ngeolocation ≤ 2 GSD", cp.COLORS["band_2"])
targets = [
    (0.2, 4.2, "AOCS (S4)", f"jitter ≤ {r1['jitter_urad']:.1f} µrad rms in 4.1 ms\nknowledge {r1['pointing_for_1gsd_deg']*3600:.1f} arcsec per GSD\nrate error < {r1['P5_rate_limit_deg_s']:.3f} deg/s"),
    (3.6, 4.6, "Orbit (S5)", "513 km (503-530 km)\nLTAN ~10:00, repeat 25 d\nGSD and line rate vary with h"),
    (7.0, 4.2, "Thermal (S2)", "FPA −15 °C, -1/+5 K band\nlens bulk stability\n(Ch. 4: ±8.6 K in Ti)"),
    (0.2, 0.2, "Power (S3)", f"imaging {r1['imaging_power_w']:.1f} W (cooler {r1['cooler_share']*100:.0f} %)\nstandby 2.4 W\nimaging duty ≤ 77 % of orbit"),
    (3.6, 0.0, "Data (S6, S8)", f"raw {r1['raw_rate_cfg_mbps']:.1f} Mbit/s, {r1['raw_MB_per_min']:.0f} MB/min\n20 GB store, 128 kbit/s HIGH\n10 min raw = {r1['dl_days_10min_raw']:.0f} days of contact"),
    (7.0, 0.2, "Structure (S1)", "imager-to-tracker alignment\nstability (15 arcsec budget)\nmount stiffness, first mode"),
]
for x, y, t, b in targets:
    box(x, y, 2.8, 1.45, t, b, cp.COLORS["band"])
    cx, cy = x + 1.4, y + (1.45 if y < 2 else 0)
    sx = 3.6 if cx < 3 else 6.4 if cx > 7 else 5.0
    sy = 3.9 if y > 2 else 2.2
    ax.annotate("", xy=(cx, cy), xytext=(sx, sy), arrowprops=dict(arrowstyle="-|>", color=cp.COLORS["accent"], lw=1.2,
                                                                   shrinkA=0, shrinkB=2))
cp.save(fig, "fig_P1_01_3_flowdown", VOL / "figures" / "out")
