"""Figure 12.4: fault-injection campaign on the scrub engine -- uncorrectable words counted in
RTL simulation against the closed-form Poisson value and the exact-model Monte Carlo
(analysis/results_ch12.json)."""
from s6_ch12_14_style import apply, save, C, ANALYSIS
import matplotlib.pyplot as plt
import json, math
apply()
r = json.loads((ANALYSIS / "results_ch12.json").read_text())["scrub_campaign"]
labs = ["A", "B", "C"]
names = {"A": "A: m = 0.05\n(period 1 024 cycles)", "B": "B: m = 0.10\n(period doubled)",
         "C": "C: m = 0.10\n(upset rate doubled)"}
fig, ax = plt.subplots(figsize=(6.4, 3.0))
w = 0.26
for i, k in enumerate(labs):
    c = r[k]
    ax.bar(i - w, c["uncorrectable"], w, color=C["blue"], label="RTL simulation" if i == 0 else None)
    ax.errorbar(i - w, c["uncorrectable"], yerr=math.sqrt(c["uncorrectable"]), color=C["ink"], lw=0.8, capsize=2)
    ax.bar(i, c["expected_unc_mc"], w, color=C["green"], label="Monte Carlo, exact bit model" if i == 0 else None)
    ax.bar(i + w, c["expected_unc_closed_form"], w, color=C["light"], label="closed form, P(k ≥ 2)" if i == 0 else None)
ax.set_xticks(range(3)); ax.set_xticklabels([names[k] for k in labs], fontsize=7)
ax.set_ylabel("uncorrectable words in 10⁶ cycles")
ax.legend(fontsize=7, loc="upper left")
save(fig, "fig_S6_12_4_scrub_campaign")
