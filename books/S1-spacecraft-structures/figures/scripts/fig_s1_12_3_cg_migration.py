#!/usr/bin/env python3
"""Fig 12.3 -- CG migration and thrust-line offset vs propellant fraction. Data: analysis/ch12_mass_properties.py."""
import json, subprocess, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = VOL.parents[1]
for f in (REPO / "design/docs/assets/fonts").glob("Montserrat-*.ttf"): fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
J = VOL / "analysis/out/ch12_mass_properties.json"
subprocess.run([sys.executable, str(VOL / "analysis/ch12_mass_properties.py")], check=True, capture_output=True)
r = json.loads(J.read_text())
f = [m["fraction"] * 100 for m in r["migration"]]
y = [m["cg_mm"][1] for m in r["migration"]]; z = [m["cg_mm"][2] for m in r["migration"]]
off = [m["offset_mm"] for m in r["migration"]]
fig, ax = plt.subplots(figsize=(6.0, 3.4))
ax.plot(f, z, "-o", ms=3, color="#1f4e79", label="CG z (mm)")
ax.plot(f, y, "-s", ms=3, color="#c55a11", label="CG y (mm)")
ax.plot(f, off, "-^", ms=3, color="#2e7d32", label="offset from thrust line (mm)")
ax.axhline(0, color="#bdbdbd", lw=0.8)
ax.set_xlabel("propellant remaining (% of 0.400 kg)"); ax.set_ylabel("mm"); ax.legend(frameon=False, fontsize=8)
ax.grid(alpha=0.3)
fig.tight_layout(); out = VOL / "figures/out/fig_s1_12_3_cg_migration.png"; out.parent.mkdir(exist_ok=True, parents=True)
fig.savefig(out, dpi=200, facecolor="white"); print(out)
