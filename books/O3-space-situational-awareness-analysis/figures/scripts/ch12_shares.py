"""Ch12: share of catalogued objects in orbit, Shapley share of the collision rate (risk
caused, with avoidance) and share of debris-generating potential for the eight largest
countries by objects. Aggregates from the author's live snapshot of 13 Nov 2026
(ch12_live_aggregates.json). Deterministic."""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch12_shares.pdf"
D = json.loads((HERE / "ch12_live_aggregates.json").read_text())
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
rows = sorted(D["league"], key=lambda r: -r["objects_in_orbit"])[:8]
tot = D["total_objects_in_orbit"]
x = np.arange(len(rows))
w = 0.27
fig, ax = plt.subplots(figsize=(6.3, 3.4))
ax.bar(x - w, [100 * r["objects_in_orbit"] / tot for r in rows], w, color="#999999", label="objects in orbit")
ax.bar(x, [100 * (r["collision_rate_share"] or 0) for r in rows], w, color="#0072B2", label="collision rate (Shapley, with avoidance)")
ax.bar(x + w, [100 * (r["criticality_share"] or 0) for r in rows], w, color="#E69F00", hatch="////", edgecolor="white", lw=0,
       label="debris-generating potential")
ax.set_xticks(x)
ax.set_xticklabels([r["label"].replace(" (CIS)", "") for r in rows], fontsize=8.5, rotation=20, ha="right")
ax.set_ylabel("Share (%)")
ax.legend(frameon=False, fontsize=9)
ax.grid(True, axis="y", color="0.9", lw=0.5)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)