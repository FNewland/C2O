"""Fig 5.2 -- FARM-1 state diagram (redrawn from the state table of CCSDS 232.1-B-2, simplified)."""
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
fig, ax = plt.subplots(figsize=(8.4, 4.6))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
S = {"S1": (0.42, 0.48, "S1  OPEN\naccepting Type-AD"), "S2": (0.80, 0.48, "S2  WAIT\nno buffer space"),
     "S3": (0.42, 0.04, "S3  LOCKOUT\nAD frames discarded")}
for k, (x, y, t) in S.items():
    box(ax, x - 0.11, y, 0.22, 0.16, t, fs=8.5, weight="semibold")
arrow(ax, (0.54, 0.59), (0.69, 0.59), "buffer full", color=COLORS["accent_2"])
arrow(ax, (0.69, 0.52), (0.54, 0.52), "buffer released", color=COLORS["accent_3"], off=(0, -0.06))
arrow(ax, (0.38, 0.48), (0.38, 0.20), "N(S) outside\nwindow", color=COLORS["accent_2"], off=(-0.08, 0))
arrow(ax, (0.46, 0.20), (0.46, 0.48), "Unlock\n(Type-BC)", color=COLORS["accent_3"], off=(0.07, 0))
arrow(ax, (0.80, 0.48), (0.53, 0.16), "N(S) outside window", color=COLORS["accent_2"], off=(0.0, 0.03))
ax.text(0.03, 0.93, "In S1 for each Type-AD frame:", fontsize=8.5, weight="semibold")
for i, t in enumerate(["N(S) = V(R): accept, V(R) := V(R)+1, Retransmit := 0",
                       "V(R) < N(S) <= V(R)+PW-1: discard, Retransmit := 1",
                       "V(R)-NW <= N(S) < V(R): discard (duplicate)",
                       "otherwise: discard, Lockout := 1, go to S3"]):
    ax.text(0.03, 0.87 - 0.05 * i, "- " + t, fontsize=7.8)
ax.text(0.68, 0.20, "In every state:\n- Type-BD frames bypass the FARM and are accepted\n"
        "- Set V(R) (Type-BC) resets the window\n- CLCW reports V(R) and the flags on each TM frame",
        fontsize=7.8, va="top")
save(fig, "fig_s7_05_2_farm")
