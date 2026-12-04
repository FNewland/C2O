"""Figure 12.3: placement of the TMR counter (tmr_counter_k) on the iCE40 UP5K, from the routed
JSON written by nextpnr in analysis/ch12_fpga_flow.py; logic cells coloured by the copy they
belong to (register copy 0, 1, 2, voter, incrementer)."""
from s6_ch12_14_style import apply, save, C, ANALYSIS
import matplotlib.pyplot as plt
import json, re
apply()
d = json.loads((ANALYSIS / "hdl_ch12" / "build" / "tmr_keep_top_routed.json").read_text())
mods = d["modules"]
top = list(mods.values())[0]
pts = {}
for name, cell in top["cells"].items():
    bel = cell.get("attributes", {}).get("NEXTPNR_BEL", "")
    m = re.match(r"X(\d+)/Y(\d+)/(lc|io|gb)(\d+)", bel)
    if not m or m.group(3) != "lc":
        continue
    x, y, z = int(m.group(1)), int(m.group(2)), int(m.group(4))
    if name.startswith("$PACKER") or name.startswith("$nextpnr"):
        continue
    if "_DFFLC" in name and "u_r0" in name: g = "register copy 0"
    elif "_DFFLC" in name and "u_r1" in name: g = "register copy 1"
    elif "_DFFLC" in name and "u_r2" in name: g = "register copy 2"
    elif "u_v" in name: g = "voter"
    else: g = "incrementer (one, shared)"
    pts.setdefault(g, []).append((x + (z % 4) * 0.2, y + (z // 4) * 0.4))
col = {"register copy 0": C["blue"], "register copy 1": C["orange"], "register copy 2": C["green"],
       "voter": C["red"], "incrementer (one, shared)": C["grey"]}
fig, ax = plt.subplots(figsize=(5.0, 4.2))
allx = [p[0] for v in pts.values() for p in v]; ally = [p[1] for v in pts.values() for p in v]
order = ["register copy 0", "register copy 1", "register copy 2", "voter", "incrementer (one, shared)"]
for g in [o for o in order if o in pts]:
    v = pts[g]
    ax.scatter([p[0] for p in v], [p[1] for p in v], s=14, color=col[g], label=f"{g} ({len(v)})", marker="s")
ax.set_xlim(min(allx) - 1, max(allx) + 2); ax.set_ylim(min(ally) - 1, max(ally) + 2)
ax.set_xlabel("tile column X"); ax.set_ylabel("tile row Y"); ax.set_aspect("equal")
ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.0, 1.0))
ax.set_title("TMR counter on iCE40 UP5K (placed logic cells)", fontsize=9)
save(fig, "fig_S6_12_3_tmr_placement")
