#!/usr/bin/env python3
"""Fig 11.2 -- Three-year ionising dose against aluminium shielding for EOSAT-1: SpaceCDF Phase A
screening model at 513 km x 97.39 deg, the published anchor points (ALENA2022 500 km polar at 5 mm;
STEINER2025 800 km polar at 2.54 mm, used as an upper bound), and part TID levels. All doses are
scaled to the 3.0-year design life. Computed by analysis/ch11_rha.py."""
import json, subprocess, sys
import numpy as np
import matplotlib.pyplot as plt
import style_ch09_12 as S
S.apply()
A = S.ROOT / "books/D4-product-assurance-reliability/analysis"
R = json.loads(subprocess.check_output([sys.executable, str(A / "ch11_rha.py"), "--json"]))
sys.dont_write_bytecode = True  # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(S.ROOT / "design/packages/spacecdf-common/src"))
from spacecdf_common.physics.radiation import estimate_radiation
t = np.linspace(0.5, 8, 200)
d = [estimate_radiation(513.0, 97.39, 3.0, x).tid_mission_krad for x in t]
fig, ax = plt.subplots(figsize=(6.8, 4.0))
ax.plot(t, d, color=S.BLUE, lw=1.8, label="SpaceCDF screening model, 513 km × 97.39°")
ax.plot([5.0], [R["alena_polar_5mm_mission_krad"]], "o", color=S.GREEN, label="ALENA2022: 500 km × 89°, 5 mm")
ax.plot([2.54], [R["upper_bound_mission_krad_2p5mm"]], "s", color=S.ORANGE, label="STEINER2025: 800 km × 98°, 2.54 mm (upper bound)")
for x in (1.0, 2.5, 4.0):
    ax.axvline(x, color=S.LIGHT, lw=0.8, zorder=0)
ax.text(2.58, 120, "series baseline 2.5 mm", fontsize=7.5, color=S.GREY, rotation=90, va="center")
for v, lab, c in ((20.0, "COTS at D3 X-4 level, 20 krad", S.PURPLE), (50.0, "INA901-SP, 50 krad", S.TEAL), (300.0, "GR712RC, 300 krad", S.INK)):
    ax.axhline(v, color=c, ls="--", lw=1.0); ax.text(7.95, v * 1.08, lab, ha="right", fontsize=7.5, color=c)
ax.axhline(R["TIDS_needed_RDM2_upper_krad"], color=S.ORANGE, ls=":", lw=1.0)
ax.text(7.95, R["TIDS_needed_RDM2_upper_krad"] * 1.08, "RDM 2 on the upper bound: 33.4 krad", ha="right", fontsize=7.5, color=S.ORANGE)
ax.set_yscale("log"); ax.set_ylim(0.2, 600); ax.set_xlim(0.5, 8)
ax.set_xlabel("Aluminium-equivalent shielding (mm)"); ax.set_ylabel("Dose over 3.0 years (krad(Si))")
ax.legend(fontsize=7.3, loc="lower left")
S.save(fig, "fig_d4_11_2_dose_depth")
