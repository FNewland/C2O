#!/usr/bin/env python3
"""Fig 12.2 -- TML against CVCM for the EOSAT-1 payload DML candidates (GSFC Outgassing Database
records), with the CDS limits (TML 1.0 %, CVCM 0.1 %). RML (TML - WVR) shown as the open marker."""
import json, subprocess, sys
import matplotlib.pyplot as plt
import style_ch09_12 as S
S.apply()
A = S.ROOT / "books/D4-product-assurance-reliability/analysis"
R = json.loads(subprocess.check_output([sys.executable, str(A / "ch12_materials.py"), "--json"]))
fig, ax = plt.subplots(figsize=(6.8, 4.2))
ax.axvspan(0, 1.0, ymin=0, ymax=1, color=S.BAND, zorder=0)
ax.axvline(1.0, color=S.INK, lw=1.0); ax.axhline(0.1, color=S.INK, lw=1.0)
for r in R["rows"]:
    c = S.BLUE if (r["cds_pass"] and r["ecss_pass"]) else (S.GOLD if r["ecss_pass"] else S.ORANGE)
    y = max(r["cvcm"], 0.004)
    ax.plot(r["tml"], y, "o", color=c, ms=6, zorder=3)
    if r["tml"] > 0.6 and abs(r["rml"] - r["tml"]) > 0.15:
        ax.plot(r["rml"], y, "o", mfc="white", mec=c, ms=6, zorder=3)
        ax.plot([r["rml"], r["tml"]], [y, y], color=c, lw=0.7, zorder=2)
    ax.annotate(r["id"], (r["tml"], y), xytext=(4, 3), textcoords="offset points", fontsize=7)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(0.03, 8); ax.set_ylim(0.003, 2)
ax.set_xlabel("Total mass loss, TML (%)  [open marker: RML = TML − WVR]"); ax.set_ylabel("CVCM (%)  [0.00 plotted at 0.004]")
ax.text(0.035, 0.12, "CVCM limit 0.1 %", fontsize=7.5); ax.text(1.05, 1.3, "TML limit 1.0 %", fontsize=7.5)
ax.plot([], [], "o", color=S.BLUE, label="passes CDS and ECSS"); ax.plot([], [], "o", color=S.GOLD, label="passes ECSS (RML), fails CDS (TML)")
ax.plot([], [], "o", color=S.ORANGE, label="fails both"); ax.legend(fontsize=7.3, loc="upper left", bbox_to_anchor=(0.0, 0.92))
S.save(fig, "fig_d4_12_2_outgassing")
