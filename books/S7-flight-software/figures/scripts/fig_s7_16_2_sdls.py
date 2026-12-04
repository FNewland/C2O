#!/usr/bin/env python3
"""Figure 16.2: a MEM_LOAD TC transfer frame with the SDLS fields of the EOSAT-1 profile,
octet counts from analysis/ch16_sdls_overhead.json (CCSDS 232.0-B-4, 355.0-B-2)."""
import json
from _s7fig import plt, COLORS, save, ANALYSIS
d = json.loads((ANALYSIS / "ch16_sdls_overhead.json").read_text())
pr = d["profiles"]["auth_cmac"]["fields"]
segs = [("TC frame\nheader", 5, COLORS["band"]), ("SPI", pr["spi"], COLORS["band_2"]),
        ("SN", pr["sn"], COLORS["band_2"]), ("TC packet: MEM_LOAD\n(6 + 3 + 517 + 2)", 528, "white"),
        ("MAC", pr["mac"], COLORS["band_2"]), ("FECF", 2, COLORS["band"])]
total = sum(s[1] for s in segs)
fig, ax = plt.subplots(figsize=(10, 2.6)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
# piecewise scale: small fields widened for legibility, the packet compressed
widths = [0.09, 0.07, 0.07, 0.55, 0.11, 0.07]
x = 0.02
for (name, n, fc), w in zip(segs, widths):
    ax.add_patch(plt.Rectangle((x, 0.35), w, 0.4, fc=fc, ec=COLORS["accent"], lw=1.1))
    ax.text(x + w / 2, 0.55, name, ha="center", va="center", fontsize=7.8)
    ax.text(x + w / 2, 0.25, f"{n} octets", ha="center", fontsize=7.5, color=COLORS["grey"])
    x += w
ax.text(0.5, 0.88, f"frame length {total} octets (limit 1024); authenticated span = header, security header and data",
        ha="center", fontsize=8.2, color=COLORS["ink"])
ax.text(0.5, 0.06, "field widths not to scale", ha="center", fontsize=7, color=COLORS["grey"])
save(fig, "fig_s7_16_2_sdls")
