#!/usr/bin/env python3
"""Fig 12.2 -- EOSAT-1 CG (wet, dry) inside the CDS 6U CG box (Y-Z and X-Y views). Data: analysis/ch12_mass_properties.py."""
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
if not J.exists(): subprocess.run([sys.executable, str(VOL / "analysis/ch12_mass_properties.py")], check=True)
r = json.loads(J.read_text())
wet, dry = r["cg_wet_mm"], r["cg_dry_mm"]
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.6), gridspec_kw={"width_ratios": [1.6, 1]})
ax = axs[0]
ax.add_patch(plt.Rectangle((-113, -183), 226, 366, fill=False, ec="#6e6e6e", lw=1))
ax.add_patch(plt.Rectangle((-45, -70), 90, 140, fc="#e8eef5", ec="#1f4e79", lw=1.2))
ax.plot(*wet[1:], "o", color="#1f4e79", label="CG wet (12.40 kg)")
ax.plot(*dry[1:], "s", color="#c55a11", label="CG dry (12.00 kg)")
ax.plot(0, 0, "+", color="#1f1f1f", ms=10)
ax.text(0, 74, "CDS 6U box ±45 × ±70 mm", ha="center", fontsize=8, color="#1f4e79")
ax.text(-108, 168, "body outline 226 × 366 mm", fontsize=7, color="#6e6e6e")
ax.set_xlabel("Y (mm)"); ax.set_ylabel("Z (mm)"); ax.set_aspect("equal"); ax.legend(loc="lower center", fontsize=7, frameon=False)
ax.set_xlim(-125, 125); ax.set_ylim(-195, 195)
ax = axs[1]
ax.add_patch(plt.Rectangle((-20, -45), 40, 90, fc="#e8eef5", ec="#1f4e79", lw=1.2))
ax.add_patch(plt.Rectangle((-50, -113), 100, 226, fill=False, ec="#6e6e6e", lw=1))
ax.plot(wet[0], wet[1], "o", color="#1f4e79"); ax.plot(dry[0], dry[1], "s", color="#c55a11")
ax.plot(0, 0, "+", color="#1f1f1f", ms=10)
ax.text(0, 50, "±20 × ±45 mm", ha="center", fontsize=8, color="#1f4e79")
ax.set_xlabel("X (mm)"); ax.set_ylabel("Y (mm)"); ax.set_aspect("equal"); ax.set_xlim(-60, 60); ax.set_ylim(-125, 125)
fig.tight_layout()
out = VOL / "figures/out/fig_s1_12_2_cg_box.png"; out.parent.mkdir(exist_ok=True, parents=True)
fig.savefig(out, dpi=200, facecolor="white"); print(out)
