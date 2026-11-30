"""ch17_example_ledger: waterfall redrawn from the numbers printed in the rev 3 figure (Appendix D, workstream 3);
no new data. PPV limit -7.85 dB; steps sum to +10.05 dB."""
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
ppv = -7.85
steps = [("code alone vs PPV", 5.59), ("waveform, matched filter,\ndemodulator", 0.22), ("carrier phase estimate", 0.08),
         ("carrier frequency +\nDoppler-rate estimate", 0.18), ("frame sync search", 0.00),
         ("timing + integration", -0.08), ("symbol-rate estimate", 0.00), ("burst detection", 4.06)]
print("sum of steps %.2f dB; full receiver at %.2f dB" % (sum(s for _, s in steps), ppv + sum(s for _, s in steps)))
fig = plt.figure(figsize=(W, 2.9)); ax = fig.add_axes([0.35, 0.15, 0.62, 0.75])
x = ppv
for i, (lab, d) in enumerate(steps):
    y = len(steps) - 1 - i
    c = TEAL if i == 0 else (MAG if d >= 0.15 else GREY)
    ax.barh(y, d, left=x, height=0.6, color=c)
    x += d
    ax.plot([x, x], [y - 0.35, y + 0.35], color=INK, lw=0.9)
    ax.text(x + 0.15, y, f"{d:+.2f} dB".replace("-", "−"), va="center", fontsize=7.5)
ax.axvline(ppv, color=INK, ls="--", lw=0.9)
ax.text(ppv + 0.12, len(steps) - 0.45, "PPV limit −7.85 dB", fontsize=7.5, va="bottom")
ax.set_yticks(range(len(steps))); ax.set_yticklabels([s for s, _ in steps][::-1], fontsize=7.5)
ax.set_ylim(-0.6, len(steps) + 0.1); ax.set_axisbelow(True); ax.set_xlim(-8.5, 4.2); ax.grid(axis="y", visible=False)
ax.set_xlabel("Es/N0 at 50 % FER (dB per channel symbol)")
ax.set_title("BPSK RRC 0.35, RS + conv: 10.05 dB above PPV")
save(fig, "ch17_example_ledger")
