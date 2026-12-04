"""Fig 6.1 -- life of a telecommand through S1 on EOSAT-1, drawn from the WE6.1 engine trace.
Data: analysis/ch06_pus_core.json (we61_a)."""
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
R = json.loads((ANALYSIS / "ch06_pus_core.json").read_text())
tm = R["we61_a"]["tm"]
fig, ax = plt.subplots(figsize=(8.6, 5.2))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
lanes = {"Ground (MCS)": 0.10, "OBSW acceptance": 0.40, "S8 handler / TTC model": 0.72}
for n, x in lanes.items():
    box(ax, x - 0.11, 0.90, 0.22, 0.07, n, fs=8.5, weight="bold")
    ax.plot([x, x], [0.05, 0.90], color=COLORS["grey_light"], lw=1.2, zorder=0)
y = 0.84
def msg(a, b, t, c=None):
    global y
    arrow(ax, (lanes[a], y), (lanes[b], y), t, color=c or COLORS["accent"], off=(0, 0.008))
    y -= 0.085
msg("Ground (MCS)", "OBSW acceptance", "TC[8,1] func 65 rate=0x01, seq 42")
ax.text(lanes["OBSW acceptance"] + 0.01, y + 0.04, "bootloader gate, bus gate,\nservice/subtype, length, power gate: pass",
        fontsize=7.2, color=COLORS["grey"], va="top")
y -= 0.05
labels = {1: "TM[1,1] acceptance success", 3: "TM[1,3] start of execution", 8: "TM[1,8] completion failure"}
msg("OBSW acceptance", "Ground (MCS)", labels[1] + f"  ({tm[0]['octets']} oct)", COLORS["accent_3"])
msg("OBSW acceptance", "S8 handler / TTC model", "dispatch(8, 1, [65, 0x01])")
msg("OBSW acceptance", "Ground (MCS)", labels[3] + f"  ({tm[1]['octets']} oct)", COLORS["accent_3"])
msg("S8 handler / TTC model", "OBSW acceptance", "refused: " + tm[2]["notice"], COLORS["accent_2"])
msg("OBSW acceptance", "Ground (MCS)", labels[8] + f" code {tm[2]['code']} + notice ({tm[2]['octets']} oct)", COLORS["accent_2"])
msg("OBSW acceptance", "Ground (MCS)", f"TM[5,2] event {tm[3]['event']} COMMAND_REJECTED ({tm[3]['octets']} oct)", COLORS["accent_2"])
save(fig, "fig_s7_06_1_s1")
