"""Figure 11.4: antenna layout on EOSAT-1 from geometry.yaml (body, patches, UHF dipole
arms along +-Y [X9-1], star trackers, imager, thruster, wings at drive 0 deg with the
root assumed at the face centre)."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
OUT = Path(__file__).resolve().parent.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 4.0))
# view from -X (Y right, Z up)
a1.add_patch(Rectangle((-0.113, -0.183), 0.226, 0.366, fc='#f2f2f2', ec='#6e6e6e'))
for s in (1, -1):
    a1.add_patch(Rectangle((s * 0.113 if s > 0 else -0.531, -0.171), 0.418, 0.342, fc='#e8eef5', ec='#1f4e79', lw=0.6))
a1.text(0.32, -0.205, '+Y wing (drive 0°)', color='#1f4e79', ha='center'); a1.text(-0.32, -0.205, '−Y wing', color='#1f4e79', ha='center')
a1.plot([-0.1715, 0.1715], [0.15, 0.15], color='#c55a11', lw=2.2); a1.annotate('UHF dipole, 0.343 m, arms along ±Y', xy=(-0.12, 0.15), xytext=(-0.5, 0.25), color='#c55a11', arrowprops=dict(arrowstyle='-', color='#c55a11', lw=0.6))
a1.plot(0, 0, 'k+', ms=8); a1.text(0.01, -0.02, 'thruster (−X face)', fontsize=6.5)
a1.annotate('', xy=(0.0, 0.26), xytext=(0.0, 0.183), arrowprops=dict(arrowstyle='->', color='#2e7d32'))
a1.text(0.01, 0.265, 'zenith patch +Z', color='#2e7d32', fontsize=6.5)
a1.annotate('', xy=(0.07, -0.26), xytext=(0.07, -0.183), arrowprops=dict(arrowstyle='->', color='#2e7d32'))
a1.text(0.075, -0.255, 'nadir patch −Z', color='#2e7d32', fontsize=6.5)
a1.set_xlim(-0.56, 0.56); a1.set_ylim(-0.3, 0.3); a1.set_aspect('equal'); a1.set_title('Seen from −X (Y right, Z up)'); a1.axis('off')
# view from +Z (X right, Y up): the zenith face, and -Z face
a2.add_patch(Rectangle((-0.05, -0.113), 0.10, 0.226, fc='#f2f2f2', ec='#6e6e6e'))
a2.add_patch(Rectangle((-0.025 - 0.018, -0.018), 0.036, 0.036, fc='#c55a11', ec='k', lw=0.5)); a2.text(-0.045, -0.035, 'S-band patch', fontsize=6.5)
for x, y, t in [(0.025, -0.06, 'ST1'), (0.025, 0.06, 'ST2 (45° to +Y)')]:
    a2.plot(x, y, 'o', color='#6a1b9a', ms=6); a2.text(x + 0.006, y + 0.006, t, color='#6a1b9a', fontsize=6.5)
a2.plot([-0.05 - 0.015] * 2, [-0.1715, 0.1715], color='#c55a11', lw=2.2); a2.text(-0.07, 0.185, 'UHF dipole (z = 0.15 m)', color='#c55a11', ha='center', fontsize=6.5)
a2.set_xlim(-0.16, 0.12); a2.set_ylim(-0.21, 0.21); a2.set_aspect('equal'); a2.set_title('+Z face from above (X right, Y up)'); a2.axis('off')
a2.text(-0.15, -0.20, 'nadir patch on −Z at (0, +0.07) m; imager boresight at the −Z face centre', fontsize=6.5, color='#6e6e6e')
fig.tight_layout(); fig.savefig(OUT / 'fig_s8_11_4_layout.png', dpi=200)
