#!/usr/bin/env python3
"""Figure 4.1: the EOSAT-1 SysML v2 textual model of Chapter 4 rendered as a tree
(parts with mass and power, the interface, the roll-ups and the requirement checks). The
listing is parsed from chapters/04_mbse_open_tools.md, as analysis/ch04_sysml_rollup.py does."""
import pathlib, re, sys
VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
apply_style()
src = re.search(r"```sysml\n(.*?)```", (VOL / "chapters/04_mbse_open_tools.md").read_text(), re.S).group(1)
src = re.sub(r"/\*.*?\*/", "", re.sub(r"//[^\n]*", "", src), flags=re.S)
parts = [(m.group(1), float(m.group(2)), float(m.group(3))) for m in re.finditer(
    r"part\s+(\w+)\s*:\s*Unit\s*\{.*?:>>\s*mass\s*=\s*([\d.]+)\s*\[kg\];.*?:>>\s*power\s*=\s*([\d.]+)\s*\[W\]", src, re.S)]
fig, ax = plt.subplots(figsize=(10, 5.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6)
ax.text(5, 5.55, "part eosat1 : Spacecraft", ha="center", fontsize=10, weight="bold", color="white",
        bbox=dict(boxstyle="round,pad=0.4", fc=COLORS["accent"], ec=COLORS["accent"]))
n = len(parts)
for i, (nm, m, p) in enumerate(parts):
    x = 0.5 + i * 9.0 / (n - 1)
    hl = nm in ("pcdu", "unallocated")
    ax.plot([5, x], [5.3, 4.25], color=COLORS["grey_light"], lw=0.8)
    ax.text(x, 3.9, f"{nm}\n{m:.2f} kg\n{p:.2f} W", ha="center", va="center", fontsize=7.4,
            color=COLORS["ink"], bbox=dict(boxstyle="round,pad=0.3", fc="white" if hl else COLORS["band"],
                                           ec=COLORS["accent_2"] if hl else COLORS["accent"], lw=1.2 if hl else 0.6))
ip = [i for i, (nm, _, _) in enumerate(parts) if nm in ("pcdu", "payload")]
x1, x2 = (0.5 + k * 9.0 / (n - 1) for k in ip)
ax.annotate("", (x2, 3.35), (x1, 3.35), arrowprops=dict(arrowstyle="-|>", color=COLORS["accent_3"], lw=1.4,
                                                        connectionstyle="arc3,rad=0.25"))
ax.text((x1 + x2) / 2, 2.5, "interface imagerSupply : RegulatedSupply\n(pcdu.rail5V 5.0 V, 5.5 W  to  payload.supply)",
        ha="center", fontsize=7.4, color=COLORS["accent_3"])
dry = sum(m for _, m, _ in parts); load = sum(p for _, _, p in parts)
mprop = float(re.search(r":>>\s*propellant\s*=\s*([\d.]+)\s*\[kg\]", src).group(1))
ax.text(2.6, 1.55, f"dryMass = sum of parts = {dry:.2f} kg\nwetMass = dryMass + {mprop:.3f} kg = {dry + mprop:.2f} kg\n"
        f"load = sum of parts = {load:.2f} W;  generation = 45.1 W", ha="center", fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.45", fc="white", ec=COLORS["grey_light"]))
ok_m = dry + mprop <= 12.0; ok_p = 45.1 >= 1.10 * load
ax.text(7.5, 1.55, f"satisfy SR-MASS-001: wetMass <= 12.00 kg   {'TRUE' if ok_m else 'FALSE'}\n"
        f"satisfy SR-PWR-001: generation >= 1.10 load   {'TRUE' if ok_p else 'FALSE'}", ha="center", fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.45", fc="white", ec=COLORS["accent_2"]))
fig.savefig(VOL / "figures/out/fig_d2_04_1_sysml.png", dpi=200, bbox_inches="tight")
print("wrote fig_d2_04_1_sysml.png", len(parts), round(dry, 2), round(load, 2))
