"""ch15_error_multiplication: flip channel bit 100 of a random scrambled stream; descramble and NRZI-decode."""
import numpy as np
from chain import *
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng = np.random.default_rng(7)
d = rng.integers(0, 2, 300).astype(np.uint8)
lv = nrzi_enc(d); s = scramble(lv)
r = s.copy(); r[100] ^= 1
lv2 = descramble(r); d2 = nrzi_dec(lv2)
rows = [("channel bits", np.flatnonzero(r != s)), ("after descrambler", np.flatnonzero(lv2 != lv)),
        ("after NRZI decode", np.flatnonzero(d2 != d))]
for n, e in rows: print(n, e - 100)
fig = plt.figure(figsize=(W, 1.3)); ax = fig.add_axes([0.41, 0.02, 0.57, 0.96])
for k, (name, e) in enumerate(rows):
    y = 2 - k
    ax.barh(y, 26, left=-3, height=0.22, color=COLORS["band"])
    for x in e - 100: ax.barh(y, 1, left=x - 0.5 + 0, height=0.6, color=MAG)
    ax.text(-3.8, y, f"{name} ({len(e)} error{'s' if len(e) > 1 else ''})", ha="right", va="center", fontsize=8, color=INK)
for x, lab in ((0.5, "0, 1"), (12.5, "12, 13"), (17.5, "17, 18")):
    ax.text(x, -0.62, lab, ha="center", va="top", fontsize=7.5, color=GREY)
ax.text(10, -1.25, "offset from the channel error (bits)", ha="center", va="top", fontsize=7.5, color=GREY)
ax.set_xlim(-3.5, 23); ax.set_ylim(-1.6, 2.5); ax.axis("off")
save(fig, "ch15_error_multiplication")
