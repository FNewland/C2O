"""Figure 17.2 — EOSAT-1's power escalation ladder (Chapter 17 §17.5, Table 17.6).
Rungs, thresholds and responses: Table 17.6 (simulation.yaml eps.bus_protection
and eps.load_shed; subsystems/fdir.yaml; fdir/fault_propagation.yaml;
monitoring/s19_rules.yaml). SoC equivalents on the linear open-circuit curve
24.0-33.6 V (subsystems/eps.yaml soc_0_v, soc_100_v). Restoration above 28.9 V:
§17.5 (Chapter 17 text)."""
from b2_common import *

NAME = "fig_b2_17_2_power_ladder"
eps = load_yaml("subsystems/eps.yaml")["battery"]
V0, V1 = float(eps["soc_0_v"]), float(eps["soc_100_v"])
sim = load_yaml("simulation.yaml")["eps"]
bp, shed = sim["bus_protection"], sim["load_shed"]
soc_of = lambda v: (v - V0) / (V1 - V0) * 100.0
lv = shed["levels_v"]
stages = shed["soc_stage_thresholds_pct"]
rungs = [  # (threshold text, SoC position, response, band)
    (f"Bus {bp['uv_v']} V", soc_of(bp["uv_v"]), "under-voltage flag; on-board warning;\nMCS yellow; payload line shed", "Y"),
    (f"Bus {lv['fpa_cooler']} V", soc_of(lv["fpa_cooler"]), "focal-plane cooler line shed", "Y"),
    (f"Bus {bp['eps_safe_v']} V", soc_of(bp["eps_safe_v"]), "EPS safe mode; on-board alarm; MCS red", "O"),
    (f"Bus {lv['ttc_tx']} V", soc_of(lv["ttc_tx"]), "S-band transmitter line shed: S-band\ngoes quiet; the UHF beacon does not", "O"),
    (f"SoC {stages[0]:.0f} %", float(stages[0]), "load-shed stage 1: payload standby,\ncooler off, heater duty halved", "O"),
    (f"Bus {lv['aocs_wheels']} V", soc_of(lv["aocs_wheels"]), "wheel line shed", "O"),
    (f"Bus {bp['aocs_safe_v']} V", soc_of(bp["aocs_safe_v"]), "attitude safe mode (COARSE_SUN);\npropulsion line shed", "O"),
    (f"SoC {stages[1]:.0f} %", float(stages[1]), "payload off; stage 2: attitude to\nCOARSE_SUN, heaters off", "R"),
    (f"Bus {bp['cascade_v']} V", soc_of(bp["cascade_v"]), "under-voltage cascade: attitude safe\nmode, payload off, heaters to standby", "R"),
    ("SoC 15 %", 15.0, "EPS safe mode (second trigger)", "R"),
    (f"SoC {stages[2]:.0f} %", float(stages[2]), "SoC critical, stage 3 (survival): computer,\nreceiver, battery heater, attitude safe\nmode remain", "R"),
]
TABLE = [46, 40, 39, 33, 30, 26, 22, 20, 20, 15, 10]
assert [round(r[1]) for r in rungs] == TABLE, [round(r[1], 1) for r in rungs]
H = 5.55
fig, ax = canvas(H)
yb0, yb1 = 0.30, H - 0.35
Y = lambda soc: yb0 + (yb1 - yb0) * soc / 100.0
bx0, bx1 = 1.00, 1.28
ax.add_patch(Rectangle((bx0, Y(0)), bx1 - bx0, Y(100) - Y(0), facecolor="#e6f2e6", edgecolor=INK, lw=0.9))
bandcol = {"Y": SEV_Y, "O": SEV_O, "R": SEV_R}
ax.add_patch(Rectangle((bx0, Y(rungs[2][1])), bx1 - bx0, Y(rungs[0][1]) - Y(rungs[2][1]), facecolor=SEV_Y, lw=0))
ax.add_patch(Rectangle((bx0, Y(rungs[7][1])), bx1 - bx0, Y(rungs[2][1]) - Y(rungs[7][1]), facecolor=SEV_O, lw=0))
ax.add_patch(Rectangle((bx0, Y(0)), bx1 - bx0, Y(rungs[7][1]) - Y(0), facecolor=SEV_R, lw=0))
for s in range(0, 101, 10):
    line(ax, [bx0 - 0.05, bx0], [Y(s), Y(s)], color=INK, lw=0.7)
    label(ax, bx0 - 0.08, Y(s), f"{s}", fs=FS_SMALL, ha="right")
    v = V0 + (V1 - V0) * s / 100
    label(ax, 0.46, Y(s), f"{v:.1f}", fs=FS_SMALL, ha="right", color=GREY)
label(ax, bx0 - 0.20, H - 0.10, "SoC (%)", fs=FS_SMALL, ha="center", va="top", weight="bold")
label(ax, 0.30, H - 0.10, "OCV (V)", fs=FS_SMALL, ha="center", va="top", weight="bold", color=GREY)
# restore line
vr = 28.9
yr_ = Y(soc_of(vr))
line(ax, [bx0, bx1 + 0.12], [yr_, yr_], color=GREEN, lw=1.0, dashed=True)
line(ax, [bx1 + 0.12, 1.68], [yr_, Y(93)], color=GREEN, lw=0.6)
label(ax, 1.74, Y(93), f"{vr} V (≈{soc_of(vr):.0f} %): above this, lines shed on bus voltage are\n"
      "restored one at a time", fs=FS_SMALL, ha="left", color=GREEN, ls=1.02)
# label columns with leaders
lx, rx = 1.74, 2.68
top_slot, bot_slot = Y(83), Y(3)
n = len(rungs)
slots = [top_slot - i * (top_slot - bot_slot) / (n - 1) for i in range(n)]
for i, ((thr, soc, resp, band), ys) in enumerate(zip(rungs, slots)):
    yr = Y(soc)
    line(ax, [bx0, bx1 + 0.12], [yr, yr], color=INK, lw=1.1)
    line(ax, [bx1 + 0.12, lx - 0.06], [yr, ys], color=GREY, lw=0.6)
    label(ax, lx, ys, f"{i + 1}  {thr}\n    ≈{soc:.0f} % SoC", fs=FS_SMALL, ha="left", va="center", ls=1.02,
          bg=bandcol[band], weight="bold")
    label(ax, rx, ys, resp, fs=FS_SMALL, ha="left", va="center", ls=1.02)
label(ax, 0.05, 0.04, "Bands: yellow, loads shed one by one; orange, safe modes; red, survival", fs=FS_SMALL,
      ha="left", va="bottom", italic=True, color=GREY)
save(fig, NAME)
