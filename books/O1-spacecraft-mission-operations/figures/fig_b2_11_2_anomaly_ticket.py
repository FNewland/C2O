"""Figure 11.2 — The lifecycle of an anomaly ticket (Chapter 11 §11.6). Generic,
from the chapter text (consistent with ECSS-E-ST-70C anomaly handling, named
only). Severity colours as the cards use them (orange/red pass the ARB)."""
from b2_common import *

NAME = "fig_b2_11_2_anomaly_ticket"
H = 4.90
fig, ax = canvas(H)
cx = 1.55
w = 2.30
seq = [("DETECTED", "white"), ("OPEN: ticket raised, severity set", BAND), ("SAFE: make-safe action confirmed", BAND),
       ("INVESTIGATING", BAND), ("ROOT CAUSE IDENTIFIED\n(or unknown, accepted by the ARB)", BAND),
       ("CORRECTIVE ACTION: change requests to\nprocedures, limits, software, training", BAND),
       ("VERIFIED: the action is shown to work", BAND), ("CLOSED", "#e6f2e6")]
y = H - 0.25
B_ = []
for t, f in seq:
    b_ = cbox(ax, cx, y, t, w=w if "\n" not in t else w + 0.35, face=f, edge=GREEN if t == "CLOSED" else BLUE)
    if B_:
        arrow(ax, B_[-1].Bm, b_.T, color=INK, lw=1.0)
    B_.append(b_)
    y = b_.b - 0.17 - th(seq[min(len(B_), len(seq) - 1)][0], FS_SMALL) / 2 - 0.06
# side states
dup = cbox(ax, 4.30, B_[1].cy, "DUPLICATE / LINKED:\nmerged into an\nexisting ticket", w=1.55, face="white",
           edge=GREY, dashed=True)
arrow(ax, B_[1].R, dup.L, color=GREY, lw=0.9, dashed=True)
arb = cbox(ax, 4.30, (B_[3].cy + B_[6].cy) / 2, "ARB REVIEW\n(orange and red\nseverity) before\nclosure", w=1.55,
           face=SEV_O, edge=ORANGE)
line(ax, [B_[3].r, 3.30, 3.30], [B_[3].cy, B_[3].cy, arb.cy + 0.15], color=ORANGE, lw=1.0)
arrow(ax, (3.30, arb.cy + 0.15), (arb.l, arb.cy + 0.15), color=ORANGE, lw=1.0)
line(ax, [arb.cx, arb.cx], [arb.b, B_[7].cy], color=ORANGE, lw=1.0)
arrow(ax, (arb.cx, B_[7].cy), B_[7].R, color=ORANGE, lw=1.0)
rec = cbox(ax, 4.30, B_[7].cy - 0.62, "RECURRED: reopened,\nlinked to the earlier\nticket", w=1.55, face="white",
           edge=SEV_R_EDGE)
ll = cbox(ax, cx, B_[7].cy - 0.62, "Lesson learned", w=1.40, face="white", edge=GREEN)
arrow(ax, B_[7].Bm, ll.T, color=GREEN, lw=1.0)
line(ax, [rec.r, W - 0.06, W - 0.06], [rec.cy, rec.cy, B_[3].cy - 0.25], color=SEV_R_EDGE, lw=0.9, dashed=True)
arrow(ax, (W - 0.06, B_[3].cy - 0.25), (B_[3].r + 0.18, B_[3].cy - 0.25), color=SEV_R_EDGE, lw=0.9,
      dashed=True)
line(ax, [B_[7].r, 3.45, 3.45], [B_[7].cy - 0.08, B_[7].cy - 0.08, rec.cy], color=SEV_R_EDGE, lw=0.9)
arrow(ax, (3.45, rec.cy), rec.L, color=SEV_R_EDGE, lw=0.9)
label(ax, 3.50, B_[7].cy - 0.20, "recurrence", fs=FS_SMALL, ha="left", va="center", color=SEV_R_EDGE, italic=True)
assert rec.b > 0.02, rec.b
save(fig, NAME)
