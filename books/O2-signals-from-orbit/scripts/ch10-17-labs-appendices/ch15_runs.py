"""ch15_runs: the real 82-byte T-MicroSat-2 frame re-encoded (4 flags before, 2 after; NRZI from level 0;
scrambler from an all-zero register). These choices reproduce the text's numbers: NRZI longest run 7 bits,
transition density 0.74; scrambled longest run 10 bits, density 0.50."""
import numpy as np
from chain import *
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
fb = bytes_to_bits([0x7E]); body = stuff(bytes_to_bits(FRAME))
d = np.concatenate([np.tile(fb, 4), body, np.tile(fb, 2)])
lv = nrzi_enc(d); sc = scramble(lv)
def runs(x):
    idx = np.flatnonzero(np.diff(x)) + 1; return np.diff(np.r_[0, idx, len(x)])
rn, rs = runs(lv), runs(sc)
print("NRZI: longest", rn.max(), "density %.3f" % np.mean(lv[1:] != lv[:-1]),
      "| scrambled: longest", rs.max(), "density %.3f" % np.mean(sc[1:] != sc[:-1]))
# a 128-bit stretch starting at the first of the 14 zero bytes (frame byte 32)
raw = bytes_to_bits(FRAME); cnt = 0; run = 0; pos = {}
for i, b in enumerate(raw):                     # map data-bit index -> on-air index (stuffing)
    pos[i] = i + cnt; run = run + 1 if b else 0
    if run == 5: cnt += 1; run = 0
a0 = 32 + pos[32 * 8]; seg = slice(a0, a0 + 128)
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.15), gridspec_kw=dict(wspace=0.35, width_ratios=[1.25, 1]))
t = np.arange(128)
a.step(t, lv[seg] * 0.8 + 1.2, where="post", color=MAG, lw=0.6)
a.step(t, sc[seg] * 0.8, where="post", color=TEAL, lw=0.6)
a.set_yticks([0.4, 1.6]); a.set_yticklabels(["scram-\nbled", "NRZI"]); a.grid(False)
a.set_xlabel("bit (14 zero bytes, then 0x11)"); a.set_xlim(0, 128); a.set_ylim(-0.15, 2.15)
a.set_title("Zero bytes: NRZI toggles,\nscrambled looks random")
L = 11; h1 = np.bincount(rn, minlength=L + 1)[1:L + 1]; h2 = np.bincount(rs, minlength=L + 1)[1:L + 1]
k = np.arange(1, L + 1)
b.bar(k - 0.2, h1, 0.4, color=MAG, label="NRZI"); b.bar(k + 0.2, h2, 0.4, color=TEAL, label="scrambled")
b.set_xticks([1, 3, 5, 7, 9, 11]); b.set_xlabel("run length (bits)"); b.set_ylabel("runs")
b.set_title(f"Longest run: {rn.max()} bits\nvs {rs.max()} (scrambled)")
b.legend(loc="upper right", labelspacing=0.2, handlelength=1.2)
save(fig, "ch15_runs")
