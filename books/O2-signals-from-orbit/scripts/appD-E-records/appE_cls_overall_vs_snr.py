"""appE_cls_overall_vs_snr: RML24 overall accuracy vs labelled SNR. Paper networks digitised
(analysis/rml24_ws2/results/paper_digitised.json, Fig. 13 / Fig. 14) and the satlink-rx statistical classifier
(analysis/rml24_ws2/results/scorecard_classify.json: overall.ours with Wilson 95 % band)."""
from _sr1 import *
import numpy as np
P = J("analysis/rml24_ws2/results/paper_digitised.json"); S = J("analysis/rml24_ws2/results/scorecard_classify.json")
labs = np.array(P["snr"], float); o = S["overall"]
fig, ax = plt.subplots(figsize=(W, 3.35))
for k, v in P["overall"].items():
    if k != "ResNet-18":
        ax.plot(labs, v, color=LIGHT, lw=0.9)
ax.plot([], [], color=LIGHT, lw=0.9, label="paper: CNN-4, AlexNet, VGG-16, CGDNN, CLDNN (22 classes)")
ax.plot(labs, P["overall"]["ResNet-18"], color=MAG, lw=1.1, ls="--", label="paper: ResNet-18, 22 classes (Fig. 13)")
ax.plot(labs, o["resnet18_21cls_from_fig14"], color=MAG, lw=1.2, marker="o", ms=2.8, label="paper: ResNet-18, 21 public classes (Fig. 14)")
ci = np.array(o["ours_ci95_per_label"])
ax.fill_between(labs, ci[:, 0], ci[:, 1], color=TEAL, alpha=0.25, lw=0)
ax.plot(labs, o["ours"], color=TEAL, lw=1.3, marker="s", ms=2.8, label="satlink-rx statistical classifier (21 classes)")
ax.set_xlabel("labelled SNR (dB)"); ax.set_ylabel("classification accuracy"); ax.set_ylim(0, 1.02); ax.set_xlim(-21, 21)
fig.tight_layout(rect=(0, 0.25, 1, 1))
fig.legend(*ax.get_legend_handles_labels(), loc="lower left", bbox_to_anchor=(0.1, 0.0), fontsize=7.2, handlelength=2.0)
save(fig, "appE_cls_overall_vs_snr")
print("ours mean %.4f; ResNet-18 21cls fig15 %.4f; +18 dB ours %.3f resnet %.3f" % (o["ours_mean"], o["resnet18_21cls_mean_fig15"],
      o["ours"][19], o["resnet18_21cls_from_fig14"][19]))
