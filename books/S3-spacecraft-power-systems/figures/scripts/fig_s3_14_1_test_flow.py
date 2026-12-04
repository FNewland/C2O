#!/usr/bin/env python3
"""Figure 14.1 -- EPS verification flow from cell to spacecraft and orbit
(schematic): the levels, the main tests at each, and the analysis that turns
test data into the orbit prediction."""
from s3a_style import apply, save, plt, INK, C, BAND
from matplotlib.patches import FancyBboxPatch

apply()
fig, ax = plt.subplots(figsize=(7.8, 4.8))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.2); ax.axis("off")


def box(x, y, w, h, title, body, fc="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=INK, lw=0.9))
    ax.text(x + w / 2, y + h - 0.2, title, ha="center", va="top", fontsize=8, weight="bold")
    ax.text(x + w / 2, y + h - 0.5, body, ha="center", va="top", fontsize=6.7)


def arr(x0, y0, x1, y1, col=INK):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", lw=0.9, color=col))


box(0.1, 3.6, 1.8, 2.4, "Solar cells", "lot acceptance\nI-V at AM0, 28 C\ntemperature coeff.\nirradiation samples\n(ECSS-E-ST-20-08)", BAND)
box(2.1, 3.6, 1.8, 2.4, "Panels, wings", "flasher I-V\nelectroluminescence\nthermal cycling\ndeployment and\nhinge tests", BAND)
box(0.1, 0.6, 1.8, 2.4, "Li-ion cells", "screening: capacity,\nimpedance, OCV stand\n(self-discharge),\nmatching, lot safety\nsamples (JSC-20793)", BAND)
box(2.1, 0.6, 1.8, 2.4, "Battery", "acceptance: capacity,\nimpedance, insulation,\nprotection, vibration,\nthermal vacuum,\nlogbook from here on", BAND)
box(4.2, 2.1, 1.9, 2.4, "EPS units", "MPPT, BMS, PDM:\nefficiency maps,\nregulation, trips,\ninrush, conducted\nemission, redundancy")
box(6.4, 2.1, 1.7, 2.4, "Spacecraft", "power-on, polarity,\nSAS + battery DITL,\nprotection tests,\nEMC, environmental\nsequence with EPTs")
box(8.3, 2.1, 1.6, 2.4, "Orbit", "COM-001 checkout\nflight baseline\ntrending\n(Chapter 15)")
arr(1.9, 4.8, 2.1, 4.8); arr(1.9, 1.8, 2.1, 1.8)
arr(3.9, 4.8, 4.2, 3.9); arr(3.9, 1.8, 4.2, 2.7); arr(6.1, 3.3, 6.4, 3.3); arr(8.1, 3.3, 8.3, 3.3)
ax.add_patch(FancyBboxPatch((4.2, 5.0), 5.7, 0.95, boxstyle="round,pad=0.02,rounding_size=0.08",
                            fc="white", ec=C[1], lw=0.9, ls="--"))
ax.text(7.05, 5.47, "analysis: translate measured I-V and capacity\nto orbit conditions (temperature, irradiance, beta,\nageing) and close the budget (Chapters 2-12)",
        ha="center", va="center", fontsize=6.6, color=C[1])
arr(3.0, 6.0, 4.2, 5.5, C[1]); arr(9.1, 5.0, 9.1, 4.5, C[1])
ax.text(0.1, 0.15, "Each level closes the requirements it can reach; higher levels repeat only what assembly can change.",
        fontsize=7.2, color=C[6])
save(fig, "fig_s3_14_1_test_flow")
