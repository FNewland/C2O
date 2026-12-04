#!/usr/bin/env python3
"""Figure 1.2 - EOSAT-1 authorisations against the ECSS phases (data: analysis/ch01_authorisation_map.json).

Volume L1, CC BY 4.0. Drawn from first principles and the sources named in the caption;
nothing is copied from a source figure. Writes figures/out/fig_L1_01_2_phase_map.png at 200 dpi.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)

for _f in font_manager.findSystemFonts():
    if "Montserrat" in _f and "Italic" not in _f:
        font_manager.fontManager.addfont(_f)
_fam = "Montserrat" if any("Montserrat" in f.name for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({"font.family": _fam, "font.size": 9, "axes.edgecolor": "#444444",
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
INK, BLUE, ORANGE, GREEN, PURPLE, GREY, LIGHT, BAND, BAND2 = ("#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32",
                                                              "#6a1b9a", "#6e6e6e", "#bdbdbd", "#e8eef5", "#fdf0e6")


def box(ax, x, y, w, h, text, fc=BAND, ec=BLUE, fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold" if bold else "normal")


def arrow(ax, x1, y1, x2, y2, text=None, fs=7, color=GREY, off=(0.0, 0.0)):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0, shrinkA=2, shrinkB=2))
    if text:
        ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], text, fontsize=fs, color=GREY,
                ha="center", va="center", backgroundcolor="white")


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.06, facecolor="white")
    print("wrote", OUT / f"{name}.png")
import datetime as dt
import matplotlib.dates as mdates

d = json.loads((VOL / "analysis" / "ch01_authorisation_map.json").read_text(encoding="utf-8"))
P = lambda s: dt.date.fromisoformat(s)
fig, ax = plt.subplots(figsize=(7.4, 4.9))
rows = d["authorisations"]
order = ["A3", "A1", "A2", "B1", "B2", "A4", "A6", "A7", "A5", "A8", "A9", "A10", "A11", "A12"]
rows = sorted(rows, key=lambda r: order.index(r["id"]))
labels = {
    "A3": "ITU notification window opens (RR 11.25)", "A1": "ITU API, preferred latest (RR 9.1) [A]",
    "A2": "ISED application, latest after API [A]", "B1": "ITU filing via ISED, earliest [B]",
    "B2": "ISED application, latest (126 d) [B]", "A4": "RSSSA complete application (180 d)",
    "A6": "Export permits before shipment", "A7": "Payload data for FAA review",
    "A5": "ISED licence made operational (T-0 - 60 d)", "A8": "SSA service in force",
    "A9": "Registration data to CSA", "A10": "First ISED annual report",
    "A11": "Decommissioning notice (6 months)", "A12": "Final debris report (60 d)",
}
ph_cols = {"0/A": "#f2f2f2", "B": BAND, "C": "#dfe9d8", "D": BAND2, "E": "#efe3f3", "F": "#f2f2f2"}
for p in d["phases"]:
    a, b = P(p["start"]), P(p["end"])
    ax.axvspan(a, b, color=ph_cols[p["phase"]], lw=0, zorder=0)
    ax.text(a + (b - a) / 2, len(rows) + 0.35, f"Phase {p['phase']}", ha="center", fontsize=7.5, color=INK)
for k in ("PDR", "CDR", "AR", "T-0", "ELR"):
    x = P(d["reviews_D2_X07"][k])
    ax.axvline(x, color=GREY, lw=0.6, ls=":", zorder=1)
    ax.text(x, -0.9, k, ha="center", fontsize=6.5, color=GREY, rotation=0)
for i, r in enumerate(rows):
    y = len(rows) - 1 - i
    x = P(r["date"])
    c = ORANGE if "[B]" in labels[r["id"]] else (BLUE if r["id"] not in ("A9", "A10", "A11", "A12") else GREEN)
    ax.plot([x], [y], marker="D", ms=5, color=c, zorder=3)
    ha, dx = ("left", 25) if x < P("2027-06-01") else ("right", -25)
    ax.text(x + dt.timedelta(days=dx), y, f"{labels[r['id']]}  {r['date']}", va="center", ha=ha, fontsize=6.6, color=INK)
ax.set_ylim(-1.3, len(rows) + 0.8)
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.set_xlim(P("2023-01-01"), P("2030-06-30"))
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.tick_params(axis="x", labelsize=7.5)
save(fig, "fig_L1_01_2_phase_map")
