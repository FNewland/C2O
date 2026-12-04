"""Figure 11.3: gain exceedance over the body sphere (fraction of random attitudes with
gain >= g) for one patch, the switched pair and the split pair.  Data: ch11_gain_maps.npz."""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; A = H.parents[1] / 'analysis'; OUT = H.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
d = np.load(A / 'ch11_gain_maps.npz'); w = np.sin(d['TH']).ravel(); w = w / w.sum()
g = np.linspace(-40, 8, 481)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for key, lab, col, ls in [('Gn', 'one patch (nadir)', '#6e6e6e', ':'), ('Gsw', 'two patches, switched', '#1f4e79', '-'),
                          ('Gsp', 'two patches, equal splitter', '#c55a11', '--')]:
    gd = 10 * np.log10(np.maximum(d[key].ravel(), 1e-12))
    ex = [(w * (gd >= x - 1e-6)).sum() for x in g]
    ax.plot(g, np.array(ex) * 100, color=col, ls=ls, lw=1.6, label=lab)
for x, txt in [(3.0, 'budget 3.0 dBi'), (-23.0, 'HIGH, Troll, 5°'), (-33.5, 'LOW'), ]:
    ax.axvline(x, color='#bdbdbd', lw=0.8); ax.text(x + 0.4, 4, txt, rotation=90, fontsize=7, color='#6e6e6e')
ax.set_xlim(-40, 8); ax.set_ylim(0, 102); ax.set_xlabel('Gain g (dBic)'); ax.set_ylabel('Sphere with gain ≥ g (%)')
ax.legend(frameon=False, fontsize=8, loc='lower left', bbox_to_anchor=(0.02, 0.25))
fig.tight_layout(); fig.savefig(OUT / 'fig_s8_11_3_exceedance.png', dpi=200)
