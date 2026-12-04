"""Fig 2.3 -- noise-temperature build-up of the EOSAT-1/AIS front end (WE2.1):
SAW after the LNA (E3 baseline) versus SAW ahead of the LNA."""
import matplotlib.pyplot as plt
import numpy as np

import p2style as S

S.apply()
cs = S.load_module("ch02_cascade")
cases = [("SAW after LNA\n(E3 baseline)", cs.R["baseline_cable_lna_saw_rfic"]),
         ("SAW before LNA", cs.R["saw_first_cable_saw_lna_rfic"])]
colors = {"antenna": S.COL["grey_l"], "loss 0.3 dB": S.COL["gold"], "LNA": S.COL["blue"],
          "loss 2.0 dB": S.COL["orange"], "AD9361": S.COL["purple"]}
names = {"antenna": "antenna (Earth, 290 K)", "loss 0.3 dB": "cable 0.3 dB", "LNA": "LNA (NF 0.75 dB)",
         "loss 2.0 dB": "SAW filter 2 dB", "AD9361": "AD9361 (NF 2 dB)"}
fig, ax = plt.subplots(figsize=(7.0, 3.4))
for k, (lab, r) in enumerate(cases):
    left = 0.0
    parts = [("antenna", 290.0)] + list(r["contrib_k"].items())
    for n, v in parts:
        ax.barh(k, v, left=left, color=colors[n], edgecolor="white", label=names[n] if k == 0 else None)
        if v > 15:
            ax.text(left + v / 2, k, f"{v:.0f}", ha="center", va="center", fontsize=7.8,
                    color="white" if n in ("LNA", "AD9361", "loss 2.0 dB") else S.COL["ink"])
        left += v
    ax.text(left + 8, k, f"T_sys = {r['t_sys_k']:.0f} K\nNF = {r['nf_cascade_db']:.2f} dB", va="center", fontsize=8)
ax.set_yticks([0, 1]); ax.set_yticklabels([c[0] for c in cases])
ax.invert_yaxis()
ax.set_xlabel("Noise temperature referred to the antenna terminal (K)")
ax.set_xlim(0, 720); ax.grid(axis="y", visible=False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=3, fontsize=7.8)
S.save(fig, "fig_P2_2_1_cascade")
