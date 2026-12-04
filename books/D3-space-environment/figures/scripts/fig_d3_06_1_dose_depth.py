"""Figure 6.1: EOSAT-1 solid-sphere dose-depth curve, 3-year design life (AP-8 MIN, AE-8 MAX,
ESP 95 % solar protons with geomagnetic transmission), with the semi-infinite slab total."""
import json
import numpy as np
import matplotlib.pyplot as plt
from _style_ch05_08 import setup, save, ANA
setup()
d = json.loads((ANA / "ch06_dose_depth.out.json").read_text())
r = d["3yr_0.95"]; mm = np.array(d["mm"])
fig, ax = plt.subplots(figsize=(6.4, 4.4))
for k, lab in (("e", "trapped electrons (AE-8 MAX)"), ("p", "trapped protons (AP-8 MIN)"),
               ("s", "solar protons (ESP 95 %)"), ("brem", "bremsstrahlung (estimate)")):
    ax.loglog(mm, np.maximum(np.array(r[k]), 1e-3) / 1000, label=lab)
ax.loglog(mm, np.array(r["total"]) / 1000, "k", lw=2, label="total, solid sphere")
ax.loglog(mm, np.array(r["slab_semi"]) / 1000, "k--", lw=1.2, label="total, semi-infinite slab")
ax.axvline(2.5, color="0.4", ls=":", lw=1)
ax.set_ylim(1e-3, 1e3); ax.set_xlim(0.1, 20)
ax.set_xlabel("Aluminium shield thickness (mm)"); ax.set_ylabel("Dose in Si over 3 years (krad)")
ax.legend(fontsize=8.5, loc="upper right")
save(fig, "fig_d3_06_1_dose_depth.png")
