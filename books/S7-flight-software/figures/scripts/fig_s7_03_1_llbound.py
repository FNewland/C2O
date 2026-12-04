#!/usr/bin/env python3
"""Figure 3.1: the rate-monotonic utilisation bound n(2^(1/n) - 1) against n, its limit ln 2, and the
E-3 task set (U = 0.29, n = 3) and its breakdown utilisation (harmonic periods). Closed form;
breakdown value from analysis/ch03_rta.json."""
import json, math
from _s7fig import plt, COLORS, save, ANALYSIS
r = json.load(open(ANALYSIS / "ch03_rta.json"))
n = list(range(1, 21)); b = [k * (2 ** (1 / k) - 1) for k in n]
fig, ax = plt.subplots(figsize=(7.5, 4.2))
ax.plot(n, b, marker="o", ms=4, label=r"$U_{LL}(n) = n(2^{1/n}-1)$")
ax.axhline(math.log(2), ls="--", color=COLORS["grey"], lw=1); ax.text(20.5, math.log(2) - 0.05, "ln 2 = 0.693", ha="right", fontsize=8)
ax.plot(3, r["U_total"], "s", color=COLORS["accent_2"], ms=8, label=f"EOSAT-1 E-3 set, U = {r['U_total']:.2f}")
ax.plot(3, r["breakdown_U"], "^", color=COLORS["accent_3"], ms=8, label=f"same set scaled to breakdown, U = {r['breakdown_U']:.2f} (harmonic periods)")
ax.set_xlabel("Number of periodic tasks n"); ax.set_ylabel("Utilisation"); ax.set_ylim(0, 1.08); ax.set_xlim(0.5, 21); ax.set_xticks([1, 3, 5, 10, 15, 20])
ax.legend(loc="lower left", fontsize=8)
save(fig, "fig_s7_03_1_llbound")
