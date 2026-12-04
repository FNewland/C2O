#!/usr/bin/env python3
"""Fig 13.2 -- synthetic signature sweep before/after a 15 % imager-joint stiffness loss. Data: analysis/ch13_signature.py."""
import json, subprocess, sys
import numpy as np
from _s1_ch1214_style import plt, C, save, VOL
subprocess.run([sys.executable, str(VOL / "analysis/ch13_signature.py")], check=True, capture_output=True)
d = np.load(VOL / "analysis/out/ch13_signature.npz"); r = json.loads((VOL / "analysis/out/ch13_signature.json").read_text())
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.loglog(d["f"], d["Tb"], color=C["a1"], lw=1.4, label="imager, before random run")
ax.loglog(d["f"], d["Ta"], "--", color=C["a2"], lw=1.4, label="imager, after (joint 15 % softer)")
ax.loglog(d["f"], d["Tb_mid"], color=C["light"], lw=1.0, label="mid-deck station, before and after")
pb, pa = r["imager_peak_before"], r["imager_peak_after"]
ax.annotate(f"{pb[0]:.0f} → {pa[0]:.0f} Hz ({r['imager_shift_pct']:.1f} %)\namplitude {r['imager_amp_change_pct']:+.0f} %",
            (pa[0], pa[1]), (500, 9), fontsize=7, arrowprops=dict(arrowstyle="->", color=C["ink"]))
ax.set_xlim(20, 2000); ax.set_ylim(0.05, 30); ax.set_xlabel("frequency (Hz)"); ax.set_ylabel("transmissibility |a/a_base|")
ax.legend(frameon=False, fontsize=7, loc="lower left"); ax.grid(which="both", alpha=0.2)
fig.tight_layout(); save(fig, "fig_s1_13_2_signature.png")
