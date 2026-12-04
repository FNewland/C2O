"""Figure 14.1: verification flow for the EOSAT-1 OBC, from board bring-up to acceptance and
handover, with the model used at each step (engineering model EM, protoflight model PFM; series
baseline: PFM plus an avionics EM, no separate QM)."""
from s6_ch12_14_style import apply, box, arrow, save, C
import matplotlib.pyplot as plt
apply()
fig, ax = plt.subplots(figsize=(7.4, 3.4)); ax.set_xlim(0, 10); ax.set_ylim(-0.2, 4.6); ax.axis("off")
row1 = [("Bare-board\ninspection,\nimpedance", "EM, PFM"), ("Power-up,\nrails, current,\nsequencing", "EM, PFM"),
        ("Boot, JTAG,\nmemory test,\nwatchdog", "EM, PFM"), ("Interfaces:\nCAN A/B,\nRS-422, PPS", "EM, PFM"),
        ("Functional test\nwith flight\nsoftware", "EM, PFM")]
row2 = [("HIL with the\nsimulator,\nfault injection", "EM"), ("Radiation:\nTID and SEE on\nCOTS lots", "piece parts"),
        ("Random vib.\n8.19 grms PF,\n60 s/axis", "PFM"), ("TVAC\n-22.6 to +43 °C\nPF range", "PFM"),
        ("EMC:\nconducted and\nradiated", "EM or PFM")]
xs = [0.1 + 2.0 * i for i in range(5)]
for (t, m), x in zip(row1, xs):
    box(ax, x, 2.7, 1.75, 1.2, t, fc=C["band"], fs=7)
    ax.text(x + 0.875, 2.55, m, ha="center", va="top", fontsize=6.3, color=C["grey"])
for (t, m), x in zip(row2, xs):
    box(ax, x, 0.7, 1.75, 1.2, t, fc="white", ec=C["blue"], fs=7)
    ax.text(x + 0.875, 0.55, m, ha="center", va="top", fontsize=6.3, color=C["grey"])
for x0, x1 in zip(xs[:-1], xs[1:]):
    arrow(ax, x0 + 1.75, 3.3, x1, 3.3)
    arrow(ax, x0 + 1.75, 1.3, x1, 1.3)
ax.text(0.1, 4.25, "Bring-up and functional verification (Section 14.2)", fontsize=8, fontweight="bold")
ax.text(0.1, 0.05, "Fault, radiation and environmental verification (Sections 14.3 to 14.5); then acceptance review and handover (14.6)",
        fontsize=7.5, color=C["blue"])
save(fig, "fig_S6_14_1_vflow")
