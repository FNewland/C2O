#!/usr/bin/env python3
"""Figure 10.1: EOSAT-1 OBC address map. Data: memory/memory_map.yaml (the S6 regions and
limits) and subsystems/memory_map.yaml (S15 store partitions, stack/heap)."""
import yaml, math
from _s7fig import plt, COLORS, save, CFG
s6 = yaml.safe_load((CFG / "memory" / "memory_map.yaml").read_text())["regions"]
sub = yaml.safe_load((CFG / "subsystems" / "memory_map.yaml").read_text())["memory_regions"]
names6 = {r["start"] for r in s6}
rows = [(r["name"], r["start"], r["size"], "S6 " + r["access"]) for r in s6]
rows += [(r["name"], r["start"], r["size"], "store/RAM (not S6)") for r in sub
         if r["start"] not in names6]
rows.sort(key=lambda r: r[1])
fig, ax = plt.subplots(figsize=(9.5, 5.2))
col = {"S6 ro": COLORS["grey"], "S6 rw": COLORS["accent"], "store/RAM (not S6)": COLORS["accent_2"]}
for i, (n, st, sz, kind) in enumerate(rows):
    ax.barh(i, math.log2(sz), color=col[kind], height=0.6)
    label = f"{sz/2**20:.2f} MiB" if sz >= 2**20 else (f"{sz/1024:.0f} KiB" if sz >= 1024 else f"{sz} B")
    ax.text(math.log2(sz) + 0.2, i, f"0x{st:08X}  {label}", va="center", fontsize=7.8)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=8)
ax.invert_yaxis(); ax.set_xlim(0, 32)
ax.set_xlabel("region size, log2(octets)")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=c, label=k) for k, c in col.items()], loc="lower right")
ax.grid(axis="y", visible=False)
save(fig, "fig_s7_10_1_memmap")
