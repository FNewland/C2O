"""appE_dec_improved_oqpsk_fm: two receiver fixes on held-out RML24 rows: OQPSK 5-symbol context MLSE and the FM
two-means slicer, WS2 (solid) against v3 (dashed) per symbol rate. Data: analysis/rml24_ws2/results/decode_summary.json
(per_rate[*].ws2/v3.curve), as rml24_ws2/figures_decode.py:improved."""
from _sr1 import *
import numpy as np
from matplotlib.lines import Line2D
S = J("analysis/rml24_ws2/results/decode_summary.json"); LAB = np.arange(-20, 21, 2)
cols = [TEAL, GREEN, PURPLE]; mk = ["o", "s", "^"]
fig, axs = plt.subplots(1, 2, figsize=(W, 2.75), sharey=True)
for ax, mod, ttl in zip(axs, ("OQPSK", "FM"), ("(a) OQPSK, sequence detector", "(b) FM, two-means slicer")):
    for (r, d), c, m in zip(S[mod]["per_rate"].items(), cols, mk):
        ax.plot(LAB, d["v3"]["curve"], color=c, ls=(0, (3, 1.5)), lw=0.9)
        ax.plot(LAB, d["ws2"]["curve"], color=c, lw=1.3, marker=m, ms=2.6)
    ax.set_title(ttl, fontsize=7.5, loc="left", pad=2)
    ax.set_xlim(-10, 20); ax.set_xticks([-5, 5, 15]); ax.set_ylim(0, 1.03); ax.set_xlabel("labelled SNR (dB)")
axs[0].set_ylabel("fraction decoded (BER ≤ 5 %)")
h = [Line2D([], [], color=c, marker=m, ms=2.6, lw=1.3, label="%d kBd" % k) for c, m, k in zip(cols, mk, (100, 250, 500))]
h.append(Line2D([], [], color=GREY, ls=(0, (3, 1.5)), lw=0.9, label="v3 (dashed)"))
fig.legend(handles=h, loc="lower center", ncol=4, fontsize=7.2, bbox_to_anchor=(0.5, 0.0), columnspacing=1.0)
fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=0.6)
save(fig, "appE_dec_improved_oqpsk_fm")
for mod in ("OQPSK", "FM"): print(mod, S[mod]["pooled"]["v3"]["snr50"], S[mod]["pooled"]["v3"]["snr90"], S[mod]["pooled"]["ws2"]["snr50"], S[mod]["pooled"]["ws2"]["snr90"])
