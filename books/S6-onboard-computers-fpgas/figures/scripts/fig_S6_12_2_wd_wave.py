"""Figure 12.2: GHDL simulation of the VHDL watchdog at simulator scale (TIMEOUT 30 cycles,
WINDOW 5), rendered from the VCD written by analysis/ch12_fpga_flow.py."""
from s6_ch12_14_style import apply, save, C, ANALYSIS
import matplotlib.pyplot as plt
import re
apply()
vcd = (ANALYSIS / "hdl_ch12" / "build" / "wdt.vcd").read_text()
ids, t, sig = {}, 0, {}
for line in vcd.splitlines():
    m = re.match(r"\$var \S+ \d+ (\S+) (\S+)", line)
    if m:
        ids.setdefault(m.group(1), m.group(2))
    elif line.startswith("#"):
        t = int(line[1:])
    elif line and line[0] in "01" and line[1:] in ids:
        sig.setdefault(ids[line[1:]], []).append((t, int(line[0])))
T_END = 1200 * 10**6  # fs (GHDL timescale 1 fs; clock period 10 ns = 1e7 fs)
def steps(name):
    ev = sig.get(name, [(0, 0)])
    xs, ys = [], []
    v = ev[0][1]; last = 0
    for tt, vv in ev:
        xs += [last, tt]; ys += [v, v]; v = vv; last = tt
    xs += [last, T_END]; ys += [v, v]
    return [x / 1e7 for x in xs], ys
names = [("rst", "rst"), ("kick", "kick"), ("bite", "bite"), ("early", "early")]
fig, axs = plt.subplots(len(names), 1, figsize=(7.2, 2.8), sharex=True)
for ax, (n, lab) in zip(axs, names):
    xs, ys = steps(n)
    ax.plot(xs, ys, color=C["red"] if n in ("bite", "early") else C["blue"], lw=1.2, drawstyle="default")
    ax.set_ylim(-0.2, 1.3); ax.set_yticks([]); ax.set_ylabel(lab, rotation=0, ha="right", va="center")
    ax.spines["left"].set_visible(False)
axs[-1].set_xlabel("clock cycle (1 cycle = 1 s at the simulator's 1 Hz tick)")
axs[0].set_xlim(0, 120)
axs[2].annotate("30 cycles after\nthe last kick", xy=(74, 1), xytext=(52, 1.05), fontsize=7,
                arrowprops=dict(arrowstyle="->", lw=0.7))
axs[2].annotate("early kick\nbites at once", xy=(108, 1), xytext=(88, 1.05), fontsize=7,
                arrowprops=dict(arrowstyle="->", lw=0.7))
fig.subplots_adjust(hspace=0.15)
save(fig, "fig_S6_12_2_wd_wave")
