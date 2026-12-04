#!/usr/bin/env python3
"""Figure 14.1: fault -> error -> failure chain, with the EOSAT-1 example of WE14.1
(non-finite attitude error packed as 0.00 deg; analysis/ch14_saturation.json) and the barrier
that stops each step. Drawn from first principles."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10, 4.4)); ax.set_xlim(0, 10); ax.set_ylim(0, 4.6); ax.axis("off")
xs = [0.2, 2.7, 5.2, 7.7]
heads = ["Fault\n(defect in code or data)", "Error\n(wrong internal state)", "Failure of the unit\n(wrong output at its interface)", "Failure seen by the\nnext level (system, ground)"]
ex = ["packer maps a value it\ncannot convert to 0\n(tm_builder: except -> 0)",
      "a NaN for aocs.att_error\n(0x0217) reaches the packer;\nfield set to 0",
      "TM[3,25] SID 2 carries\natt_error = 0.00 deg",
      "operator and ground limit\ncheck see perfect pointing"]
bar = ["coding standard,\nreview, unit test", "reject non-finite input;\nmark field invalid", "plausibility check\nbefore packing", "independent cross-check\n(rates, star tracker flag)"]
for i, x in enumerate(xs):
    box(ax, x, 2.9, 2.1, 1.1, heads[i], fc=COLORS["band"], fs=7.6, weight="bold")
    box(ax, x, 1.5, 2.1, 1.1, ex[i], fc="white", fs=7.4)
    box(ax, x, 0.15, 2.1, 0.9, bar[i], fc=COLORS["band_2"], ec=COLORS["accent_2"], fs=7.4)
    if i < 3:
        arrow(ax, (x + 2.1, 3.45), (xs[i + 1], 3.45))
ax.text(0.2, 2.65, "EOSAT-1 example (WE14.1)", fontsize=8, color=COLORS["grey"])
ax.text(0.2, 1.17, "barrier that breaks the chain here", fontsize=8, color=COLORS["accent_2"])
save(fig, "fig_s7_14_1_chain")
