"""Figure 3.2 — The life of a telecommand on EOSAT-1 (Chapter 3 §3.5): NOM-003's
step that raises the telemetry rung to HIGH (TTC_SET_DATA_RATE, TC[8,1]).
Values: TC uplink 4 kbit/s and light time 3-22 ms (§3.5.2; NUMBER_LOG TC uplink
rate); transmitter hold 300 s (simulation.yaml ttc.auto_tx_hold_s); radio
housekeeping every 8 s (telemetry/hk_structures.yaml TTC). Sequence drawn from
§3.5.1-§3.5.5; not to time scale."""
from b2_common import *

NAME = "fig_b2_03_2_tc_life"
sim = load_yaml("simulation.yaml")
hold = int(sim["ttc"]["auto_tx_hold_s"])
hk = {s["name"]: s for s in load_yaml("telemetry/hk_structures.yaml")["structures"]}
ttc_period = int(hk["TTC"]["interval_s"])
H = 7.30
fig, ax = canvas(H)

lanes = ["Card and\noperator", "Mission\ncontrol system", "Ground\nstation", "Spacecraft\ncomputer",
         "Spacecraft\nradio (TT&C)"]
xs = [0.52, 1.58, 2.62, 3.70, 4.76]
ytop = H - 0.06
for x, n in zip(xs, lanes):
    box(ax, x - 0.49, ytop - 0.40, 0.98, 0.40, n, face=BAND, edge=BLUE, fs=FS_SMALL, lw=0.9)
    line(ax, [x, x], [ytop - 0.40, 0.06], color=GREY_L, lw=1.0, z=0.8)

y = ytop - 0.52
GAP = 0.08


def msg(i, j, text, *, col=INK, dashed=False):
    """Label above, arrow below; consumes its own height."""
    global y
    h = th(text, FS_SMALL, 1.1)
    xm = (xs[i] + xs[j]) / 2
    label(ax, xm, y, text, fs=FS_SMALL, va="top", color=col, ls=1.1, bg="white")
    y -= h + 0.04
    arrow(ax, (xs[i], y), (xs[j], y), color=col, lw=1.0, dashed=dashed)
    y -= GAP + 0.04


def act(i, text, *, col=INK, face="white", advance=True):
    global y
    w = tw(text, FS_SMALL) + 0.14
    h = th(text, FS_SMALL, 1.15) + 0.08
    x = min(max(xs[i] - w / 2, 0.04), W - 0.04 - w)
    box(ax, x, y - h, w, h, text, face=face, edge=col, fs=FS_SMALL, lw=0.9)
    if advance:
        y -= h + GAP
    return h


act(0, "1  Step read;\nGO requested\nand given on\nthe voice loop")
act(1, "2  TC[8,1] TTC_SET_DATA_RATE (HIGH)\nbuilt from the database: argument\n"
       "range, console authority, criticality;\nwarns if below 10° elevation")
msg(1, 2, "3  released")
msg(2, 3, "4  uplinked at 4 kbit/s;\nlight time 3–22 ms")
act(3, "5  Acceptance checks:\nlength, checksum, service,\nfunction, boot-loader set,\nunit powered")
msg(3, 1, "TM[1,1] accepted, or\nTM[1,2] rejected with a failure code", col=BLUE)
msg(3, 1, "6  TM[1,3] execution started", col=BLUE)
msg(3, 4, "7  function runs")
act(4, "Gates: antenna\ndeployed?\ndownlink mode on?")
msg(3, 1, "TM[1,7] completed, or TM[1,8] failed\n(names the open gate) + COMMAND_REJECTED", col=BLUE)
act(3, f"8  Transmitter hold\nre-armed for {hold} s")
msg(4, 1, f"9  next radio housekeeping\n(every {ttc_period} s): active rung = HIGH", col=GREEN)
h = act(0, "10  Operator\nverifies HIGH;\nstep complete", advance=False)
box(ax, 1.22, y - 0.42, 1.94, 0.42, "Each stage logged with\nground and on-board time", face="white",
    edge=GREY, fs=FS_SMALL, lw=0.9, dashed=True)
label(ax, W - 0.06, 0.10, "Not to time scale", fs=FS_SMALL, ha="right", va="bottom", italic=True, color=GREY)
assert y - max(h, 0.42) > 0.05, y
save(fig, NAME)
