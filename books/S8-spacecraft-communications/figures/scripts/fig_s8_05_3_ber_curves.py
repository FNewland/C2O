#!/usr/bin/env python3
"""Figure 5.3: decoded BER versus Eb/N0 for the EOSAT-1 TM codes (data from analysis/ch05_coding_gain.json)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
OUTDIR = VOL / "figures" / "out"
ANA = VOL / "analysis"
plt.rcParams.update({
    "font.family": ["DejaVu Sans"], "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e3e3e3", "grid.linewidth": 0.6,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "axes.prop_cycle": matplotlib.cycler(color=["#1f4e79", "#c0504d", "#4f8f3a", "#8064a2", "#d08a1a", "#555555"]),
})
def save(fig, name):
    fig.savefig(OUTDIR / name, dpi=200, bbox_inches="tight")
    print("wrote", OUTDIR / name)
import json, math
import numpy as np
d = json.load(open(ANA / "ch05_coding_gain.json"))
fig, ax = plt.subplots(figsize=(6.4, 4.2))
g = np.array(d["curve_grid_db"])
ax.semilogy(g, d["curve_uncoded"], label="Uncoded BPSK/QPSK")
ax.semilogy(g, d["curve_conv_union"], label="Conv. r = 1/2, K = 7, soft (union bound)")
mc = d["conv_mc"]
ax.semilogy([m["ebn0_db"] for m in mc], [m["ber"] for m in mc], "o", ms=4, color="#c0504d",
            label="Conv., Monte Carlo (this book's decoder)")
ax.semilogy(g, d["curve_rs_only"], label="RS(255,223) alone, hard decision")
cc = [c for c in d["concat"] if c["ber_out"] > 1e-12]
ax.semilogy([c["ebn0_info_db"] for c in cc], [c["ber_out"] for c in cc], "s-", ms=4,
            label="RS + conv., ideal interleaving")
for k, lab, col in [("capacity_r_concat_db", "limit r = 0.437", "#555555"),
                    ("capacity_r_rs_db", "limit r = 0.875", "#999999")]:
    ax.axvline(d[k], ls=":", color=col, lw=1)
    ax.text(d[k] + 0.08, 2e-2, lab, rotation=90, color=col, fontsize=7, va="top")
ax.axhline(1e-5, color="#888888", lw=0.8, ls="--")
ax.plot([d["cfg_required_concat_db"], d["cfg_required_rs_db"]], [1e-5, 1e-5], "kv", ms=6,
        label="ttc.yaml effective requirement")
ax.set_xlim(-0.5, 11); ax.set_ylim(1e-8, 0.5)
ax.set_xlabel("Eb/N0 per information bit (dB)"); ax.set_ylabel("Decoded bit error rate")
ax.legend(fontsize=7, loc="lower left", frameon=True, framealpha=0.95, edgecolor="white")
save(fig, "fig_s8_05_3_ber_curves.png")
