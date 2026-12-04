#!/usr/bin/env python3
"""Figure 9.2 -- regime comparison matrix for a small LEO Earth-observation satellite
(text-labelled heat table). Data hand-coded from the sources named in each cell's key,
as read on 2026-12-01 (Chapter 9, Table 9.6). Output: figures/out/fig_L1_09_2_regime_matrix.png"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1] / "out" / "fig_L1_09_2_regime_matrix.png"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})

rows = ["Spectrum licence", "Remote sensing licence", "Launch / payload review",
        "Disposal rule (LEO)", "Third-party insurance (orbit)", "Typical lead time"]
cols = ["Canada", "United States", "United Kingdom"]
# (text, level) level: 0 light burden / clear, 1 moderate, 2 heavy or uncertain
cells = [
    [("ISED, CPC-2-6-02\n126-day standard", 1), ("FCC Part 25 (§25.122\nstreamlined) or Part 5/97", 1), ("UK spectrum authority\n+ ITU filing (not covered)", 1)],
    [("GAC, RSSSA\n180-day decision", 2), ("NOAA Part 960\ntiers 1-3", 1), ("Within CAA orbital\nlicence assessment", 1)],
    [("TC, Aeronautics Act\ninterim; C-28 pending", 2), ("FAA §450.43\npayload review", 0), ("CAA SIA (from UK)\nor OSA (abroad)", 1)],
    [("5 yr (ISED D10,\nbinding from 2028)", 1), ("5 yr after end of\nmission (§25.283(e))", 1), ("IADC guidelines via\ninternational obligations", 1)],
    [("No general in-orbit\nrequirement found", 1), ("None in §25.122", 0), ("€60 m baseline (OSA)\nwaiver possible", 2)],
    [("ISED 6 mo; RSSSA 8 mo\nbefore launch", 2), ("NOAA 60 d; FCC\nnot stated in rule", 1), ("6 mo (12 mo novel)\n+ £6 500 fee", 1)],
]
colours = {0: "#e8f1fa", 1: "#c6dbef", 2: "#6baed6"}
fig, ax = plt.subplots(figsize=(7.6, 4.6), dpi=200)
nr, nc = len(rows), len(cols)
for i in range(nr):
    for j in range(nc):
        t, lv = cells[i][j]
        ax.add_patch(plt.Rectangle((j, nr - 1 - i), 1, 1, facecolor=colours[lv], edgecolor="white", lw=2))
        ax.text(j + 0.5, nr - 0.5 - i, t, ha="center", va="center", fontsize=7.6,
                color="white" if lv == 2 else "#1a1a1a")
ax.set_xlim(0, nc); ax.set_ylim(0, nr)
ax.set_xticks([j + 0.5 for j in range(nc)]); ax.set_xticklabels(cols, fontweight="bold")
ax.xaxis.tick_top()
ax.set_yticks([nr - 0.5 - i for i in range(nr)]); ax.set_yticklabels(rows)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
ax.text(0, -0.35, "Shading: darker = heavier or less certain burden for EOSAT-1 (the book's judgement). As of 1 December 2026.",
        fontsize=7, color="#444444", transform=ax.transData)
fig.tight_layout()
fig.savefig(OUT, dpi=200, facecolor="white")
print(OUT)
