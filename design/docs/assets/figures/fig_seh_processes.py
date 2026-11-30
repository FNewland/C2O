"""NASA SEH 17 common technical processes — three tiers."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from oer_style import apply_style, COLORS, save

apply_style()
fig, ax = plt.subplots(figsize=(6.0, 4.6))
fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.9)
ax.set_xlim(0, 12)
ax.set_ylim(0.3, 9.9)
ax.axis("off")
ax.set_title("NASA SEH — 17 common technical processes\n(NPR 7123.1)", pad=6, fontsize=11)

tiers = [
    {"name": "System design", "color": COLORS["accent"], "y": (7.1, 9.8), "cols": 1,
     "items": ["1. Stakeholder Expectations Definition", "2. Technical Requirements Definition",
               "3. Logical Decomposition", "4. Design Solution Definition"]},
    {"name": "Product realisation", "color": COLORS["accent_3"], "y": (4.65, 6.85), "cols": 2,
     "items": ["5. Product Implementation", "6. Product Integration", "7. Product Verification",
               "8. Product Validation", "9. Product Transition"]},
    {"name": "Technical management", "color": COLORS["accent_2"], "y": (0.4, 4.4), "cols": 2,
     "items": ["10. Technical Planning", "11. Requirements Management", "12. Interface Management",
               "13. Technical Risk Management", "14. Configuration Management",
               "15. Technical Data Management", "16. Technical Assessment", "17. Decision Analysis"]},
]

dy = 0.5
top = 9.8
for tier in tiers:
    cols = tier["cols"]
    rows = -(-len(tier["items"]) // cols)
    y1 = top
    y0 = y1 - (0.95 + (rows - 1) * dy + 0.45)      # heading + item rows + bottom padding
    top = y0 - 0.22
    ax.add_patch(FancyBboxPatch((0.1, y0), 11.8, y1 - y0, boxstyle="round,pad=0.05",
                                linewidth=0, facecolor=tier["color"], alpha=0.16))
    ax.text(0.4, y1 - 0.36, tier["name"].upper(), fontsize=9.5, fontweight="bold",
            color=tier["color"], ha="left", va="center")
    col_w = (11.8 - 0.3) / cols
    for i, item in enumerate(tier["items"]):
        c, r = i % cols, i // cols
        ax.text(0.4 + c * col_w, y1 - 0.95 - r * dy, item, fontsize=9,
                color=COLORS["ink"], ha="left", va="center")
ax.set_ylim(top + 0.1, 9.95)

save(fig, Path(__file__).stem)
