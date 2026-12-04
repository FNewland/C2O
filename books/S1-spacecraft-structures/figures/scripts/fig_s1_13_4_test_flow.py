#!/usr/bin/env python3
"""Fig 13.4 -- protoflight mechanical test flow for EOSAT-1 in a test pod (schematic)."""
from _s1_ch1214_style import plt, C, save
steps = [("Mass, CG,\nfit check", C["grey"]), ("Functional\ntest", C["grey"]), ("Fixture\nsurvey", C["a3"])]
axis = [("Survey\n0.25 g", C["a3"]), ("Random\n−12/−6/−3 dB", C["a1"]), ("Random\nfull, 1 min", C["a1"]), ("Survey\n0.25 g", C["a3"]),
        ("Compare\n5 % / 20 %", C["a2"])]
end = [("Deployment\ntest", C["a4"]), ("Functional\ntest", C["grey"]), ("Inspection,\ntorque check", C["grey"])]
fig, ax = plt.subplots(figsize=(7.0, 3.4)); ax.axis("off"); ax.set_xlim(0, 10.5); ax.set_ylim(0, 4)
def box(x, y, t, c, w=1.25, h=0.75):
    ax.add_patch(plt.Rectangle((x, y), w, h, fc="white", ec=c, lw=1.4)); ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=7)
for i, (t, c) in enumerate(steps):
    box(0.2 + i * 1.5, 3.0, t, c)
    if i: ax.annotate("", (0.2 + i * 1.5, 3.37), (0.2 + i * 1.5 - 0.25, 3.37), arrowprops=dict(arrowstyle="->", color=C["ink"]))
ax.add_patch(plt.Rectangle((0.05, 1.45), 9.2, 1.2, fill=False, ec=C["light"], ls="--"))
ax.text(0.15, 2.5, "repeat for X, Y, Z", fontsize=7, color=C["grey"])
for i, (t, c) in enumerate(axis):
    box(0.4 + i * 1.75, 1.6, t, c, w=1.45)
    if i: ax.annotate("", (0.4 + i * 1.75, 1.97), (0.4 + i * 1.75 - 0.3, 1.97), arrowprops=dict(arrowstyle="->", color=C["ink"]))
for i, (t, c) in enumerate(end):
    box(0.2 + i * 1.5, 0.2, t, c)
    if i: ax.annotate("", (0.2 + i * 1.5, 0.57), (0.2 + i * 1.5 - 0.25, 0.57), arrowprops=dict(arrowstyle="->", color=C["ink"]))
ax.annotate("", (1.0, 2.65), (3.6, 3.0), arrowprops=dict(arrowstyle="->", color=C["ink"]))
ax.annotate("", (0.8, 0.95), (8.0, 1.45), arrowprops=dict(arrowstyle="->", color=C["ink"]))
ax.text(5.5, 0.55, "anomaly → stop, NCR, review board (§13.9)", fontsize=7, color=C["a2"])
fig.tight_layout(); save(fig, "fig_s1_13_4_test_flow.png")
