"""Fig 6.3 -- one source for the TM/TC database: flight tables, ground database and checks."""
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
R = json.loads((ANALYSIS / "ch06_pus_core.json").read_text())["we63"]
fig, ax = plt.subplots(figsize=(8.6, 4.2))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
box(ax, 0.02, 0.62, 0.24, 0.30, f"Source YAML\ntc_catalog ({R['tc_catalog']} TCs)\nparameters ({R['parameters_yaml']})\n"
    f"hk_structures ({len(R['hk_sids'])} SIDs)\nevents ({R['events']})", fs=8)
box(ax, 0.02, 0.15, 0.24, 0.30, f"Autonomy tables\ns12 ({R['s12_definitions']} defs)\ns19 ({R['s19_rules']} rules)\nobcp (4 procedures)", fs=8)
box(ax, 0.40, 0.70, 0.22, 0.18, "generator\n(generate_xtce.py)", fs=8, fc=COLORS["band_2"], ec=COLORS["accent_2"])
box(ax, 0.40, 0.25, 0.22, 0.18, "consistency checker\n(ch06_pus_core.py)", fs=8, fc=COLORS["band_2"], ec=COLORS["accent_2"])
box(ax, 0.74, 0.74, 0.24, 0.18, f"XTCE eosat1.xml\n{R['xtce_metacommands']} MetaCommands\nHK containers SIDs {', '.join(map(str, R['xtce_hk_container_sids']))}", fs=7.5)
box(ax, 0.74, 0.46, 0.24, 0.18, "flight tables\n(OBSW: packers, S12/S19,\nOBCP store)", fs=8)
box(ax, 0.74, 0.12, 0.24, 0.22, f"report\nSIDs without container:\n{R['hk_sids_without_container']}\ncatalogue vs XTCE: "
    f"{len(R['catalog_not_in_xtce'])} differences", fs=7.5, ec=COLORS["accent_2"])
arrow(ax, (0.26, 0.80), (0.40, 0.79)); arrow(ax, (0.62, 0.79), (0.74, 0.83))
arrow(ax, (0.26, 0.74), (0.74, 0.56), rad=-0.1)
arrow(ax, (0.26, 0.32), (0.40, 0.33)); arrow(ax, (0.26, 0.66), (0.40, 0.38))
arrow(ax, (0.86, 0.74), (0.62, 0.40), rad=0.2); arrow(ax, (0.62, 0.32), (0.74, 0.25))
save(fig, "fig_s7_06_3_db")
