"""appD_satnogs_scatter: per SatNOGS observation, frames satlink-rx recovers from the published .ogg against
the station's own frames (WS4). Data: analysis/satnogs_audio/results/bench_rows.json; re-plot of
make_figures.py:fig_scatter (same log(1+n) axes and the same seeded jitter, rng seed 0)."""
from _sr1 import *
import numpy as np, collections
rows = J("analysis/satnogs_audio/results/bench_rows.json")["rows"]
groups = collections.OrderedDict([
    (("g3ruh", "satnogs ogg encoder"), ("G3RUH, Vorbis q1.0 (gr-satnogs)", TEAL, "o", 13)),
    (("g3ruh", "libsndfile"), ("G3RUH, Vorbis q0.4 (libsndfile)", MAG, "s", 12)),
    (("afsk", "satnogs ogg encoder"), ("AFSK 1200, Vorbis q1.0", GREEN, "^", 16)),
    (("afsk", "libsndfile"), ("AFSK 1200, Vorbis q0.4", PURPLE, "D", 11))])
rng = np.random.default_rng(0)
fig, ax = plt.subplots(figsize=(W, 3.3))
for k, (lab, col, mk, s) in groups.items():
    rs = [r for r in rows if r["family"] == k[0] and (r["ogg"].get("encoder") or "") == k[1]]
    x = np.log10(1 + np.array([r["theirs"] for r in rs])) + rng.uniform(-.03, .03, len(rs))
    y = np.log10(1 + np.array([r["ours"] for r in rs])) + rng.uniform(-.03, .03, len(rs))
    ax.scatter(x, y, s=s, c=col, marker=mk, label="%s (n = %d)" % (lab, len(rs)), edgecolors="white", linewidths=0.4, zorder=3)
m = 2.6
ax.plot([0, m], [0, m], color=GREY, lw=0.8, ls="--", zorder=1)
ax.text(2.35, 2.25, "equal", color=GREY, ha="left", fontsize=7.2, rotation=0)
t = [0, 1, 2, 5, 10, 20, 50, 100, 200]
ax.set_xticks(np.log10(1 + np.array(t))); ax.set_xticklabels(t)
ax.set_yticks(np.log10(1 + np.array(t))); ax.set_yticklabels(t)
ax.set_xlim(-0.08, m); ax.set_ylim(-0.08, m)
ax.set_xlabel("station's own unique frames (SatNOGS)")
ax.set_ylabel("satlink-rx FCS-valid frames from the .ogg")
ax.legend(loc="upper left", fontsize=7.2, handletextpad=0.2, borderaxespad=0.2)
fig.tight_layout()
save(fig, "appD_satnogs_scatter")
print(len(rows))
