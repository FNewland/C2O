#!/usr/bin/env python3
"""Fig 5.3 -- Euler and Johnson column curves for 7075-T7351 with the WE 5.3 rail points."""
import numpy as np
from _style_ch05_08 import plt, C, data, save

d = data("ch05_beams")["WE5.2"]
E, sy = 72e9, 435e6
lt = d["lambda_transition"]
lam = np.linspace(5, 260, 500)
eu = np.pi ** 2 * E / lam ** 2 / 1e6
jo = (sy - sy ** 2 / (4 * np.pi ** 2 * E) * lam ** 2) / 1e6
fig, ax = plt.subplots(figsize=(6.2, 3.6))
ax.plot(lam, np.minimum(eu, sy / 1e6), color=C["grey"], lw=0.8, ls=":", label="Euler (capped at yield)")
ax.plot(lam[lam <= lt], jo[lam <= lt], color=C["blue"], lw=1.8, label="Johnson parabola")
ax.plot(lam[lam >= lt], eu[lam >= lt], color=C["orange"], lw=1.8, label="Euler")
req = d["sigma_axial"] * 1.875 / 1e6
ax.axhline(req, color=C["red"], lw=1, ls="--")
ax.text(200, req + 6, f"required, 1.875 x limit = {req:.1f} MPa", color=C["red"], fontsize=7.5, ha="center")
for k, mk in (("rib_pitch_122mm", "o"), ("unbraced_366mm", "s")):
    c = d["columns"][k]
    ax.plot(c["slenderness"], c["sigma_cr"] / 1e6, mk, color=C["black"])
    ax.annotate(f"{'braced at ribs' if 'rib' in k else 'unbraced'}: {c['sigma_cr']/1e6:.0f} MPa",
                (c["slenderness"], c["sigma_cr"] / 1e6), xytext=(8, 10), textcoords="offset points", fontsize=7.5)
ax.axvline(lt, color=C["grey"], lw=0.6)
ax.text(lt + 2, 400, f"transition $L_e/r$ = {lt:.0f}", fontsize=7.5, color=C["grey"])
ax.set_xlabel("slenderness $L_e/r_{min}$"); ax.set_ylabel("critical stress (MPa)")
ax.set_ylim(0, 460); ax.legend(loc="upper right", fontsize=7.5)
save(fig, "fig_s1_05_3_column")
