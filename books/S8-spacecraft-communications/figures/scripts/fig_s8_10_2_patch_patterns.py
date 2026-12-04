"""Figure 10.2: patch E- and H-plane patterns, two-slot model against the E2 cos^q model.
Data: analysis/ch10_patch_patterns.npz."""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; A = H.parents[1] / 'analysis'; OUT = H.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
d = np.load(A / 'ch10_patch_patterns.npz'); th = np.degrees(d['th']); q = float(d['q'])
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(th, 10 * np.log10(d['DE']), color='#1f4e79', lw=1.6, label='E-plane, two-slot model (infinite ground plane)')
ax.plot(th, 10 * np.log10(d['DH']), color='#c55a11', lw=1.6, label='H-plane, two-slot model')
g = 10 ** 0.65 * np.cos(np.radians(th)) ** q
ax.plot(th, 10 * np.log10(np.maximum(g, 0.1)), color='#2e7d32', lw=1.6, ls='--', label='E2 model: 6.5 dBic cos$^{1.23}$θ, −10 dBi floor')
ax.axhline(3.0, color='#6e6e6e', lw=0.8, ls=':'); ax.text(2, 3.4, 'budget value 3.0 dBi', color='#6e6e6e', fontsize=8)
ax.set_xlim(0, 90); ax.set_ylim(-15, 9); ax.set_xlabel('Angle from boresight θ (deg)'); ax.set_ylabel('Directivity (dBi)')
ax.legend(frameon=False, fontsize=7.5, loc='lower left')
fig.tight_layout(); fig.savefig(OUT / 'fig_s8_10_2_patch_patterns.png', dpi=200)
