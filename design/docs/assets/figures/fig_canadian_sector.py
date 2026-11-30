"""Canadian space sector — illustrative map of categories of actors."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from oer_style import apply_style, COLORS, save

apply_style()
# Data units = inches; two columns of category boxes sized for the 4.42 in print
# column (items 8.5 pt, box titles 10 pt, title 11 pt at ~0.82 print scale).
W, HFIG = 5.3, 5.44
fig = plt.figure(figsize=(W, HFIG))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, HFIG)
ax.axis("off")
ax.text(W / 2, HFIG - 0.05, "The Canadian space sector — illustrative map of actors",
        ha="center", va="top", fontsize=11, fontweight="semibold")

BW, H, GAP = 2.56, 1.17, 0.1
XL, XR = 0.04, 0.04 + BW + GAP
ROWS = [HFIG - 0.42 - H - k * (H + GAP) for k in range(3)]   # end users below at y = 0.04
categories = [
    {"name": "Federal", "color": COLORS["accent"],
     "x": XL, "y": ROWS[0], "w": BW, "h": H,
     "items": ["Canadian Space Agency (CSA)", "ISED (spectrum licensing)",
               "Global Affairs Canada (GAC)",
               "GAC: RSSSA, export permits"]},
    {"name": "Industry primes", "color": COLORS["accent_2"],
     "x": XR, "y": ROWS[0], "w": BW, "h": H,
     "items": ["MDA Space · Telesat", "Magellan Aerospace", "ABB Canada"]},
    {"name": "New space", "color": COLORS["accent_3"],
     "x": XL, "y": ROWS[1], "w": BW, "h": H,
     "items": ["GHGSat (methane)", "Kepler Communications",
               "NorthStar (SSA)", "Mission Control · ExoFly"]},
    {"name": "Universities & labs", "color": COLORS["accent_4"],
     "x": XR, "y": ROWS[1], "w": BW, "h": H,
     "items": ["UTIAS · McGill · uOttawa", "Western · Calgary · UBC",
               "Concordia · Sherbrooke", "York · Laval · Dalhousie"]},
    {"name": "Funding", "color": COLORS["accent_5"],
     "x": XL, "y": ROWS[2], "w": BW, "h": H,
     "items": ["CSA STDP", "CSA FAST", "CSA CSEP",
               "NSERC / CFI · Provincial"]},
    {"name": "International ties", "color": COLORS["accent_6"],
     "x": XR, "y": ROWS[2], "w": BW, "h": H,
     "items": ["NASA Artemis · ISS", "ESA cooperation",
               "ITU · COPUOS", "Five Eyes (defence)"]},
    {"name": "End users", "color": COLORS["grey"],
     "x": XL, "y": 0.04, "w": 2 * BW + GAP, "h": H,
     "items": ["Climate / GHG monitoring · Arctic surveillance · Maritime traffic",
               "Remote-area connectivity (broadband / IoT)",
               "Defence ISR · Disaster response · Forestry & agriculture",
               "Indigenous community-led monitoring"]},
]

for cat in categories:
    box = FancyBboxPatch((cat["x"], cat["y"]), cat["w"], cat["h"],
                         boxstyle="round,pad=0.02", linewidth=0,
                         facecolor=cat["color"], alpha=0.16)
    ax.add_patch(box)
    ax.text(cat["x"] + 0.08, cat["y"] + cat["h"] - 0.16, cat["name"],
            fontsize=10, color=cat["color"], fontweight="bold", va="center")
    for j, item in enumerate(cat["items"]):
        ax.text(cat["x"] + 0.1, cat["y"] + cat["h"] - 0.39 - j * 0.19, "· " + item,
                fontsize=8.5, color=COLORS["ink"], va="center")

save(fig, Path(__file__).stem, pad=0.05)
