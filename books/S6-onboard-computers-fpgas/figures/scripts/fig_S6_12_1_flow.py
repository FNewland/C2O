"""Figure 12.1: the open FPGA flow used in Chapter 12, from HDL to bitstream, with the
verification branches (simulation, formal) and the reports each step produces."""
from s6_ch12_14_style import apply, box, arrow, save, C
import matplotlib.pyplot as plt
apply()
fig, ax = plt.subplots(figsize=(7.2, 3.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
main = [("HDL source\nVerilog / VHDL", 0.2), ("Synthesis\nYosys synth_ice40", 2.2),
        ("Place and route\nnextpnr-ice40", 4.2), ("Bitstream\nIceStorm icepack", 6.2),
        ("Lab board\niCE40 UP5K", 8.2)]
for t, x in main:
    box(ax, x, 3.0, 1.6, 1.0, t, fc=C["band"])
for (_, x0), (_, x1) in zip(main[:-1], main[1:]):
    arrow(ax, x0 + 1.6, 3.5, x1, 3.5)
rep = [("netlist JSON\n'stat': LUT4, DFF,\ncarry, BRAM", 2.2), ("placed design\ntiming report: Fmax,\nslack", 4.2),
       ("binary .bin\n(104 kB for UP5K)", 6.2)]
for t, x in rep:
    ax.text(x + 0.8, 2.55, t, ha="center", va="top", fontsize=7, color=C["grey"])
ver = [("Simulation\nGHDL (VHDL), Icarus,\nVerilator (Verilog)", 0.2, 0.6), ("Testbenches\ncocotb (Python)\nself-checking HDL", 2.6, 0.6),
       ("Formal proof\nSymbiYosys + Z3\nk-induction", 5.0, 0.6), ("Fault injection\nbit flips in\nsimulation", 7.4, 0.6)]
for t, x, y in ver:
    box(ax, x, y, 2.0, 1.05, t, fc="white", ec=C["blue"])
arrow(ax, 1.0, 3.0, 1.2, 1.65, color=C["blue"])
arrow(ax, 1.4, 3.0, 3.6, 1.65, color=C["blue"])
arrow(ax, 1.6, 3.0, 6.0, 1.65, color=C["blue"])
arrow(ax, 1.8, 3.0, 8.4, 1.65, color=C["blue"])
ax.text(0.2, 4.55, "Implementation path", fontsize=8, fontweight="bold")
ax.text(0.2, 0.15, "Verification branches (run on the same HDL, before and alongside synthesis)", fontsize=8,
        color=C["blue"])
save(fig, "fig_S6_12_1_flow")
