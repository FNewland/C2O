"""appD_tms_timeline: every beacon slot in a detected T-MicroSat-2 burst, burst Es/N0 against time, marked by
who decoded it. Data: analysis/tms_canonical/answer_key.json + bursts_raw.json, slot mapping from build_key.slots_of;
same logic as analysis/tms_canonical/figures.py (timeline), one-run profile = PROFILE_max (68 frames)."""
import sys
from _sr1 import *
sys.path.insert(0, REPO + "/analysis/tms_canonical")
from build_key import slots_of
BEST = "PROFILE_max"
k = J("analysis/tms_canonical/answer_key.json"); bursts = J("analysis/tms_canonical/bursts_raw.json")
real = {r["slot"]: r for r in k["rows"] if r["real"]}
bestset = set(k["run_sets"][BEST])
pts = {"best": [], "else": [], "never": []}; seen = set(); noesn0 = []
for b in bursts:
    sl = slots_of(b["idx"]); e = b["esn0_db"]
    if e is None:
        noesn0 += [s for s in sl]; continue
    for s in sl:
        if s in seen: continue
        seen.add(s); r = real.get(s)
        pts["best" if (r and r["counter"] in bestset) else ("else" if r else "never")].append((b["t_mid"], e))
fig, ax = plt.subplots(figsize=(W, 2.6))
sty = {"best": (TEAL, "o", 9, "decoded by the documented configuration (%d plotted, + 0xd1)"),
       "else": (MAG, "s", 12, "decoded only by other configurations (%d)"),
       "never": (GREY, "x", 13, "never decoded (%d)")}
for kk, (c, m, s, lab) in sty.items():
    xs, ys = zip(*pts[kk])
    ax.scatter(xs, ys, s=s, c=c, marker=m, label=lab % len(pts[kk]), linewidths=0.4 if m != "x" else 0.9,
               edgecolors="white" if m != "x" else None, zorder=3)
ax.set_xlabel("time in recording (s)"); ax.set_ylabel("burst $E_s/N_0$ (dB)")
ax.set_xlim(25, 290)
fig.tight_layout(rect=(0, 0.2, 1, 1))
fig.legend(*ax.get_legend_handles_labels(), loc="lower left", bbox_to_anchor=(0.12, 0.0), fontsize=7.2, handletextpad=0.3)
save(fig, "appD_tms_timeline")
print({kk: len(v) for kk, v in pts.items()}, "slots without Es/N0:", [hex(s % 256) for s in noesn0], "real:", len(real),
      "best:", len(bestset))
