"""Figure 12.3: full-band diplexer arms (Chebyshev 0.1 dB, orders from Section 12.6)
and the two rejection requirements.  Data: analysis/ch12_diplexer.npz."""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; A = H.parents[1] / 'analysis'; OUT = H.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
d = np.load(A / 'ch12_diplexer.npz'); f = d['f'] / 1e6
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(f, -d['Arx'], color='#1f4e79', lw=1.6, label='receive arm (2025–2110 MHz)')
ax.plot(f, -d['Atx'], color='#c55a11', lw=1.6, label='transmit arm (2200–2290 MHz)')
ax.plot([2195, 2295], [-float(d['rx_req'])] * 2, color='#1f4e79', lw=2.5, alpha=0.5)
ax.text(2272, -float(d['rx_req']) + 3, f'RX-arm rejection ≥ {float(d["rx_req"]):.0f} dB\n(blocking, Ch 13)', fontsize=7.5, color='#1f4e79')
ax.plot([2020, 2115], [-float(d['tx_req'])] * 2, color='#c55a11', lw=2.5, alpha=0.5)
ax.text(2030, -float(d['tx_req']) + 3, f'TX arm ≥ {float(d["tx_req"]):.1f} dB\n(TX noise, Ch 13)', fontsize=7.5, color='#c55a11')
ax.set_ylim(-130, 3); ax.set_xlim(f[0], f[-1]); ax.set_xlabel('Frequency (MHz)'); ax.set_ylabel('Transmission (dB), lossless prototype')
ax.legend(frameon=False, fontsize=8, loc='lower left')
fig.tight_layout(); fig.savefig(OUT / 'fig_s8_12_3_diplexer.png', dpi=200)
