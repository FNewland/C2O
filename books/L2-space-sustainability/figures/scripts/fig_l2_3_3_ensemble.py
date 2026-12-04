#!/usr/bin/env python3
"""Figure 3.3 -- lifetime distribution for EOSAT-1 counted from its own end of mission
(2028-08 to 2029-08), NOAA cycle-25 prediction with three cycle-26 amplitudes, five B
multipliers (195 members), NRLMSIS 2.1 global-mean density (SpaceCDF table). Left: F10.7
scenarios. Right: residual lifetime of the disposal orbit and natural lifetime, with p50/p90.
Data: analysis/ch03_lifetime.py (L7)."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l2_fig_early_common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

c.apply_style()
C = c.COLORS
s = json.loads((c.ANALYSIS / "ch03_series.out.json").read_text())
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.1), gridspec_kw={"width_ratios": [1, 1.1]})
f = s["f107"]
for sc, col in (("weak", C["accent_2"]), ("nominal", C["accent"]), ("strong", C["accent_3"])):
    a1.plot(f["year"], f[sc], color=col, lw=1.2, label=f"cycle 26 {sc}")
a1.axvspan(2028.63, 2029.63, color=C["band_2"], zorder=0)
a1.text(2028.7, 200, "end of\nmission", fontsize=6.8)
a1.set_xlabel("Year")
a1.set_ylabel("F10.7 (sfu, monthly)")
a1.set_xlim(2026.5, 2045)
a1.legend(fontsize=6.8, loc="upper right")
bins = np.arange(0, 19.5, 0.5)
for key, col, lab in (("disposal", C["accent"], "disposal orbit"), ("natural", C["accent_2"], "natural decay")):
    x = np.array(s["ensemble"][key])
    a2.hist(x, bins=bins, color=col, alpha=0.75, label=lab)
    p50, p90 = np.percentile(x, 50), np.percentile(x, 90)
    a2.axvline(p50, color=col, lw=1.0)
    a2.axvline(p90, color=col, lw=1.0, ls="--")
a2.axvline(5.0, color=C["ink"], lw=0.8, ls=":")
a2.text(5.15, a2.get_ylim()[1] * 0.92, "5 yr", fontsize=7)
a2.set_xlabel("Lifetime after end of mission (years)")
a2.set_ylabel("Ensemble members")
a2.legend(fontsize=6.8, loc="upper right", title="solid p50, dashed p90", title_fontsize=6.5)
fig.tight_layout(w_pad=1.5)
c.save(fig, "fig_l2_3_3_ensemble")
