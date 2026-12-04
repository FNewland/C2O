#!/usr/bin/env python3
"""Figure 3.3: spacecraft gain of the switched two-patch pair (E2/E3) and the resulting
margin at Troll, 5 deg, for each rung, against the angle of the station direction from the
+Z body axis (the pattern model is symmetric about Z). Data: analysis/ch03_pattern_margin.py."""
import sys, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
def imp(n):
    s = importlib.util.spec_from_file_location(n, VOL / "analysis" / f"{n}.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
dl = imp("ch03_downlink_budget"); pm = imp("ch03_pattern_margin")
ttc, orbit, gs = dl.cfg()
h, re = float(orbit["altitude_km"]), float(orbit["earth_radius_km"])
tiers = {t["name"]: t for t in ttc["tm_rate_tiers"]}
th = np.linspace(0, 180, 1801)
g = pm.g_pair_switch_db(np.radians(th))
apply_style()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.0, 3.7))
a1.plot(th, pm.g_patch_db(np.radians(th)), color=COLORS["accent"], lw=1.0, ls="--", label="+Z patch alone")
a1.plot(th, pm.g_patch_db(np.radians(180 - th)), color=COLORS["accent_6"], lw=1.0, ls="--", label="−Z patch alone")
a1.plot(th, g, color=COLORS["ink"], lw=1.8, label="switched pair (best patch)")
a1.axhline(3.0, color=COLORS["accent_2"], lw=1.0)
a1.text(2, 3.4, "budget value 3.0 dBi", fontsize=7, color=COLORS["accent_2"])
a1.set_xlabel("Station direction from +Z body axis (°)"); a1.set_ylabel("Spacecraft gain (dBi)")
a1.set_xlim(0, 180); a1.set_ylim(-12, 8); a1.legend(fontsize=7, loc="lower left", bbox_to_anchor=(0.0, 0.2))
cols = {"SAFE": COLORS["accent_3"], "LOW": COLORS["accent"], "HIGH": COLORS["accent_2"]}
for t in ("SAFE", "LOW", "HIGH"):
    m0 = dl.downlink(ttc, h, re, 18.5, tiers[t], 5.0)["margin_db"]
    a2.plot(th, m0 + g - 3.0, color=cols[t], label=t)
a2.axhline(0, color=COLORS["ink"], lw=0.8)
a2.set_xlabel("Station direction from +Z body axis (°)"); a2.set_ylabel("Margin at Troll, 5° (dB)")
a2.set_xlim(0, 180); a2.set_ylim(-2, 56); a2.legend(fontsize=7, loc="upper center", ncol=3)
fig.tight_layout()
out = VOL / "figures" / "out" / "fig_s8_03_3_margin_sphere.png"
fig.savefig(out, dpi=200, bbox_inches="tight"); print("wrote", out)
