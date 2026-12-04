#!/usr/bin/env python3
"""Fig 12.1 -- EOSAT-1 tank pressure ladder (operating, MDP, proof, burst, lines). Data: analysis/ch12_tank.py."""
import json, subprocess, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = VOL.parents[1]
for f in (REPO / "design/docs/assets/fonts").glob("Montserrat-*.ttf"): fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
subprocess.run([sys.executable, str(VOL / "analysis/ch12_tank.py")], check=True, capture_output=True)
r = json.loads((VOL / "analysis/out/ch12_tank.json").read_text())
rows = [("EOL blowdown", 9.33, "#bdbdbd"), ("BOL loaded, 20 °C", r["inputs"]["p_bol_bar"], "#6e6e6e"),
        ("hot, 50 °C (calc.)", r["p_hot_bar"], "#6e6e6e"), ("MDP (alarm band)", r["MDP_bar"], "#1f4e79"),
        ("tank proof ×1.25", r["proof_bar"], "#2e7d32"), ("tank burst ×1.5", r["burst_bar"], "#c55a11"),
        ("line burst ×4.0", r["line_burst_bar"], "#6a1b9a")]
fig, ax = plt.subplots(figsize=(6.2, 3.4))
for i, (lab, p, c) in enumerate(rows):
    ax.barh(i, p, color=c, height=0.6); ax.text(p + 1.5, i, f"{p:.1f} bar", va="center", fontsize=8)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r_[0] for r_ in rows]); ax.invert_yaxis()
ax.set_xlabel("pressure (bar)"); ax.set_xlim(0, 120)
fig.tight_layout(); out = VOL / "figures/out/fig_s1_12_1_pressure_ladder.png"; out.parent.mkdir(exist_ok=True, parents=True)
fig.savefig(out, dpi=200, facecolor="white"); print(out)
