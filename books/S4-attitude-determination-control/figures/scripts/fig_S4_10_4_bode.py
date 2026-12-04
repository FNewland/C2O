"""Fig 10.4: open-loop Bode plots (body X axis) for three wheel modes, with delay."""
import math
import numpy as np
from _s4style import plt, data, save, C
d = data("ch10_loop.json")
w = np.logspace(-3.3, 0.3, 800)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.0, 5.4), sharex=True)
for mode, col in (("DESAT", C["accent_4"]), ("NOMINAL", C["accent"]), ("FINE_POINT", C["accent_2"]), ("SLEW", C["accent_3"])):
    ax_ = d[mode]["axes"]["X"]
    L = (ax_["kd"] * 1j * w + ax_["kp"]) / (ax_["I"] * (1j * w) ** 2) * np.exp(-1j * w * 0.75)
    a1.loglog(w, np.abs(L), color=col, label=f"{mode}: $\\omega_c$ {ax_['wc']:.3f} rad/s, PM {ax_['pm']:.0f}°")
    ph = np.degrees(np.unwrap(np.angle(L)))
    a2.semilogx(w, ph, color=col)
    a1.plot(ax_["wc"], 1, "o", color=col, ms=4)
a1.axhline(1, color=C["ink"], lw=0.6)
a2.axhline(-180, color=C["ink"], lw=0.6)
a1.set_ylabel("|L(jω)|"); a1.legend(fontsize=7.5)
a2.set_ylabel("Phase (deg)"); a2.set_xlabel("Frequency (rad/s)"); a2.set_ylim(-260, -90)
a2.text(1.2e-3, -250, "Includes 0.75 s equivalent delay (1 s estimate hold + half the 0.5 s control step)", fontsize=7.5, color=C["grey"])
save(fig, "fig_S4_10_4_bode")
