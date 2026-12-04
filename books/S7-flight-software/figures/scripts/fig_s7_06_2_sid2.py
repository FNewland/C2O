"""Fig 6.2 -- octet map of HK structure SID 2 (AOCS) as packed today and after bit-packing
booleans and small enumerations. Data: telemetry/hk_structures.yaml, analysis/ch06_pus_core.json."""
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
import struct, yaml
CFG = pathlib.Path(__file__).resolve().parents[4] / "sim/configs/eosat1"
R = json.loads((ANALYSIS / "ch06_pus_core.json").read_text())["we62"]
hk = yaml.safe_load((CFG / "telemetry/hk_structures.yaml").read_text())["structures"]
sid2 = next(s for s in hk if s["sid"] == 2)
rep = {r["param"]: r["new"] for r in R["repacked"]}
fig, axes = plt.subplots(2, 1, figsize=(9.0, 2.9), sharex=True)
col = {"h": COLORS["accent"], "H": COLORS["accent_6"], "I": COLORS["accent_4"], "i": COLORS["accent_4"],
       "B": COLORS["accent_2"], "hdr": COLORS["grey_light"]}
def draw(ax, packed, title):
    x = 0
    ax.barh(0, 19, left=0, color=col["hdr"], edgecolor="white", lw=0.4)
    ax.text(9.5, 0, "headers\n+SID+PEC 19", ha="center", va="center", fontsize=7)
    x = 19
    for p in sid2["parameters"]:
        key = f"0x{p['param_id']:04X}"
        w = struct.calcsize(">" + p["pack_format"])
        if packed and key in rep:
            w = rep[key] / 8
        ax.barh(0, w, left=x, color=col[p["pack_format"]], edgecolor="white", lw=0.3)
        x += w
    ax.set_yticks([]); ax.set_title(title, loc="left", fontsize=9)
    ax.grid(False); ax.spines["left"].set_visible(False)
    return x
n1 = draw(axes[0], False, f"As packed: {R['packet_octets_now']} octets every {R['interval_s']:g} s")
n2 = draw(axes[1], True, f"Booleans and enumerations bit-packed: {R['packet_octets_new']} octets "
          f"({R['octets_saved']} saved, {R['bps_saved']} bit/s)")
axes[1].set_xlabel("Octet offset in the packet")
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=col["h"], label="int16"), Patch(color=col["H"], label="uint16"),
                    Patch(color=col["I"], label="32-bit"), Patch(color=col["B"], label="uint8 flag/enum"),
                    Patch(color=col["hdr"], label="overhead")], loc="lower center", ncol=5,
           bbox_to_anchor=(0.5, -0.08), fontsize=8)
fig.tight_layout()
save(fig, "fig_s7_06_2_sid2")
