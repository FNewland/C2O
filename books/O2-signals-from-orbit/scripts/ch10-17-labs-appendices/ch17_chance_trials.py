"""ch17_chance_trials: port of tools/figs_rev3/rev3_figs.py part 3 to the 4.43 in page (content unchanged)."""
import numpy as np, math
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
N = np.logspace(2, 6.3, 300); P = 1 - np.exp(-N / 65536.)
fig, a = plt.subplots(figsize=(W, 3.05))
a.loglog(N, P, color=TEAL, lw=1.3, label="CRC-16 alone: 1 − exp(−N/65 536)")
a.loglog(N, 1 - np.exp(-N / 65536. / 2 ** 22), color=ORANGE, lw=1.3, ls="--", label="CRC-16 + a legal AX.25 address (~22 more bits)")
pts = ((2427, "2 427 (Appendix D, GEOSCAN): 0.04"), (5027, "5 027 (Worked example C.1): 0.08"),
       (15000, "15 000 (Worked example C.2): 0.21"), (1e5, "100 000 (a long search): 0.78"))
for i, (n, lab) in enumerate(pts):
    pp = 1 - math.exp(-n / 65536.); L = "ABCD"[i]
    a.plot([n], [pp], "o", color=MAG, ms=3.5)
    a.text(n / 1.25, pp * 2.2, L, color=MAG, fontsize=7.5, ha="right", va="bottom", fontweight="bold")
    a.text(1.4e2, 10 ** (-3.6 - 0.75 * i), f"{L}  {lab}", color=MAG, fontsize=7.5)
a.set_xlabel("distinct candidate frames tried, N"); a.set_ylabel("P(at least one false pass)")
a.legend(loc="upper center", bbox_to_anchor=(0.45, -0.2), labelspacing=0.2)
fig.tight_layout(); a.set_ylim(1e-9, 3)
save(fig, "ch17_chance_trials")
