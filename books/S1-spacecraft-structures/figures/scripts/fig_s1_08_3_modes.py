#!/usr/bin/env python3
"""Fig 8.3 -- first three modes with effective mass of the EOSAT-1 X lumped model (analysis/ch08_dynamics.py)."""
import numpy as np
from _style_ch05_08 import plt, C, data, save

d = data("ch08_dynamics")["WE8.1"]["models"]["x"]
modes = [m for m in d["modes"] if m["meff"] > 0.05][:3]
fig, axs = plt.subplots(1, 3, figsize=(8.6, 3.2), sharey=True)
for ax, m in zip(axs, modes):
    beam = sorted((float(k.split("@")[1].replace("mm", "")), v) for k, v in m["shape"].items() if k.startswith("beam_w"))
    zz = [-183] + [b[0] for b in beam] + [183]; ww = [0] + [b[1] for b in beam] + [0]
    ax.plot(zz, ww, "o-", color=C["blue"], lw=1.6, label="box beam")
    pos = {"wing_+X": 0, "wing_-X": 0, "imager": -95, "prop_module": 52}
    col = {"wing_+X": C["orange"], "wing_-X": C["orange"], "imager": C["green"], "prop_module": C["purple"]}
    for k, zp in pos.items():
        ax.plot(zp, m["shape"][k], "s", color=col[k], ms=7)
    ax.axhline(0, color=C["grey"], lw=0.5)
    ax.set_title(f"{m['f']:.0f} Hz, $m_{{eff}}$ = {m['meff']:.2f} kg", fontsize=8.5)
    ax.set_xlabel("body Z (mm)")
axs[0].set_ylabel("normalised X displacement")
axs[0].plot([], [], "s", color=C["orange"], label="wings"); axs[0].plot([], [], "s", color=C["green"], label="imager")
axs[0].plot([], [], "s", color=C["purple"], label="prop. module"); axs[0].legend(fontsize=7, loc="lower left")
save(fig, "fig_s1_08_3_modes")
