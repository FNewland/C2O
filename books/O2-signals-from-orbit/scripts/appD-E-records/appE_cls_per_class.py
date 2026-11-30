"""appE_cls_per_class: RML24 per-class accuracy vs labelled SNR, satlink-rx statistical classifier (held-out rows,
analysis/rml24_v3/results/stage2_qam.json) against ResNet-18 (paper Fig. 14, digitised:
analysis/rml24_ws2/results/paper_digitised.json). Same data as rml24_ws2/scorecard_classify.py figure 2, redrawn as
7 x 3 small multiples at 3.4 in, shared axes, labels only on the outer panels."""
from _sr1 import *
import numpy as np
from matplotlib.lines import Line2D
ORDER = ["BPSK", "QPSK", "8PSK", "16QAM", "32QAM", "64QAM", "16APSK", "32APSK", "GMSK", "OQPSK", "FQPSK", "ARTM",
         "SOQPSK", "FM", "PM", "BPSK_FM", "BPSK_PM", "QPSK_FM", "QPSK_PM", "FSK_PM", "FQPSK_PM"]
st2 = J("analysis/rml24_v3/results/stage2_qam.json"); P = J("analysis/rml24_ws2/results/paper_digitised.json")
labs = np.array(P["snr"], float)
fig, axs = plt.subplots(3, 7, figsize=(W, 3.4), sharex=True, sharey=True)
for ax, m in zip(axs.flat, ORDER):
    ax.plot(labs, P["resnet18_per_class"][m], color=MAG, lw=0.9, ls=(0, (3, 1.5)))
    ax.plot(labs, st2["classes"][m]["acc"], color=TEAL, lw=1.0)
    ax.set_title(m.replace("_", " "), fontsize=7, pad=1.5, fontweight="normal")
    ax.set_ylim(0, 1.04); ax.set_xlim(-21, 21)
    ax.set_xticks([-10, 10]); ax.set_yticks([0, 0.5, 1])
    ax.tick_params(labelsize=7, length=2, pad=1)
for ax in axs[:, 0]:
    ax.set_yticklabels(["0", "0.5", "1"])
fig.supylabel("accuracy", fontsize=7.5, x=0.01)
XL = "labelled SNR (dB)"
fig.legend(handles=[Line2D([], [], color=TEAL, lw=1.2, label="satlink-rx statistical classifier (no neural net)"),
                    Line2D([], [], color=MAG, lw=1.1, ls=(0, (3, 1.5)), label="ResNet-18 (paper Fig. 14)")],
           loc="lower center", ncol=2, fontsize=7.2, bbox_to_anchor=(0.5, 0.0), columnspacing=1.2)
fig.tight_layout(rect=(0.02, 0.1, 1, 1), h_pad=0.5, w_pad=0.2)
fig.text(0.55, 0.075, XL, ha="center", fontsize=7.5)
save(fig, "appE_cls_per_class")
