#!/usr/bin/env python3
"""Figure 3.2: downlink margin against elevation for each rung at the five EOSAT-1 stations
(scalar 3.0 dBi), and the HIGH rung at Troll with the E2 pattern for a nadir-pointed pass.
Data: analysis/ch03_downlink_budget.py and ch03_pattern_margin.py functions."""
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
el = np.arange(5.0, 90.01, 0.25)
apply_style()
fig, ax = plt.subplots(figsize=(8.0, 4.4))
cols = {"SAFE": COLORS["accent_3"], "LOW": COLORS["accent"], "HIGH": COLORS["accent_2"]}
for t in ("SAFE", "LOW", "HIGH"):
    gts = [s["g_t_db"] for s in gs]
    lo = [dl.downlink(ttc, h, re, min(gts), tiers[t], e)["margin_db"] for e in el]
    hi = [dl.downlink(ttc, h, re, max(gts), tiers[t], e)["margin_db"] for e in el]
    ax.fill_between(el, lo, hi, color=cols[t], alpha=0.25, lw=0)
    ax.plot(el, lo, color=cols[t], lw=1.6, label=f"{t}: Troll (lowest G/T) to Inuvik (highest)")
    ax.plot(el, hi, color=cols[t], lw=0.8)
mp = [dl.downlink(ttc, h, re, 18.5, tiers["HIGH"], e,
                  sc_gain=float(pm.g_patch_db(np.radians(dl.nadir_angle_deg(e, h, re)))))["margin_db"] for e in el]
ax.plot(el, mp, color=COLORS["ink"], ls="--", lw=1.4, label="HIGH, Troll, E2 patch pattern (nadir-pointed)")
ax.axvline(10, color=COLORS["grey"], lw=0.8, ls=":")
ax.text(10.5, 3, "HIGH ground rule 10°", fontsize=7, color=COLORS["grey"])
ax.set_xlabel("Elevation at the station (°)"); ax.set_ylabel("Margin over required Eb/N0 (dB)")
ax.set_xlim(5, 90); ax.set_ylim(0, 72)
ax.legend(fontsize=7, loc="lower right")
fig.tight_layout()
out = VOL / "figures" / "out" / "fig_s8_03_2_margin_elevation.png"
fig.savefig(out, dpi=200, bbox_inches="tight"); print("wrote", out)
