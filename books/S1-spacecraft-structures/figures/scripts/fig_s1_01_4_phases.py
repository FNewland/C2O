"""Fig 1.4 -- structural deliverables across ECSS phases and reviews (schematic)."""
from _style import C, plt, save

fig, ax = plt.subplots(figsize=(7.6, 3.6))
phases = [("A", 0, 2), ("B", 2, 5), ("C", 5, 8), ("D", 8, 12)]
for i, (p, a, b) in enumerate(phases):
    ax.barh(4.6, b - a, left=a, height=0.5, color=["#dfe7f0", "#c5d4e6", "#a9c0dc", "#8eacd1"][i], edgecolor="white")
    ax.text((a + b) / 2, 4.6, f"Phase {p}", ha="center", va="center", fontsize=8.5, weight="bold")
for name, x in (("PRR", 2), ("SRR", 3.3), ("PDR", 5), ("CDR", 8), ("QR", 10.6), ("AR", 12)):
    ax.plot([x, x], [0.2, 4.3], color="#888888", lw=0.7, ls=":")
    ax.text(x, 4.05, name, ha="center", fontsize=8, color=C[1], weight="bold")
rows = [
    (3.3, "Requirements and loads", [(0.2, 1.8, "Concept,\nmass estimate"), (2.2, 4.8, "Load cycle 1,\nfactor set, spec"), (5.2, 7.8, "Load cycle 2,\nupdated spec")]),
    (2.4, "Analysis", [(0.2, 1.8, "Hand sizing"), (2.2, 4.8, "Prelim. analyses, FEM v1"), (5.2, 7.8, "Detailed MoS, FEM v2"), (8.2, 11.8, "Correlated FEM, final MoS")]),
    (1.5, "Test", [(2.2, 4.8, "Model philosophy,\ntest plan"), (5.2, 7.8, "Test specification"), (8.2, 11.8, "Protoflight vibration, correlation")]),
    (0.6, "Close-out", [(5.2, 7.8, "Verification\nmatrix status"), (8.2, 11.8, "Verification close-out, data for O1")]),
]
for y, lab, items in rows:
    ax.text(-0.15, y, lab, ha="right", va="center", fontsize=8)
    for a, b, t in items:
        ax.barh(y, b - a, left=a, height=0.6, color="white", edgecolor=C[0], lw=0.9)
        ax.text((a + b) / 2, y, t, ha="center", va="center", fontsize=6.4)
ax.set_xlim(-2.2, 12.3); ax.set_ylim(0, 5.1); ax.axis("off")
save(fig, "fig_s1_01_4_phases")
