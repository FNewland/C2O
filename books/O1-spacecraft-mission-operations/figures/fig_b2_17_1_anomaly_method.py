"""Figure 17.1 — The anomaly method (Chapter 17 §17.2, Table 17.2): the five
steps, their questions, the two feedback paths and the time scales. Drawn from
the chapter text."""
from b2_common import *

NAME = "fig_b2_17_1_anomaly_method"
steps = [("1  Detect", "Is something\nwrong, and\nhow badly?"), ("2  Make safe", "Will it\nsurvive to the\nnext contact?"),
         ("3  Diagnose", "What\nhappened,\nand why?"), ("4  Recover", "How do we get\nback without\nmaking it worse?"),
         ("5  Close out", "What changes\nso it does not\nhappen again?")]
H = 3.30
fig, ax = canvas(H)
bw, gap = 0.96, 0.11
x0 = (W - 5 * bw - 4 * gap) / 2
yb, bh = 1.55, 0.40
B_ = []
for i, (n, q) in enumerate(steps):
    x = x0 + i * (bw + gap)
    col = [SEV_O, SEV_O, BAND, BAND, "#e6f2e6"][i]
    box(ax, x, yb, bw, bh, n, face=col, edge=BLUE, fs=FS_SMALL, weight="bold")
    label(ax, x + bw / 2, yb - 0.06, q, fs=FS_SMALL, va="top", italic=True, ls=1.05)
    B_.append(x)
    if i:
        arrow(ax, (x - gap, yb + bh / 2), (x, yb + bh / 2), color=INK, lw=1.2)
# feedback arrows above the boxes
def back(i, j, text, h):
    xa, xb = B_[i] + bw / 2, B_[j] + bw / 2
    line(ax, [xa, xa, xb], [yb + bh, yb + bh + h, yb + bh + h], color=SEV_R_EDGE, lw=1.0, dashed=True)
    arrow(ax, (xb, yb + bh + h), (xb, yb + bh), color=SEV_R_EDGE, lw=1.0, dashed=True)
    label(ax, (xa + xb) / 2, yb + bh + h + 0.04, text, fs=FS_SMALL, va="bottom", color=SEV_R_EDGE, ls=1.0)


back(2, 1, "new evidence:\nthe state is not safe", 0.22)
back(3, 2, "recurrence or\nunexpected result", 0.46)
# time-scale brackets on top
def brack(i0, i1, text, y):
    xa, xb = B_[i0] + 0.03, B_[i1] + bw - 0.03
    line(ax, [xa, xa, xb, xb], [y - 0.05, y, y, y - 0.05], color=GREY, lw=0.9)
    label(ax, (xa + xb) / 2, y + 0.04, text, fs=FS_SMALL, va="bottom", color=GREY, ls=1.0)


brack(0, 1, "minutes: in the pass", 2.98)
brack(2, 3, "hours to days: between passes,\nwith the backroom", 2.98)
brack(4, 4, "days to weeks:\nreview board", 2.98)
box(ax, B_[1] - 0.40, 0.10, 2.35, 0.50, "On-board autonomy may already have\nmade it safe: find out first",
    face="white", edge=ORANGE, fs=FS_SMALL, dashed=True)
arrow(ax, (B_[1] + bw / 2, 0.60), (B_[1] + bw / 2, 0.80), color=ORANGE, lw=0.9)
save(fig, NAME)
