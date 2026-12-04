#!/usr/bin/env python3
"""Fig 4.2 -- EOSAT-1 envelope (geometry.yaml) in an EXOpod Nova 6U and 6UXL rail slot, to scale
(rail lengths 340.5 / 365.9 mm, rail width 226.3 mm [EXONOVA Table 1]); stowed wing stack from S1 E-10."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
for f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#1f1f1f", "axes.labelcolor": "#1f1f1f", "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "axes.grid": False})
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a",
     "grey": "#6e6e6e", "lg": "#bdbdbd", "band": "#e8eef5", "band2": "#fdf0e6"}
def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")
import yaml
from matplotlib.patches import Rectangle
g = yaml.safe_load((REPO / "sim/configs/eosat1/geometry.yaml").read_text(encoding="utf-8"))
X, Y, Z = (1000 * s for s in g["bus"]["size_m"])
fig, axs = plt.subplots(1, 2, figsize=(7.4, 4.6), sharey=True)
for ax, (L, nm) in zip(axs, ((340.5, "EXOpod Nova 6U slot (rail 340.5 mm)"), (365.9, "EXOpod Nova 6UXL slot (rail 365.9 mm)"))):
    ax.add_patch(Rectangle((-226.3 / 2, 0), 226.3, L, fill=False, ec=C["a1"], lw=1.8, ls="--"))
    ax.add_patch(Rectangle((-Y / 2, 0), Y, Z, fc=C["band"], ec=C["ink"], lw=1.0, alpha=0.9))
    for s in (-1, 1):
        ax.add_patch(Rectangle((s * Y / 2 if s > 0 else -Y / 2 - 15, 0.5 * (Z - 342)), 15, 342, fc=C["band2"], ec=C["a2"], lw=0.8))
    over = Z - L
    if over > 0.5:
        ax.add_patch(Rectangle((-Y / 2, L), Y, over, fc=C["a2"], ec="none", alpha=0.6))
        ax.text(0, L + over / 2, f"{over:.1f} mm beyond the rail", ha="center", va="center", fontsize=7.6, color="white")
    else:
        ax.text(0, Z + 8, f"Z = {Z:.0f} mm vs {L} mm (within ±0.5 mm)", ha="center", fontsize=7.4)
    ax.set_title(nm, fontsize=8.6, loc="left")
    ax.set_aspect("equal"); ax.set_xlim(-165, 165); ax.set_ylim(-10, 395)
    ax.set_xlabel("EOSAT-1 Y (mm)")
axs[0].set_ylabel("EOSAT-1 Z, deployment axis (mm)")
axs[1].annotate("stowed wing\nstack (S1 E-10)", xy=(-120, 60), xytext=(-60, 30), fontsize=7, color=C["a2"], arrowprops=dict(arrowstyle="-", color=C["a2"], lw=0.7))
fig.text(0.02, -0.01, "Grey: EOSAT-1 body 226 × 366 mm (geometry.yaml). Dashed: rail envelope. Orange: stowed wing stacks, 15 mm outboard of the rail plane per S1 E-10.", fontsize=7, color=C["grey"])
save(fig, "fig_v2_04_2_envelope")
