"""Figure 9.1: input impedance of a centre-fed dipole against length at 437.5 MHz.
Data: analysis/ch09_dipole_sweep.npz (run analysis/ch09_dipole.py first)."""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; A = H.parents[1] / 'analysis'; OUT = H.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False,
                     'axes.spines.right': False, 'figure.facecolor': 'white'})
d = np.load(A / 'ch09_dipole_sweep.npz'); L = d['L'] / d['lam']
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(L, d['zm'].real, color='#1f4e79', lw=1.8, label='R, thin-wire MoM (a = 1.25 mm)')
ax.plot(L, d['zm'].imag, color='#c55a11', lw=1.8, label='X, thin-wire MoM')
ax.plot(L, d['zc'].real, color='#1f4e79', lw=1.2, ls='--', label='R, induced EMF')
ax.plot(L, d['zc'].imag, color='#c55a11', lw=1.2, ls='--', label='X, induced EMF')
ax.axhline(0, color='#6e6e6e', lw=0.6); ax.axhline(50, color='#6e6e6e', lw=0.6, ls=':')
ax.axvline(0.343 / d['lam'], color='#2e7d32', lw=1.0)
ax.text(0.343 / d['lam'] + 0.002, -60, 'EOSAT-1 as configured\n0.343 m tip to tip', color='#2e7d32', fontsize=8)
ax.text(0.402, 54, '50 Ω', color='#6e6e6e', fontsize=8)
ax.set_xlabel('Dipole length L / λ'); ax.set_ylabel('Input impedance (Ω)')
ax.set_xlim(0.40, 0.56); ax.legend(frameon=False, fontsize=7.5, loc='upper left')
fig.tight_layout(); fig.savefig(OUT / 'fig_s8_09_1_dipole_impedance.png', dpi=200)
