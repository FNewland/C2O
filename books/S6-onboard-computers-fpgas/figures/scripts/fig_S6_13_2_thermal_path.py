"""Figure 13.2: (left) thermal path from structure to the GR712RC junction as a resistor network;
(right) junction temperature against board temperature for three case-to-board designs, with the
derated limit and the EOSAT-1 temperature marks (analysis/results_ch13_junction.json)."""
from s6_ch12_14_style import apply, save, C, ANALYSIS, box
import matplotlib.pyplot as plt
import json
apply()
r = json.loads((ANALYSIS / "results_ch13_junction.json").read_text())
fig, (a0, a1) = plt.subplots(1, 2, figsize=(8.0, 3.4), gridspec_kw={"width_ratios": [1.15, 1.3], "wspace": 0.35})
a0.set_xlim(0, 5.2); a0.set_ylim(0, 6.2); a0.axis("off")
nodes = [("junction  $T_j$", 5.3), ("case  $T_c$", 3.9), ("board  $T_b$", 2.5), ("structure  $T_s$", 1.1)]
for t, y in nodes:
    box(a0, 0.9, y - 0.3, 2.2, 0.6, t, fc=C["band"])
labels = [r"$\theta_{jc}$ = 4 K/W (data sheet)", r"$\theta_{cb}$ = 3, 8 or 20 K/W (design)",
          r"$1/G$ = 1.67 K/W (tcs.yaml)"]
for (t, y0), (_, y1), lab in zip(nodes[:-1], nodes[1:], labels):
    a0.plot([2.0, 2.0], [y0 - 0.3, y1 + 0.3], color=C["ink"], lw=1.0)
    a0.add_patch(plt.Rectangle((1.9, (y0 + y1) / 2 - 0.2), 0.2, 0.4, fc="white", ec=C["ink"], lw=1.0))
    a0.text(2.25, (y0 + y1) / 2, lab, fontsize=6.5, va="center")
a0.annotate("P = 1.5 W", xy=(0.9, 5.3), xytext=(0.0, 5.9), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.7))
cols = {"strap_3": C["green"], "pad_vias_8": C["blue"], "leads_only_20": C["red"]}
labs = {"strap_3": r"$\theta_{cb}$ 3 K/W (strap)", "pad_vias_8": r"$\theta_{cb}$ 8 K/W (pad and vias)",
        "leads_only_20": r"$\theta_{cb}$ 20 K/W (leads only)"}
tb = [20 + i for i in range(0, 61)]
for k, cb in (("strap_3", 3), ("pad_vias_8", 8), ("leads_only_20", 20)):
    a1.plot(tb, [t + 1.5 * (4 + cb) for t in tb], color=cols[k], lw=1.3, label=labs[k])
a1.axhline(r["Tj_derated_limit_C"], color=C["ink"], ls="--", lw=0.9)
a1.text(36, r["Tj_derated_limit_C"] + 2.0, "derated limit 110 °C (ECSS, EEE-INST-002)", fontsize=6.5)
for name, t in (("predicted hot", 33), ("protoflight", 43), ("yellow", 60), ("FDIR", 65), ("red", 70)):
    a1.axvline(t, color=C["light"], lw=0.8, zorder=0)
    a1.text(t + 0.3, 41, name, rotation=90, fontsize=6, color=C["grey"], va="bottom")
a1.set_xlabel("board temperature (°C)"); a1.set_ylabel("junction temperature (°C)")
a1.set_xlim(20, 80); a1.set_ylim(40, 125); a1.legend(fontsize=6.5, loc="lower right")
save(fig, "fig_S6_13_2_thermal_path")
