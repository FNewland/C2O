"""Fig 12.2: FDIR levels that act on the EOSAT-1 AOCS (fdir.yaml and the AOCS model's own checks)."""
from _s4style import plt, save, C
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(9.2, 4.8)); ax.set_axis_off(); ax.set_xlim(0, 14); ax.set_ylim(0, 8)
rows = [
 (6.7, "Level 3: system", "obdh.reboot_count > 4, CAN bus loss → spacecraft_emergency", C["band_2"]),
 (5.0, "Level 2: subsystem", "aocs.att_error > 5° for 420 s (phase ≥ 6) → safe_mode_aocs (COARSE_SUN)\n"
       "aocs.wheels_enabled < 2 (phase ≥ 6) → safe_mode_aocs;  bus < 26.1 V → safe_mode_aocs", C["band"]),
 (3.3, "Level 1: unit", "aocs.rwN_temp > 65 °C → disable_rwN;  star tracker innovation gate,\n"
       "10 rejects → MEKF re-initialisation (aocs_estimator)", C["band"]),
 (1.6, "In-mode guards", "FINE: ST lost or < 3 wheels → NOMINAL;  |ω| > 2 °/s → DETUMBLE;\n"
       "DESAT 3600 s timeout → event 0x020E;  DETUMBLE refused without magnetometer", C["band"]),
]
for y, lab, txt, col in rows:
    ax.add_patch(FancyBboxPatch((0.3, y - 0.6), 3.2, 1.2, boxstyle="round,pad=0.04", fc=C["accent"], ec="none"))
    ax.text(1.9, y, lab, color="white", ha="center", va="center", fontsize=9, weight="bold")
    ax.add_patch(FancyBboxPatch((3.8, y - 0.6), 9.9, 1.2, boxstyle="round,pad=0.04", fc=col, ec=C["ink"], lw=0.8))
    ax.text(4.0, y, txt, ha="left", va="center", fontsize=8)
ax.annotate("", (1.9, 7.4), (1.9, 0.8), arrowprops=dict(arrowstyle="->", lw=1.2, color=C["grey"]))
ax.text(0.15, 7.6, "wider effect, slower, more persistence", fontsize=7.5, color=C["grey"])
save(fig, "fig_S4_12_2_fdir")
