"""Fig 5.1 -- nesting of an EOSAT-1 MEM_LOAD telecommand and an HK packet, with octet counts.
Data: analysis/ch05_link_overheads.json (WE5.1, 5.6, WE5.2)."""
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
R = json.loads((ANALYSIS / "ch05_link_overheads.json").read_text())
m = R["memload_max"]; w = R["we52"]
fig, axes = plt.subplots(2, 1, figsize=(8.6, 6.4))
for ax in axes:
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
ax = axes[0]
ax.set_title("Uplink: TC[6,2] MEM_LOAD of 512 octets", loc="left", fontsize=10)
pk = 6 + 3 + 1 + 4 + 512 + 2
rows = [
    (0.72, [("Primary\nheader 6", 0.10), ("Sec. hdr\n3", 0.07), ("mem id 1, addr 4", 0.12),
            ("data 512", 0.50), ("PEC 2", 0.07)], f"Space packet  {pk} octets"),
    (0.46, [("TC frame\nheader 5", 0.10), (f"packet {pk}", 0.76), ("FECF 2", 0.07)],
     f"TC transfer frame  {m['memload512_frame_octets']} octets"),
    (0.20, [("Start 2", 0.06), (f"{-(-m['memload512_frame_octets']//7)} BCH codeblocks x 8 (7 info + 1 parity)", 0.75),
            ("Tail 8", 0.08)], f"CLTU  {m['memload512_cltu_octets']} octets"),
]
for y, parts, lab in rows:
    x = 0.02
    for t, wdt in parts:
        box(ax, x, y, wdt, 0.14, t, fs=7.5)
        x += wdt + 0.005
    ax.text(0.02, y + 0.165, lab, ha="left", va="center", fontsize=8, color=COLORS["accent"], weight="bold")
ax.text(0.02, 0.03, f"payload efficiency {m['memload512_cltu_efficiency']:.3f}; at 4 kbit/s one CLTU "
        f"takes {R['fop']['t_cltu_s']:.3f} s", fontsize=8, color=COLORS["grey"])
ax = axes[1]
ax.set_title("Downlink: HK packets in a 1115-octet TM frame, RS interleave 5", loc="left", fontsize=10)
rows = [
    (0.72, [("Hdr 6", 0.07), ("Sec 9", 0.07), ("SID 2", 0.05), ("parameters", 0.55), ("PEC 2", 0.06)],
     "HK packet  19 + parameters"),
    (0.46, [("TM hdr 6", 0.08), ("data field 1103: packets, first-header pointer", 0.64),
            ("OCF 4", 0.06), ("FECF 2", 0.06)], "TM transfer frame  1115"),
    (0.20, [("ASM 4", 0.06), ("frame 1115 = 5 x 223", 0.56), ("RS check 5 x 32 = 160", 0.21)],
     f"CADU  {w['cadu_octets']}"),
]
for y, parts, lab in rows:
    x = 0.02
    for t, wdt in parts:
        box(ax, x, y, wdt, 0.14, t, fs=7.5, fc=COLORS["band_2"], ec=COLORS["accent_2"])
        x += wdt + 0.005
    ax.text(0.02, y + 0.165, lab, ha="left", va="center", fontsize=8, color=COLORS["accent_2"], weight="bold")
c = w["cases"]["with_ASM_and_OCF"]
ax.text(0.02, 0.03, f"all 11 SIDs: {w['gen_bps']} bit/s of packets -> {c['channel_bps']} bit/s on the channel "
        f"(factor {c['factor']})", fontsize=8, color=COLORS["grey"])
fig.tight_layout()
save(fig, "fig_s7_05_1_nesting")
