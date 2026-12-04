"""Fig 11.1 -- GNSS-R geometry. Left: side view of the bistatic geometry
(schematic). Right: plan view around the specular point of iso-delay circles at
0.25-chip steps and iso-Doppler lines for EOSAT-1 at 513 km, nadir geometry,
computed from first principles (same model as ch11_gnssr.py)."""
from figstyle_ch09_12 import apply_style, save, load_json, C, GREY, INK
import matplotlib.pyplot as plt
import numpy as np

apply_style()
r = load_json("ch11_gnssr.json")["results"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.3), gridspec_kw=dict(width_ratios=[1, 1.1]))
# side view
a1.plot([-1.2, 1.2], [0, 0], color=INK, lw=1)
a1.fill_between([-1.2, 1.2], [0, 0], -0.15, color="#dfe6ee", lw=0)
gx, gy = -0.9, 1.6; rx, ry = 0.5, 0.8
sx = 0.0
a1.plot([gx, sx], [gy, 0], color=C[0], lw=1.4); a1.plot([sx, rx], [0, ry], color=C[1], lw=1.4)
a1.plot([gx, rx], [gy, ry], color=GREY, lw=0.8, ls="--")
a1.plot([sx, sx], [0, 1.0], color=GREY, lw=0.6, ls=":")
a1.plot(gx, gy, "s", color=INK); a1.text(gx + 0.05, gy, "GPS", fontsize=7.5, va="center")
a1.plot(rx, ry, "o", color=INK); a1.text(rx + 0.06, ry, "EOSAT-1\nnadir antenna", fontsize=7.5, va="center")
a1.text(-0.55, 0.85, "direct (zenith antenna)", fontsize=6.5, color=GREY, rotation=-30)
a1.text(sx, -0.1, "specular point", fontsize=7, ha="center")
a1.text(0.03, 0.55, r"$\theta_i$", fontsize=9); a1.text(-0.17, 0.55, r"$\theta_i$", fontsize=9)
a1.fill_between([-0.6, 0.6], [0, 0], [0.03, 0.03], color=C[2], alpha=0.4, lw=0)
a1.text(-0.6, 0.06, "glistening zone", fontsize=6.5, color=C[2])
a1.set_xlim(-1.25, 1.35); a1.set_ylim(-0.18, 1.75); a1.set_aspect("equal"); a1.axis("off")
# plan view
H, lam, chip, v = 513e3, r["lambda_m"], r["chip_m"], r["v_rx_ms"]
x = np.linspace(-40e3, 40e3, 401); X, Y = np.meshgrid(x, x)
Rr = np.sqrt(X**2 + Y**2 + H**2)
tau = (Rr - H) / chip; fd = v * X / (lam * Rr)
cs = a2.contour(X / 1e3, Y / 1e3, tau, levels=[0.25, 0.5, 1, 1.5, 2, 3, 4], colors=[C[0]], linewidths=0.9)
a2.clabel(cs, fmt="%.2g", fontsize=6)
cd = a2.contour(X / 1e3, Y / 1e3, fd, levels=np.arange(-3000, 3001, 1000), colors=[C[1]], linewidths=0.8, linestyles="--")
a2.clabel(cd, fmt="%d Hz", fontsize=6)
a2.plot(0, 0, "+", color=INK)
a2.set_xlabel("Along-track distance (km)"); a2.set_ylabel("Cross-track distance (km)")
a2.set_aspect("equal")
a2.annotate("velocity", xy=(30, 35), xytext=(12, 35), fontsize=7, va="center",
            arrowprops=dict(arrowstyle="->", color=INK, lw=0.8))
fig.tight_layout()
save(fig, "fig_P2_11_2_specular_geometry")
