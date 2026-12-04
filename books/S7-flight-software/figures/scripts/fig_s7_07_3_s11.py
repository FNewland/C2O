"""Fig 7.3 -- S11 time-based schedule as implemented on EOSAT-1 (tc_scheduler.py): execution
states, insertion and release; the clock-step cases of WE7.4."""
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
fig, ax = plt.subplots(figsize=(8.6, 4.0))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
box(ax, 0.08, 0.55, 0.24, 0.20, "ENABLED\nrelease every activity with\ntag <= on-board second", fs=8, weight="bold")
box(ax, 0.62, 0.55, 0.24, 0.20, "DISABLED\nactivities kept,\nnothing released", fs=8, weight="bold")
arrow(ax, (0.32, 0.69), (0.62, 0.69), "TC[11,2]", color=COLORS["accent_2"])
arrow(ax, (0.62, 0.60), (0.32, 0.60), "TC[11,1]", color=COLORS["accent_3"], off=(0, -0.07))
arrow(ax, (0.20, 0.55), (0.62, 0.52), "TC[11,3] reset: disable and delete all", color=COLORS["accent_2"], rad=0.25, off=(0, -0.16))
ax.text(0.02, 0.97, "In either state: TC[11,4] insert (u32 tag, whole seconds) -> TM[11,128] handle;  TC[11,5] delete;  TC[11,16] -> TM[11,10]",
        fontsize=7.6, va="top")
ax.text(0.02, 0.28, "Clock events seen by an ENABLED schedule (activities A, B, C due at +2, +3, +4 s, inserted C, A, B):",
        fontsize=8, weight="bold")
ax.text(0.04, 0.20, "no step: A at +2 s, B at +3 s, C at +4 s\n"
        "step +5 s: all three in the first tick, in insertion order C, A, B\n"
        "step -5 s: A, B, C each 5 s late; nothing runs twice", fontsize=8, va="top")
save(fig, "fig_s7_07_3_s11")
