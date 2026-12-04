#!/usr/bin/env python3
"""Fig 5.2 -- EOSAT-1 non-volatile address space to scale (subsystems/memory_map.yaml), marking
which regions the PUS S6 map (memory/memory_map.yaml) also declares."""
from s6_ch05_08_style import apply, save, C
from ch05_08_common import cfg
import matplotlib.pyplot as plt

apply()
sub = cfg("subsystems/memory_map.yaml")["memory_regions"]
pus = {(r["start"], r["size"]) for r in cfg("memory/memory_map.yaml")["regions"]}
nv = [r for r in sub if r["type"] != "ram"]
fig, ax = plt.subplots(figsize=(6.6, 3.8))
MiB = 2**20
for r in nv:
    s, z = r["start"] / MiB, r["size"] / MiB
    inpus = (r["start"], r["size"]) in pus
    col = C["blue"] if inpus else C["orange"]
    ax.barh(0, z, left=s, height=0.6, color=col, edgecolor="white", lw=0.8)
ax.barh(0, 16 - 0xFC0000 / MiB, left=0xFC0000 / MiB, height=0.6, color=C["light"])
labels = [("Boot ROM + backup\n(2 × 64 KiB)", 0.0), ("App A, App B\n(2 × 512 KiB)", 1.5),
          ("Config\n128 KiB", 2.06), ("HK Store 4 MiB", 5.0), ("Event 512 KiB", 7.25),
          ("Science Store 8 MiB", 11.5), ("Alarm\n256 KiB", 15.6)]
ys = [0.55, -0.6, 0.95, -0.55, 0.55, -0.55, 0.55]
for (t, x), y in zip(labels, ys):
    ax.annotate(t, (x, 0.3 if y > 0 else -0.3), xytext=(x, y + (0.25 if y > 0 else -0.25)), ha="center",
                fontsize=8, arrowprops=dict(arrowstyle="-", color=C["grey"], lw=0.6))
ax.set_xlim(-0.2, 16.2); ax.set_ylim(-1.4, 1.75)
ax.set_yticks([])
ax.set_xticks(range(0, 17, 2)); ax.set_xlabel("Address (MiB from 0x0000 0000)")
ax.spines["left"].set_visible(False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=C["blue"], label="declared in both maps (reachable by PUS S6)"),
                   Patch(color=C["orange"], label="subsystem map only (S15 stores)"),
                   Patch(color=C["light"], label="unmapped to 16 MiB")], loc="upper center",
          bbox_to_anchor=(0.5, 1.12), ncol=3, fontsize=7.5)
ax.text(8, -1.3, "RAM (not drawn): Scratchpad 256 KiB at 0x2000 0000 in both maps; Stack/Heap 128 KiB subsystem map only;"
        " aocs_gains 12 B at 0x2010 0000 PUS map only", ha="center", fontsize=7, color=C["grey"])
save(fig, "fig_S6_05_2_memory_map")
