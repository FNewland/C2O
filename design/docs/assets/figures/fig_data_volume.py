"""Daily downlink capacity by band vs payload data production — closure check."""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from oer_style import apply_style, COLORS, SERIES, save

apply_style()
fig, ax = plt.subplots(figsize=(4.9, 4.6))

# Capacity = rate × passes/day × pass duration (no protocol overhead)
configs = [
    ("UHF 9.6 kbit/s",     9_600),
    ("S-band 1 Mbit/s",    1_000_000),
    ("S-band 4 Mbit/s",    4_000_000),
    ("X-band 50 Mbit/s",   50_000_000),
    ("X-band 200 Mbit/s",  200_000_000),
]
n_pass, t_min = 4, 8
labels = [c[0] for c in configs]
volumes_GB = [R * n_pass * t_min * 60 / 8 / 1e9 for _, R in configs]

y = np.arange(len(labels))
ax.barh(y, volumes_GB, color=SERIES[:len(labels)], alpha=0.9, height=0.6, zorder=3)
for i, v in enumerate(volumes_GB):
    ax.text(v * 1.15, i, f"{v:.3g} GB/day", va="center", fontsize=9, clip_on=True, zorder=5,
            bbox=dict(boxstyle="square,pad=0.15", facecolor="white", edgecolor="none"))
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=9)
ax.set_xscale("log")
ax.set_xlabel("Daily downlink capacity (GB/day, log)")
ax.set_xlim(0.001, 1e4)
ax.set_ylim(-2.5, len(labels) - 0.4)
ax.grid(True, which="both", axis="x", alpha=0.3)
ax.grid(False, axis="y")
ax.set_title(f"Daily downlink capacity by band\n({n_pass} × {t_min}-min passes, single polar station)",
             fontsize=10.5)

# Payload production estimates (GB/day) — vertical lines, labelled inside the axes
sources = [
    ("HK only (5 MB)", 0.005),
    ("Imager, 1 band (0.5 GB)", 0.5),
    ("4-band imager (2.5 GB)", 2.5),
    ("SAR, compressed (30 GB)", 30),
    ("Hyperspectral (60 GB)", 60),
]
for k, (name, vol) in enumerate(sources):
    ax.axvline(vol, color=COLORS["accent_2"], lw=0.9, ls="--", zorder=2)
    # one label row per source so that neighbouring labels never collide;
    # the two right-most labels sit left of their lines
    ytxt = [-0.6, -1.0, -1.4, -1.8, -2.2][k]
    right = vol > 10
    ax.text(vol / 1.1 if right else vol * 1.1, ytxt, name, fontsize=8.5, color=COLORS["accent_2"],
            ha="right" if right else "left", va="center", clip_on=True, zorder=5,
            bbox=dict(boxstyle="square,pad=0.1", facecolor="white", edgecolor="none"))
ax.text(0.0011, -1.8, "payload\nproduction:", fontsize=8.5,
        color=COLORS["accent_2"], ha="left", va="center", style="italic", zorder=5,
        bbox=dict(boxstyle="square,pad=0.1", facecolor="white", edgecolor="none"))

save(fig, Path(__file__).stem)
