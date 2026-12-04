"""Fig 7.1 EGSE block diagram for EOSAT-1: SCOEs, umbilical, check-out terminal (sim MCS), simulator as SVF, smo-link."""
import matplotlib.pyplot as plt
from _v1b_style import apply, save, box, arrow, INK, BLUE, ORANGE, GREEN, GREY, BAND, BAND2, PURPLE, TEAL
apply()
fig, ax = plt.subplots(figsize=(7.4, 4.6)); ax.set_xlim(0, 12); ax.set_ylim(0, 7.4); ax.axis("off")
box(ax, 4.4, 4.6, 3.2, 2.4, "", fc=BAND2, ec=ORANGE, lw=1.4)
ax.text(6.0, 6.7, "EOSAT-1 PFM (or FlatSat)", ha="center", fontsize=8, weight="bold")
for i, t in enumerate(["OBC", "EPS / PDU + BPX battery", "S-band radio, UHF beacon", "AOCS, payload, prop"]):
    ax.text(6.0, 6.3 - i * 0.42, t, ha="center", fontsize=7)
box(ax, 0.2, 5.5, 2.8, 1.3, "Power SCOE\nsolar array simulator,\nbattery charge/discharge", fc=BAND, fs=7)
box(ax, 0.2, 3.7, 2.8, 1.3, "Umbilical SCOE\nTM/TC bridge, battery\nmonitor, RBF/arm status", fc=BAND, fs=7)
box(ax, 9.0, 5.5, 2.8, 1.3, "RF SCOE\nattenuators, coupler,\nS-band modem, UHF rx", fc=BAND, fs=7)
box(ax, 9.0, 3.7, 2.8, 1.3, "Special check-out\nstar/GPS/optical stimuli,\nHelmholtz cage", fc=BAND, fs=7)
arrow(ax, 3.0, 6.15, 4.4, 6.15, style="<|-|>"); ax.text(3.7, 6.3, "power", ha="center", fontsize=6.5)
arrow(ax, 3.0, 4.35, 4.4, 5.0, style="<|-|>"); ax.text(3.55, 4.95, "umbilical", ha="center", fontsize=6.5)
arrow(ax, 7.6, 6.15, 9.0, 6.15, style="<|-|>"); ax.text(8.3, 6.3, "RF (cable\nor antenna hat)", ha="center", fontsize=6.5)
arrow(ax, 9.0, 4.35, 7.6, 5.0, style="-|>"); ax.text(8.45, 4.95, "stimuli", ha="center", fontsize=6.5)
box(ax, 3.2, 1.5, 5.6, 1.9, "", fc="white", ec=BLUE, lw=1.4)
ax.text(6.0, 3.05, "Check-out terminal = operations MCS\n(sim/smo-mcs)", ha="center", va="center", fontsize=7.3, weight="bold", color=BLUE)
ax.text(6.0, 2.1, "TC manager, TM processor and limits,\nprocedure runner, archive; flight database\n(tc_catalog, parameters, hk_structures)\n+ AIT limit set (V1-X15)", ha="center", va="center", fontsize=6.3)
for x in (1.6, 10.4):
    arrow(ax, x, 3.7, x if x < 6 else x, 3.2, style="-", color=GREY)
ax.plot([1.6, 3.2], [3.2, 2.9], color=GREY); ax.plot([10.4, 8.8], [3.2, 2.9], color=GREY)
ax.text(1.4, 2.35, "frames over\nTCP (smo-link\ngateway)", fontsize=6.3, color=GREY, ha="center")
box(ax, 0.2, 0.2, 2.9, 1.1, "Simulator as SVF\n(smo-simulator, same DB)", fc=BAND, fs=7, ec=TEAL)
box(ax, 9.0, 0.2, 2.8, 1.1, "Test conductor, QA,\nwitness consoles", fc="white", fs=7)
box(ax, 4.5, 0.2, 3.0, 1.0, "Archive → test report\n(tm_report, as-run log)", fs=7)
arrow(ax, 3.1, 0.75, 3.2, 1.5, style="<|-|>", color=TEAL); arrow(ax, 6.0, 1.5, 6.0, 1.2); arrow(ax, 9.0, 0.75, 8.8, 1.5, style="<|-|>")
save(fig, "fig_v1_07_1_egse")
