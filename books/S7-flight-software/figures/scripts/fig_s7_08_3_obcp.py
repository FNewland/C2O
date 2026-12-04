"""Fig 8.3 -- the EOSAT-1 OBCP engine (obcp.py) as a state machine, with the step outcome path that
the interpreter does not observe (WE8.2)."""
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
fig, ax = plt.subplots(figsize=(8.6, 4.4))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
box(ax, 0.02, 0.62, 0.16, 0.16, "not loaded", fs=8.5, weight="bold")
box(ax, 0.30, 0.62, 0.16, 0.16, "IDLE\n(loaded)", fs=8.5, weight="bold")
box(ax, 0.60, 0.62, 0.18, 0.16, "RUNNING\nstep k, wait w", fs=8.5, weight="bold")
arrow(ax, (0.18, 0.72), (0.30, 0.72), "TC[18,1] load")
arrow(ax, (0.30, 0.66), (0.18, 0.66), "TC[18,2]", off=(0, -0.07))
arrow(ax, (0.46, 0.73), (0.60, 0.73), "TC[18,3] start\nOBCP_STARTED")
arrow(ax, (0.60, 0.65), (0.46, 0.65))
ax.text(0.53, 0.60, "last step sent: COMPLETED\nTC[18,4]: ABORTED", ha="center", fontsize=7.5, color=COLORS["grey"], va="top")
ax.text(0.80, 0.70, "each tick: w -= dt;\nwhile w <= 0: send step k,\nk += 1, w += delay(k)", fontsize=7.5, va="center")
box(ax, 0.30, 0.18, 0.20, 0.18, "acceptance pre-check\n(service, subtype, length)", fs=7.5, fc=COLORS["band_2"], ec=COLORS["accent_2"])
box(ax, 0.64, 0.18, 0.22, 0.18, "engine._dispatch_tc:\npower gate, handler,\nTM[1,2] / TM[1,8] / TM[1,7]", fs=7.5)
arrow(ax, (0.64, 0.62), (0.50, 0.36), "step TC", off=(0.05, 0))
arrow(ax, (0.50, 0.27), (0.64, 0.27), "pass", off=(0, 0.01))
arrow(ax, (0.38, 0.36), (0.38, 0.62), color=COLORS["accent_2"])
ax.text(0.36, 0.46, "fail: STEP_FAILED\n+ ABORTED", ha="right", fontsize=7.5, color=COLORS["accent_2"])
ax.text(0.50, 0.08, "outcome not returned to the interpreter: the procedure continues", fontsize=7.8, color=COLORS["accent_2"])
save(fig, "fig_s7_08_3_obcp")
