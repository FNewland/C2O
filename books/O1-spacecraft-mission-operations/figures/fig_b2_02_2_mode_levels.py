"""Figure 2.2 — The three levels of EOSAT-1 modes (Chapter 2 §2.4.2, §2.9).
Phases: Table 2.8 (manual/00_mission_overview.md §6.0). Mode word: Table 2.9
(manual/08_fdir.md §10.2). AOCS modes and thresholds: Table 2.5 and §2.4.2
(subsystems/aocs.yaml control.transitions: 0.5 deg/s for 30 s; 15 deg for 60 s)."""
from b2_common import *

NAME = "fig_b2_02_2_mode_levels"
H = 5.78
fig, ax = canvas(H)

SOL = dict(color=INK, lw=1.1)
DSH = dict(color=INK, lw=1.1, dashed=True)


def band(y0, y1, title):
    ax.add_patch(Rectangle((0.02, y0), W - 0.04, y1 - y0, facecolor="#f7f7f7", edgecolor=GREY_L,
                           lw=0.8, zorder=0.5))
    label(ax, 0.10, y1 - 0.06, title, fs=FS_HEAD, weight="bold", ha="left", va="top", color=BLUE)


# ---------------------------------------------------------------- mission phase
band(3.72, 5.53, "Mission phase (on board, telemetered)")
bw, bh, gx = 1.17, 0.42, 0.12
xa = [0.12 + i * (bw + gx) for i in range(4)]
ya = 4.66
names_a = ["0\nPRE_SEPARATION", "1\nSEPARATION_TIMER", "2\nINITIAL_POWER_ON", "3\nBOOTLOADER_OPS"]
for x, n in zip(xa, names_a):
    box(ax, x, ya, bw, bh, n, fs=FS_SMALL, edge=BLUE)
for i in range(3):
    arrow(ax, (xa[i] + bw, ya + bh / 2), (xa[i + 1], ya + bh / 2), **SOL)
yb = 3.88
xb = [0.12 + 1.5 * (bw + gx) - (bw + gx) * 0.5 + i * (bw + gx) for i in range(3)]
xb = [xa[1] + 0.0, xa[2] + 0.0, xa[3] + 0.0]
for x, n in zip(xb, ["4\nLEOP", "5\nCOMMISSIONING", "6\nNOMINAL"]):
    box(ax, x, yb, bw, bh, n, fs=FS_SMALL, edge=BLUE)
# 3 -> 4 autonomous (application boot): from box 3 down-left to box 4
arrow(ax, (xa[3] + 0.25, ya), (xb[0] + bw - 0.15, yb + bh), **SOL)
label(ax, (xa[3] + xb[0] + bw) / 2 - 0.05, (ya + yb + bh) / 2 + 0.02, "application boot", fs=FS_SMALL,
      ha="center", va="center", bg="#f7f7f7")
arrow(ax, (xb[0] + bw, yb + bh / 2), (xb[1], yb + bh / 2), **DSH)
arrow(ax, (xb[1] + bw, yb + bh / 2), (xb[2], yb + bh / 2), **DSH)
# reboot: from 4/5/6 back to 3 (up the right side)
line(ax, [xb[2] + bw, W - 0.07, W - 0.07], [yb + bh / 2, yb + bh / 2, ya + bh / 2], color=ORANGE)
arrow(ax, (W - 0.07, ya + bh / 2), (xa[3] + bw, ya + bh / 2), color=ORANGE, lw=1.1)
label(ax, xa[0] + 0.02, yb + 0.30, "reboot from 4, 5 or 6", fs=FS_SMALL, ha="left", color=ORANGE)
label(ax, xa[0] + 0.02, yb + 0.12, "returns to phase 3", fs=FS_SMALL, ha="left", color=ORANGE)
# legend for solid / dashed
lx, ly = 0.12, 5.66
line(ax, [lx, lx + 0.30], [ly, ly], **SOL)
label(ax, lx + 0.36, ly, "autonomous", fs=FS_SMALL, ha="left")
line(ax, [lx + 1.45, lx + 1.75], [ly, ly], **DSH)
label(ax, lx + 1.81, ly, "ground command or declaration", fs=FS_SMALL, ha="left")
# hmm keep legend inside canvas
# ---------------------------------------------------------------- mode word
band(2.35, 3.62, "Spacecraft mode word (derived, not commanded)")
mw = [("SAFE", "phase below 6, or a\nsafe-level fault latched", SEV_O),
      ("NOMINAL", "commissioned,\nnot imaging", "#e6f2e6"),
      ("SCIENCE", "commissioned,\npayload imaging", "#e6f2e6"),
      ("EMERGENCY", "emergency-level\nfault latched", SEV_R)]
