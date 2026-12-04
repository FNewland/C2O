#!/usr/bin/env python3
"""Figure 14.2: structure of a recovery block (checkpoint, primary, acceptance test,
rollback, alternate), after the description in Torres-Pomales (2000), redrawn."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(9.5, 4.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
box(ax, 0.2, 2.0, 1.6, 1.0, "establish\ncheckpoint\n(save state)", fc="white", fs=8)
box(ax, 2.3, 3.2, 1.8, 1.0, "primary\nalgorithm", fs=8.5)
box(ax, 2.3, 0.8, 1.8, 1.0, "alternate\nalgorithm k", fs=8.5)
box(ax, 4.8, 2.0, 1.8, 1.0, "acceptance\ntest", fc=COLORS["band_2"], ec=COLORS["accent_2"], fs=8.5)
box(ax, 7.4, 3.2, 2.2, 1.0, "pass: discard\ncheckpoint, continue", fc="white", fs=8)
box(ax, 7.4, 0.8, 2.2, 1.0, "fail and no alternate\nleft: signal failure\n(raise event, FDIR)", fc="white", fs=7.6)
arrow(ax, (1.8, 2.7), (2.3, 3.6)); arrow(ax, (4.1, 3.6), (4.8, 2.8))
arrow(ax, (6.6, 2.8), (7.4, 3.6), "pass", off=(-0.1, 0.05))
arrow(ax, (6.6, 2.2), (7.4, 1.3), "fail, none left", off=(0.75, -0.1))
arrow(ax, (5.7, 2.0), (4.1, 1.3), "fail: roll back to\ncheckpoint, try next", off=(0.2, -0.65))
arrow(ax, (4.1, 1.1), (4.8, 2.2))
save(fig, "fig_s7_14_2_rb")
