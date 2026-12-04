"""Fig 8.1 -- data flow of one on-board processing cycle: parameter sample, S12 check, S5 event,
S19 rule, S8 action, with the WE8.1 battery-critical example. Data: analysis/ch08_autonomy.json."""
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
R = json.loads((ANALYSIS / "ch08_autonomy.json").read_text())["we81"]
fig, ax = plt.subplots(figsize=(8.8, 3.9))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
B = [(0.01, "Subsystem models\nEPS: SoC 9.9 %\n(1 Hz tick)"), (0.21, "S12 monitor\n0x0101 < 10.0 %\nrepetition 1"),
     (0.41, "S5 event\n0x9101 (S12)\n0x0102 (EPS model)"), (0.61, "S19 rules on 0x0102\n1001, 1002,\n1003, 8006"),
     (0.81, "S8 actions\npayload line off, cooler off,\npayload mode off, burn abort")]
for x, t in B:
    box(ax, x, 0.50, 0.18, 0.28, t, fs=7.6)
for i in range(4):
    arrow(ax, (B[i][0] + 0.18, 0.64), (B[i + 1][0], 0.64))
ax.text(0.30, 0.86, "TM[12,12] check transition to ground", fontsize=7.5, color=COLORS["accent_3"])
arrow(ax, (0.30, 0.78), (0.30, 0.86), color=COLORS["accent_3"])
ax.text(0.50, 0.86, "TM[5,x] event report to ground", fontsize=7.5, color=COLORS["accent_3"])
arrow(ax, (0.50, 0.78), (0.50, 0.86), color=COLORS["accent_3"])
ax.text(0.02, 0.36, f"WE8.1 (simulator engine): SoC first below 10 % in tick {R['first_tick_below_10']}; "
        f"all four rules fired in the same tick (latency {R['latency_ticks']} ticks).", fontsize=8)
ax.text(0.02, 0.27, "Rules fire synchronously inside the event emission, in rule-table order, with no "
        "acceptance or S1 reports of their own.", fontsize=8, color=COLORS["grey"])
ax.text(0.02, 0.18, "An action that raises an event re-enters the dispatcher in the same tick "
        "(3003/5004 -> 0x0F0A -> 8005).", fontsize=8, color=COLORS["grey"])
save(fig, "fig_s7_08_1_chain")
