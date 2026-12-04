"""Figure 12.1: EOSAT-1 S-band feed chain with the loss allocation of E4 and the
diplexer arms of Section 12.6 (block diagram)."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
H = Path(__file__).resolve().parent; A = H.parents[1] / 'analysis'; OUT = H.parent / 'out'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5})
dx = json.loads((A / 'ch12_diplexer_isolation.json').read_text())['full_band']
fig, ax = plt.subplots(figsize=(7.4, 3.2)); ax.axis('off'); ax.set_xlim(0, 100); ax.set_ylim(0, 44)
def box(x, y, w, h, t, c='#e8eef5'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.3', fc=c, ec='#1f1f1f', lw=0.7))
    ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=7)
def arrow(x0, y0, x1, y1, t='', dy=1.5):
    ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='<->', lw=0.8))
    if t: ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, t, ha='center', fontsize=6.5, color='#1f4e79')
box(1, 28, 13, 9, 'PA\n2.0 W\n(33 dBm)', '#fdf0e6'); box(1, 7, 13, 9, 'LNA, receiver\nNF 3.5 dB (E5)', '#fdf0e6')
box(20, 16, 14, 13, f'diplexer\nTX arm N = {dx["tx_order"]}\nRX arm N = {dx["rx_order"]}')
arrow(14, 32, 20, 26, ''); arrow(14, 11, 20, 19, '')
ax.text(15, 37.5, f'TX arm {dx["tx_IL_dB_air cavity / combline (Qu 2000)"]:.2f}–{dx["tx_IL_dB_ceramic coaxial (Qu 500)"]:.2f} dB', fontsize=6.5, color='#c55a11')
ax.text(15, 3.5, f'RX arm {dx["rx_IL_dB_air cavity / combline (Qu 2000)"]:.2f}–{dx["rx_IL_dB_ceramic coaxial (Qu 500)"]:.2f} dB', fontsize=6.5, color='#c55a11')
box(40, 18, 8, 9, 'SMA'); arrow(34, 22.5, 40, 22.5)
box(54, 18, 14, 9, '0.3 m coax\n(RG-405 class)'); arrow(48, 22.5, 54, 22.5)
box(73, 18, 8, 9, 'SMA'); arrow(68, 22.5, 73, 22.5)
box(86, 18, 10, 9, 'SPDT\nswitch (E3)'); arrow(81, 22.5, 86, 22.5)
ax.text(64, 32, 'coax + 2 SMA: 0.5 dB (E4)', ha='center', fontsize=6.5, color='#1f4e79')
ax.text(91, 31, '0.5 dB', ha='center', fontsize=6.5, color='#1f4e79')
box(80, 3, 8, 8, 'zenith\npatch', '#f2f2f2'); box(91, 3, 8, 8, 'nadir\npatch', '#f2f2f2')
ax.annotate('', xy=(84, 11.3), xytext=(89, 17.5), arrowprops=dict(arrowstyle='->', lw=0.8))
ax.annotate('', xy=(95, 11.3), xytext=(93, 17.5), arrowprops=dict(arrowstyle='->', lw=0.8))
ax.text(70, 7, 'mismatch\nallocation\n0.3 dB (E4)', ha='center', fontsize=6.5, color='#1f4e79')
ax.text(50, 41, 'E4: 0.5 coax/SMA + 0.5 switch + 0.3 mismatch + 0.7 modem = 2.0 dB; diplexer not in E4 (S8-DR-61)', ha='center', fontsize=7)
fig.tight_layout(); fig.savefig(OUT / 'fig_s8_12_1_feed_chain.png', dpi=200)
