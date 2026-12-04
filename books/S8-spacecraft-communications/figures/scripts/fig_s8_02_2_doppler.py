#!/usr/bin/env python3
"""Figure 2.2: Doppler shift and Doppler rate at 2200 MHz (and 2025 / 437.5 MHz) for the
highest and the ~10 deg EOSAT-1 passes in the 48 h after TLE epoch (SGP4).
Data: analysis/ch02_doppler.py --series analysis/ch02_doppler_series.npz (rerun here)."""
import sys, subprocess
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
npz = VOL / "analysis" / "ch02_doppler_series.npz"
subprocess.run([sys.executable, str(VOL / "analysis" / "ch02_doppler.py"), "--series", str(npz)],
               check=True, capture_output=True)
d = np.load(npz)
C = 299792458.0
apply_style()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.0, 3.6))
for key, ls, lab in (("hi", "-", f"{d['hi_station']} pass, max el. {float(d['hi_maxel']):.1f}°"),
                     ("lo", "--", f"{d['lo_station']} pass, max el. {float(d['lo_maxel']):.1f}°")):
    t = d[f"{key}_t"]; rd = d[f"{key}_rdot"]
    for f, c, nm in ((d["f_dl"], COLORS["accent_2"], "2200 MHz"), (d["f_ul"], COLORS["accent"], "2025 MHz"),
                     (d["f_uhf"], COLORS["accent_3"], "437.5 MHz")):
        a1.plot(t, -rd * f / C / 1e3, ls=ls, color=c, lw=1.5, label=f"{nm}, {lab}" if True else None)
    rate = np.gradient(-rd, float(d["step"])) * d["f_dl"] / C
    a2.plot(t, rate, ls=ls, color=COLORS["accent_2"], lw=1.5, label=lab)
a1.set_xlabel("Time from closest approach (s)"); a1.set_ylabel("Doppler shift (kHz)")
a2.set_xlabel("Time from closest approach (s)"); a2.set_ylabel("Doppler rate at 2200 MHz (Hz/s)")
h, l = a1.get_legend_handles_labels()
a1.legend(h[:3] + h[3:4], ["2200 MHz", "2025 MHz", "437.5 MHz", "dashed: 10° pass"], fontsize=7, loc="upper right")
a2.legend(fontsize=7, loc="lower center")
fig.tight_layout()
out = VOL / "figures" / "out" / "fig_s8_02_2_doppler.png"
fig.savefig(out, dpi=200, bbox_inches="tight")
print("wrote", out)
