"""Figure 6.7 — Two-step commanding of an EOSAT-1 burn (Chapter 6 §6.8.4).
Commands, criticality, 300 s window and interlocks from commands/tc_catalog.yaml
(PROP_SET_BURN, PROP_ARM: critical; arming within 300 s of the load, with the arm
code; interlocks catbed >= 180 C, tank pressure band, propellant, AOCS mode and
attitude error, SoC, phase, eclipse, valves; each failure its own code). The arm
code value is deliberately not printed. Sequence not to time scale."""
from b2_common import *

NAME = "fig_b2_06_7_burn_two_step"
H = 6.85
fig, ax = canvas(H)
lanes = ["Propulsion\nconsole", "Flight Director\n(voice loop)", "MCS", "Spacecraft"]
xs = [0.62, 1.95, 3.12, 4.48]
ytop = H - 0.06
for x, n in zip(xs, lanes):
    box(ax, x - 0.56, ytop - 0.40, 1.12, 0.40, n, face=BAND, edge=BLUE, fs=FS_SMALL, lw=0.9)
    line(ax, [x, x], [ytop - 0.40, 0.06], color=GREY_L, lw=1.0, z=0.8)
y = ytop - 0.52
GAP = 0.08


def msg(i, j, text, col=INK, dashed=False):
    global y
    h = th(text, FS_SMALL, 1.1)
    label(ax, (xs[i] + xs[j]) / 2, y, text, fs=FS_SMALL, va="top", color=col, bg="white", ls=1.1)
    y -= h + 0.03
    arrow(ax, (xs[i], y), (xs[j], y), color=col, lw=1.0, dashed=dashed)
    y -= GAP + 0.05


def act(i, text, col=INK, face="white", w=None):
    global y
    ww = w or tw(text, FS_SMALL) + 0.16
    hh = th(text, FS_SMALL, 1.12) + 0.08
    x = min(max(xs[i] - ww / 2, 0.04), W - 0.04 - ww)
    box(ax, x, y - hh, ww, hh, text, face=face, edge=col, fs=FS_SMALL, lw=0.9)
    y -= hh + GAP


def phase(text):
    global y
    line(ax, [0.04, W - 0.04], [y + 0.02, y + 0.02], color=GREY, lw=0.6, dashed=True)
    label(ax, 0.06, y - 0.01, text, fs=FS_SMALL, ha="left", va="top", weight="bold", color=ORANGE, bg="white")
    y -= 0.20


phase("1  GO for the burn")
msg(0, 1, "requests GO")
act(1, "polls Flight Dynamics (AOCS) and\nPower & Thermal; gives GO")
phase("2  Load")
act(0, "arm → execute at the console\n(two operator actions)", w=1.70)
msg(0, 3, "PROP_SET_BURN (critical)")
act(3, "accepts; publishes the\npredicted burn duration")
msg(3, 1, "Flight Dynamics cross-checks the predicted duration", col=BLUE)
phase("3  Arm (within 300 s of the load)")
msg(1, 0, "GO for arm")
act(0, "arm → execute at the console", w=1.70)
msg(0, 3, "PROP_ARM + arm code")
act(3, "interlocks: catalyst bed ≥ 180 °C, tank pressure band, propellant,\n"
       "AOCS mode and attitude error, SoC, mission phase, eclipse, valves")
msg(3, 2, "accepted, or rejected with its own failure code", col=BLUE)
phase("4  Execute")
msg(1, 0, "GO for execute")
msg(0, 3, "PROP_EXECUTE (or a time-tagged start)")
act(3, "burn")
msg(3, 2, "achieved delta-V in telemetry; verified", col=GREEN)
assert y > 0.05, y
save(fig, NAME)
