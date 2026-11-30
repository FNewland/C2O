"""Figure 6.6 — The stages of telecommand verification (Chapter 6 §6.8.3).
Ground stages, PUS service 1 reports TM[1,1]...TM[1,8] (ECSS-E-ST-70-41C
service 1, named only) and the final telemetry verification, with the
response at each stage from §6.8.3 and Chapter 3 §3.5.6. Generic ladder."""
from b2_common import *

NAME = "fig_b2_06_6_tc_verification"
H = 4.45
fig, ax = canvas(H)
steps = [
    ("Ground", "Built\n(arguments, authority, criticality)", None),
    ("Ground", "Released to station", None),
    ("Ground", "Uplinked: frame accepted\n(COP-1 confirms the frame only)", None),
    ("On board", "Accepted  TM[1,1]", "rejected  TM[1,2]\n+ failure code"),
    ("On board", "Started  TM[1,3]", "start failed  TM[1,4]"),
    ("On board", "Progress  TM[1,5] (step n of m)", "progress failed  TM[1,6]"),
    ("On board", "Completed  TM[1,7]\n(completion is not success)", "completion failed\nTM[1,8]"),
    ("Telemetry", "Effect verified in telemetry\n(readback, mode or current)", None),
]
x0, bw, gap = 0.95, 2.42, 0.15
fx = 3.62
y = H - 0.10
prev = None
groups = {}
for grp, ok, fail in steps:
    bh = th(ok, FS_SMALL) + 0.12
    yb = y - bh
    face = {"Ground": "white", "On board": BAND, "Telemetry": "#e6f2e6"}[grp]
    box(ax, x0, yb, bw, bh, ok, face=face, edge=BLUE if grp != "Telemetry" else GREEN, fs=FS_SMALL,
        weight="bold" if grp == "Telemetry" else "normal")
    if prev is not None:
        arrow(ax, (x0 + bw / 2, prev), (x0 + bw / 2, y), color=INK, lw=1.0)
    if fail:
        arrow(ax, (x0 + bw, yb + bh / 2), (fx, yb + bh / 2), color=SEV_R_EDGE, lw=1.0)
        cbox(ax, fx + 0.81, yb + bh / 2, fail, w=1.62, face="white", edge=SEV_R_EDGE)
    groups.setdefault(grp, []).append((yb, y))
    prev = yb
    y = yb - gap
# group brackets on the left
for grp, spans in groups.items():
    ya, yb_ = spans[0][1], spans[-1][0]
    line(ax, [0.80, 0.72, 0.72, 0.80], [ya, ya, yb_, yb_], color=GREY, lw=0.9)
    label(ax, 0.62, (ya + yb_) / 2, grp, fs=FS_SMALL, rot=90, color=GREY, weight="bold")
# side annotations
label(ax, 0.62, y + 0.04, "Each stage has its own timeout and response. After a rejection, do not resend\n"
      "blindly: read the failure code first.", fs=FS_SMALL, ha="left", va="top", color=SEV_R_EDGE, ls=1.1)
save(fig, NAME)
