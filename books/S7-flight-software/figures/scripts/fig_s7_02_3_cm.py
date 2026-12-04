#!/usr/bin/env python3
"""Figure 2.3: software configuration-management flow for EOSAT-1's OBSW, from change request to an
uplinked, verified image. Identifiers from obdh.yaml (sw_version 0x030B) and memory_map.yaml (app_a/app_b)."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10, 3.8)); ax.set_xlim(0, 10); ax.set_ylim(0, 4); ax.axis("off")
steps = [("Change\nrequest\n(SPR, NCR)", COLORS["band_2"]), ("Branch and\nimplement", None), ("Review,\nunit and\nregression\ntests", None),
         ("Tag and\nbuild\n(repro-\nducible)", None), ("Release\nimage,\nCRC-32,\nsw_version", COLORS["band_2"]), ("Validate\non SIL and\nflatsat", None),
         ("Uplink to\napp_b by\nMEM_LOAD,\nMEM_CHECK", None), ("Select,\nboot,\nconfirm\n0x030B", COLORS["band_2"])]
w = 1.0
for i, (t, fc) in enumerate(steps):
    x = 0.1 + i * 1.23
    box(ax, x, 1.8, w, 1.25, t, fc=fc or COLORS["band"], ec=COLORS["accent_2"] if fc else None, fs=6.6)
    if i:
        arrow(ax, (x - 0.21, 2.42), (x - 0.01, 2.42))
ax.add_patch(plt.Rectangle((0.05, 0.35), 9.8, 0.8, fc="white", ec=COLORS["grey"], ls="--"))
ax.text(4.95, 0.75, "Configuration items under control: source, build scripts and toolchain version, TM/TC database (XTCE),\n"
        "on-board tables and OBCPs, test procedures and results, the released binary and its checksum", ha="center", va="center", fontsize=7.6)
ax.text(4.95, 3.45, "Every arrow leaves a record: who, what, which baseline, which evidence", ha="center", fontsize=8.3, color=COLORS["grey"])
save(fig, "fig_s7_02_3_cm")
