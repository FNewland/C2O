"""Figure 9.2: UHF dipole gain cuts, free space and on the 6U body (wire-grid MoM).
Data: analysis/ch09_pattern_*.npz and ch09_free_pattern.npz (run ch09_body_dipole.py)."""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; A = H.parents[1] / 'analysis'; OUT = H.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8.5, 'figure.facecolor': 'white'})
cases = [('ch09_free_pattern.npz', 'dipole alone', '#6e6e6e', ':'),
         ('ch09_pattern_s15_g30.npz', 'on body, wings stowed', '#1f4e79', '-'),
         ('ch09_pattern_s15_g30_wings.npz', 'wings deployed, drive 0°', '#c55a11', '-'),
         ('ch09_pattern_s15_g30_wings90.npz', 'wings deployed, drive 90°', '#2e7d32', '--')]
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.9), subplot_kw={'projection': 'polar'})
for ax, (phi0, title) in zip(axs, [(0.0, 'X–Z plane (−X anti-velocity left, nadir down)'),
                                    (np.pi / 2, 'Y–Z plane (dipole axis horizontal, nadir down)')]):
    for f, lab, col, ls in cases:
        d = np.load(A / f); TH, PH, D = d['TH'], d['PH'], 10 * np.log10(d['D'])
        ph = PH[0]; i0 = np.argmin(abs(ph - phi0)); i1 = np.argmin(abs(ph - (phi0 + np.pi) % (2 * np.pi)))
        th = TH[:, 0]
        ang = np.concatenate([th, 2 * np.pi - th[::-1]])
        g = np.concatenate([D[:, i0], D[::-1, i1]])
        ax.plot(ang, np.clip(g, -20, 10), color=col, ls=ls, lw=1.4, label=lab)
    ax.set_theta_zero_location('N'); ax.set_theta_direction(1)
    ax.set_rlim(-20, 10); ax.set_rticks([-20, -10, 0, 10]); ax.set_yticklabels([]) 
    ax.set_xticks(np.radians([0, 90, 180, 270]))
    ax.set_xticklabels(['+Z', '+X' if phi0 == 0 else '+Y', '−Z\n(nadir)', '−X' if phi0 == 0 else '−Y'])
    ax.set_title(title, fontsize=8, pad=16)
axs[0].legend(frameon=False, fontsize=7, loc='lower center', bbox_to_anchor=(1.15, -0.30), ncol=4)
fig.text(0.5, 0.03, 'Gain in dBi; rings at −20, −10, 0 and +10 dBi', ha='center', fontsize=8)
fig.subplots_adjust(bottom=0.20, top=0.84, wspace=0.45)
fig.savefig(OUT / 'fig_s8_09_3_body_pattern.png', dpi=200)
