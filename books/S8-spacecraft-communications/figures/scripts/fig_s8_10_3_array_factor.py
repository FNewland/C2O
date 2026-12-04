"""Figure 10.3: 4 x 4 patch array cuts at 8.2 GHz: broadside at d = 0.5 and 0.7 lambda,
and scanned to 45 deg, showing the grating lobe.  Data: analysis/ch10_*npz."""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; A = H.parents[1] / 'analysis'; OUT = H.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.4), sharey=True)
for ax, pre, title in [(axs[0], 'broadside', 'Broadside'), (axs[1], 'scan45', 'Scanned to 45°')]:
    for d_, col in [(0.5, '#1f4e79'), (0.7, '#c55a11')]:
        z = np.load(A / f'ch10_{pre}_d{d_}.npz')
        ax.plot(z['ang'], 10 * np.log10(np.maximum(z['cut'], 1e-3)), color=col, lw=1.4, label=f'd = {d_} λ')
    ax.set_xlim(-90, 90); ax.set_ylim(-20, 22); ax.set_title(title, fontsize=9); ax.set_xlabel('Angle from array normal (deg)')
axs[0].set_ylabel('Directivity (dBi)'); axs[0].legend(frameon=False, fontsize=8)
axs[1].annotate('grating lobe', xy=(-50, 15.5), xytext=(-85, 19), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.7))
fig.tight_layout(); fig.savefig(OUT / 'fig_s8_10_3_array_factor.png', dpi=200)
