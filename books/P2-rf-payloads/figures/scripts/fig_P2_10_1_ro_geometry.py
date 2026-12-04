"""Fig 10.1 -- radio-occultation geometry (schematic, bending exaggerated, not to
scale): GPS transmitter, ray bent towards the Earth through the limb, LEO
receiver, tangent radius r_t, impact parameter a and bending angle alpha."""
from figstyle_ch09_12 import apply_style, save, C, GREY, INK
import matplotlib.pyplot as plt
import numpy as np

apply_style()
fig, ax = plt.subplots(figsize=(7.0, 3.4))
th = np.linspace(np.radians(35), np.radians(145), 300)
ax.fill_between(np.cos(th), np.sin(th), -0.25, color="#dfe6ee", lw=0)
ax.plot(np.cos(th), np.sin(th), color=INK, lw=1)
ax.plot(np.cos(th) * 1.07, np.sin(th) * 1.07, color=GREY, lw=0.6, ls=":")
ax.text(-0.95, 0.66, "neutral atmosphere\n(exaggerated)", fontsize=7, color=GREY)
# bent ray: hyperbola-like arch with asymptote slopes +-s, apex at tangent point
s, y0 = 0.09, 1.03
x = np.linspace(-1.9, 1.6, 400)
y = y0 - np.sqrt((s * x) ** 2 + 0.002) + np.sqrt(0.002)
ax.plot(x, y, color=C[0], lw=1.7)
gx, gy = x[0], y[0]; lx, ly = x[-1], y[-1]
ax.plot([gx], [gy], "s", color=INK, ms=6); ax.text(gx, gy + 0.06, "GPS satellite", fontsize=7.5)
ax.plot([lx], [ly], "o", color=INK, ms=6); ax.text(lx + 0.06, ly - 0.03, "EOSAT-1", fontsize=7.5)
ax.annotate("", xy=(lx - 0.3, ly + 0.0), xytext=(lx, ly), arrowprops=dict(arrowstyle="->", color=INK, lw=0.8))
ax.text(lx - 0.45, ly - 0.1, "aft-looking antenna", fontsize=7)
# straight continuation of the incoming asymptote
xa = np.linspace(-0.2, 1.6, 10)
ax.plot(xa, y0 + s * xa, color=GREY, lw=0.8, ls="--")
ax.annotate("", xy=(0.95, y0 - s * 0.95 + 0.005), xytext=(0.95, y0 + s * 0.95),
            arrowprops=dict(arrowstyle="<->", color=C[1], lw=0.8))
ax.text(0.99, y0 + 0.13, r"bending angle $\alpha$", color=C[1], fontsize=8)
ax.plot([0, 0], [-0.25, y0], color=GREY, lw=0.6, ls="-.")
ax.text(0.03, 0.45, r"tangent radius $r_t$", fontsize=7.5)
ax.text(0.03, 0.30, r"impact parameter $a = n(r_t)\,r_t$", fontsize=7.5)
ax.text(0.0, y0 + 0.05, "tangent point", fontsize=7, ha="center")
ax.set_xlim(-2.0, 2.05); ax.set_ylim(-0.25, 1.3)
ax.set_aspect("equal"); ax.axis("off")
save(fig, "fig_P2_10_1_ro_geometry")
