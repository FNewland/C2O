#!/usr/bin/env python3
"""Fig 9.1 -- EEE part level and NASA risk class against mission duration, with EOSAT-1 marked.
Data: EEE-INST-002 sec. 6 typical mission durations (Level 1 >= 5 y, Level 2 1-5 y, Level 3 <1-2 y);
DUGAN-NEPP slide 2 risk classes (A > 5 y, B 2-5 y, C < 2 y, D < 1 y). EOSAT-1 design life from eps.yaml."""
import yaml
import matplotlib.pyplot as plt
import style_ch09_12 as S
S.apply()
life = yaml.safe_load((S.ROOT / "sim/configs/eosat1/subsystems/eps.yaml").read_text())["array_losses"]["design_life_years"]
rows = [("EEE-INST-002 Level 1", 5, 15, S.BLUE), ("EEE-INST-002 Level 2", 1, 5, S.BLUE), ("EEE-INST-002 Level 3", 0.1, 2, S.BLUE),
        ("Risk class A", 5, 15, S.ORANGE), ("Risk class B", 2, 5, S.ORANGE), ("Risk class C", 0.1, 2, S.ORANGE), ("Risk class D", 0.1, 1, S.ORANGE)]
fig, ax = plt.subplots(figsize=(7.0, 3.4))
for i, (lab, lo, hi, c) in enumerate(rows):
    y = len(rows) - 1 - i
    ax.barh(y, hi - lo, left=lo, height=0.55, color=c, alpha=0.85 if "Level" in lab else 0.6, edgecolor="white")
    ax.text(0.085, y, lab, ha="right", va="center", fontsize=8.5)
ax.axvline(life, color=S.INK, lw=1.2)
ax.text(life * 1.04, len(rows) - 0.45, f"EOSAT-1 design life {life:.1f} y", fontsize=8.5, va="center")
ax.axvline(0.75, color=S.GREY, lw=1.0, ls="--")
ax.text(0.75 * 1.04, len(rows) - 0.45, "9-month IOD\n(Problem 9.1)", fontsize=7.5, color=S.GREY, va="center")
ax.set_xscale("log"); ax.set_xlim(0.1, 15); ax.set_ylim(-0.6, len(rows) + 0.1)
ax.set_xticks([0.1, 0.25, 0.5, 1, 2, 3, 5, 10, 15]); ax.set_xticklabels(["0.1", "0.25", "0.5", "1", "2", "3", "5", "10", "15"])
ax.set_yticks([]); ax.spines["left"].set_visible(False)
ax.set_xlabel("Mission duration (years, log scale)")
fig.text(0.13, -0.04, "Open-ended bars: 'less than' or 'greater than' in the source; Level 3 and class C/D lower ends drawn at 0.1 y.", fontsize=7, color=S.GREY)
S.save(fig, "fig_d4_09_1_part_levels")
