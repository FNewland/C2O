"""Licensing timeline for a Canadian CubeSat overlaid on the Phase A–D schedule (Ch 2 §2.7.4).

Schedule: the Chapter 2 Problem 4 project (SRR ≈ month 4, PDR month 9, CDR
month 18, launch month 30). Regulatory durations are the indicative values of
Table 2.1 (ISED pre-application 2–4 weeks; ISED technical review 3–6 months;
ITU coordination 2–7 years) and of §2.6/§2.8 (RSSSA licence and export permits
must be in hand before launch; apply early). The bars are indicative, not a
prediction for any particular mission.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from oer_style import apply_style, COLORS, save

apply_style()

fig, ax = plt.subplots(figsize=(6.2, 4.9))
T_END = 30
FS = 8.5
WB = dict(boxstyle="square,pad=0.06", facecolor="white", edgecolor="none")

# --- lifecycle phases (top band) --------------------------------------------
phases = [("Phase A", 0, 4), ("Phase B", 4, 9), ("Phase C", 9, 18), ("Phase D", 18, 30)]
cols = [COLORS["accent"], COLORS["accent_3"], COLORS["accent_5"], COLORS["accent_2"]]
y_ph = 8.45
for (name, a, b), c in zip(phases, cols):
    ax.add_patch(Rectangle((a, y_ph - 0.4), b - a, 0.8, facecolor=c, alpha=0.85, lw=0))
    ax.text((a + b) / 2, y_ph, name, ha="center", va="center", color="white",
            fontsize=FS, fontweight="bold")
for m, lab in [(4, "SRR"), (9, "PDR"), (18, "CDR"), (30, "Launch")]:
    ax.axvline(m, color=COLORS["grey"], lw=0.8, ls=":", zorder=0)
    ax.text(m, y_ph + 0.6, lab, ha="center", va="bottom", fontsize=FS, color=COLORS["ink"], zorder=4,
            bbox=WB)

# --- regulatory tasks (bars, label written above each bar) -------------------
# (label, start, end, colour, note, y)
tasks = [
    ("ISED pre-application (2–4 wk)", 3.0, 4.0, COLORS["accent"], "", 7.05),
    ("ISED technical review (3–6 mo)", 4.0, 10.0, COLORS["accent"], "", 5.65),
    ("ITU coordination (2–7 yr)", 6.0, 30.0, COLORS["accent_2"], "critical path", 4.25),
    ("RSSSA operating licence (EO)", 9.0, 24.0, COLORS["accent_3"], "", 1.75),
    ("Export permits (EIPA; ITAR TAA)", 18.0, 27.0, COLORS["accent_4"], "", 0.35),
]
for lab, a, b, c, note, y in tasks:
    ax.add_patch(Rectangle((a, y - 0.3), b - a, 0.6, facecolor=c, alpha=0.85, lw=0))
    ax.text(0.15, y + 0.42, lab, ha="left", va="bottom", fontsize=FS, color=COLORS["ink"],
            bbox=WB, zorder=4)
    if note:
        ax.text((a + b) / 2, y, note, ha="center", va="center", fontsize=FS,
                color="white", style="italic", fontweight="bold", zorder=4)
y_itu = tasks[2][5]
# ITU coordination may run past launch: hatched extension
ax.add_patch(Rectangle((30, y_itu - 0.3), 2.5, 0.6, facecolor="none",
                       edgecolor=COLORS["accent_2"], hatch="///", lw=0.8, clip_on=True))

# --- milestones (diamonds) ---------------------------------------------------
ms = [(4.0, tasks[0][5]), (6.0, y_itu), (29.0, y_itu)]
for x, y in ms:
    ax.plot(x, y, marker="D", ms=6, color=COLORS["ink"], zorder=5)
ax.text(4.6, tasks[0][5], "formal application", ha="left", va="center", fontsize=FS, style="italic",
        bbox=WB, zorder=4)
ax.text(6.0, y_itu - 0.45, "ITU API filing (by ISED)", ha="left", va="top",
        fontsize=FS, style="italic", bbox=WB, zorder=4)
ax.text(29.2, y_itu - 0.95, "MIFR entry → radio licence", ha="right", va="top",
        fontsize=FS, style="italic", bbox=WB, zorder=4)

ax.text(0.15, -1.65, "Start spectrum work in Phase A: ITU coordination alone can take\n"
        "longer than the whole development schedule.", fontsize=FS, style="italic",
        color=COLORS["grey"], va="bottom", linespacing=1.1, bbox=WB, zorder=4)

ax.set_xlim(0, 32.5)
ax.set_ylim(-1.75, 9.6)
ax.set_xlabel("Months after project kick-off")
ax.set_xticks(range(0, 31, 3))
ax.set_yticks([])
ax.grid(False)
ax.spines["left"].set_visible(False)
save(fig, Path(__file__).stem)
