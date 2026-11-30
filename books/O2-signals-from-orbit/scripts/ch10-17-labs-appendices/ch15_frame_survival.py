"""ch15_frame_survival: P(82-byte frame passes) vs channel BER, (1-p)^676 with G3RUH+NRZI vs (1-p)^659 without."""
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
p = np.logspace(-5, -1.5, 400)
fig, ax = plt.subplots(figsize=(W, 2.2))
ax.semilogx(p, (1 - p) ** 676, color=TEAL, label="G3RUH + NRZI: 659 + 17 bits right")
ax.semilogx(p, (1 - p) ** 659, color=MAG, ls="--", label="no scrambler: 659 bits right")
ax.set_xlabel("channel bit error rate"); ax.set_ylabel("P(frame passes FCS)"); ax.set_ylim(-0.02, 1.03)
ax.legend(loc="lower left", labelspacing=0.2)
save(fig, "ch15_frame_survival")
