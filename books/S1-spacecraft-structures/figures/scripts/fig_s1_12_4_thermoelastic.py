#!/usr/bin/env python3
"""Fig 12.4 -- imager bracket tilt vs lateral gradient, in pixels, with the FINE_POINT sigma. Data: analysis/ch12_thermoelastic.py."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = VOL.parents[1]
for f in (REPO / "design/docs/assets/fonts").glob("Montserrat-*.ttf"): fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
subprocess.run([sys.executable, str(VOL / "analysis/ch12_thermoelastic.py")], check=True, capture_output=True)
r = json.loads((VOL / "analysis/out/ch12_thermoelastic.json").read_text())
i = r["inputs"]; ifov = r["ifov_urad"]
dT = np.linspace(0, 20, 101)
fig, ax = plt.subplots(figsize=(6.0, 3.4))
for H, ls in ((0.010, ":"), (0.020, "-"), (0.040, "--")):
    tilt = i["alpha_al"] * dT * H / i["w_m"] * 1e6
    ax.plot(dT, tilt / ifov, ls, color="#1f4e79", label=f"standoff H = {H*1e3:.0f} mm")
ax.axhline(1.0, color="#c55a11", lw=1); ax.text(0.3, 1.03, "one pixel (65.1 µrad)", color="#c55a11", fontsize=8)
ax.axhline(r["fine_point_sigma_urad"] / ifov, color="#2e7d32", lw=1)
ax.text(0.3, r["fine_point_sigma_urad"] / ifov + 0.03, "FINE_POINT 1σ (0.007°)", color="#2e7d32", fontsize=8)
ax.plot([10], [r["cases"]["A_lateral"]["pixels"]], "o", color="#1f1f1f")
ax.set_xlabel("temperature difference across the bracket (K)"); ax.set_ylabel("boresight tilt (pixels)")
ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0.0, 0.85)); ax.set_xlim(0, 20); ax.set_ylim(0, 4)
fig.tight_layout(); out = VOL / "figures/out/fig_s1_12_4_thermoelastic.png"; out.parent.mkdir(exist_ok=True, parents=True)
fig.savefig(out, dpi=200, facecolor="white"); print(out)
