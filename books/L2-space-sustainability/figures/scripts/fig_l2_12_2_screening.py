#!/usr/bin/env python3
"""Fig 12.2 -- EOSAT-1 screening LCA by life-cycle phase, with ranges: (a) CO2 from the
launch share (primary emission index, five Transporter launches) and from the ground segment
(energy and grid brackets); (b) stratospheric-relevant species: black carbon from the launch
share, Al2O3 and NO from re-entry of EOSAT-1 and its upper-stage share.
Data: analysis/ch12_lca_screen.out.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "figures" / "out" / "fig_l2_12_2_screening.png"
R = json.load(open(ROOT / "analysis" / "ch12_lca_screen.out.json"))["results"]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8.5, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.3), gridspec_kw={"width_ratios": [1, 1.4]})
co2 = R["L1"]["CO2_kg_nominal_range"]; ops = R["L3"]["ops_CO2e_kg_range"]; mid = R["L3"]["ops_CO2e_kg_mid"]
labels = ["launch share\n(CO₂, primary)", "ground segment\n(CO₂e, 2 yr)", "manufacture"]
lo = [co2[0], ops[0], 0]; hi = [co2[1], ops[1], 0]
for i in range(2):
    a1.bar(i, hi[i] - lo[i], bottom=lo[i], color=["#1f4e79", "#2e7d32"][i], alpha=0.8, width=0.6)
a1.plot([1 - 0.3, 1 + 0.3], [mid, mid], color="k", lw=1.2)
a1.text(2, 300, "not\nquantified", ha="center", fontsize=7.5, color="#6e6e6e")
a1.set_yscale("log"); a1.set_ylim(100, 3e4); a1.set_xticks(range(3)); a1.set_xticklabels(labels, fontsize=7.5)
a1.set_ylabel("kg"); a1.set_title("(a) carbon dioxide", fontsize=9, loc="left")
L2 = R["L2"]; bc = R["L1"]["BC_kg_nominal_range"]
items = [("BC, launch share", bc[0], bc[1], "#1f4e79"),
         ("Al₂O₃, EOSAT-1", L2["EOSAT1_Al2O3_kg"], L2["EOSAT1_Al2O3_kg"], "#c55a11"),
         ("Al₂O₃, upper-stage share", *L2["upper_stage_share_Al2O3_kg_range"], "#c55a11"),
         ("NO, EOSAT-1", L2["EOSAT1_NO_kg"], L2["EOSAT1_NO_kg"], "#6a1b9a"),
         ("NO, upper-stage share", *L2["upper_stage_share_NO_kg_range"], "#6a1b9a")]
for i, (lab, l, h, c) in enumerate(items):
    if h > l:
        a2.barh(i, h - l, left=l, color=c, alpha=0.8, height=0.55)
    else:
        a2.plot(l, i, "D", color=c, ms=6)
        a2.text(l + 2, i, f"{l:.1f}", va="center", fontsize=7.5)
a2.set_yticks(range(len(items))); a2.set_yticklabels([x[0] for x in items], fontsize=7.5)
a2.invert_yaxis(); a2.set_xlim(0, 130); a2.set_xlabel("kg"); a2.set_title("(b) upper-atmosphere species", fontsize=9, loc="left")
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
