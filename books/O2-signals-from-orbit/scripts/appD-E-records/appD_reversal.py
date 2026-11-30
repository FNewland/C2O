"""appD_reversal: the detector ROC reversal, flat AWGN vs the station's measured channel.
Data: analysis/blind_reception/matrix/merged.json ['det2_refit']['roc'] (the record behind
analysis/blind_reception/figures/mkfigs.py:fig8, i.e. fig8_reversal)."""
from _sr1 import *
import numpy as np
from matplotlib.lines import Line2D
D = J("analysis/blind_reception/matrix/merged.json")["det2_refit"]["roc"]
rad = D["references"]["rad_search"]
fig, axs = plt.subplots(1, 2, figsize=(W, 2.75), sharey=True)
def dB(v): return ("%+.2f" % v).replace("-", "−")
for key, letter, a in (("awgn", "(a) white Gaussian noise", axs[0]), ("measured", "(b) measured channel", axs[1])):
    R = D[key]; lv = np.array(R["levels"], float)
    a.plot([rad, rad], [-0.03, 1.04], color=GREEN, lw=0.9, ls=(0, (1.6, 1.4)))
    a.plot(lv, R["pd"]["ours"], "-o", color=TEAL, mfc="white", ms=2.8, mew=0.8, lw=1.1)
    a.plot(lv, R["pd"]["new"], ls=(0, (4, 1.5)), marker="s", color=MAG, mfc="white", ms=2.8, mew=0.8, lw=1.1)
    a.axhline(0.9, color=GREY, lw=0.5, ls=":")
    sp, nw = R["esn0_pd90_shipped"], R["esn0_pd90_det2"]
    for v, c in ((sp, TEAL), (nw, MAG)):
        a.plot([v, v], [0, 0.9], color=c, lw=0.7, ls=":")
    a.annotate("", xy=(nw, 0.9), xytext=(sp, 0.9), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=0.7,
               mutation_scale=6, shrinkA=0, shrinkB=0))
    word = "apparent gain" if R["gain_db"] > 0 else "loss"
    a.text(-9.0, 1.27, "Δ = %s dB, %s\n$P_d$ = 0.9 at %s and %s dB" % (dB(R["gain_db"]), word, dB(sp), dB(nw)),
           ha="left", va="top", fontsize=7.2, linespacing=1.25)
    a.set_xlim(-9.4, 9.2); a.set_ylim(-0.03, 1.3); a.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    a.set_xlabel("$E_s/N_0$ per symbol (dB)")
    a.set_title(letter, fontsize=7.5, loc="left", pad=2)
axs[0].set_ylabel("probability of detecting the burst")
fig.legend(handles=[
    Line2D([], [], color=TEAL, marker="o", mfc="white", ms=2.8, lw=1.1, label="shipped detector (multi-resolution)"),
    Line2D([], [], color=MAG, ls=(0, (4, 1.5)), marker="s", mfc="white", ms=2.8, lw=1.1, label="candidate (frame-integrating)"),
    Line2D([], [], color=GREEN, ls=(0, (1.6, 1.4)), lw=0.9, label="search-charged radiometer, $P_d$ = 0.9")],
    loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, fontsize=7.2, columnspacing=1.0, handlelength=2.2)
fig.tight_layout(rect=(0, 0.13, 1, 1), w_pad=0.6)
save(fig, "appD_reversal")
for k in ("awgn", "measured"):
    print(k, D[k]["esn0_pd90_shipped"], D[k]["esn0_pd90_det2"], D[k]["gain_db"])
