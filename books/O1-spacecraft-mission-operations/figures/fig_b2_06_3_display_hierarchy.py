"""Figure 6.3 — The four-level display hierarchy (Chapter 6 §6.4.2). Levels and
EOSAT-1 examples from §6.4.2. Generic."""
from b2_common import *

NAME = "fig_b2_06_3_display_hierarchy"
H = 3.45
fig, ax = canvas(H)
tiers = [("Level 1  Overview", "Is the spacecraft well?", "spacecraft overview,\npass countdown,\nalarm summary"),
         ("Level 2  Subsystem", "Where is the problem?", "power-flow mimic,\nattitude view,\nthermal zones"),
         ("Level 3  Unit", "What is this unit doing?", "one reaction wheel,\none heater circuit,\nthe transponder"),
         ("Level 4  Detail", "What exactly is the value?", "parameter tables,\nraw values,\non-demand reads")]
cx = 2.25
top, th_ = H - 0.20, 0.79
for i, (name, q, ex) in enumerate(tiers):
    yt = top - i * th_
    yb = yt - th_ + 0.06
    half_t = 0.55 + i * 0.26
    half_b = 0.55 + (i + 1) * 0.26 - 0.04
    face = [BAND, "#dbe5f1", "#cbd9ea", "#bcd0e6"][i]
    ax.add_patch(Polygon([(cx - half_b, yb), (cx + half_b, yb), (cx + half_t, yt), (cx - half_t, yt)],
                         closed=True, facecolor=face, edgecolor=BLUE, lw=1.0, zorder=2))
    label(ax, cx, yt - 0.20, name, fs=FS_SMALL, weight="bold")
    label(ax, cx, yt - 0.42, q, fs=FS_SMALL, italic=True)
    label(ax, 3.92, (yt + yb) / 2, ex, fs=FS_SMALL, ha="left", ls=1.05)
    line(ax, [cx + (half_t + half_b) / 2 + 0.04, 3.86], [(yt + yb) / 2, (yt + yb) / 2], color=GREY_L, lw=0.7)
label(ax, 3.92, H - 0.02, "EOSAT-1 examples", fs=FS_SMALL, ha="left", va="top", color=GREY, italic=True)
# navigation arrows on the left
arrow(ax, (0.26, top - 0.25), (0.26, top - 4 * th_ + 0.25), color=ORANGE, lw=1.4)
label(ax, 0.12, top - 2 * th_, "diagnose (down)", fs=FS_SMALL, rot=90, color=ORANGE)
arrow(ax, (0.46, top - 4 * th_ + 0.25), (0.46, top - 0.25), color=GREEN, lw=1.4)
label(ax, 0.60, top - 2 * th_ - 0.05, "keep the picture (up)", fs=FS_SMALL, rot=90, color=GREEN)
save(fig, NAME)
