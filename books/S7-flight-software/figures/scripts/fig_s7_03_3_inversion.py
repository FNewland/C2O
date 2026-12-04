#!/usr/bin/env python3
"""Figure 3.3: priority inversion in a three-task set in the pattern of the Mars Pathfinder account, without
a protocol and with priority inheritance. Data: analysis/ch03_inversion.json (0.1 ms simulation)."""
import json
from _s7fig import plt, COLORS, save, ANALYSIS
d = json.load(open(ANALYSIS / "ch03_inversion.json")); dt = d["dt_ms"]
fig, axs = plt.subplots(2, 1, figsize=(10, 4.6), sharex=True)
col = {"H": COLORS["accent_2"], "M": COLORS["accent"], "L": COLORS["accent_3"]}
for ax, proto, title in zip(axs, ("none", "PIP"), ("No protocol: M runs while H waits for L's mutex", "Priority inheritance: L runs at H's priority until it releases the mutex")):
    tl = d[proto]["timeline"]
    for row, name in enumerate(("H", "M", "L")):
        y = 2 - row
        s = None
        for i, x in enumerate(tl + [None]):
            on = x is not None and x.rstrip("*") == name
            cs = x is not None and x.endswith("*")
            if on and s is None: s, scs = i, cs
            if s is not None and (not on or cs != scs):
                ax.broken_barh([(s * dt, (i - s) * dt)], (y - 0.3, 0.6), color=col[name], alpha=1 if scs else 0.55, ec="white")
                s = i if on else None; scs = cs
        rel = [t for t in d["tasks"] if t["n"] == name][0]["r"]
        ax.plot(rel, y + 0.42, "v", color=COLORS["ink"], ms=5)
    rH = d[proto]["response_ms"]["H"]
    ax.axvline(2 + 10, color=COLORS["grey"], ls="--", lw=1); ax.text(12.3, 2.55, "H deadline", fontsize=7.5, color=COLORS["grey"])
    ax.text(2 + rH + 0.4, 2.42, f"H done, R = {rH:.0f} ms", va="center", fontsize=8)
    ax.set_yticks([2, 1, 0]); ax.set_yticklabels(["H (high)", "M (medium)", "L (low)"], fontsize=8)
    ax.set_title(title, fontsize=9.5); ax.grid(axis="y", visible=False); ax.set_ylim(-0.6, 2.9)
axs[1].set_xlabel("Time (ms); dark shade = inside the shared mutex; triangles = releases")
axs[1].set_xlim(0, 40)
fig.tight_layout()
save(fig, "fig_s7_03_3_inversion")
