#!/usr/bin/env python3
"""Fig. 9.2 -- EOSAT-1 protoflight random envelope with +/-3 dB tolerance and +/-6 dB abort lines.
Data: SPX-RPUG Table 4-6 MPE (+3 dB) and GEVS Table 2.4-4 workmanship (NUMBERS H1)."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
import numpy as np
import matplotlib.pyplot as plt
try:
    from c2o_core.plotting import apply_style, COLORS
    apply_style()
except Exception:
    COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32", "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5"}
OUT = HERE.parent / "out" / "fig_v1_09_2_random_tol.png"

def asd_at(bp, f):
    fs = np.array([b[0] for b in bp]); ps = np.array([b[1] for b in bp])
    return np.exp(np.interp(np.log(f), np.log(fs), np.log(ps)))
n = 1 / (10 * math.log10(2)) * 3
WM = [(20, 0.04 * (20 / 80) ** n), (80, 0.04), (500, 0.04), (2000, 0.04 * (2000 / 500) ** (-n))]
MPE = [(20, 0.01), (50, 0.015), (700, 0.015), (800, 0.03), (925, 0.03), (2000, 0.00644)]
f = np.geomspace(20, 2000, 2000)
env = np.maximum(2 * asd_at(MPE, f), asd_at(WM, f))
g = math.sqrt(np.trapezoid(env, f))
fig, ax = plt.subplots(figsize=(7.5, 4.4))
ax.fill_between(f, env / 10 ** 0.3, env * 10 ** 0.3, color=COLORS["band"], label="tolerance ±3 dB (GEVS §1.13)")
ax.loglog(f, env, color=COLORS["accent"], label=f"protoflight envelope, {g:.2f} grms")
ax.loglog(f, env * 10 ** 0.6, color=COLORS["accent_2"], lw=1.2, ls="--", label="abort +6 dB (procedure)")
ax.loglog(f, env / 10 ** 0.6, color=COLORS["accent_2"], lw=1.2, ls="--")
ax.loglog(f, 2 * asd_at(MPE, f), color=COLORS["grey"], lw=1.0, ls=":", label="MPE + 3 dB")
ax.loglog(f, asd_at(WM, f), color=COLORS["accent_3"], lw=1.0, ls=":", label="GEVS workmanship")
ax.set_xlim(20, 2000); ax.set_ylim(1e-3, 0.5)
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Acceleration spectral density (g²/Hz)")
ax.legend(loc="lower center", ncol=2, fontsize=8)
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
