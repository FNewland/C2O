#!/usr/bin/env python3
"""Figure 9.2: ECSS project reviews (ECSS-M-ST-10C Rev.1 4.4.3) against NASA life-cycle and
technical reviews (NPR 7123.1D Appendix G), in lifecycle order. Solid: close equivalents;
dashed: partial overlap. The pairing is this book's reading of the two documents."""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS, plt  # noqa: E402

apply_style()
ecss = ["MDR", "PRR", "SRR", "PDR", "CDR", "QR", "AR", "ORR", "FRR", "LRR", "CRR", "ELR", "MCR"]
nasa = ["MCR", "SRR", "MDR/SDR", "PDR", "CDR", "PRR", "SIR", "TRR", "SAR", "ORR", "MRR/FRR",
        "PLAR", "CERR", "DR", "DRR"]
links = [("MDR", "MCR", 1), ("PRR", "SRR", 1), ("SRR", "MDR/SDR", 1), ("PDR", "PDR", 1), ("CDR", "CDR", 1),
         ("QR", "SIR", 0), ("QR", "TRR", 0), ("AR", "SAR", 1), ("ORR", "ORR", 1), ("FRR", "MRR/FRR", 1),
         ("LRR", "MRR/FRR", 0), ("CRR", "PLAR", 1), ("ELR", "DR", 1), ("MCR", "DRR", 1), ("CDR", "PRR", 0)]
ye = {k: -i * (14 / (len(ecss) - 1)) for i, k in enumerate(ecss)}
yn = {k: -i * (14 / (len(nasa) - 1)) for i, k in enumerate(nasa)}
fig, ax = plt.subplots(figsize=(7.5, 7.5))
for a, b, solid in links:
    ax.plot([0.12, 0.88], [ye[a], yn[b]], color=COLORS["accent"] if solid else COLORS["grey"],
            ls="-" if solid else "--", lw=1.4 if solid else 1.0)
for k, y in ye.items():
    ax.text(0.1, y, k, ha="right", va="center", fontsize=10, fontweight="bold")
for k, y in yn.items():
    ax.text(0.9, y, k, ha="left", va="center", fontsize=10, fontweight="bold")
ax.text(0.1, 1.0, "ECSS\n(ECSS-M-ST-10C)", ha="right", fontsize=10, color=COLORS["accent"])
ax.text(0.9, 1.0, "NASA\n(NPR 7123.1D App. G)", ha="left", fontsize=10, color=COLORS["accent"])
ax.set_xlim(-0.2, 1.3); ax.set_ylim(-14.8, 2.2); ax.axis("off")
save(fig, "fig_d2_09_2_crosswalk", HERE.parent / "out", strict=False)
