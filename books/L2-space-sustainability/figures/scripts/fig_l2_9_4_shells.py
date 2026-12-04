#!/usr/bin/env python3
"""Fig 9.4 -- time EOSAT-1 spends in each 5 km altitude bin during natural decay from 513 km
and after the NOM-014 disposal burn (mean solar activity), against the catalogued density
bands taken from O3 Ch 5 (Orrery snapshot of 13 Nov 2026). Uses analysis/ch09_collision.py."""
import importlib.util
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("ch09", ROOT / "analysis" / "ch09_collision.py")
ch09 = importlib.util.module_from_spec(spec); spec.loader.exec_module(ch09)
OUT = ROOT / "figures" / "out" / "fig_l2_9_4_shells.png"
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "figure.facecolor": "white"})
_, wn, _, _, _, _ = ch09.exposure(ch09.H0, ch09.H0, 1.0)
_, wd, _, _, _, _ = ch09.exposure(ch09.H0, 390e3, 1.0)
h = ch09.EDGES[:-1] + 2.5
fig, ax = plt.subplots(figsize=(6.6, 3.6))
ax.axvspan(450, 500, color="#fdf0e6", zorder=0)
ax.text(475, 1.02, "dense shells\n(450-500 km)", ha="center", va="top", fontsize=7.5,
        transform=ax.get_xaxis_transform(), color="#c55a11")
ax.step(h, wn, where="mid", color="#1f4e79", lw=1.5, label="natural decay (4.95 yr)")
ax.step(h, wd, where="mid", color="#2e7d32", lw=1.5, label="after disposal burn (1.46 yr)")
ax.set_xlim(150, 540); ax.set_xlabel("altitude (km)"); ax.set_ylabel("years spent per 5 km bin")
ax2 = ax.twinx()
ax2.step(h, ch09.S_EDGES, where="mid", color="#6e6e6e", lw=1, ls="--", label="catalogued density")
ax2.set_yscale("log"); ax2.set_ylim(1e-8, 1e-6); ax2.set_ylabel("density (km⁻³)", color="#6e6e6e")
l1, b1 = ax.get_legend_handles_labels(); l2, b2 = ax2.get_legend_handles_labels()
ax.legend(l1 + l2, b1 + b2, frameon=False, fontsize=8, loc="upper left")
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
