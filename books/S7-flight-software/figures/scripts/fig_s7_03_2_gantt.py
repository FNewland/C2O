#!/usr/bin/env python3
"""Figure 3.2: fixed-priority schedule of the EOSAT-1 rate groups (E-3) from a synchronous release.
Data: analysis/ch03_gantt.json (1 ms simulation by analysis/ch03_rta.py). Shows the first 2 s and the
10 s hyperperiod strip."""
import json
from _s7fig import plt, COLORS, save, ANALYSIS
g = json.load(open(ANALYSIS / "ch03_gantt.json")); r = json.load(open(ANALYSIS / "ch03_rta.json"))
names = g["tasks"]; tl = g["timeline"]
col = [COLORS["accent"], COLORS["accent_2"], COLORS["accent_3"]]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 4.8), gridspec_kw={"height_ratios": [3, 1.2]})
def segs(tl, k, t0, t1):
    out, s = [], None
    for t in range(t0, t1):
        if tl[t] == k and s is None: s = t
        if tl[t] != k and s is not None: out.append((s, t - s)); s = None
    if s is not None: out.append((s, t1 - s))
    return out
for k, n in enumerate(names):
    a1.broken_barh(segs(tl, k, 0, 2000), (2 - k - 0.35, 0.7), color=col[k])
    for rel in range(0, 2001, r["periods_ms"][k]):
        a1.plot([rel, rel], [2 - k + 0.42, 2 - k + 0.6], color=COLORS["ink"], lw=1)
a1.set_yticks([2, 1, 0]); a1.set_yticklabels([f"{n}\nT={T} ms, C={C} ms" for n, T, C in zip(names, r["periods_ms"], r["wcet_ms"])], fontsize=8)
a1.set_xlim(0, 2000); a1.set_xlabel("Time from synchronous release (ms)"); a1.grid(axis="y", visible=False)
a1.annotate(f"RG-1 response {r['RTA_ms'][1]} ms", xy=(190, 1.35), xytext=(560, 1.55), fontsize=8, arrowprops=dict(arrowstyle="->", color=COLORS["grey"]))
a1.annotate(f"RG-S response {r['RTA_ms'][2]} ms", xy=(490, 0.35), xytext=(700, 0.55), fontsize=8, arrowprops=dict(arrowstyle="->", color=COLORS["grey"]))
a1.set_title("First 2 s; ticks mark releases", fontsize=10)
busy = [0 if x is None else 1 for x in tl]
w = 100
a2.bar([i * w / 1000 for i in range(len(busy) // w)], [100 * sum(busy[i * w:(i + 1) * w]) / w for i in range(len(busy) // w)], width=w / 1000, align="edge", color=COLORS["grey"])
a2.set_xlim(0, 10); a2.set_ylim(0, 100); a2.set_ylabel("Busy (%)\nper 100 ms", fontsize=8); a2.set_xlabel("Time over the 10 s hyperperiod (s)")
a2.axhline(100 * r["U_total"], color=COLORS["accent_2"], lw=1, ls="--"); a2.text(10.05, 100 * r["U_total"], f"U = {r['U_total']:.2f}", fontsize=8, va="center", color=COLORS["accent_2"])
fig.tight_layout()
save(fig, "fig_s7_03_2_gantt")
