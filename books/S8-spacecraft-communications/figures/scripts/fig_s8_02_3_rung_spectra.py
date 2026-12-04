#!/usr/bin/env python3
"""Figure 2.3: power spectra of the three EOSAT-1 rungs on one axis (raised-cosine shape of
SRRC-filtered BPSK/QPSK, alpha 0.35, coded symbol rates from analysis/ch02_frequency_plan.py),
with occupied bandwidth (1+alpha)Rs marked; level per Hz normalised to equal total power."""
import sys, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
spec = importlib.util.spec_from_file_location("fp", VOL / "analysis" / "ch02_frequency_plan.py")
fp = importlib.util.module_from_spec(spec); spec.loader.exec_module(fp)
res = fp.main()
apply_style()
fig, ax = plt.subplots(figsize=(8.0, 3.6))
f = np.linspace(-80e3, 80e3, 16001)
cols = {"SAFE": COLORS["accent_3"], "LOW": COLORS["accent"], "HIGH": COLORS["accent_2"]}
for name in ("SAFE", "LOW", "HIGH"):
    rs = res["bandwidth"][name]["coded_symbol_rate_sps"]
    p = fp.rc_psd(f, rs, 0.35) / rs        # equal total power -> density 1/Rs in band
    with np.errstate(divide="ignore"):
        pdb = 10 * np.log10(np.maximum(p, 1e-30))
    ax.plot(f / 1e3, pdb, color=cols[name], label=f"{name}: {rs/1e3:.2f} ksym/s, occupied {res['bandwidth'][name]['occupied_1plusalpha_khz']:.2f} kHz")
    bw = res["bandwidth"][name]["occupied_1plusalpha_khz"]
    ax.axvspan(-bw / 2, bw / 2, color=cols[name], alpha=0.06, lw=0)
ax.set_ylim(-60, -25); ax.set_xlim(-80, 80)
ax.set_xlabel("Offset from carrier (kHz)"); ax.set_ylabel("Power spectral density (dB re 1 W/Hz, equal power)")
ax.legend(fontsize=7, loc="upper right")
fig.tight_layout()
out = VOL / "figures" / "out" / "fig_s8_02_3_rung_spectra.png"
fig.savefig(out, dpi=200, bbox_inches="tight")
print("wrote", out)
