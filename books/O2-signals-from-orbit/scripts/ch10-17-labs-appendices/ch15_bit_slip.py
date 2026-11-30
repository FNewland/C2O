"""ch15_bit_slip: delete channel bit 300 of the re-encoded T-MicroSat-2 frame (same encoding as ch15_runs),
descramble and NRZI-decode, and compare with the transmitted bits at the original and the shifted alignment."""
import numpy as np
from chain import *
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
fb = bytes_to_bits([0x7E]); body = stuff(bytes_to_bits(FRAME))
d = np.concatenate([np.tile(fb, 4), body, np.tile(fb, 2)])
lv = nrzi_enc(d); sc = scramble(lv)
r = np.delete(sc, 300); dh = nrzi_dec(descramble(r))
n = len(dh)
bad0 = np.flatnonzero(dh != d[:n])                  # original alignment
bad1 = np.flatnonzero(dh[:n] != d[1:n + 1])         # one bit later
print("original alignment: first error", bad0.min(), "n", len(bad0))
print("shifted alignment: last error", bad1[bad1 >= 300].max(), "errors after 318:", np.sum(bad1 > 318))
fig, ax = plt.subplots(figsize=(W, 1.75))
ax.vlines(bad0, 1.6, 2.4, color=MAG, lw=0.6); ax.vlines(bad1, 0.6, 1.4, color=TEAL, lw=0.6)
ax.axvline(300, color=INK, ls=":", lw=0.8); ax.text(304, 2.55, "one channel bit deleted here", fontsize=7.5, va="bottom")
ax.set_yticks([1, 2]); ax.set_yticklabels(["compared one\nbit later", "compared at the\noriginal position"])
ax.set_ylim(0.4, 2.95); ax.set_xlim(0, n); ax.grid(axis="y", visible=False)
ax.set_xlabel("decoded bit index (each tick: a bit that disagrees)")
save(fig, "ch15_bit_slip")
