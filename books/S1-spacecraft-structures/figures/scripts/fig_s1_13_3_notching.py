#!/usr/bin/env python3
"""Fig 13.3 -- Y-axis interface-force contributions and the notched random input. Data: analysis/ch13_test_levels.py."""
import json, subprocess, sys
import numpy as np
from _s1_ch1214_style import plt, C, save, VOL
subprocess.run([sys.executable, str(VOL / "analysis/ch13_test_levels.py")], check=True, capture_output=True)
r = json.loads((VOL / "analysis/out/ch13_test_levels.json").read_text())
bp = np.array(r["env_breakpoints"]); f = np.geomspace(20, 2000, 4000)
env = np.exp(np.interp(np.log(f), np.log(bp[:, 0]), np.log(bp[:, 1])))
n = r["notch_y"]; envn = env.copy()
for b0, b1 in n["bands_Hz"]:
    envn = np.where((f >= b0) & (f <= b1), envn * 10 ** (n["depth_dB"] / 10), envn)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 3.4))
a1.loglog(f, env, color=C["light"], lw=2, label="specification")
a1.loglog(f, envn, color=C["a1"], lw=1.2, label=f"notched {n['depth_dB']:.1f} dB, {n['grms_notched']:.2f} g rms")
a1.set_xlim(20, 2000); a1.set_ylim(0.005, 0.1); a1.set_xlabel("frequency (Hz)"); a1.set_ylabel("ASD (g²/Hz)")
a1.legend(frameon=False, fontsize=7, loc="lower center"); a1.grid(which="both", alpha=0.2)
for key, c, lab in (("y_Q10", C["a1"], "Q = 10"), ("y_Q25", C["a2"], "Q = 25")):
    rows = r["primary_mode"][key]["rows"]
    a2.plot([x["f"] for x in rows], [x["F3_N"] for x in rows], "o", color=c, ms=5, label=f"{lab}: SRSS {r['primary_mode'][key]['F_3sig_SRSS_N']:.0f} N")
a2.axhline(r["primary_mode"]["y_Q10"]["F_QS_test_N"], color=C["a3"], lw=1)
a2.text(700, r["primary_mode"]["y_Q10"]["F_QS_test_N"] * 1.04, "1.25 × 17 g × 12.40 kg", color=C["a3"], fontsize=7)
a2.set_xscale("log"); a2.set_xticks([300, 500, 1000, 2000]); a2.set_xticklabels(["300", "500", "1000", "2000"]); a2.minorticks_off(); a2.set_xlabel("mode frequency (Hz)"); a2.set_ylabel("3σ modal interface force (N)")
a2.legend(frameon=False, fontsize=7, loc="upper left"); a2.set_ylim(0, 3500)
fig.tight_layout(); save(fig, "fig_s1_13_3_notching.png")
