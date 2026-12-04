"""Fig 8.2 -- trigger-action graph of the 30 EOSAT-1 S19 rules (monitoring/s19_rules.yaml), with
event and parameter triggers, actions, and the rule-to-rule edges found in WE8.3."""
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
import yaml
CFG = pathlib.Path(__file__).resolve().parents[4] / "sim/configs/eosat1"
rules = yaml.safe_load((CFG / "monitoring/s19_rules.yaml").read_text())["s19_rules"]
funcs = {c["func_id"]: c["name"] for c in yaml.safe_load((CFG / "commands/tc_catalog.yaml").read_text())["commands"]
         if c["service"] == 8}
W = json.loads((ANALYSIS / "ch08_autonomy.json").read_text())["we83"]
trig = []
for r in rules:
    k = ("E" if r["trigger"]["kind"] == "event" else "P") + f"{r['trigger']['id']:04X}"
    if k not in trig: trig.append(k)
acts = []
for r in rules:
    if r["action_func_id"] not in acts: acts.append(r["action_func_id"])
fig, ax = plt.subplots(figsize=(8.8, 9.0))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
ty = {k: 0.97 - i * (0.94 / (len(trig) - 1)) for i, k in enumerate(trig)}
ry = {r["ea_id"]: 0.97 - i * (0.94 / (len(rules) - 1)) for i, r in enumerate(rules)}
ay = {a: 0.97 - i * (0.94 / (len(acts) - 1)) for i, a in enumerate(acts)}
multi = {m["ea_id"] for m in W["multi_monitor_bindings"]}
for k, y in ty.items():
    c = COLORS["accent"] if k[0] == "E" else COLORS["accent_6"]
    ax.text(0.17, y, ("event 0x" if k[0] == "E" else "param 0x") + k[1:], ha="right", va="center", fontsize=7, color=c)
for r in rules:
    y = ry[r["ea_id"]]
    k = ("E" if r["trigger"]["kind"] == "event" else "P") + f"{r['trigger']['id']:04X}"
    en = r.get("enabled", True)
    col = COLORS["accent_2"] if r["ea_id"] in multi else (COLORS["grey"] if not en else COLORS["ink"])
    ax.plot([0.18, 0.40], [ty[k], y], color=COLORS["grey_light"], lw=0.7, ls="-" if en else ":")
    ax.text(0.41, y, f"{r['ea_id']}" + ("" if en else " (off)") + (" [" + r["trigger"]["limit"] + "]" if r["trigger"].get("limit") else ""),
            va="center", fontsize=7, color=col)
    ax.plot([0.52, 0.70], [y, ay[r["action_func_id"]]], color=COLORS["grey_light"], lw=0.7, ls="-" if en else ":")
for a, y in ay.items():
    ax.text(0.71, y, f"{a} {funcs.get(a, '?')}", va="center", fontsize=7)
for a, b in W["rule_edges"]:
    ax.annotate("", xy=(0.50, ry[b]), xytext=(0.50, ry[a]),
                arrowprops=dict(arrowstyle="-|>", color=COLORS["accent_4"], lw=1.0, connectionstyle="arc3,rad=-0.5"))
ax.text(0.02, -0.02, "Left: triggers (blue events, teal parameters). Middle: rules ([side] = one-sided; orange = bound to a "
        "parameter with several S12 monitors). Right: S8 actions. Purple arcs: rule whose action raises another rule's trigger.",
        fontsize=7, color=COLORS["grey"], wrap=True)
save(fig, "fig_s7_08_2_rulegraph")
