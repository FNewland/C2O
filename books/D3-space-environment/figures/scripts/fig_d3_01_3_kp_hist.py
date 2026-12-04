"""Figure 1.3: distribution of the 3-hourly Kp index 1957-2025, percent of intervals per
Kp class, with NOAA G-scale levels. Data: GFZ Kp file (analysis/data/), via
analysis/ch01_activity_cases.out.json. Run: python3 figures/scripts/fig_d3_01_2_kp_hist.py"""
import json
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS

apply_style()
R = json.loads((ANALYSIS / "ch01_activity_cases.out.json").read_text())
pct = R["kp_pct_by_class"]
x = list(range(10)); y = [pct[str(i)] for i in x]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
cols = [C["blue"]] * 5 + [C["orange"]] * 5
ax.bar(x, y, color=cols, width=0.7)
ax.set_yscale("log")
ax.set_ylim(0.02, 60)
for i, v in zip(x, y):
    ax.text(i, v * 1.15, f"{v:.2g}", ha="center", fontsize=7.5)
for i, gl in zip(range(5, 10), ["G1", "G2", "G3", "G4", "G5"]):
    ax.text(i, 0.025, gl, ha="center", fontsize=7.5, color="white" if i < 9 else C["ink"])
ax.set_xticks(x)
ax.set_xlabel("Kp class (rounded: e.g. 5− , 5o, 5+ all count as 5)")
ax.set_ylabel("Share of 3-h intervals (%)")
ax.set_title(f"Kp 1957–2025, {R['kp_n_intervals']:,} intervals", fontsize=9)
save(fig, "fig_d3_01_3_kp_hist")
