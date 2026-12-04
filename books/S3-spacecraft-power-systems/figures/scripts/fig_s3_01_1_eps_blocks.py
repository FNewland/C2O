#!/usr/bin/env python3
"""Figure 1.1 -- functional block diagram of a spacecraft EPS (schematic)."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import s3a_style as st

st.apply()
fig, ax = plt.subplots(figsize=(8.0, 4.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")


def box(x, y, w, h, title, sub, col):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc="white", ec=col, lw=1.6))
    ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center", fontsize=9.5, weight="semibold", color=col)
    ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center", fontsize=7.6, color=st.INK)


def arrow(x0, y0, x1, y1, col=st.INK, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=11,
                                 lw=1.3, color=col, linestyle=ls))


box(0.2, 3.6, 1.9, 1.3, "GENERATE", "solar array\nstrings, diodes", st.C[1])
box(2.8, 3.6, 2.0, 1.3, "CONDITION", "MPPT / shunt\ncharge control", st.C[0])
box(5.5, 3.6, 1.9, 1.3, "DISTRIBUTE", "PDU: switches,\nLCLs, fuses", st.C[0])
box(8.0, 3.6, 1.8, 1.3, "LOADS", "OBC, TT&C, AOCS,\npayload, heaters", st.C[6])
box(2.8, 1.2, 2.0, 1.3, "STORE", "Li-ion battery\nBMS, heater", st.C[2])
box(5.5, 1.2, 1.9, 1.3, "MONITOR", "V, I, T, SoC\ntelemetry", st.C[3])
box(8.0, 1.2, 1.8, 1.3, "PROTECT", "UV/OV, OC trips,\nload shed, FDIR", st.C[4])
arrow(2.1, 4.25, 2.8, 4.25); arrow(4.8, 4.25, 5.5, 4.25); arrow(7.4, 4.25, 8.0, 4.25)
arrow(3.55, 3.6, 3.55, 2.5, st.C[2], "<|-|>")
arrow(6.45, 3.6, 6.45, 2.5, st.C[3], "-|>", "--")
arrow(4.8, 1.85, 5.5, 1.85, st.C[3], "-|>", "--")
arrow(7.4, 1.85, 8.0, 1.85, st.C[4], "-|>", "--")
arrow(8.9, 2.5, 8.9, 3.6, st.C[4], "-|>", "--")
ax.text(5.0, 5.55, "power path (solid)    monitoring and control (dashed)", ha="center", fontsize=8,
        color=st.C[6], style="italic")
ax.text(0.2, 0.45, "Interfaces: AOCS (attitude, SADA), TCS (array and battery temperatures, heaters), "
        "OBDH (commands, telemetry, FDIR), TT&C, payload", fontsize=7.6, color=st.C[6])
st.save(fig, "fig_s3_01_1_eps_blocks")
