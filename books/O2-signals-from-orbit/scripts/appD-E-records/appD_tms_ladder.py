"""appD_tms_ladder: the prior-knowledge ladder on T-MicroSat-2.
Left: legal AX.25 frames per rung (Sept, no Chase: analysis/three_passes/ladder/ladder.json; 4 Oct re-measure with
Chase 8, L0 and L3: analysis/ws1_realdata/scorecard.json station.tms.ours v1_L0 / v1_L3).
Right: FCS candidates and chance expectation candidates/65 536 (ladder.json)."""
from _sr1 import *
import numpy as np
L = J("analysis/three_passes/ladder/ladder.json")["rungs"]
S = J("analysis/ws1_realdata/scorecard.json")["station"]["tms"]["ours"]
rungs = ["L0", "L1", "L2", "L3"]; xl = ["L0\nblind", "L1\n+Doppler", "L2\n+rate", "L3\n+shape"]
sep = [L[r]["legal_ax25"] for r in rungs]; cand = [L[r]["candidates"] for r in rungs]
ch = [L[r]["chance_expect"] for r in rungs]
octv = {"L0": S["v1_L0"]["n_real"], "L3": S["v1_L3"]["n_real"]}
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.55), gridspec_kw=dict(width_ratios=[1.15, 1]))
x = np.arange(4); w = 0.38
a.bar(x - w / 2, sep, w, color=TEAL, label="Sept, no Chase")
a.bar([0 + w / 2, 3 + w / 2], [octv["L0"], octv["L3"]], w, color=MAG, hatch="////", edgecolor="white", lw=0, label="4 Oct, Chase 8")
for xi, v in zip(x, sep): a.text(xi - w / 2, v + 0.8, str(v), ha="center", fontsize=7.2)
for xi, v in ((0, octv["L0"]), (3, octv["L3"])): a.text(xi + w / 2, v + 0.8, str(v), ha="center", fontsize=7.2)
a.set_xticks(x); a.set_xticklabels(xl, fontsize=7.2); a.set_ylim(0, 52); a.set_ylabel("legal AX.25 frames")
a.legend(loc="upper center", fontsize=7, ncol=1, handlelength=1.2, borderaxespad=0.1)
a.grid(axis="x", visible=False)
b.semilogy(x, ch, "-o", color=ORANGE, ms=3.5, lw=1.2)
for xi, c, v in zip(x, cand, ch):
    b.text(xi, v * (1.6 if xi < 2 else 1.5), "{:,}\n{:.2f}".format(c, v).replace(",", " "), ha="center", va="bottom", fontsize=7, linespacing=1.1)
b.set_xticks(x); b.set_xticklabels(rungs, fontsize=7.5); b.set_xlim(-0.7, 3.45); b.set_ylim(0.1, 40)
b.set_ylabel("chance expectation of a false FCS pass", fontsize=7.5)
b.text(0.97, 0.97, "labels: FCS candidates,\nand candidates / 65 536", transform=b.transAxes, fontsize=7, color=GREY, ha="right", va="top")
fig.tight_layout(w_pad=0.8)
save(fig, "appD_tms_ladder")
print(sep, cand, [round(c, 2) for c in ch], octv, "drop x%.1f" % (cand[0] / cand[3]))
