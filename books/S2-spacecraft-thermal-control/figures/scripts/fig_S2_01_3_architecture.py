#!/usr/bin/env python3
"""Figure 1.3: EOSAT-1 thermal architecture (schematic).

Left: the six body faces unfolded to scale (geometry.yaml 100 x 226 x 366 mm), shaded by
coating fraction from tcs.yaml (cells, Z-93 white, black aperture). Right: the internal
nodes, heaters and the isolated -Z imager island with their conductances (tcs.yaml).
Output: figures/out/fig_S2_01_3_architecture.png (200 dpi). CC BY 4.0.
"""
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle, FancyBboxPatch  # noqa: E402

apply_style()
tcs = yaml.safe_load(open(REPO / "sim/configs/eosat1/subsystems/tcs.yaml", encoding="utf-8"))
X, Y, Z = 100, 226, 366   # mm
surf = {s["node"]: s for s in tcs["network"]["surfaces"] if "normal" in s}
cols = {0.91: "#2b3a67", 0.17: "#f4f4f4", 0.90: "#111111"}

fig = plt.figure(figsize=(11, 5.6))
ax = fig.add_axes([0.02, 0.05, 0.50, 0.88])
# unfolded cross: -Y | -X | +Y | +X in a row (heights Z), +Z above -X, -Z below -X
layout = {"panel_my": (0, 0, X, Z, "-Y\nSun\nside"), "panel_mx": (X, 0, Y, Z, "-X (thruster)"),
          "panel_py": (X + Y, 0, X, Z, "+Y\nbattery\nwall,\nnever\nsunlit"), "panel_px": (2 * X + Y, 0, Y, Z, "+X (velocity)"),
          "panel_pz": (X, Z, Y, X, "+Z zenith"), "panel_mz": (X, -X, Y, X, "-Z nadir: imager radiator")}
for node, (x0, y0, w, h, lab) in layout.items():
    s = surf[node]
    y = y0
    for c in s["coatings"]:
        hh = h * c["fraction"]
        ax.add_patch(Rectangle((x0, y), w, hh, facecolor=cols[c["alpha"]], edgecolor="none"))
        y += hh
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor="none", edgecolor=COLORS["ink"], linewidth=1.0))
    a = sum(c["fraction"] * c["alpha"] for c in s["coatings"])
    e = sum(c["fraction"] * c["epsilon"] for c in s["coatings"])
    ax.text(x0 + w / 2, y0 + h / 2, f"{lab}\n{s['area_m2']:.4f} m\u00b2\n\u03b1 {a:.2f}  \u03b5 {e:.2f}",
            ha="center", va="center", fontsize=7, color="white" if node != "panel_mz" else COLORS["ink"],
            bbox=dict(facecolor=(0, 0, 0, 0.35) if node != "panel_mz" else (1, 1, 1, 0.7), edgecolor="none", pad=2))
ax.set_xlim(-10, 2 * X + 2 * Y + 10)
ax.set_ylim(-X - 10, Z + X + 10)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Body faces unfolded to scale (mm), coating shares from tcs.yaml", fontsize=10)
for k, (lab, c) in enumerate((("TJ cells \u03b1 0.91 \u03b5 0.85", cols[0.91]), ("Z-93 white \u03b1 0.17 \u03b5 0.92", cols[0.17]),
                             ("black aperture \u03b1 0.90 \u03b5 0.88", cols[0.90]))):
    ax.add_patch(Rectangle((2 * X + Y + 10, Z + 70 - 28 * k), 18, 18, facecolor=c, edgecolor=COLORS["ink"], lw=0.5))
    ax.text(2 * X + Y + 34, Z + 79 - 28 * k, lab, va="center", fontsize=7.5)

# right: node schematic
bx = fig.add_axes([0.54, 0.05, 0.45, 0.88])
bx.axis("off")
bx.set_xlim(0, 10)
bx.set_ylim(0, 10)
bx.set_title("Internal nodes, conductances (W/K) and heaters", fontsize=10)


def box(x, y, w, h, txt, fc=COLORS["band"], ec=COLORS["ink"]):
    bx.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", facecolor=fc, edgecolor=ec, lw=0.9))
    bx.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=7.5)


box(3.6, 4.4, 2.8, 1.4, "structure\n3.2 kg, 2867 J/K", fc="#dfe7ef")
box(0.2, 7.6, 2.4, 1.2, "OBC stack 315 J/K\nheater 4 W, -10/-5 \u00b0C", fc=COLORS["band_2"])
box(3.8, 8.0, 2.4, 1.2, "battery (BPX) 540 J/K\nheater 8 W, +5/+10 \u00b0C", fc=COLORS["band_2"])
box(7.4, 7.6, 2.4, 1.2, "+Y panel 171 J/K\n(never sunlit)")
box(0.2, 4.6, 2.4, 1.0, "AOCS 810 J/K")
box(0.2, 2.9, 2.4, 1.0, "TT&C 270 J/K")
box(7.4, 4.6, 2.4, 1.0, "propulsion 1830 J/K")
box(7.4, 2.9, 2.4, 1.0, "thruster 50 J/K\ncatbed 12 W")
box(3.4, 0.4, 3.2, 2.0, "imager island\npayload 990 J/K + -Z radiator 135 J/K\nFPA cooler 15 W -> frame", fc="#e7f2e7", ec=COLORS["accent_3"])
links = [((2.6, 8.2), (3.9, 5.6), "0.6"), ((5.0, 8.0), (5.0, 5.8), "0.05"), ((6.2, 8.6), (7.4, 8.2), "0.25"),
         ((7.4, 7.9), (6.4, 5.6), "1.0"), ((2.6, 5.1), (3.6, 5.1), "1.0"), ((2.6, 3.4), (3.7, 4.4), "0.8"),
         ((7.4, 5.1), (6.4, 5.1), "0.4"), ((8.6, 3.9), (8.6, 4.6), "0.042"), ((5.0, 2.4), (5.0, 4.4), "0.04 + 0.02")]
for (x1, y1), (x2, y2), lab in links:
    bx.plot([x1, x2], [y1, y2], color=COLORS["grey"], lw=1.2)
    bx.text((x1 + x2) / 2 + 0.12, (y1 + y2) / 2, lab, fontsize=7, color=COLORS["accent"])
bx.text(0.2, 1.5, "Panels to structure:\n\u00b1X 1.5, \u00b1Y 1.0, +Z 0.6,\n-Z 0.04 (isolated)\nWings: 0.05 hinges", fontsize=7.5)
out = VOL / "figures" / "out" / "fig_S2_01_3_architecture.png"
fig.savefig(out, dpi=200, bbox_inches="tight")
print(out)
