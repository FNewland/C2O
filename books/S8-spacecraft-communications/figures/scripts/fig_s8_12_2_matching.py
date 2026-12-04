"""Figure 12.2: return loss of the retuned square patch, edge-fed unmatched and with
three matches.  Data: analysis/ch12_matching.npz."""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; A = H.parents[1] / 'analysis'; OUT = H.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
d = np.load(A / 'ch12_matching.npz'); f = d['f'] / 1e6
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(f, -d['rlN'], color='#6e6e6e', lw=1.4, ls=':', label='edge-fed, unmatched')
ax.plot(f, -d['rlA'], color='#1f4e79', lw=1.6, label='quarter-wave transformer (128.5 Ω)')
ax.plot(f, -d['rlB'], color='#c55a11', lw=1.4, ls='--', label='lumped L-section')
ax.plot(f, -d['rlC'], color='#2e7d32', lw=1.4, ls='-.', label='probe inset 13.4 mm')
ax.axhline(-10, color='#bdbdbd', lw=0.8); ax.axhline(-9.54, color='#bdbdbd', lw=0.8, ls=':')
ax.axvline(2025, color='#6a1b9a', lw=0.8); ax.text(2027, -45, 'uplink\n2025 MHz', color='#6a1b9a', fontsize=7.5)
ax.axvline(2200, color='#6a1b9a', lw=0.8); ax.text(2202, -45, 'downlink\n2200 MHz', color='#6a1b9a', fontsize=7.5)
ax.set_ylim(-50, 1); ax.set_xlim(f[0], f[-1]); ax.set_xlabel('Frequency (MHz)'); ax.set_ylabel('S11 (dB)')
ax.legend(frameon=False, fontsize=7.5, loc='lower right')
fig.tight_layout(); fig.savefig(OUT / 'fig_s8_12_2_matching.png', dpi=200)
