#!/usr/bin/env python3
"""Fig 8.3 -- single-pass Doppler positioning: Monte Carlo solutions and the CRLB 1-sigma and 3-sigma
ellipses (data: ch08_geoloc.py, ch08_doppler_mc.npy)."""
import json
import math
import numpy as np
import p2style as S
import matplotlib.pyplot as plt

S.apply()
g = S.load_module("ch08_geoloc")
err = np.load(S.ANALYSIS / "ch08_doppler_mc.npy")
cov = g.cov_km
ev, V = np.linalg.eigh(cov)
th = np.linspace(0, 2 * np.pi, 361)
fig, ax = plt.subplots(figsize=(5.2, 4.8))
ax.plot(err[:, 1], err[:, 0], ".", ms=3, color=S.COL["blue"], alpha=0.6, label="Monte Carlo solutions (300)")
for k, ls in ((1, "-"), (3, "--")):
    pts = (V @ np.diag(k * np.sqrt(ev)) @ np.stack([np.cos(th), np.sin(th)]))
    ax.plot(pts[1], pts[0], color=S.COL["orange"], ls=ls, label=f"CRLB {k}σ ellipse")
ax.set_xlabel("East error (km)"); ax.set_ylabel("North error (km)")
ax.set_aspect("equal"); ax.legend(fontsize=7.5, loc="upper left")
lim = 3.5 * math.sqrt(ev.max())
ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
fig.tight_layout()
S.save(fig, "fig_P2_8_3_crlb")
