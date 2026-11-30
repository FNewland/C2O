"""Figure 8.4 — A daily planning cycle for a small LEO mission (Chapter 8 §8.6).
Generic and illustrative: the order of the day's activities from the chapter;
clock times are indicative only. EOSAT-1 planner horizon 24 h (planner.yaml)."""
from b2_common import *

NAME = "fig_b2_08_4_daily_cycle"
items = [  # (start h, end h, text, colour)
    (6.5, 8.5, "Overnight passes reviewed: plan vs actual,\npass reports, anomalies", BLUE),
    (7.5, 9.0, "Flight dynamics delivers orbit, pass and\neclipse predictions", PURPLE),
    (9.0, 11.0, "Planner builds the next 24–48 h plan;\nconstraint check", GREEN),
    (11.0, 12.0, "Flight Director reviews and approves", ORANGE),
    (12.5, 14.0, "Uplink on a worked pass; schedule verified", BLUE),
    (14.0, 21.0, "Worked passes; unattended passes with\nautomatic monitoring", GREY),
    (21.0, 23.0, "Daily operations report; handover", GOLD),
]
rh = 0.40
H = 0.55 + rh * len(items) + 0.30
fig, ax = canvas(H)
x0, x1 = 2.75, 5.05
X = lambda h: x0 + (x1 - x0) * (h - 6) / 18.0
ytop = H - 0.30
for a, b, t in ((6, 12, "Morning"), (12, 15, "Noon"), (15, 24, "Afternoon, evening")):
    ax.add_patch(Rectangle((X(a), ytop + 0.02), X(b) - X(a), 0.24, facecolor=BAND, edgecolor="white", lw=1.0))
    label(ax, (X(a) + X(b)) / 2, ytop + 0.14, t, fs=FS_SMALL, weight="bold")
for i, (a, b, t, c) in enumerate(items):
    y = ytop - (i + 1) * rh
    if i % 2 == 0:
        ax.add_patch(Rectangle((0.04, y), x1 - 0.04 + 0.04, rh, facecolor="#f5f6f8", edgecolor="none", zorder=0.3))
    label(ax, 0.08, y + rh / 2, t, fs=FS_SMALL, ha="left", ls=1.05)
    ax.add_patch(Rectangle((X(a), y + 0.08), X(b) - X(a), rh - 0.16, facecolor=c, edgecolor=c, zorder=2))
yb = ytop - len(items) * rh
line(ax, [x0, x1], [yb, yb], color=INK, lw=0.8)
for h in range(6, 25, 6):
    line(ax, [X(h), X(h)], [yb - 0.05, yb], color=INK, lw=0.8)
    line(ax, [X(h), X(h)], [yb, ytop], color=GREY_L, lw=0.5, z=0.5)
    label(ax, X(h), yb - 0.08, f"{h:02d}:00", fs=FS_SMALL, va="top")
label(ax, 0.08, yb - 0.08, "Illustrative clock times", fs=FS_SMALL, ha="left", va="top", italic=True, color=GREY)
save(fig, NAME)
