#!/usr/bin/env python3
"""Figure 3.1 -- paraxial two-group model of an image-space telecentric EOSAT-1 lens.

Marginal (on-axis) and chief/marginal (full field) rays from the ray-transfer-matrix
model in analysis/ch03_first_order.json ("layout"). Thin lenses drawn as lines.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402

L = json.load(open(VOL / "analysis" / "ch03_first_order.json"))["layout"]
f1, f2, d, s, bfd = L["f1"], L["f2"], L["d"], L["stop_from_L1"], L["bfd"]
D = 84.5 / 2.8
half = math.atan(22.528 / 84.5)


def trace(y0, u0):
    """Return z, y samples through L1 (z=0), stop, L2 (z=d), image (z=d+bfd); y0,u0 just before L1."""
    zs = [-40.0, 0.0]
    ys = [y0 - 40.0 * u0, y0]
    u = u0 - y0 / f1
    y = y0
    for z_next in (s, d):
        y = y + u * (z_next - zs[-1])
        zs.append(z_next)
        ys.append(y)
    u = u - y / f2
    y = y + u * bfd
    zs.append(d + bfd)
    ys.append(y)
    return zs, ys


fig, ax = plt.subplots(figsize=(9.5, 4.6))
ep = L["ep_from_L1"]
for frac, col, lw in ((1, cp.COLORS["accent"], 1.3), (-1, cp.COLORS["accent"], 1.3)):
    z, y = trace(frac * D / 2, 0.0)
    ax.plot(z, y, color=col, lw=lw)
tu = math.tan(half)
for frac, ls in ((0, "-"), (1, "--"), (-1, "--")):
    y0 = -tu * ep + frac * D / 2
    z, y = trace(y0, tu)
    ax.plot(z, y, color=cp.COLORS["accent_2"], lw=1.6 if frac == 0 else 1.0, ls=ls)
for zl, ca, name in ((0, L["ca_L1"], f"group 1, f = {f1:.0f} mm"), (d, L["ca_L2"], f"group 2, f = {f2:.0f} mm")):
    ax.annotate("", xy=(zl, ca / 2), xytext=(zl, -ca / 2), arrowprops=dict(arrowstyle="<->", color=cp.COLORS["ink"], lw=1.6))
    ax.text(zl, ca / 2 + 2.5, f"{name}\nclear aperture {ca:.1f} mm", ha="center", fontsize=8)
st = L["stop_diam"]
ax.plot([s, s], [st / 2, st / 2 + 8], color=cp.COLORS["ink"], lw=3)
ax.plot([s, s], [-st / 2, -st / 2 - 8], color=cp.COLORS["ink"], lw=3)
ax.text(s, -st / 2 - 12, f"stop Ø {st:.1f} mm", ha="center", fontsize=8)
ax.plot([d + bfd] * 2, [-22.528, 22.528], color=cp.COLORS["accent_3"], lw=3)
ax.text(d + bfd + 2, 0, "detector line\n45.06 mm", fontsize=8, va="center", color=cp.COLORS["accent_3"])
ax.axhline(0, color=cp.COLORS["grey_light"], lw=0.7)
ax.text(ep, -20, f"entrance pupil\n(virtual, Ø {D:.1f} mm)", ha="center", fontsize=7.5, color=cp.COLORS["grey"])
ax.plot([ep, ep], [-D / 2, D / 2], color=cp.COLORS["grey"], lw=1, ls=":")
ax.set_xlabel("Axial position from group 1 (mm)")
ax.set_ylabel("Height (mm)")
ax.set_xlim(-40, d + bfd + 25)
ax.set_ylim(-42, 45)
ax.text(-38, 40, f"EFL {L['efl']:.1f} mm, F/2.8, track {L['track']:.1f} mm, BFD {bfd:.2f} mm,\nchief ray parallel to the axis at the image (telecentric)",
        fontsize=8)
cp.save(fig, "fig_P1_03_1_paraxial_layout", VOL / "figures" / "out")
