"""Ch12: PCA scores of countries on eight standardised indicators, marked by Ward archetype
(orrery.risk.assets.profiles). PC1 + PC2 explain under 60 %, so Orrery itself would not
display this map; it is drawn here to teach why. Aggregates from the author's live snapshot
of 13 Nov 2026 (ch12_live_aggregates.json). Deterministic."""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch12_pca.pdf"
D = json.loads((HERE / "ch12_live_aggregates.json").read_text())
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
P = D["pca"]
groups = sorted({p["group"] for p in P["points"]})
style = dict(zip(groups, [("#999999", "o"), ("#0072B2", "s"), ("#D55E00", "^"), ("#009E73", "D"), ("#CC79A7", "v")]))
fig, ax = plt.subplots(figsize=(6.0, 3.8))
for gname in groups:
    pts = [p for p in P["points"] if p["group"] == gname]
    col, mk = style[gname]
    ax.plot([p["x"] for p in pts], [p["y"] for p in pts], ls="none", marker=mk, ms=5, mfc="none", mec=col, mew=1.2,
            label=f"{gname} ({len(pts)})")
for p in P["points"]:
    if p["key"] in ("US", "CIS", "PRC", "UK", "FR", "JPN", "IND", "TBD", "GREC", "UKR"):
        ax.annotate(p["label"].replace(" (CIS)", ""), (p["x"], p["y"]), xytext=(4, 3), textcoords="offset points", fontsize=8)
e = P["explained"]
ax.set_xlabel(f"PC1 ({100 * e[0]:.0f} %): {P['axis_labels'][0]}")
ax.set_ylabel(f"PC2 ({100 * e[1]:.0f} %)")
ax.axhline(0, color="0.85", lw=0.6)
ax.axvline(0, color="0.85", lw=0.6)
ax.legend(frameon=False, fontsize=8, loc="upper right", title="Ward archetype", title_fontsize=8.5)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)