"""Fig 9.3 -- two-point calibration (cold sky + noise diode) and the RSS error of
the retrieved brightness versus scene temperature (ch09_calibration_rfi.py)."""
from figstyle_ch09_12 import apply_style, save, load_json, C, GREY
import matplotlib.pyplot as plt
import numpy as np

apply_style()
d = load_json("ch09_calibration_rfi.json")
f = d["fig93"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.0))
Tc, Th = f["Tc"], f["Th"]
gain, offset = 10.0, 2000.0   # illustrative counts per K and offset
T = np.linspace(0, 330, 50)
a1.plot(T, offset + gain * T, color=C[0], lw=1.4)
a1.plot([Tc, Th], [offset + gain * Tc, offset + gain * Th], "o", color=C[1], ms=6)
a1.annotate("cold sky\n(%.2f K)" % Tc, (Tc, offset + gain * Tc), xytext=(30, 2300), fontsize=7.5)
a1.annotate("cold sky + diode\n(%.0f K)" % Th, (Th, offset + gain * Th), xytext=(120, 5150), fontsize=7.5)
a1.set_xlabel("Scene brightness $T_B$ (K)")
a1.set_ylabel("Radiometer output (counts, illustrative)")
a2.plot(f["ts"], f["total"], color=C[0], lw=1.4)
a2.axvline(Tc, color=GREY, lw=0.7, ls=":")
a2.axvline(Th, color=GREY, lw=0.7, ls=":")
a2.axvline(250, color=C[2], lw=0.7, ls="--")
a2.set_xlabel("Scene brightness $T_B$ (K)")
a2.set_ylabel("Calibration error, RSS (K)")
a2.set_ylim(0, 0.8)
fig.tight_layout()
save(fig, "fig_P2_9_1_calibration")
