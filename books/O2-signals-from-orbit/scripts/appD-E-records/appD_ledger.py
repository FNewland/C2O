"""appD_ledger: WS3 implementation-loss ledger, 12 families (analysis/ws3/out/lad_*.json + ppv_cache.json).
Rows come from the repo's own analysis/ws3/make_figs.py:ledger(); the bars follow its fig_overview
bucketing (code / genie demod+code / demodulator / sync-carrier-timing-phase / rate / detection).
Redrawn taller (3.4 in) with hatching so the six categories survive greyscale."""
import os, sys
os.environ["WS3_FIG"] = "/tmp/ws3fig"
from _sr1 import *
sys.path.insert(0, REPO)
_cwd = os.getcwd(); os.chdir(REPO)
from analysis.ws3 import make_figs as M
rows = M.ledger()
os.chdir(_cwd)
apply_style(); plt.rcParams["axes.axisbelow"] = True     # make_figs changes rcParams on import
from matplotlib.patches import Patch

cats = ["code, vs the PPV limit", "genie demod + code", "demodulator", "sync, carrier, timing, phase",
        "rate", "detection"]
colr = [TEAL, PURPLE, MAG, GREEN, ORANGE, CYAN]
hatch = [None, "////", None, None, "....", "\\\\\\\\"]
def bucket(rung):
    if rung == "code": return 0
    if rung in ("demod", "genie"): return 2
    if rung in ("rate", "rate_bh", "rate_v3", "blind"): return 4
    if rung == "detect": return 5
    return 3
fig, ax = plt.subplots(figsize=(W, 3.4))
plt.rcParams["hatch.linewidth"] = 0.5
for i, r in enumerate(rows):
    acc = [0.0] * 6
    for j, s in enumerate(r["steps"]):
        b = 0 if (j == 0 and s["rung"] == "code") else (1 if j == 0 else bucket(s["rung"]))
        acc[b] += s["delta"]
    left = 0.0
    for b in (0, 1, 2, 3, 4, 5):
        v = acc[b]
        if abs(v) < 1e-9: continue
        if v > 0:
            ax.barh(i, v, left=left, color=colr[b], height=0.64, edgecolor="white", linewidth=0.5, hatch=hatch[b])
            left += v
        else:
            ax.barh(i, v, left=0, color=colr[b], height=0.64, alpha=0.45, edgecolor="white", linewidth=0.5, hatch="////")
    ax.text(left + 0.15, i, "%.1f dB" % r["gap"], va="center", fontsize=7.2)
ax.set_yticks(range(len(rows)))
lab = [r["label"].replace("GFSK BT 0.5 h 0.5", "GFSK BT 0.5, h 0.5").replace("4-FSK h 1", "4-FSK, h 1")
       .replace("LoRa SF7 CR4/5", "LoRa SF7, CR 4/5").replace("LoRa SF9 CR4/5", "LoRa SF9, CR 4/5")
       .replace("LoRa SF12 CR4/5", "LoRa SF12, CR 4/5") for r in rows]
ax.set_yticklabels(lab, fontsize=7.2); ax.tick_params(axis="y", length=0)
ax.invert_yaxis(); ax.axvline(0, color=INK, lw=0.7)
ax.set_xlim(-0.4, 14.6); ax.set_xticks(range(0, 15, 2))
ax.set_xlabel("dB above the PPV limit at 50 % frame error rate")
ax.grid(axis="y", visible=False)
h = [Patch(facecolor=c, hatch=hh, edgecolor="white", label=n) for c, hh, n in zip(colr, hatch, cats)]
fig.tight_layout(rect=(0, 0.17, 1, 1))
fig.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, fontsize=7.2, handlelength=1.6,
           columnspacing=1.2)
save(fig, "appD_ledger")
for r in rows:
    print(r["mod"], "%.2f" % r["gap"], "ppv %.2f" % r["ppv"], ["%s %.2f" % (s["rung"], s["delta"]) for s in r["steps"]],
          "thr", ["%.2f" % s["thr"] for s in r["steps"]])
