#!/usr/bin/env python3
"""Figure 16.1: EOSAT-1 threat model: assets, trust boundaries and threat paths, after the
threat catalogue of CCSDS 350.1-G-3 section 3.4, redrawn for this spacecraft."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10, 5.4)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
ax.add_patch(plt.Rectangle((0.1, 0.3), 3.3, 5.3, fc="none", ec=COLORS["accent"], ls="--", lw=1.1))
ax.text(0.2, 5.35, "ground segment boundary", fontsize=8, color=COLORS["accent"])
ax.add_patch(plt.Rectangle((6.4, 0.3), 3.5, 5.3, fc="none", ec=COLORS["accent"], ls="--", lw=1.1))
ax.text(6.5, 5.35, "space segment boundary", fontsize=8, color=COLORS["accent"])
box(ax, 0.3, 4.0, 2.9, 1.0, "MCS, procedures,\nkey store, archive", fc=COLORS["band"], fs=8)
box(ax, 0.3, 2.3, 2.9, 1.0, "ground stations (5)\nand their networks", fc=COLORS["band"], fs=8)
box(ax, 0.3, 0.6, 2.9, 1.0, "development and build\nchain (code, images, DB)", fc=COLORS["band"], fs=8)
box(ax, 6.6, 4.0, 3.1, 1.0, "TC decoder + SDLS check\n(application VCs)", fc=COLORS["band"], fs=8)
box(ax, 6.6, 2.3, 3.1, 1.0, "boot loader channel\n(restricted set, unauthenticated)", fc=COLORS["band_2"], ec=COLORS["accent_2"], fs=7.8)
box(ax, 6.6, 0.6, 3.1, 1.0, "OBSW images, memory map,\nS6/S8/S19 services", fc=COLORS["band"], fs=8)
box(ax, 3.9, 2.4, 2.0, 1.2, "RF link\n(uplink 2025 MHz,\ndownlink 2200 MHz)", fc="white", fs=7.6)
arrow(ax, (3.2, 2.8), (3.9, 3.0), both=True); arrow(ax, (5.9, 3.0), (6.6, 4.4)); arrow(ax, (5.9, 3.0), (6.6, 2.8))
T = COLORS["accent_2"]
ax.text(4.9, 4.6, "masquerade,\nreplay", ha="center", fontsize=8, color=T)
ax.text(4.9, 1.6, "jamming, denial of service,\ninterception of data", ha="center", fontsize=8, color=T)
ax.text(1.75, 3.65, "unauthorised access", ha="center", fontsize=7.5, color=T)
ax.text(1.75, 1.95, "ground system loss", ha="center", fontsize=7.5, color=T)
ax.text(4.9, 0.6, "supply chain, tainted hardware,\nsoftware threats", ha="center", fontsize=8, color=T)
arrow(ax, (3.2, 1.1), (6.6, 1.1), color=T, ls="--")
save(fig, "fig_s7_16_1_threats")