for (n, cond, face), x in zip(mw, xa):
    box(ax, x, 2.98, bw, 0.30, n, fs=FS, weight="bold", face=face, edge=INK, lw=0.9)
    label(ax, x + bw / 2, 2.72, cond, fs=FS_SMALL, va="center", ls=1.1)

# ---------------------------------------------------------------- AOCS modes
band(0.02, 2.25, "AOCS modes (Table 2.5)")
aw, ah = 1.08, 0.30
r1 = 1.42
xs = [0.12, 1.20, 2.45, 4.10]
ws = [0.85, 1.00, 1.00, 1.08]
row1 = ["OFF", "SAFE_BOOT", "DETUMBLE", "COARSE_SUN"]
for x, n, aw in zip(xs, row1, ws):
    box(ax, x, r1, aw, ah, n, fs=FS_SMALL, edge=GREEN if n == "COARSE_SUN" else INK,
        lw=1.6 if n == "COARSE_SUN" else 0.9)
for i, t in enumerate(("boot", "auto", "rate < 0.5°/s\nfor 30 s")):
    xe0 = xs[i] + ws[i]
    arrow(ax, (xe0, r1 + ah / 2), (xs[i + 1], r1 + ah / 2), **SOL)
    label(ax, (xe0 + xs[i + 1]) / 2, r1 + ah + 0.06, t, fs=FS_SMALL, va="bottom", ls=1.05)
aw = 1.08
# row 2: ECLIPSE <-> NOMINAL
r2 = 0.80
xn, xe = 2.72, 1.12
box(ax, xn, r2, aw, ah, "NOMINAL", fs=FS_SMALL, edge=INK)
box(ax, xe, r2, aw, ah, "ECLIPSE", fs=FS_SMALL, edge=INK)
arrow(ax, (xs[3] + aw / 2, r1), (xn + aw, r2 + ah / 2 + 0.02), **SOL)
label(ax, 4.62, 1.02, "Sun error < 15°\nfor 60 s, star\ntracker in use", fs=FS_SMALL, ha="center",
      va="center", ls=1.05)
arrow(ax, (xn, r2 + ah / 2 + 0.06), (xe + aw, r2 + ah / 2 + 0.06), **SOL)
arrow(ax, (xe + aw, r2 + ah / 2 - 0.06), (xn, r2 + ah / 2 - 0.06), **SOL)
label(ax, (xe + aw + xn) / 2, r2 + ah + 0.10, "shadow entry / exit", fs=FS_SMALL)
# row 3: commanded branches from NOMINAL
r3 = 0.10
br = [("SLEW", 0.30), ("DESAT", 1.55), ("FINE_POINT", 2.80), ("INERTIAL", 4.05)]
for n, x in br:
    box(ax, x, r3, 0.98, 0.28, n, fs=FS_SMALL, edge=INK, dashed=False)
    arrow(ax, (xn + aw / 2, r2), (x + 0.49, r3 + 0.28), **DSH)
label(ax, 0.12, 0.56, "by command", fs=FS_SMALL, ha="left", italic=True)
# safe-mode entry from any mode -> COARSE_SUN
arrow(ax, (4.92, 1.90), (4.92, r1 + ah), color=ORANGE, lw=1.2)
label(ax, W - 0.12, 2.19, "safe-mode entry\n(from any mode)", fs=FS_SMALL, ha="right", va="top",
      color=ORANGE, ls=1.05)

save(fig, NAME)
