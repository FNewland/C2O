"""Fig 7.1 -- the EOSAT-1 CUC: 4-octet coarse and 2-octet fine fields, the implicit P-field, and
where it sits in the TM secondary header. Data: analysis/ch07_clock_budget.json."""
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
R = json.loads((ANALYSIS / "ch07_clock_budget.json").read_text())["we72"]
fig, ax = plt.subplots(figsize=(8.6, 3.4))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
ax.text(0.02, 0.93, f"P-field (not transmitted; agency epoch, level 2): {R['pfield_level2_hex']} = 0 | 010 | 11 | 10",
        fontsize=8.5)
segs = [("ext\n0", 0.04), ("time code id\n010", 0.12), ("coarse-1\n11", 0.08), ("fine\n10", 0.08)]
x = 0.02
for t, w in segs:
    box(ax, x, 0.70, w, 0.14, t, fs=7.5, fc=COLORS["band_2"], ec=COLORS["accent_2"]); x += w + 0.005
ax.text(0.02, 0.58, "TM secondary header, 9 octets (EOSAT-1 tailoring)", fontsize=8.5, weight="bold")
segs = [("0x10\nver.", 0.07), ("service", 0.07), ("subtype", 0.07),
        (f"coarse: 4 octets, s since J2000 epoch\nroll-over {R['rollover']}", 0.44),
        (f"fine: 2 octets\n1/65536 s = {R['resolution_us']} us", 0.22)]
x = 0.02
for t, w in segs:
    box(ax, x, 0.30, w, 0.20, t, fs=7.5); x += w + 0.005
ax.text(0.02, 0.14, f"Example {R['example_utc']} UTC  ->  coarse {R['example_coarse']}, fine {R['example_fine']}"
        f"  ->  octets {R['example_hex']}", fontsize=8)
save(fig, "fig_s7_07_1_cuc")
