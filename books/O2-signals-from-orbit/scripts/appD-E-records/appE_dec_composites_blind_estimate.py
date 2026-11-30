"""appE_dec_composites_blind_estimate: PM/FM composite classes, truth-free decode estimate (solid) against truth-scored
decoding (thin dotted with dots, same colour as its rate; 0 where no stored truth row overlaps the frame), per symbol rate.
Data: analysis/rml24_ws2/results/decode_summary.json (per_rate[*].blind_est.curve and .ws2.curve), as
rml24_ws2/figures_decode.py:blind. Redrawn 2 x 4 at 3.4 in with one shared legend (rates by position: lowest, middle,
highest; PM 100/250/500 kBd, the others 20/50/100 kBd)."""
from _sr1 import *
import numpy as np
from matplotlib.lines import Line2D
S = J("analysis/rml24_ws2/results/decode_summary.json"); LAB = np.arange(-20, 21, 2)
mods = ["PM", "BPSK_PM", "QPSK_PM", "FSK_PM", "BPSK_FM", "QPSK_FM", "FQPSK_PM"]
cols = [TEAL, GREEN, PURPLE]; ls = ["-", (0, (4, 1.5)), (0, (6, 1.5, 1.5, 1.5))]
fig, axs = plt.subplots(2, 4, figsize=(W, 3.4), sharex=True, sharey=True)
for ax, mod in zip(axs.flat, mods):
    rates = list(S[mod]["per_rate"].items())
    for (r, d), c, l in zip(rates, cols, ls):
        if "blind_est" in d:
            ax.plot(LAB, d["blind_est"]["curve"], color=c, lw=1.1, ls=l)
        if d.get("ws2"):
            ax.plot(LAB, d["ws2"]["curve"], color=c, lw=0.7, ls=":", marker="o", ms=1.6)
    kb = "/".join(str(int(r) // 1000) for r, _ in rates)
    ax.set_title("%s\n%s kBd" % (mod.replace("_", " "), kb), fontsize=7, pad=1.5, fontweight="normal", linespacing=1.1)
    ax.set_ylim(0, 1.03); ax.set_xlim(-21, 21); ax.set_xticks([-10, 0, 10]); ax.set_yticks([0, 0.5, 1])
    ax.tick_params(labelsize=7, length=2, pad=1)
for ax in axs[:, 0]: ax.set_yticklabels(["0", "0.5", "1"])
L = axs.flat[-1]; L.axis("off")
h = [Line2D([], [], color=c, ls=l, lw=1.1, label=n) for c, l, n in zip(cols, ls, ("lowest rate", "middle rate", "highest rate"))]
h += [Line2D([], [], color=GREY, ls=":", marker="o", ms=1.6, lw=0.7, label="truth-scored\n(same colour)")]
L.legend(handles=h, loc="center", fontsize=7, title="truth-free estimate:", title_fontsize=7, handlelength=2.0,
         borderaxespad=0)
fig.text(0.02, 0.55, "fraction decoded", rotation=90, va="center", fontsize=7.5)
fig.text(0.53, 0.015, "labelled SNR (dB)", ha="center", fontsize=7.5)
fig.tight_layout(rect=(0.03, 0.04, 1, 1), h_pad=0.6, w_pad=0.3)
save(fig, "appE_dec_composites_blind_estimate")
