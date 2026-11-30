"""appE_dec_thresholds_vs_ideal: RML24 decode 50 % thresholds (labelled SNR) per class and rate, WS2 receiver (bars),
v3 (ticks) and the ideal coherent uncoded receiver (diamonds). Data: analysis/rml24_ws2/results/decode_summary.json,
same rows as rml24_ws2/figures_decode.py:thresholds; split into two panels (linear/CPM | FM, composites, 32-ary)."""
from _sr1 import *
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
S = J("analysis/rml24_ws2/results/decode_summary.json")
def rows_for(mods):
    rows = []
    for mod in mods:
        for r, d in S[mod]["per_rate"].items():
            n, o = d.get("ws2"), d.get("v3")
            if (n and n["snr50"] is not None) or (o and o["snr50"] is not None):
                rows.append(("%s %dk" % (mod.replace("_", " "), int(r) // 1000), o and o["snr50"], n and n["snr50"], d["ideal"]))
    return rows
groups = [rows_for(["BPSK", "QPSK", "GMSK", "OQPSK"]), rows_for(["FM", "QPSK_PM", "QPSK_FM", "32QAM", "32APSK"])]
fig, axs = plt.subplots(1, 2, figsize=(W, 3.4))
for ax, rows, (lo, hi) in zip(axs, groups, ((-7, 11), (-1, 21))):
    y = np.arange(len(rows))[::-1]
    for yi, (name, o, n, idl) in zip(y, rows):
        if n is not None:
            ax.barh(yi, n - lo, left=lo, height=0.58, color=TEAL)
        if o is not None:
            ax.plot(o, yi, marker="|", ms=7, mew=1.6, color=MAG, ls="")
        if idl is not None:
            ax.plot(idl, yi, marker="D", ms=3.4, color=INK, mec="white", mew=0.4, ls="")
    ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=7.2); ax.tick_params(axis="y", length=0)
    ax.set_xlim(lo, hi); ax.set_ylim(-0.6, len(rows) - 0.4); ax.grid(axis="y", visible=False)
fig.text(0.55, 0.115, "labelled SNR (dB) at which 50 % of frames decode (uncoded BER ≤ 5 %)", ha="center", fontsize=7.5)
fig.legend(handles=[Patch(color=TEAL, label="satlink-rx WS2"), Line2D([], [], marker="|", ms=7, mew=1.6, color=MAG, ls="", label="v3 (previous)"),
                    Line2D([], [], marker="D", ms=3.4, color=INK, ls="", label="ideal coherent receiver")],
           loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=3, fontsize=7.2, columnspacing=1.0, handletextpad=0.4)
fig.tight_layout(rect=(0, 0.13, 1, 1), w_pad=0.8)
save(fig, "appE_dec_thresholds_vs_ideal")
for rows in groups:
    for r in rows: print(r)
