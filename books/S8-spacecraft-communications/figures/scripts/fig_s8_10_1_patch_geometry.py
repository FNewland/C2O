"""Figure 10.1: the EOSAT-1 S-band patch (square, dual-fed RHCP) on the +-Z face,
plan and section with fringing fields.  Dimensions from analysis/ch10_patch_design.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
H = Path(__file__).resolve().parent; A = H.parents[1] / 'analysis'; OUT = H.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'figure.facecolor': 'white'})
d = json.loads((A / 'ch10_patch_design.json').read_text())
a = d['square_side_mm']; y0 = d['square_inset_mm']
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.6), gridspec_kw={'width_ratios': [1.25, 1]})
ax1.add_patch(Rectangle((-50, -113), 100, 226, fc='#f2f2f2', ec='#6e6e6e', lw=0.8))
ax1.text(0, -128, '−Z face, 100 (X) × 226 (Y) mm: the ground plane', ha='center', fontsize=7, color='#6e6e6e')
ax1.plot(0, 0, marker='+', color='#6e6e6e', ms=10); ax1.text(3, -8, 'imager boresight\n(face centre)', fontsize=6.5, color='#6e6e6e')
cy = 70.0                                     # geometry.yaml sband_patch_nadir y = +0.07 m
ax1.add_patch(Rectangle((-a / 2, cy - a / 2), a, a, fc='#c55a11', ec='#1f1f1f', lw=0.8, alpha=0.85))
ax1.plot([-a / 2 + y0], [cy - a / 2], 'ko', ms=4); ax1.plot([-a / 2], [cy - a / 2 + y0], 'ko', ms=4)
ax1.annotate('feed 1 (0°)', xy=(-a / 2 + y0, cy - a / 2), xytext=(-10, cy - a / 2 - 22), fontsize=7, arrowprops=dict(arrowstyle='-', lw=0.6))
ax1.annotate('feed 2 (−90°),\n90° hybrid', xy=(-a / 2, cy - a / 2 + y0), xytext=(-98, cy - 30), fontsize=7, arrowprops=dict(arrowstyle='-', lw=0.6))
ax1.annotate('', xy=(a / 2, cy + a / 2 + 5), xytext=(-a / 2, cy + a / 2 + 5), arrowprops=dict(arrowstyle='<->', lw=0.7))
ax1.text(0, cy + a / 2 + 8, f'{a:.1f} mm square', ha='center', fontsize=7)
ax1.text(53, cy - a / 2 + 2, f'probes {y0:.1f} mm\nin from the edges', fontsize=6.5)
ax1.set_xlim(-100, 100); ax1.set_ylim(-135, 120); ax1.set_aspect('equal'); ax1.axis('off')
ax1.set_title('Plan', fontsize=8)
h = 1.524 * 6
ax2.add_patch(Rectangle((-40, -2), 80, 2, fc='#8d6e63', ec='none'))
ax2.add_patch(Rectangle((-40, 0), 80, h, fc='#e8eef5', ec='#6e6e6e', lw=0.6))
ax2.add_patch(Rectangle((-a / 2, h), a, 1.2, fc='#c55a11', ec='none'))
for s in (-1, 1):
    x = s * a / 2
    ax2.add_patch(FancyArrowPatch((x - s * 3, h + 0.6), (x + s * 6, 0.2), connectionstyle=f'arc3,rad={0.5*s}',
                                  arrowstyle='->', mutation_scale=7, lw=0.8, color='#1f4e79'))
    ax2.annotate('', xy=(x + s * 9, h + 9), xytext=(x + s * 2, h + 2), arrowprops=dict(arrowstyle='->', color='#2e7d32', lw=0.8))
ax2.text(0, h + 14, 'radiating edges: fringing fields add in phase', ha='center', fontsize=7, color='#2e7d32')
ax2.text(0, h / 2, f'RO4003C, εr 3.55, h = 1.524 mm (×6 vertical)', ha='center', va='center', fontsize=6.5)
ax2.text(0, -5, 'ground plane (face panel)', ha='center', fontsize=6.5)
ax2.annotate('', xy=(-a / 2 + y0, h), xytext=(-a / 2 + y0, -2), arrowprops=dict(arrowstyle='-', lw=1.2, color='k'))
ax2.set_xlim(-45, 45); ax2.set_ylim(-9, 30); ax2.axis('off'); ax2.set_title('Section (E-plane)', fontsize=8)
fig.tight_layout(); fig.savefig(OUT / 'fig_s8_10_1_patch_geometry.png', dpi=200)
