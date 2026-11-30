"""Lab 15 figure: the 88 bits from 502 (first flag of the run found in step 3) at three stages: channel bits,
after the G3RUH descrambler, after NRZI decoding (flags boxed). Uses tms_hard.npy written by Lab 14 (run
lab14_timing.py first, which runs the lab's code) and the lab's own functions."""
import os
from sr3_common import *
from matplotlib.patches import Rectangle
wd = os.path.join(os.environ.get("SR3_TMP", "build/script_cache"), "l14v")
ch = np.load(os.path.join(wd, "tms_hard.npy")).astype(np.uint8)
FLAG = np.array([0, 1, 1, 1, 1, 1, 1, 0], np.uint8)
def descramble(r, hist=None):
    h = np.zeros(17, np.uint8) if hist is None else hist
    x = np.r_[h, r]
    return x[17:] ^ x[5:-12] ^ x[:-17]
def nrzi_decode(v, prev=0):
    return (1 ^ (v ^ np.r_[prev, v[:-1]])).astype(np.uint8)
de = descramble(ch); nr = nrzi_decode(de)
w = np.lib.stride_tricks.sliding_window_view(nr, 8); fl = np.flatnonzero((w == FLAG).all(1))
s0, n = 502, 88
fls = [f for f in fl if s0 <= f and f + 8 <= s0 + n]
print("flags in window:", fls, "-> frame starts at", fls[-1] + 8)
apply_style()
fig, ax = plt.subplots(figsize=(W, 1.25), layout="constrained")
rows = [("channel bits", ch), ("descrambled", de), ("NRZI decoded", nr)]
cw, rh, gap = 1.0, 0.8, 0.35
for r, (name, v) in enumerate(rows):
    y = -(r*(rh+gap))
    for i in range(n):
        ax.add_patch(Rectangle((i*cw, y), cw*0.86, rh, lw=0, color=TEAL if v[s0+i] else COLORS["band"]))
    ax.text(-1.2, y+rh/2, name, ha="right", va="center", fontsize=7.5)
yb = -(2*(rh+gap))
for f in fls:
    ax.add_patch(Rectangle(((f-s0)*cw-0.12, yb-0.12), 8*cw, rh+0.24, fill=False, ec=MAG, lw=0.9))
xs = (fls[-1]+8-s0)*cw - 0.07
ax.plot([xs, xs], [yb-0.3, rh+0.25], color=INK, lw=1.1)
ax.text(xs+0.6, rh+0.3, "frame starts (bit %d)" % (fls[-1]+8), color=INK, fontsize=7.5, va="bottom")
ax.text(0, rh+0.3, "flags (0x7E) boxed", color=MAG, fontsize=7.5, va="bottom")
ax.set_xlim(-0.5, n*cw+0.3); ax.set_ylim(yb-0.4, rh+1.05); ax.axis("off")
save(fig, "lab15_rows")
