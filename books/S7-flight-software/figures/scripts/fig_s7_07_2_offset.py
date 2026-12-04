"""Fig 7.2 -- on-board clock offset over a week: ground sets at nominal and +/-3 sigma drift, then GPS
discipline, a holdover and re-acquisition. Values: obdh.yaml (12 +/- 4 ppm, 1 s jump threshold)."""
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
import numpy as np, yaml
CFG = pathlib.Path(__file__).resolve().parents[4] / "sim/configs/eosat1"
o = yaml.safe_load((CFG / "subsystems/obdh.yaml").read_text())
ppm, sig = o["clock_drift_ppm_nominal"], o["clock_drift_sigma_ppm"]
t = np.linspace(0, 7, 7 * 24 * 12 + 1)            # days, 5 min steps
syncs = [0, 1.0, 2.0]                              # NOM-008 once a day for two days, then missed
gps_on, gps_off, gps_back = 4.0, 5.2, 6.0
def offset(p):
    y = np.zeros_like(t); last = 0.0
    for i, d in enumerate(t):
        if d >= gps_on and not (gps_off <= d < gps_back):
            y[i] = 0.0; last = d; continue
        ref = max([s for s in syncs if s <= d] + ([gps_off] if d >= gps_off and d < gps_back else []))
        y[i] = p * 1e-6 * (d - ref) * 86400
    return y
fig, ax = plt.subplots(figsize=(8.4, 3.8))
lo, hi = max(0, ppm - 3 * sig), ppm + 3 * sig
ax.fill_between(t, offset(lo), offset(hi), color=COLORS["band"], label=f"{lo:g}-{hi:g} ppm (+/-3 sigma)")
ax.plot(t, offset(ppm), color=COLORS["accent"], label=f"nominal {ppm:g} ppm")
ax.axhline(o["clock_jump_event_threshold_s"], color=COLORS["accent_2"], ls="--", lw=1)
ax.text(0.05, 1.08, "1 s: NOM-008 threshold and S5 jump-event threshold", fontsize=7.5, color=COLORS["accent_2"])
for s in syncs:
    ax.axvline(s, color=COLORS["grey_light"], lw=0.8)
ax.axvspan(gps_on, gps_off, color=COLORS["accent_3"], alpha=0.10)
ax.axvspan(gps_back, 7, color=COLORS["accent_3"], alpha=0.10)
ax.axvspan(gps_off, gps_back, color=COLORS["accent_5"], alpha=0.12)
ax.text(2.1, 4.6, "NOM-008\nmissed", fontsize=8); ax.text(4.05, 4.6, "GPS\ndisciplined", fontsize=8)
ax.text(5.25, 4.6, "HOLDOVER", fontsize=8); ax.text(6.05, 4.6, "GPS", fontsize=8)
ax.set_xlabel("Days"); ax.set_ylabel("On-board minus true time (s)")
ax.set_ylim(-0.2, 5.4); ax.set_xlim(0, 7)
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.88))
save(fig, "fig_s7_07_2_offset")
