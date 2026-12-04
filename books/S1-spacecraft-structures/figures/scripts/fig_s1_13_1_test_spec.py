#!/usr/bin/env python3
"""Fig 13.1 -- EOSAT-1 protoflight random test specification with ECSS-E-ST-10-03 tolerance bands. Data: analysis/ch13_test_levels.py."""
import json, subprocess, sys
import numpy as np
from _s1_ch1214_style import plt, C, save, VOL
subprocess.run([sys.executable, str(VOL / "analysis/ch13_test_levels.py")], check=True, capture_output=True)
r = json.loads((VOL / "analysis/out/ch13_test_levels.json").read_text())
bp = np.array(r["env_breakpoints"]); f = np.geomspace(20, 2000, 2000)
env = np.exp(np.interp(np.log(f), np.log(bp[:, 0]), np.log(bp[:, 1])))
spx = np.exp(np.interp(np.log(f), np.log([20, 50, 700, 800, 925, 2000]), np.log([0.01, 0.015, 0.015, 0.03, 0.03, 0.00644])))
wm = np.exp(np.interp(np.log(f), np.log([20, 80, 500, 2000]), np.log([0.04 * 0.25 ** (3 / (10 * np.log10(2))), 0.04, 0.04, 0.04 * 0.25 ** (3 / (10 * np.log10(2)))])))
lo = env * 10 ** (np.where(f <= 1000, -1, -3) / 10); hi = env * 10 ** 0.3
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.fill_between(f, lo, hi, color=C["band"], label="tolerance −1/+3 dB (≤1 kHz), ±3 dB above")
ax.loglog(f, env, color=C["a1"], lw=2, label=f"EOSAT-1 protoflight, {r['grms']['env_numeric']:.2f} g rms")
ax.loglog(f, 2 * spx, "--", color=C["a2"], lw=1, label=f"MPE + 3 dB, {r['grms']['mpe3']:.2f} g rms")
ax.loglog(f, spx, ":", color=C["a2"], lw=1, label=f"MPE (SpaceX), {r['grms']['mpe']:.2f} g rms")
ax.loglog(f, wm, "-.", color=C["a3"], lw=1, label="GEVS workmanship, 6.79 g rms")
ax.set_xlim(20, 2000); ax.set_ylim(0.004, 0.2)
ax.set_xlabel("frequency (Hz)"); ax.set_ylabel("ASD (g²/Hz)"); ax.legend(frameon=False, fontsize=7, loc="lower center")
ax.grid(which="both", alpha=0.2); fig.tight_layout(); save(fig, "fig_s1_13_1_test_spec.png")
