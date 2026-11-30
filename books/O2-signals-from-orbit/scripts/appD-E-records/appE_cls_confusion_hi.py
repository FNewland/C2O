"""appE_cls_confusion_hi: stage-1 confusion at labels >= 10 dB, held-out rows (analysis/rml24_ws2/results/
scorecard_classify.json classes[*].confusion_hi_stage1; same matrix as scorecard_classify.py figure 3).
Sequential map white -> series deep blue; cell values >= 0.02 printed."""
from _sr1 import *
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
ORDER = ["BPSK", "QPSK", "8PSK", "16QAM", "32QAM", "64QAM", "GMSK", "OQPSK", "FQPSK", "ARTM", "SOQPSK", "FM", "PM",
         "16APSK", "32APSK", "BPSK_FM", "BPSK_PM", "QPSK_FM", "QPSK_PM", "FSK_PM", "FQPSK_PM"]
S = J("analysis/rml24_ws2/results/scorecard_classify.json")
n = len(ORDER); C = np.zeros((n, n))
for i, m in enumerate(ORDER):
    for k, v in S["classes"][m]["confusion_hi_stage1"].items():
        C[i, ORDER.index(k)] = v
cmap = LinearSegmentedColormap.from_list("sb", ["#ffffff", "#c9d7e6", COLORS["accent"], "#0b1f33"])
fig, ax = plt.subplots(figsize=(W, 4.25))
im = ax.imshow(C, cmap=cmap, vmin=0, vmax=1)
for i in range(n):
    for j in range(n):
        if C[i, j] >= 0.02:
            ax.text(j, i, ("%.2f" % C[i, j]).replace("1.00", "1").lstrip("0"), ha="center", va="center", fontsize=7,
                    color="white" if C[i, j] > 0.55 else INK)
lab = [m.replace("_", " ") for m in ORDER]
ax.set_xticks(range(n)); ax.set_xticklabels(lab, rotation=90, fontsize=7)
ax.set_yticks(range(n)); ax.set_yticklabels(lab, fontsize=7)
ax.set_xlabel("predicted class"); ax.set_ylabel("true class"); ax.grid(False)
ax.tick_params(length=0)
fig.tight_layout(pad=0.2)
save(fig, "appE_cls_confusion_hi")
d = np.diag(C); print({m: round(v, 3) for m, v in zip(ORDER, d)})
print("32QAM->32APSK", C[4, ORDER.index("32APSK")], "32APSK->32QAM", C[ORDER.index("32APSK"), 4])
