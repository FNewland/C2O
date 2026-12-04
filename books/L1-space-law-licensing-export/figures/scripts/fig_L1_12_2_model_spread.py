#!/usr/bin/env python3
"""Figure 12.2: the lifetime answer depends on the atmosphere model and the solar-activity
assumption. Natural decay from 513 km and the disposal orbit, by model.
Data: analysis/ch12_debris.json (D1, D5); NRLMSIS sustained-F10.7 values quoted from prop.yaml."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
for _p in list(Path(__file__).resolve().parents[4].glob("design/docs/assets/fonts/Montserrat-*.ttf")) + list(Path.home().glob(".fonts/Montserrat-*.ttf")):
    font_manager.fontManager.addfont(str(_p))

V = Path(__file__).resolve().parents[2]
d = json.loads((V / "analysis" / "ch12_debris.json").read_text())
d1, d5 = d["D1"], d["D5"]
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "font.size": 8.5, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
nat = [("CIRA-72 mean", d1["natural_mean_yr"]), ("CIRA-72 × 0.35", d1["natural_solmin_yr"]),
       ("SpaceCDF, strong cycle 26", d5["natural_from_EOO_strong_yr"]),
       ("SpaceCDF, nominal cycle 26", d5["natural_from_EOO_nominal_yr"]),
       ("SpaceCDF, weak cycle 26", d5["natural_from_EOO_weak_yr"]),
       ("NRLMSIS, F10.7 = 70 held (prop.yaml)", 33.0)]
dis = [("CIRA-72 mean", d1["disposal_mean_yr"]), ("CIRA-72 × 0.35", d1["disposal_solmin_yr"]),
       ("SpaceCDF nominal (estimate)", d5["est_disposal_orbit_from_EOO_nominal_yr"]),
       ("SpaceCDF weak (estimate)", d5["est_disposal_orbit_from_EOO_weak_yr"]),
       ("NRLMSIS, F10.7 = 70 held (prop.yaml)", 7.2)]
fig, axs = plt.subplots(2, 1, figsize=(6.2, 4.8), gridspec_kw={"height_ratios": [6, 5]})
for ax, data, title in ((axs[0], nat, "Natural decay from 513 km"), (axs[1], dis, "Disposal orbit 513 × 390 km")):
    labs = [x[0] for x in data][::-1]; vals = [x[1] for x in data][::-1]
    cols = ["#7f7f7f" if "held" in l else ("#c55a11" if v > 5 else "#1f4e79") for l, v in zip(labs, vals)]
    ax.barh(labs, vals, color=cols, height=0.6)
    for i, v in enumerate(vals):
        ax.text(v * 1.12, i, f"{v:.1f}", va="center", fontsize=7.5, bbox=dict(fc="white", ec="none", pad=0.6))
    ax.axvline(5, color="0.3", lw=0.9, ls="--")
    ax.set_xscale("log"); ax.set_xlim(0.8, 80)
    ax.set_title(title, fontsize=9, loc="left")
axs[1].set_xlabel("Years to re-entry (log scale); dashed line: 5-year limit")
fig.tight_layout()
out = V / "figures" / "out" / "fig_L1_12_2_model_spread.png"
fig.savefig(out, dpi=200)
print(out)
