#!/usr/bin/env python3
"""Figure 7.2: spectral regrowth of filtered QPSK/OQPSK through the illustrative PA (analysis/ch07_pa_operating_point.py)."""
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
import json, sys
import numpy as np
sys.path.insert(0, str(ANA))
import ch07_pa_operating_point as pa
d = json.load(open(ANA / "ch07_pa_operating_point.json"))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.4))
for kind in ("QPSK", "OQPSK"):
    s = d["sweep"][kind]
    a1.plot([q["obo"] for q in s], [q["acpr"] for q in s], marker="o", ms=2.5, label=kind)
a1.axhline(-30, ls="--", color="#888888", lw=0.8)
a1.set_xlabel("Output back-off (dB)"); a1.set_ylabel("Adjacent-channel power ratio (dBc)")
a1.set_xlim(0.5, 14); a1.legend(fontsize=7, frameon=False)
rng = np.random.default_rng(7)
x = pa.waveform("QPSK", rng)
for ibo, lab in ((12.0, "OBO 12 dB"), (2.0, "OBO 3 dB"), (-2.0, "OBO 1.1 dB")):
    f, p = pa.psd(pa.pa(x * 10 ** (-ibo / 20)))
    p = p / p.max()
    a2.plot(f, 10 * np.log10(p), lw=0.9, label=lab)
a2.set_xlim(-3, 3); a2.set_ylim(-70, 3)
a2.set_xlabel("Frequency offset (multiples of symbol rate)"); a2.set_ylabel("PSD (dB, normalised)")
a2.legend(fontsize=7, frameon=False, loc="lower center")
fig.tight_layout()
save(fig, "fig_s8_07_2_regrowth.png")
