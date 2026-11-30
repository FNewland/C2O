"""Figure 2.4 — The EOSAT-1 ground segment (Chapter 2 §2.11).
Stations: orbit.yaml ground_stations. Consoles: mcs/positions.yaml (seven).
Links: subsystems/ttc.yaml (S-band 2025/2200 MHz; UHF beacon 437.5 MHz)."""
from b2_common import *

NAME = "fig_b2_02_4_ground_segment"
orbit = load_yaml("orbit.yaml")
check_consoles()
stations = ["Svalbard", "Inuvik", "Iqaluit", "Troll", "O'Higgins"]
assert sorted(stations) == sorted(g["name"] for g in orbit["ground_stations"])

H = 4.95
fig, ax = canvas(H)

# spacecraft (two lines: name + S-band frequencies)
box(ax, 1.45, 4.40, 2.30, 0.50, "", face=BAND2, edge=ORANGE, lw=1.3)
label(ax, 2.60, 4.76, "EOSAT-1 spacecraft", fs=FS, weight="bold")
label(ax, 2.60, 4.53, "S-band: 2025 MHz up, 2200 MHz down", fs=FS_SMALL)
# UHF beacon
box(ax, 4.00, 4.43, 1.25, 0.44, "Any UHF receiver\n(beacon, 437.5 MHz)", face="white", edge=PURPLE,
    fs=FS_SMALL)
arrow(ax, (3.75, 4.65), (4.00, 4.65), color=PURPLE, lw=1.2)

# simulator, top-left, dashed
box(ax, 0.04, 4.28, 1.36, 0.66, "Simulator: replaces\nspacecraft and stations\nfor validation, training",
    face="white", edge=GREY, dashed=True, fs=FS_SMALL, color=GREY)
line(ax, [0.14, 0.14], [4.30, 3.08], color=GREY, dashed=True, lw=0.9)
arrow(ax, (0.14, 3.08), (0.30, 3.08), color=GREY, dashed=True, lw=0.9)

# stations
sw, sh, sy = 0.84, 0.38, 3.48
sx = [0.30 + i * (sw + 0.08) for i in range(5)]
for x, s in zip(sx, stations):
    box(ax, x, sy, sw, sh, s, face="white", edge=BLUE, fs=FS_SMALL)
    arrow(ax, (2.60, 4.40), (x + sw / 2, sy + sh), color=BLUE, lw=0.9, style="<|-|>", ms=6)

# ground network bar
gx1 = sx[-1] + sw
box(ax, 0.30, 2.95, gx1 - 0.30, 0.26, "Ground network (stations to operations centre)", face=BAND,
    edge=BLUE, fs=FS, style="rect")
for x in sx:
    line(ax, [x + sw / 2, x + sw / 2], [sy, 3.21], color=BLUE, lw=0.9)

# operations centre
oc_y0, oc_y1 = 0.62, 2.78
ax.add_patch(Rectangle((0.06, oc_y0), W - 0.12, oc_y1 - oc_y0, facecolor="#fafafa", edgecolor=INK, lw=1.0,
                       zorder=1))
label(ax, 0.14, oc_y1 - 0.06, "Operations centre", fs=FS_HEAD, weight="bold", ha="left", va="top")
line(ax, [2.40, 2.40], [2.95, oc_y1], color=BLUE, lw=1.2)
# MCS with seven consoles
mx0, mw = 0.14, 3.02
box(ax, mx0, 0.72, mw, 1.70, "", face="white", edge=BLUE, lw=1.2)
label(ax, mx0 + mw / 2, 2.29, "Mission control system", fs=FS, weight="bold", color=BLUE)
cw, ch = 1.42, 0.26
for i, c in enumerate(CONSOLES):
    col, row = i % 2, i // 2
    x = mx0 + 0.07 + col * (cw + 0.04)
    y = 1.90 - row * (ch + 0.06)
    box(ax, x, y, cw, ch, c, face=BAND, edge=BLUE, fs=FS_SMALL, lw=0.7, style="rect")
label(ax, mx0 + 0.07 + cw + 0.04 + cw / 2, 0.94 + ch / 2, "seven consoles", fs=FS_SMALL, italic=True,
      color=GREY)
# planner / archive / flight dynamics (right column)
fx, fw = 3.32, 1.86
items = (("Mission planner", GREEN), ("Archive and trending", GOLD), ("Flight dynamics", PURPLE))
for i, (t, c) in enumerate(items):
    y = 1.98 - i * 0.56
    box(ax, fx, y, fw, 0.40, t, face="white", edge=c, fs=FS)
    arrow(ax, (fx, y + 0.20), (mx0 + mw, y + 0.20), color=GREY, lw=0.9, style="<|-|>", ms=6)

# external interfaces (below the centre)
box(ax, 3.32, 0.06, 1.86, 0.40, "Orbit element sets\n(external)", face="white", edge=GREY, fs=FS_SMALL,
    dashed=True)
arrow(ax, (4.25, 0.46), (4.25, 0.86), color=GREY, lw=0.9, dashed=True)
box(ax, 0.14, 0.06, 2.20, 0.40, "Users of image products\n(external)", face="white", edge=GREY, fs=FS_SMALL,
    dashed=True)
# products leave via the archive (route down the gap right of the MCS)
line(ax, [3.32, 3.24], [1.62, 1.62], color=GREY, dashed=True, lw=0.9)
line(ax, [3.24, 3.24], [1.62, 0.26], color=GREY, dashed=True, lw=0.9)
arrow(ax, (3.24, 0.26), (2.34, 0.26), color=GREY, dashed=True, lw=0.9)

save(fig, NAME)
