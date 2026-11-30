"""Figure 9.2 — Conjunction response flow (Chapter 9 §9.6). Steps from §9.6
(triage, track, assess, decide at the manoeuvre commitment point, screen,
coordinate, execute, share). The 1e-4 threshold is the example quoted in §9.6
from NASA's public CA handbook; the one-orbit lead-time note is the chapter's
EOSAT-1 result (§9.6.3). Drawn from the text; no figure copied."""
from b2_common import *

NAME = "fig_b2_09_2_conjunction_flow"
H = 5.60
fig, ax = canvas(H)
cx = 1.55
k = dict(face=BAND, edge=BLUE, lw=1.0, w=2.70)
A = cbox(ax, cx, 5.30, "Conjunction data message (CDM)\nreceived from the screening service", face=INK, edge=INK,
         color="white", w=2.70)
T = cbox(ax, cx, 4.62, "Triage: credible and inside the review\nhorizon? (object, TCA, miss distance,\ndata quality)", **k)
Tr = cbox(ax, cx, 3.85, "Track: Pc and miss distance across\nsuccessive CDMs", **k)
As = cbox(ax, cx, 3.18, "Assess: Pc against the threshold (e.g. 1 × 10⁻⁴);\ncovariance, own-orbit freshness,"
          " planned burns", face=BAND, edge=BLUE, lw=1.0, w=2.95)
D = (cx, 2.35)
diamond(ax, D[0], D[1], 2.10, 0.78, "Manoeuvre\ncommitment point:\nabove threshold?", fs=FS_SMALL, face="white",
        edge=ORANGE)
M = cbox(ax, cx, 1.45, "No: monitor to TCA,\nthen close the event", face="white", edge=GREEN, w=2.00)
for a, b in ((A, T), (T, Tr), (Tr, As)):
    arrow(ax, a.Bm, b.T, color=INK, lw=1.0)
arrow(ax, As.Bm, (D[0], D[1] + 0.39), color=INK, lw=1.0)
arrow(ax, (D[0], D[1] - 0.39), M.T, color=GREEN, lw=1.0)
label(ax, D[0] + 0.06, D[1] - 0.47, "no", fs=FS_SMALL, ha="left", color=GREEN)
label(ax, cx + 1.40, 4.62, "not credible:\nclose", fs=FS_SMALL, ha="left", color=GREY, italic=True, ls=1.05)
arrow(ax, T.R, (cx + 1.38, 4.62), color=GREY, lw=0.9)
# yes branch on the right, top to bottom
rx = 4.30
steps = ["Design avoidance options", "Screen each option\n(no new conjunction)",
         "Flight Director decides\n(with the Mission Manager)", "Coordinate with the other\noperator, if active",
         "Upload and execute\n(NOM-004 / NOM-013)", "Post-burn orbit\ndetermination", "Share the new\nephemeris; close"]
ys = [3.95, 3.40, 2.78, 2.16, 1.54, 0.95, 0.38]
prev = None
for s_, y in zip(steps, ys):
    b_ = cbox(ax, rx, y, s_, face="white", edge=ORANGE, w=1.80)
    if prev is not None:
        arrow(ax, prev.Bm, b_.T, color=ORANGE, lw=1.0)
    else:
        first = b_
    prev = b_
line(ax, [D[0] + 1.05, 3.10, 3.10], [D[1], D[1], first.cy], color=ORANGE, lw=1.0)
arrow(ax, (3.10, first.cy), first.L, color=ORANGE, lw=1.0)
label(ax, D[0] + 1.10, D[1] + 0.05, "yes", fs=FS_SMALL, ha="left", va="bottom", color=ORANGE)
box(ax, 0.10, 0.10, 2.70, 0.62, "Lead time under one orbit: an avoidance\nmanoeuvre is no longer effective for "
    "EOSAT-1", face="white", edge=SEV_R_EDGE, fs=FS_SMALL, dashed=True)
save(fig, NAME)
