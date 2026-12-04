"""Figure 1.1: OBC functions, their timescales and their allocation to hardware,
firmware (boot software) and flight software. Allocation as argued in Chapter 1 §1.1."""
from _s6style_ch01_04 import *
import matplotlib.pyplot as plt

style()
# (function, timescale, H, F, S) with 2 = primary, 1 = supporting role
rows = [
    ("Reset, power-on and watchdog bite", "ms", 2, 1, 0),
    ("Error detection and correction (EDAC)", "ns", 2, 0, 1),
    ("Memory scrubbing", "min", 2, 0, 1),
    ("Time keeping (oscillator, CUC counter)", "µs-s", 2, 0, 1),
    ("Telecommand frame decoding and CRC", "ms", 1, 1, 2),
    ("Boot image selection and CRC check", "s", 1, 2, 0),
    ("Bus access (CAN, UART, SPI)", "µs-ms", 2, 0, 1),
    ("Telemetry packet formatting", "s", 0, 1, 2),
    ("Packet storage (S15)", "s-h", 1, 0, 2),
    ("Attitude control loop", "0.25-1 s", 0, 0, 2),
    ("On-board monitoring and FDIR", "s", 1, 0, 2),
    ("Mode management and autonomy", "s-days", 0, 0, 2),
]
cols = ["Hardware", "Boot\nfirmware", "Flight\nsoftware"]
colc = [BLUE, ORANGE, GREEN]
fig, ax = plt.subplots(figsize=(7.0, 4.6))
ax.set_xlim(0, 9.2); ax.set_ylim(-1.4, len(rows) + 0.4); ax.axis("off")
x0 = [6.1, 7.3, 8.5]
for j, (c, cc) in enumerate(zip(cols, colc)):
    ax.text(x0[j], len(rows) - 0.1, c, ha="center", va="bottom", fontsize=8.5, color=cc, fontweight="bold")
ax.text(0.0, len(rows) - 0.1, "Function", ha="left", va="bottom", fontsize=8.5, fontweight="bold")
ax.text(4.75, len(rows) - 0.1, "Timescale", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
for i, (f, ts, *a) in enumerate(rows):
    y = len(rows) - 1 - i
    if i % 2 == 0:
        ax.add_patch(plt.Rectangle((0, y - 0.45), 9.1, 0.9, fc="#f5f5f5", ec="none"))
    ax.text(0.05, y, f, va="center", fontsize=8)
    ax.text(4.75, y, ts, va="center", ha="center", fontsize=8, color=GREY)
    for j, v in enumerate(a):
        if v == 2:
            ax.plot(x0[j], y, "o", ms=9, color=colc[j])
        elif v == 1:
            ax.plot(x0[j], y, "o", ms=9, mfc="white", mec=colc[j], mew=1.4)
ax.plot(0.2, -1.05, "o", ms=8, color=INK); ax.text(0.42, -1.05, "primary implementation", va="center", fontsize=7.5)
ax.plot(3.2, -1.05, "o", ms=8, mfc="white", mec=INK); ax.text(3.42, -1.05, "supporting role", va="center", fontsize=7.5)
save(fig, "fig_S6_01_1_function_map")
