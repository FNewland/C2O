"""Figure 5.2 — Sequence of a GO/NO-GO poll (Chapter 5 §5.5.1, steps 1-6).
Example: payload power on, polled positions per the GO/NO-GO matrix
(mcs/gonogo_matrix.yaml, Chapter 4 Table 4.4). Generic sequence."""
from b2_common import *

NAME = "fig_b2_05_2_gonogo_poll"
H = 5.92
fig, ax = canvas(H)
lanes = ["Owner console\n(e.g. Payload)", "Flight\nDirector", "Polled positions\n(Power & Thermal,\n"
         "Flight Dynamics (AOCS),\nFDIR / Systems)", "MCS log"]
xs = [0.66, 1.92, 3.30, 4.70]
ws = [1.22, 1.00, 1.56, 0.96]
ytop = H - 0.06
hh = 0.74
for x, w, n in zip(xs, ws, lanes):
    box(ax, x - w / 2, ytop - hh, w, hh, n, face=BAND, edge=BLUE, fs=FS_SMALL, lw=0.9)
    line(ax, [x, x], [ytop - hh, 0.06], color=GREY_L, lw=1.0, z=0.8)

y = ytop - hh - 0.12


def msg(i, j, text, col=INK, log=True, dashed=False):
    global y
    h = th(text, FS_SMALL, 1.1)
    label(ax, (xs[i] + xs[j]) / 2, y, text, fs=FS_SMALL, va="top", color=col, bg="white", ls=1.1)
    y -= h + 0.04
    arrow(ax, (xs[i], y), (xs[j], y), color=col, lw=1.0, dashed=dashed)
    if log:
        ax.add_patch(Circle((xs[3], y), 0.04, facecolor=GREEN, edgecolor=GREEN, zorder=3))
        line(ax, [max(xs[i], xs[j]), xs[3]], [y, y], color=GREEN, lw=0.6, dashed=True, z=1)
    y -= 0.13


msg(0, 1, "request: GO for payload power on?", log=False)
msg(1, 2, "1  “All positions, Flight — GO/NO-GO\nfor payload power on”")
msg(2, 1, "2  answers in fixed order:\n“go”, “no-go” + reason, or “hold” + reason")
# decision diamond on the FD lane
dy = 0.36
diamond(ax, xs[1], y - dy, 0.86, 0.62, "all GO?", fs=FS_SMALL, face="white", edge=ORANGE)
yd = y - dy
# no branch to the right
arrow(ax, (xs[1] + 0.43, yd), (xs[2] - 0.60, yd), color=SEV_R_EDGE, lw=1.0)
label(ax, xs[1] + 0.50, yd + 0.04, "no", fs=FS_SMALL, ha="left", va="bottom", color=SEV_R_EDGE)
box(ax, xs[2] - 0.60, yd - 0.26, 1.85, 0.52, "investigate the reason;\nre-poll or abandon", face="white",
    edge=SEV_R_EDGE, fs=FS_SMALL, lw=0.9)
y = yd - 0.31 - 0.10
label(ax, xs[1] + 0.06, y + 0.02, "yes", fs=FS_SMALL, ha="left", va="top", color=GREEN)
y -= 0.20
msg(1, 0, "3  “Go for payload power on”")
msg(0, 1, "4  read-back: “Flight, Payload —\ngoing for payload power on”")
# command and verification on the owner lane
box(ax, xs[0] - 0.62, y - 0.42, 1.24, 0.42, "command sent;\nverification report", face="white",
    edge=INK, fs=FS_SMALL, lw=0.9)
ax.add_patch(Circle((xs[3], y - 0.20), 0.04, facecolor=GREEN, edgecolor=GREEN, zorder=3))
line(ax, [xs[0] + 0.58, xs[3]], [y - 0.20, y - 0.20], color=GREEN, lw=0.6, dashed=True, z=1)
y -= 0.55
msg(0, 1, "5  “Flight, Payload — payload power on,\ncurrent nominal”")
box(ax, xs[3] - 0.50, y - 0.62, 1.00, 0.62, "6  logged: time,\npositions polled,\nanswers, result", face="white",
    edge=GREEN, fs=FS_SMALL, lw=0.9)
label(ax, 0.06, 0.10, "● = entry in the MCS log", fs=FS_SMALL, ha="left", va="bottom", color=GREEN)
assert y - 0.62 > 0.25, y
save(fig, NAME)
