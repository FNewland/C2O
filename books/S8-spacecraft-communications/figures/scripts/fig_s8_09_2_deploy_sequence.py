"""Figure 9.3: antenna deployment sequence after separation (schematic).
Times from manual 09_leop (T+30 min deploy, ~60 s burn, redundant after 60 s,
BEACON_START ~10 s after confirmation) and CDS Rev 14.1 (30 min / 45 min)."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT = Path(__file__).resolve().parent.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'figure.facecolor': 'white'})
fig, ax = plt.subplots(figsize=(7.2, 3.2))
lanes = ['CDS limits', 'OBC sequence', 'Burn-wire circuits', 'Telemetry', 'RF']
for i, l in enumerate(lanes):
    ax.text(-1.5, 4 - i, l, ha='right', va='center', fontsize=8, fontweight='bold')
    ax.axhline(4 - i, color='#e0e0e0', lw=0.6, zorder=0)
def bar(y, t0, t1, txt, col):
    ax.barh(y, t1 - t0, left=t0, height=0.5, color=col, edgecolor='none')
    ax.text((t0 + t1) / 2, y, txt, ha='center', va='center', fontsize=7, color='white')
bar(4, 0, 30, 'no deployment before 30 min', '#6e6e6e'); bar(4, 30, 45, 'no RF before 45 min', '#9e9e9e')
bar(3, 0, 30, 'separation timer (RX on, TX off)', '#1f4e79')
bar(3, 30, 32, '', '#c55a11'); ax.text(32.3, 3, 'deploy, verify', va='center', fontsize=7)
bar(2, 30, 31, '', '#c55a11'); ax.text(32.3, 2.18, 'primary circuit, 60 s', fontsize=7, va='center')
bar(2, 31, 32, '', '#b8860b'); ax.text(32.3, 1.82, 'redundant circuit if no microswitch change', fontsize=7, va='center')
ax.annotate('0x0536: 1 stowed → 2 deployed\n(3 = partial/jammed)', xy=(31, 1), xytext=(35, 1.0), fontsize=7,
            va='center', arrowprops=dict(arrowstyle='->', color='#1f1f1f', lw=0.7))
bar(0, 31.67, 45, 'S-band SAFE rung on', '#2e7d32'); ax.text(31.7, -0.45, 'first transmission T+31.67 min', fontsize=7, color='#2e7d32')
ax.axvline(45, color='#6a1b9a', lw=1); ax.text(45.3, 3.5, 'CDS 45 min', color='#6a1b9a', fontsize=7)
ax.set_xlim(-0.5, 50); ax.set_ylim(-0.9, 4.6); ax.set_yticks([])
ax.set_xlabel('Time after separation (min)')
for s in ('top', 'right', 'left'):
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(OUT / 'fig_s8_09_2_deploy_sequence.png', dpi=200)
