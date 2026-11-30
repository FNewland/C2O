"""Figure 6.1 — The telemetry processing chain of a mission control system
(Chapter 6 §6.2, Table 6.2). Stages and failure symptoms are Table 6.2's;
playback rule from §6.7.4 (played-back telemetry never raises or clears a live
alarm). Generic; drawn top to bottom to fit the page width."""
from b2_common import *

NAME = "fig_b2_06_1_tm_chain"
stages = [
    ("Station", "frames, ground receive time", "no frames: link or station"),
    ("Frame processing", "sync, decoding, virtual channel (VC):\nreal-time VC or playback VC", "frame errors;\nlock problems"),
    ("Packet extraction and identification", "APID, service, subtype, report structure", "unknown packets:\ndatabase mismatch"),
    ("Decommutation", "raw values", "a whole report\nimplausible"),
    ("Calibration", "engineering values, units, states", "plausible but\nwrong value"),
    ("Validity and derived parameters", "valid or invalid; ground-derived values", "limits unchecked;\npredictions invalid"),
    ("Monitoring", "ground limits, freshness; on-board event\nand monitor reports raise alarms", "alarms; stale or\ndegraded values"),
    ("Displays", "consoles and wall", ""),
]
H = 5.42
fig, ax = canvas(H)
x0, bw = 0.38, 2.70
gap = 0.15
sx = 3.18
label(ax, x0 + bw / 2, H - 0.06, "Stage", fs=FS_SMALL, va="top", weight="bold", color=GREY)
label(ax, sx, H - 0.06, "Symptom if it fails", fs=FS_SMALL, ha="left", va="top", weight="bold", color=GREY)
y = H - 0.30
centres = []
for i, (n, d, sym) in enumerate(stages):
    bh = th(n, FS_SMALL) + th(d, FS_SMALL, 1.05) + 0.10
    yb = y - bh
    mon = n == "Monitoring"
    box(ax, x0, yb, bw, bh, "", face=SEV_Y if mon else (BAND if i else "white"), edge=BLUE, lw=1.0)
    label(ax, x0 + 0.08, yb + bh - 0.05, n, fs=FS_SMALL, weight="bold", ha="left", va="top", ls=1.0)
    label(ax, x0 + 0.08, yb + 0.05, d, fs=FS_SMALL, ha="left", va="bottom", ls=1.05, color=INK)
    if sym:
        label(ax, sx, yb + bh / 2, sym, fs=FS_SMALL, ha="left", italic=True, color=SEV_R_EDGE, ls=1.05)
    centres.append((yb, yb + bh))
    if i:
        arrow(ax, (x0 + bw / 2, y + gap), (x0 + bw / 2, y), color=INK, lw=1.0)
    y = yb - gap
assert y > 0, y
# overlap check of descriptions vs names is automatic; archive column
ax_x0 = 4.62
box(ax, ax_x0, centres[-1][0], 0.62, centres[0][1] - centres[-1][0], "", face=BAND2, edge=GOLD, lw=1.2)
label(ax, ax_x0 + 0.31, (centres[0][1] + centres[-1][0]) / 2, "Archive: every packet, parameter,\nevent, "
      "alarm and command, with on-board\nand ground times", fs=FS_SMALL, rot=90, ls=1.1)
for (yb, yt) in centres[1:-1]:
    yy = yb + 0.06
    arrow(ax, (x0 + bw, yy), (ax_x0, yy), color=GOLD, lw=0.7, ms=5, dashed=True)
# playback bypass of the live-alarm stage only, down the left margin
yv = (centres[5][0] + centres[5][1]) / 2
yd = (centres[7][0] + centres[7][1]) / 2
line(ax, [x0, 0.20, 0.20], [yv, yv, yd], color=TEAL, lw=1.2, dashed=True)
arrow(ax, (0.20, yd), (x0, yd), color=TEAL, lw=1.2, dashed=True)
label(ax, 0.10, (yv + yd) / 2, "playback VC", fs=FS_SMALL, rot=90, color=TEAL)
label(ax, x0, centres[7][0] - 0.08, "Played-back (stored) telemetry is processed and archived but never raises\n"
      "or clears a live alarm: it bypasses the live monitoring stage.", fs=FS_SMALL, ha="left", va="top",
      color=TEAL, ls=1.1)
save(fig, NAME)
