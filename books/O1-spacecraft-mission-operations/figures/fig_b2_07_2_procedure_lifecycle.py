"""Figure 7.2 — The procedure lifecycle (Chapter 7 §7.6.2). Generic, from the
chapter's description (drafting, desk and database checks, simulator validation,
approval, release, flight, findings; urgent in-flight path). No figure copied."""
import math
from b2_common import *

NAME = "fig_b2_07_2_procedure_lifecycle"
H = 4.55
fig, ax = canvas(H)
steps = ["Need identified\n(design, anomaly, lesson,\nsoftware change)", "Draft", "Desk check", "Database\ncheck",
         "Simulator\nvalidation", "Approval\nboard", "Release to the\noperational set\n(revision n+1)", "Flown"]
cx, cy, rx, ry = 1.85, 2.42, 1.22, 1.45
B_ = []
for k, s_ in enumerate(steps):
    a = math.radians(90 - k * 360 / len(steps))
    x, y = cx + rx * math.cos(a), cy + ry * math.sin(a) + (0.30 if k == 0 else 0.0)
    B_.append(cbox(ax, x, y, s_, face=BAND if k else SEV_Y, edge=BLUE if k else GOLD, lw=1.0, minw=0.80))
for k in range(len(B_)):
    a, b = B_[k], B_[(k + 1) % len(B_)]
    # connect nearest edges along the ring
    ax0, ay0 = a.cx, a.cy
    bx0, by0 = b.cx, b.cy
    dx, dy = bx0 - ax0, by0 - ay0
    def edge(bb, ux, uy):
        sx = (bb.w / 2) / abs(ux) if ux else 1e9
        sy = (bb.h / 2) / abs(uy) if uy else 1e9
        s_ = min(sx, sy)
        return (bb.cx + ux * s_, bb.cy + uy * s_)
    n = math.hypot(dx, dy)
    p0 = edge(a, dx / n, dy / n)
    p1 = edge(b, -dx / n, -dy / n)
    arrow(ax, p0, p1, color=GREEN if k == len(B_) - 1 else INK, lw=1.0)
label(ax, cx, cy + 0.05, "findings feed\nthe next need", fs=FS_SMALL, color=GREEN, italic=True)
# urgent in-flight branch on the right
ux = 4.55
U = [cbox(ax, ux, 4.15, "Urgent in-flight\nchange: draft", w=1.30, face="white", edge=SEV_R_EDGE),
     cbox(ax, ux, 3.35, "Simulator check", w=1.30, face="white", edge=SEV_R_EDGE),
     cbox(ax, ux, 2.50, "FD and spacecraft\nengineer approve", w=1.30, face="white", edge=SEV_R_EDGE),
     cbox(ax, ux, 1.65, "Flown once", w=1.30, face="white", edge=SEV_R_EDGE),
     cbox(ax, ux, 0.82, "Formal review\nafterwards", w=1.30, face="white", edge=SEV_R_EDGE)]
for a, b in zip(U, U[1:]):
    arrow(ax, a.Bm, b.T, color=SEV_R_EDGE, lw=1.0)
arrow(ax, U[-1].L, (B_[0].r + 0.02, B_[0].cy - 0.05), color=SEV_R_EDGE, lw=0.9, dashed=True, rad=-0.0) if False else None
line(ax, [U[-1].l, 3.70, 3.70], [U[-1].cy, U[-1].cy, 0.18], color=SEV_R_EDGE, lw=0.9, dashed=True)
line(ax, [3.70, 0.12, 0.12], [0.18, 0.18, B_[0].cy], color=SEV_R_EDGE, lw=0.9, dashed=True)
arrow(ax, (0.12, B_[0].cy), (B_[0].l, B_[0].cy), color=SEV_R_EDGE, lw=0.9, dashed=True)
label(ax, 1.90, 0.24, "the review feeds the normal loop", fs=FS_SMALL, color=SEV_R_EDGE, va="bottom",
      italic=True, bg="white")
save(fig, NAME)
