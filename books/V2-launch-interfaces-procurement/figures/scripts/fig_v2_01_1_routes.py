#!/usr/bin/env python3
"""Fig 1.1 -- routes to orbit for a CubeSat as a decision tree (no data; boxes from a list)."""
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
from matplotlib.patches import FancyBboxPatch

nodes = {
    "root": (0.50, 0.92, "Spacecraft ready to fly\n(orbit, mass, date, hazards)"),
    "q1": (0.50, 0.74, "Does the ISS orbit\n(about 400 km, 51.6°) serve the mission?"),
    "iss": (0.15, 0.52, "ISS deployment\n(J-SSOD, NRCSD)\ncrewed-vehicle safety rules"),
    "q2": (0.62, 0.52, "Is a rideshare going to\nthe required orbit and date?"),
    "rs": (0.24, 0.28, "Rideshare on a large launcher\n(dispenser slot, broker or\nlauncher's own programme)"),
    "q3": (0.75, 0.28, "Can a kick stage or OTV\nclose the orbit gap?"),
    "otv": (0.52, 0.06, "Rideshare + orbital\ntransfer vehicle"),
    "ded": (0.84, 0.06, "Dedicated small launcher\n(whole vehicle, own orbit\nand date)"),
}
edges = [("root", "q1", ""), ("q1", "iss", "yes, and mass\nwithin deployer limit"), ("q1", "q2", "no"),
         ("q2", "rs", "yes"), ("q2", "q3", "no"), ("q3", "otv", "yes"), ("q3", "ded", "no")]
fig, ax = plt.subplots(figsize=(7.4, 5.2))
ax.set_axis_off(); ax.set_xlim(-0.01, 1.0); ax.set_ylim(-0.04, 1.0)
for k, (x, y, t) in nodes.items():
    q = k.startswith("q") or k == "root"
    w, h = (0.40, 0.10) if q else (0.28, 0.13)
    fc = C["band"] if q else "white"
    ec = C["a1"] if q else C["a2"]
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.008",
                                fc=fc, ec=ec, lw=1.2))
    ax.text(x, y, t, ha="center", va="center", fontsize=7.8, color=C["ink"])
for a, b, lab in edges:
    xa, ya, _ = nodes[a]; xb, yb, _ = nodes[b]
    ax.annotate("", xy=(xb, yb + 0.065), xytext=(xa, ya - 0.055),
                arrowprops=dict(arrowstyle="-|>", color=C["grey"], lw=1.0))
    if lab:
        ax.text((xa + xb) / 2 + 0.02, (ya + yb) / 2 + 0.02, lab, fontsize=7.5, color=C["grey"], ha="left", va="center")
ax.text(0.0, -0.035, "Blue boxes: decisions. Orange boxes: routes. EOSAT-1 (12.40 kg, 513 km SSO) leaves at 'no' on the first question.",
        fontsize=7.5, color=C["grey"])
save(fig, "fig_v2_01_1_routes")
