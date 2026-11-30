"""ch16_asm_correlation: ASM 1ACFFC1D aperiodic autocorrelation; soft correlation of a simulated 3000-bit
BPSK stream at Es/N0 = 4 dB with the ASM at bit 700 and an inverted copy at bit 2100."""
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
asm = np.array([(0x1ACFFC1D >> (31 - i)) & 1 for i in range(32)]); a = 1 - 2 * asm
ac = np.correlate(a, a, "full"); lags = np.arange(-31, 32)
print("peak", ac.max(), "largest sidelobe", np.abs(ac[lags != 0]).max())
rng = np.random.default_rng(16)
N = 3000; bits = rng.integers(0, 2, N); bits[700:732] = asm; bits[2100:2132] = 1 - asm
sig = np.sqrt(1 / (2 * 10 ** 0.4)); y = (1 - 2 * bits) + sig * rng.normal(size=N)
c = np.correlate(y, a, "valid"); pos = np.arange(len(c))
thr = 24
over = np.flatnonzero(np.abs(c) >= thr); other = [p for p in over if abs(p - 700) > 2 and abs(p - 2100) > 2]
print("c[700] %.1f c[2100] %.1f; random crossings:" % (c[700], c[2100]), [(p, round(c[p], 1)) for p in other])
fig, (l, r) = plt.subplots(1, 2, figsize=(W, 2.1), gridspec_kw=dict(wspace=0.32, width_ratios=[1, 1.6]))
l.bar(lags, ac, width=0.8, color=TEAL)
l.set_xlabel("shift (bits)"); l.set_ylabel("correlation"); l.set_title("ASM with itself")
l.text(5, 25, f"peak {ac.max()}\nlargest\nsidelobe {np.abs(ac[lags != 0]).max()}", fontsize=7.5)
r.plot(pos, c, color=GREY, lw=0.4)
for s in (thr, -thr): r.axhline(s, color=ORANGE, ls="--", lw=0.9)
r.plot(700, c[700], "o", color=TEAL, ms=3.5); r.text(60, 40, f"marker: {c[700]:+.0f}".replace("-", "−"), color=TEAL, fontsize=7.5)
r.plot(2100, c[2100], "o", color=MAG, ms=3.5); r.text(2040, c[2100] - 3, f"inverted: {c[2100]:+.0f}".replace("-", "−"), color=MAG, fontsize=7.5, va="top", ha="right")
for p in other:
    r.plot(p, c[p], "s", color=ORANGE, ms=3.5); r.text(2980, 40, f"random: {c[p]:+.0f}".replace("-", "−"), color=ORANGE, fontsize=7.5, ha="right")
r.text(20, -thr - 3, f"threshold ±{thr}", color=ORANGE, fontsize=7.5, va="top")
r.set_ylim(-52, 52); r.set_xlabel("position in stream (bits)")
r.set_title("Noisy stream, Es/N0 = 4 dB")
save(fig, "ch16_asm_correlation")
