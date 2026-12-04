"""Figure 7.3: expected uncorrectable codewords per year vs scrub period."""
import json
import numpy as np
import matplotlib.pyplot as plt
from _style_ch05_08 import setup, save, ANA
setup()
r = json.loads((ANA / "ch07_edac_scrub.out.json").read_text())
W = r["W_codewords"]; Y = 365.25 * 86400
T = np.logspace(np.log10(600), np.log10(90 * 86400), 200)
fig, ax = plt.subplots(figsize=(6.4, 4.0))
for k, lab in (("quiet_LIS", "Ch. 7 quiet rate, GCR LIS bound"), ("quiet_FF400", "Ch. 7 quiet rate, force field 400 MV"),
               ("simulator", "simulator constant"), ("worst_week", "CREME96 worst week (sustained)")):
    lam = r["rates_per_s"][k]
    ax.loglog(T / 3600, lam**2 * T * Y / (2 * W), label=lab)
ax.axhline(1e-3, color="0.4", ls=":"); ax.text(0.2, 1.3e-3, "1e-3 per year", fontsize=8.5, color="0.3")
ax.axvline(24, color="0.6", ls="--", lw=0.8); ax.text(26, 1e-6, "24 h [X-3]", fontsize=8.5)
ax.set_xlabel("Scrub period (h)"); ax.set_ylabel("Uncorrectable codewords per year")
ax.set_ylim(1e-7, 1e2)
ax.legend(fontsize=8.5, loc="upper left")
save(fig, "fig_d3_07_3_scrub.png")
