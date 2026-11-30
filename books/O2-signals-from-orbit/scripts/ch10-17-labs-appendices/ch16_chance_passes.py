"""ch16_chance_passes: CRC-16 (AX.25 FCS, CRC-16/X.25) false passes of random 82-byte strings vs the chance line."""
import numpy as np
from scipy.stats import poisson
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
T = np.zeros(256, np.uint32)
for i in range(256):
    c = i
    for _ in range(8): c = (c >> 1) ^ 0x8408 if c & 1 else c >> 1
    T[i] = c
def fcs_ok(block):                         # block: (n, 82) uint8; FCS sent low byte first
    crc = np.full(block.shape[0], 0xFFFF, np.uint32)
    for j in range(80): crc = (crc >> 8) ^ T[(crc ^ block[:, j]) & 0xFF]
    fcs = (~crc) & 0xFFFF
    return (block[:, 80] == (fcs & 0xFF)) & (block[:, 81] == (fcs >> 8))
# check on the real T-MicroSat-2 frame
from chain import FRAME
assert fcs_ok(np.frombuffer(FRAME, np.uint8)[None, :])[0]
rng = np.random.default_rng(42)
Ns = [10_000, 30_000, 100_000, 300_000, 1_000_000, 4_000_000]; hits = []
for N in Ns:
    k = 0
    for s in range(0, N, 500_000):
        n = min(500_000, N - s); k += int(fcs_ok(rng.integers(0, 256, (n, 82), dtype=np.uint8)).sum())
    hits.append(k); print(N, k, "expected %.2f" % (N / 65536))
x = np.logspace(3, 7, 300); lam = x / 65536
fig, ax = plt.subplots(figsize=(W, 2.6))
ax.fill_between(x, np.maximum(poisson.ppf(0.025, lam), 0.1), np.maximum(poisson.ppf(0.975, lam), 0.1), color=TEAL, alpha=0.18, lw=0, label="95 % range of a Poisson count")
ax.loglog(x, lam, color=TEAL, label="chance: candidates / 65 536")
ax.loglog(Ns, np.maximum(hits, 0.1), "^", color=MAG, ms=5, label="random strings, Monte Carlo")
ax.axhline(1, color=GREY, ls=":", lw=0.8); ax.text(1.2e3, 1.15, "one false frame", fontsize=7.5, color=GREY)
ax.set_ylim(0.08, 300); ax.set_xlim(7e2, 1.2e7)
ax.set_xlabel("candidate frames handed to a CRC-16 check"); ax.set_ylabel("false passes")
ax.legend(loc="upper left", labelspacing=0.2)
save(fig, "ch16_chance_passes")
