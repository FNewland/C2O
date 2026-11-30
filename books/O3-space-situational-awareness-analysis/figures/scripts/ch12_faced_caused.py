"""Ch12: risk faced (mean no-avoidance catastrophic-collision probability of active
satellites) against risk caused (Shapley share of the collision rate with avoidance) for
countries, log-log. Aggregates from the author's live snapshot of 13 Nov 2026
(ch12_live_aggregates.json). Deterministic."""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch12_faced_caused.pdf"
D = json.loads((HERE / "ch12_live_aggregates.json").read_text())
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
rows = [r for r in D["league"] if r["p_mean"] and r["collision_rate_share"] and r["collision_rate_share"] > 0]
fig, ax = plt.subplots(figsize=(6.0, 3.8))
sizes = [max(8, min(200, 4 * r["actives"] ** 0.5)) for r in rows]
ax.scatter([r["collision_rate_share"] * 100 for r in rows], [r["p_mean"] for r in rows], s=sizes,
           facecolors="none", edgecolors="#0072B2", linewidths=1.0)
for r in rows:
    if r["key"] in ("US", "CIS", "PRC", "UK", "FR", "JPN", "IND", "SWTZ", "UKR", "IT"):
        ax.annotate(r["label"].replace(" (CIS)", ""), (r["collision_rate_share"] * 100, r["p_mean"]),
                    xytext=(4, 3), textcoords="offset points", fontsize=8)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("Risk caused: Shapley share of the collision rate (%)")
ax.set_ylabel(r"Risk faced: mean $P_1$ per active satellite")
ax.grid(True, which="major", color="0.9", lw=0.5)
ax.text(0.98, 0.02, "marker area ~ number of active satellites", transform=ax.transAxes, ha="right",
        fontsize=8, color="0.35")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)