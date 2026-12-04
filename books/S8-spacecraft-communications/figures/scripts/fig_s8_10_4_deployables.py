"""Figure 10.4: aperture gain G = eta 4 pi A / lambda^2 (eta = 0.55, assumed) against
aperture area at four bands, with the 6U faces and two deployable sizes marked, and
the published gains of DEVARAJ19 (15 dBi, X) and CASTRO23 (about 7 dBi, UHF)."""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT = Path(__file__).resolve().parent.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
C = 299792458.0; eta = 0.55
A = np.logspace(-3, 0, 200)
fig, ax = plt.subplots(figsize=(6.6, 4.0))
for f, lab, col in [(437.5e6, 'UHF 437.5 MHz', '#6e6e6e'), (2.2e9, 'S 2.2 GHz', '#1f4e79'),
                    (8.2e9, 'X 8.2 GHz', '#c55a11'), (26e9, 'Ka 26 GHz', '#2e7d32')]:
    G = 10 * np.log10(eta * 4 * np.pi * A / (C / f) ** 2)
    ax.plot(A, np.where(G > 0, G, np.nan), color=col, lw=1.6, label=lab)
for a_, txt in [(0.0226, '±Z face'), (0.0827, '±X face'), (np.pi * 0.25 ** 2, '0.5 m dish'), (np.pi * 0.5 ** 2, '1 m dish')]:
    ax.axvline(a_, color='#bdbdbd', lw=0.8, ls='--'); ax.text(a_ * 1.05, 47, txt, rotation=90, fontsize=7, va='top', color='#6e6e6e')
ax.axhline(15, color='#c55a11', lw=0.6, ls=':'); ax.text(1.1e-3, 15.6, 'DEVARAJ19 X-band, 15 dBi', fontsize=7, color='#c55a11')
ax.axhline(7, color='#6e6e6e', lw=0.6, ls=':'); ax.text(1.1e-3, 7.6, 'CASTRO23 UHF helix, ≈7 dBi', fontsize=7, color='#6e6e6e')
ax.set_xscale('log'); ax.set_xlim(1e-3, 1); ax.set_ylim(0, 48)
ax.set_xlabel('Aperture area (m²)'); ax.set_ylabel('Aperture gain (dBi), η = 0.55')
ax.legend(frameon=False, fontsize=8, loc='lower right')
fig.tight_layout(); fig.savefig(OUT / 'fig_s8_10_4_deployables.png', dpi=200)
