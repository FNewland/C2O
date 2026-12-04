#!/usr/bin/env python3
"""Figure 1.3 -- EOSAT-1 stowed, two orthogonal views with unit callouts. Data: sim/configs/eosat1/geometry.yaml (positions, boresights), eps.yaml (wings)."""
import sys
import logging
import warnings
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
VOL = REPO / "books" / "V1-assembly-integration-test"
OUT = VOL / "figures" / "out"
sys.path.append(str(REPO / "tools" / "c2o_core" / "src"))
sys.path.append(str(VOL / "analysis"))
warnings.filterwarnings("ignore")
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
from c2o_core.plotting import apply_style, save, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
apply_style()


def box(ax, x, y, w, h, txt, ec=None, fc="white", fs=8, lw=1.2, **kw):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02",
                                facecolor=fc, edgecolor=ec or COLORS["accent"], lw=lw))
    ax.text(x, y, txt, ha="center", va="center", fontsize=fs, **kw)


def arrow(ax, a, b, color=None, **kw):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color=color or COLORS["ink"], lw=1, **kw))
import yaml
from matplotlib.patches import Rectangle
geo = yaml.safe_load(open(REPO / "sim/configs/eosat1/geometry.yaml", encoding="utf-8"))
X, Y, Z = geo["bus"]["size_m"]
fig, axs = plt.subplots(1, 2, figsize=(10, 6.2), gridspec_kw=dict(width_ratios=[1, 1.6]))
# view A: looking along -X (Y horizontal, Z vertical); view B: looking along +Y (X horizontal, Z vertical)
views = [(axs[0], 1, 2, "View along body X (Y right, Z up)"), (axs[1], 0, 2, "View along body Y (X right, Z up)")]
items = []
for s in geo["star_trackers"]:
    items.append((s["id"].upper() + " star tracker", s["position_m"]))
for a in geo["antennas"]:
    items.append((a["id"].replace("_", " "), a["position_m"]))
items.append(("Imager aperture (-Z)", geo["payload"]["position_m"]))
for t in geo["thrusters"]:
    items.append(("Thruster (thrust +X)", t["position_m"]))
LABELS = {1: {"ST1 star tracker": (-0.2, 0.225), "ST2 star tracker": (0.2, 0.225),
              "Imager aperture (-Z)": (-0.15, -0.215), "sband patch nadir": (0.15, -0.215)},
          0: {"sband patch zenith": (-0.12, 0.215), "uhf dipole": (-0.12, 0.15), "Thruster (thrust +X)": (-0.12, 0.0),
              "ST2 star tracker": (0.12, 0.215), "Imager aperture (-Z)": (0.12, -0.15)}}
for ax, i, j, title in views:
    w = [X, Y, Z][i]; h = Z
    ax.add_patch(Rectangle((-w / 2, -h / 2), w, h, facecolor=COLORS["band"], edgecolor=COLORS["accent"], lw=1.5))
    if i == 1:  # stowed wings folded on +-Y faces: thin slabs
        for sgn in (1, -1):
            ax.add_patch(Rectangle((sgn * w / 2 - (0.012 if sgn > 0 else 0), -0.171), 0.012, 0.342,
                                   facecolor=COLORS["band_2"], edgecolor=COLORS["accent_2"], lw=1))
        ax.text(w / 2 + 0.02, 0.0, "wing +Y\n(stowed)", fontsize=7, color=COLORS["accent_2"])
        ax.text(-w / 2 - 0.02, 0.0, "wing -Y\n(stowed)", fontsize=7, color=COLORS["accent_2"], ha="right")
    for k, (name, p) in enumerate(items):
        ax.plot(p[i], p[j], "o", color=COLORS["accent_2"], ms=5)
        lab = LABELS[i].get(name)
        if lab:
            ax.annotate("ST1 and ST2 star trackers" if (i == 0 and "ST2" in name) else name, (p[i], p[j]), lab, fontsize=7, ha="left" if lab[0] > p[i] else "right",
                        va="center", arrowprops=dict(arrowstyle="-", color=COLORS["grey"], lw=0.6))
    ax.set_aspect("equal"); ax.set_xlim(-0.26, 0.26); ax.set_ylim(-0.24, 0.25)
    ax.set_title(title, fontsize=10); ax.set_xlabel(["X", "Y", "Z"][i] + " (m)"); ax.set_ylabel("Z (m)")
    ax.grid(False)
fig.text(0.1, 0.02, "Internal units (stack order not defined in geometry.yaml): OBC pair, EPS/PDU, battery,\n"
            "S-band transceivers, UHF beacon, 4 wheels, 3 rods, gyros, magnetometer, GPS, propulsion module, FPA cooler",
            fontsize=7, color=COLORS["grey"], va="bottom")
fig.suptitle(f"EOSAT-1 stowed: bus {X*1000:.0f} x {Y*1000:.0f} x {Z*1000:.0f} mm", fontsize=11)
save(fig, "fig_v1_01_3_eosat1_units", OUT, strict=False)
