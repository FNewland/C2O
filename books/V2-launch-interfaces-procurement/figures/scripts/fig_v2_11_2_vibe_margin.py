#!/usr/bin/env python3
"""Fig 11.2 -- margin of the GEVS workmanship ASD over the two protoflight levels
the SpaceX rideshare guide allows a CubeSat: MPE (Table 6-2, containerized unit)
and MPE + 3 dB (Table 6-1, payload level). Spectra and search: analysis/ch11_vcd.py."""
import importlib.util
import math
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
spec = importlib.util.spec_from_file_location("ch11", VOL / "analysis/ch11_vcd.py")
ch11 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ch11)
apply_style()
ff = np.logspace(math.log10(20), math.log10(2000), 3000)
ff[0], ff[-1] = 20, 2000
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.4, 5.6), sharex=True, gridspec_kw={"height_ratios": [1.25, 1]})
a1.loglog(ff, [ch11.asd_at(ch11.MPE, f) for f in ff], color=COLORS["grey"], lw=1.4, label="MPE, 5.57 grms")
a1.loglog(ff, [2 * ch11.asd_at(ch11.MPE, f) for f in ff], color=COLORS["accent"], lw=1.8, label="MPE + 3 dB, 7.87 grms")
a1.loglog(ff, [ch11.asd_at(ch11.GEVS, f) for f in ff], color=COLORS["accent_2"], lw=1.8, ls="--", label="GEVS workmanship, 6.78 grms")
a1.set_ylabel("ASD (g$^2$/Hz)"); a1.set_ylim(0.004, 0.1)
a1.legend(loc="lower center", fontsize=8, frameon=False, ncol=1)
for fac, c, lab in ((1.0, COLORS["grey"], "GEVS − MPE"), (2.0, COLORS["accent"], "GEVS − (MPE + 3 dB)")):
    db = [10 * math.log10(ch11.asd_at(ch11.GEVS, f) / (fac * ch11.asd_at(ch11.MPE, f))) for f in ff]
    a2.semilogx(ff, db, color=c, lw=1.6, label=lab)
    i = int(np.argmin(db))
    a2.plot(ff[i], db[i], "o", color=c, ms=5)
    a2.annotate(f"{db[i]:.2f} dB at {ff[i]:.0f} Hz", (ff[i], db[i]), xytext=(ff[i] * 0.22, db[i] - 0.9), fontsize=8,
                arrowprops=dict(arrowstyle="-", lw=0.7, color=COLORS["ink"]))
a2.axhline(0, color=COLORS["ink"], lw=0.8)
a2.axhspan(-8, 0, color=COLORS["band_2"], zorder=0)
a2.set_ylim(-6.5, 5); a2.set_xlim(20, 2000)
a2.set_ylabel("Margin (dB)"); a2.set_xlabel("Frequency (Hz)")
a2.legend(loc="upper right", fontsize=8, frameon=False)
a2.text(23, -6.0, "shaded: workmanship test does not envelope the level", fontsize=7.5, color=COLORS["accent_2"])
fig.tight_layout()
fig.savefig(VOL / "figures/out/fig_v2_11_2_vibe_margin.png", dpi=200, bbox_inches="tight")
print("wrote fig_v2_11_2_vibe_margin.png")
