"""Fig 11.4: line-of-sight response to wheel dynamic imbalance, rigid body with the FINE loop."""
import numpy as np
from _s4style import plt, data, save, C
d = data("ch10_loop.json")
ax_ = d["FINE_POINT"]["axes"]["Y"]
I, kp, kd = ax_["I"], ax_["kp"], ax_["kd"]
f = np.logspace(-3, 2, 800); w = 2 * np.pi * f
H = w ** 2 / np.abs(-I * w ** 2 + 1j * kd * w + kp)       # theta per unit U_d (rad per kg m^2)
fig, ax = plt.subplots(figsize=(7.2, 3.8))
ax.loglog(f, H, color=C["accent"], label="rigid body + FINE loop (body Y)")
ax.axhline(1 / I, color=C["grey"], ls="--", lw=1); ax.text(1.5e-3, 1 / I * 1.25, "high-frequency limit 1/I", fontsize=8, color=C["grey"])
ax.axvspan(1.0, 3.0, color=C["band_2"]); ax.text(1.05, 2e-3, "deployed wing\nmode ≥ 1 Hz\n(S1 E-07)", fontsize=7.5)
for fr, lab in ((200 / 60, "desat target\n200 rpm"), (20.0, "bias\n1200 rpm"), (5500 / 60, "limit\n5500 rpm")):
    ax.axvline(fr, color=C["accent_2"], lw=0.8); ax.text(fr * 1.05, 2e-4, lab, fontsize=7.5, color=C["accent_2"])
ax.set_xlabel("Wheel speed as frequency (Hz)"); ax.set_ylabel(r"$\theta/U_d$ (rad per kg m²)")
ax.set_ylim(1e-4, 30); ax.legend(fontsize=8, loc="upper left")
save(fig, "fig_S4_11_4_jitter")
