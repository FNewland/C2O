"""Figure 5.3 — Timeline of an anomaly call-out (Chapter 5 §5.6, Table 5.6).
Times of the calls are those of the illustrative exchange in Table 5.6 (0-34 s).
Limits: mcs/limits.yaml eps.bus_voltage yellow 28.4 V, red 27.7 V; on-board
warning 28.4 V with the payload line shed (simulation.yaml eps.load_shed;
monitoring/s12_definitions.yaml); card link CTG-001 (mcs/alarm_procedures.yaml).
Time to LOS from Table 5.6 (five minutes at 30 s). The voltage trace is
schematic."""
import numpy as np
from b2_common import *

NAME = "fig_b2_05_3_anomaly_callout"
lim = {l["param_id"]: l for l in load_yaml("mcs/limits.yaml")["limits"]}
bus = lim[0x0105]                         # eps.bus_voltage
YEL, RED = float(bus["yellow_low"]), float(bus["red_low"])
assert (YEL, RED) == (28.4, 27.7), (YEL, RED)
LOS_AT_30 = 300.0                         # Table 5.6: "five minutes to LOS" at t = 30 s

T0, T1 = -12, 40
fig = plt.figure(figsize=(W, 4.60))
# track 1: spacecraft
a1 = fig.add_axes([0.25, 0.755, 0.72, 0.21])
t = np.linspace(T0, T1, 300)
v = np.where(t < 0, YEL - 0.0125 * (t + 8.0), YEL - 0.1 - 0.003 * t)   # schematic: 28.3 V at the call-out
a1.plot(t, v, color=BLUE, lw=1.6)
a1.axhline(YEL, color=GOLD, lw=1.0)
a1.axhline(RED, color=SEV_R_EDGE, lw=1.0)
a1.text(T1 - 0.5, YEL + 0.04, f"yellow {YEL} V", fontsize=FS_SMALL, ha="right", va="bottom", color=INK)
a1.text(T1 - 0.5, RED + 0.02, f"red {RED} V", fontsize=FS_SMALL, ha="right", va="bottom", color=SEV_R_EDGE)
tc = float(t[np.argmin(np.abs(v - YEL))])
a1.axvline(tc, color=GREY, lw=0.7, ls=":")
a1.text(tc + 0.6, 27.95, "on-board warning;\nevent-action: payload line off", fontsize=FS_SMALL, ha="left",
        va="center", color=INK)
a1.set_xlim(T0, T1)
a1.set_ylim(27.55, 28.68)
a1.set_yticks([RED, YEL])
a1.tick_params(labelsize=FS_SMALL)
a1.set_xticklabels([])
a1.grid(False)
fig.text(0.02, 0.86, "Spacecraft\n(bus voltage,\nschematic)", fontsize=FS_SMALL, ha="left", va="center")

# track 2: MCS
a2 = fig.add_axes([0.25, 0.625, 0.72, 0.075])
a2.set_xlim(T0, T1)
a2.set_ylim(0, 1)
a2.axis("off")
a2.add_patch(Rectangle((tc, 0.1), 3 - tc, 0.8, facecolor=SEV_Y, edgecolor=GOLD, lw=0.8))
a2.text(tc + 0.4, 0.5, "UNACK", fontsize=FS_SMALL, va="center", ha="left")
a2.add_patch(Rectangle((3, 0.1), T1 - 3, 0.8, facecolor="white", edgecolor=GOLD, lw=0.8))
a2.text(3.6, 0.5, "acknowledged (3 s); card link CTG-001 offered", fontsize=FS_SMALL, va="center",
        ha="left")
fig.text(0.02, 0.6625, "Mission\ncontrol system", fontsize=FS_SMALL, ha="left", va="center")

# track 3: voice (Table 5.6), one row per call
a3 = fig.add_axes([0.25, 0.255, 0.72, 0.345])
a3.set_xlim(T0, T1)
calls = [(0, 3, "Power: call-out (28.3 V, below yellow)"), (3, 7, "Flight: hold; “Systems, on-board state?”"),
         (7, 12, "Systems: warning; payload line off"), (12, 15, "Payload: payload off confirmed"),
         (17, 26, "Power: assessment; recommends CTG-001"), (26, 30, "Flight: CTG-001, Power leads"),
         (33, 34, "Power: going for step 1")]
n = len(calls)
a3.set_ylim(0, n)
a3.axis("off")
for k, (a, b, txt) in enumerate(calls):
    row = n - 1 - k
    a3.add_patch(Rectangle((a, row + 0.22), max(b - a, 0.8), 0.56, facecolor=BLUE, edgecolor=BLUE, lw=0.5))
    if a < 15:
        a3.text(max(b, a + 0.8) + 0.5, row + 0.5, txt, fontsize=FS_SMALL, va="center", ha="left")
    else:
        a3.text(a - 0.5, row + 0.5, txt, fontsize=FS_SMALL, va="center", ha="right")
fig.text(0.02, 0.43, "Voice\n(FD loop,\nTable 5.6)", fontsize=FS_SMALL, ha="left", va="center")

# time axis + time to LOS bar
ax_t = fig.add_axes([0.25, 0.235, 0.72, 0.01])
ax_t.set_xlim(T0, T1)
ax_t.set_yticks([])
ax_t.set_xticks(range(-10, 41, 10))
ax_t.tick_params(labelsize=FS_SMALL)
ax_t.spines["left"].set_visible(False)
ax_t.grid(False)
fig.text(0.61, 0.14, "Time from the call-out (s)", fontsize=FS_SMALL, ha="center")
a4 = fig.add_axes([0.25, 0.025, 0.72, 0.065])
a4.set_xlim(T0, T1)
a4.set_ylim(0, 1)
a4.axis("off")
tt = np.linspace(T0, T1, 60)
left = LOS_AT_30 + 30 - tt
pg = Polygon([(T0, 0.1), (T1, 0.1), (T1, 0.1 + 0.8 * left[-1] / left[0]), (T0, 0.9)], closed=True,
             facecolor=GREY_L, edgecolor="none")
pg._no_contain = True
a4.add_patch(pg)
a4.text(T0 + 0.5, 0.5, f"{int(left[0] // 60)} min {int(round(left[0] % 60))} s", fontsize=FS_SMALL, va="center",
        ha="left")
a4.text(T1 - 0.5, 0.5, f"{int(left[-1] // 60)} min {int(round(left[-1] % 60))} s", fontsize=FS_SMALL, va="center",
        ha="right")
fig.text(0.02, 0.058, "Time to LOS", fontsize=FS_SMALL, ha="left", va="center")
save(fig, NAME)
