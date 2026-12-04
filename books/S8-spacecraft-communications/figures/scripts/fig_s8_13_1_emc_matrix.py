#!/usr/bin/env python3
"""Figure 13.1 - emission and susceptibility test matrix for the EOSAT-1 RF units (table-figure)."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = Path(__file__).resolve().parent.parent/"out"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8, "figure.facecolor": "white"})
cols = ["Conducted\nemission\n(CE)", "Conducted\nsusceptibility\n(CS)", "Radiated\nemission\n(RE)", "Radiated\nsusceptibility\n(RS)", "System\nself-compat."]
rows = ["S-band transceiver (unit)", "UHF beacon (unit)", "OBC and DC/DC (unit)", "RF feed and antennas", "Integrated spacecraft"]
# T test, A analysis, - not required, T* tailored test
cells = [["T", "T", "T*", "T*", "-"],
         ["T", "T", "T*", "A", "-"],
         ["T", "T", "T", "A", "-"],
         ["-", "-", "A", "A", "-"],
         ["A", "A", "T*", "A", "T"]]
colr = {"T": "#1f4e79", "T*": "#5b8bbf", "A": "#c55a11", "-": "#e0e0e0"}
fig, ax = plt.subplots(figsize=(6.6, 3.3))
for i, r in enumerate(rows):
    for j, c in enumerate(cells[i]):
        ax.add_patch(plt.Rectangle((j, len(rows)-1-i), 0.95, 0.9, color=colr[c]))
        ax.text(j+0.475, len(rows)-1-i+0.45, c, ha="center", va="center", color="white" if c != "-" else "#555", fontsize=10, weight="bold")
ax.set_xlim(-0.05, len(cols)); ax.set_ylim(-0.6, len(rows)+1.1)
for j, c in enumerate(cols): ax.text(j+0.475, len(rows)+0.05, c, ha="center", va="bottom", fontsize=7.5)
for i, r in enumerate(rows): ax.text(-0.1, len(rows)-1-i+0.45, r, ha="right", va="center")
ax.text(0, -0.45, "T test   T* test tailored to protect the 2025 MHz receiver and GPS L1   A analysis   - not required", fontsize=7)
ax.axis("off"); fig.tight_layout(); fig.savefig(OUT/"fig_s8_13_1_emc_matrix.png", dpi=200, bbox_inches="tight")
