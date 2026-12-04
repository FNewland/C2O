#!/usr/bin/env python3
"""Figure 13.2: functional-coverage closure of the BCH decoder test, five random seeds and
the analytic expectation. Data: analysis/ch13_coverage.json (ch13_coverage.py)."""
import json
import numpy as np
from _s7fig import plt, COLORS, SERIES, save, ANALYSIS
d = json.loads((ANALYSIS / "ch13_coverage.json").read_text())
step = d["curve_step"]; bins = d["bins"]
fig, ax = plt.subplots(figsize=(8, 4.4))
for i, (seed, c) in enumerate(d["curves"].items()):
    x = np.arange(1, len(c) * step + 1, step)
    ax.plot(x, 100 * np.array(c) / bins, color=COLORS["grey_light"], lw=1.0,
            label="random seeds (5)" if i == 0 else None)
e = d["expected_curve"]
x = np.arange(1, len(e) * step + 1, step)
ax.plot(x, 100 * np.array(e) / bins, color=COLORS["accent"], lw=2.0, label="expected, $\\sum_b 1-(1-p_b)^n$")
ax.axhline(95, color=COLORS["accent_2"], lw=0.9, ls="--")
ax.axvline(d["expected_tests_to_95pct"], color=COLORS["accent_2"], lw=0.9, ls="--")
ax.text(d["expected_tests_to_95pct"] + 40, 60, f"95 % after {d['expected_tests_to_95pct']} tests", fontsize=8, color=COLORS["accent_2"])
ax.axvline(d["directed_tests_to_close"], color=COLORS["accent_3"], lw=0.9, ls=":")
ax.text(d["directed_tests_to_close"] + 40, 30, f"{d['directed_tests_to_close']} directed tests close all bins", fontsize=8, color=COLORS["accent_3"])
ax.set_xlabel("tests run"); ax.set_ylabel("functional coverage (% of 129 bins)")
ax.set_xlim(0, 2500); ax.set_ylim(0, 102); ax.legend(loc="lower right", frameon=False)
save(fig, "fig_s7_13_2_coverage")
