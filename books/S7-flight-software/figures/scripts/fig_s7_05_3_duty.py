"""Fig 5.3 -- channel duty of real-time HK on each TM rung (all SIDs and boot set), with ASM and OCF.
Data: analysis/ch05_link_overheads.json."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS, SERIES  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch  # noqa: E402
apply_style()
OUT = pathlib.Path(__file__).resolve().parents[1] / "out"
ANALYSIS = pathlib.Path(__file__).resolve().parents[2] / "analysis"


def box(ax, x, y, w, h, text, fc=None, ec=None, fs=8.5, weight="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.005,rounding_size=0.03",
                                fc=fc or COLORS["band"], ec=ec or COLORS["accent"], lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight=weight,
            color=COLORS["ink"])


def arrow(ax, p, q, text=None, color=None, fs=7.5, rad=0.0, off=(0, 0.02)):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=10,
                                 connectionstyle=f"arc3,rad={rad}",
                                 color=color or COLORS["grey"], lw=1.0))
    if text:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], text, ha="center",
                va="bottom", fontsize=fs, color=color or COLORS["grey"])


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print("wrote", OUT / f"{name}.png")
import numpy as np
R = json.loads((ANALYSIS / "ch05_link_overheads.json").read_text())
tiers = R["tiers"]; names = list(tiers)
allc = R["we52"]["cases"]["with_ASM_and_OCF"]["channel_bps"]
f = R["we52"]["cases"]["with_ASM_and_OCF"]["factor"]
bootc = R["we53"]["boot_bps"] * f
fig, ax = plt.subplots(figsize=(7.2, 3.8))
x = np.arange(len(names)); wd = 0.36
d_all = [100 * allc / tiers[n] for n in names]
d_boot = [100 * bootc / tiers[n] for n in names]
b1 = ax.bar(x - wd / 2, d_all, wd, label="all 11 SIDs", color=COLORS["accent"])
b2 = ax.bar(x + wd / 2, d_boot, wd, label="boot set (SIDs 1, 11)", color=COLORS["accent_2"])
for bars in (b1, b2):
    for r in bars:
        ax.text(r.get_x() + r.get_width() / 2, r.get_height() * 1.08, f"{r.get_height():.1f} %",
                ha="center", fontsize=8)
ax.axhline(100, color=COLORS["ink"], lw=1, ls="--")
ax.text(2.45, 112, "100 % of rung", fontsize=8, ha="right")
ax.set_yscale("log"); ax.set_ylim(0.5, 600)
ax.set_xticks(x, [f"{n}\n{tiers[n]/1000:g} kbit/s" for n in names])
ax.set_ylabel("Channel duty (%)")
ax.legend(loc="upper right")
ax.grid(axis="x", visible=False)
save(fig, "fig_s7_05_3_duty")
