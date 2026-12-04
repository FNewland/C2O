#!/usr/bin/env python3
"""Figure 1.1: temperature-definition chain, ECSS and GEVS side by side, for the EOSAT-1 OBC.

Data: analysis/ch01_aft_bands.json (iOBC-class AFT -25 ... +65 C, X1; margins X2).
Output: figures/out/fig_S2_01_1_temperature_chain.png (200 dpi). CC BY 4.0.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

apply_style()
d = json.loads((VOL / "analysis" / "ch01_aft_bands.json").read_text())["bands"]["obc_operating"]
ecss = [("Qualification (acceptance + 5 K)", d["ecss_qualification_c"], COLORS["grey_light"]),
        ("Acceptance (design + 5 K)", d["ecss_acceptance_c"], COLORS["band_2"]),
        ("Design range = unit allowable", d["aft_c"], COLORS["band"]),
        ("Predicted limit (calculated + 10 K uncertainty)", d["pred_band_pre_corr_c"], COLORS["accent"])]
gevs = [("Qualification test (AFT + 15 \u00b0C)", d["gevs_qualification_c"], COLORS["grey_light"]),
        ("Protoflight test (AFT + 10 \u00b0C)", d["gevs_protoflight_c"], COLORS["band_2"]),
        ("Acceptance test (AFT + 5 \u00b0C)", d["gevs_acceptance_c"], COLORS["band"]),
        ("Allowable flight temperature (AFT)", d["aft_c"], "#d6e4f0"),
        ("Analytical prediction range (AFT - 5 \u00b0C)", d["pred_band_post_corr_c"], COLORS["accent_2"])]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharex=True)
for ax, rows, title in ((axes[0], ecss, "ECSS-E-ST-31C chain"), (axes[1], gevs, "GEVS (GSFC-STD-7000B) chain")):
    for k, (lab, (lo, hi), col) in enumerate(rows):
        y = len(rows) - k
        ax.barh(y, hi - lo, left=lo, height=0.62, color=col, edgecolor=COLORS["ink"], linewidth=0.6)
        txtcol = "white" if col in (COLORS["accent"], COLORS["accent_2"]) else COLORS["ink"]
        ax.text((lo + hi) / 2, y, f"{lab}\n{lo:+.0f} ... {hi:+.0f} °C", ha="center", va="center",
                fontsize=7.5, color=txtcol)
    ax.set_yticks([])
    ax.set_axisbelow(True)
    ax.set_title(title)
    ax.set_xlabel("Temperature (°C)")
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
axes[0].set_xlim(-45, 85)
fig.suptitle("EOSAT-1 OBC (iOBC class, allowable -25 ... +65 °C): bands derived from one allowable range",
             fontsize=10, y=1.0)
fig.tight_layout()
out = VOL / "figures" / "out" / "fig_S2_01_1_temperature_chain.png"
fig.savefig(out, dpi=200, bbox_inches="tight")
print(out)
