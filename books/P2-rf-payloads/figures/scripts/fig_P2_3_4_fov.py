"""Fig 3.4 -- angle from each EOSAT-1 sensor boresight to points along the zenith (+Z)
monopole, for the E2 layout and for the same root with a 12 deg tilt toward +Y,
against the star-tracker half-FOV (6 deg) and baffle exclusion cone (25 deg).
Data: geometry.yaml, analysis/ch03_fov_clearance.py."""
import math

import matplotlib.pyplot as plt
import numpy as np

import p2style as S

S.apply()
fc = S.load_module("ch03_fov_clearance")
s = np.linspace(0, fc.L, 400)
fig, ax = plt.subplots(figsize=(7.0, 3.9))
root = fc.E2["mono_z"][0]
for tilt, ls in ((0.0, "-"), (12.0, "--")):
    u = fc.unit([0, math.sin(math.radians(tilt)), math.cos(math.radians(tilt))])
    for sid, c in (("st1", S.COL["blue"]), ("st2", S.COL["green"])):
        pos, bs, half = fc.SENSORS[sid]
        v = root + s[:, None] * u - pos
        ang = np.degrees(np.arccos(np.clip((v @ bs) / np.linalg.norm(v, axis=1), -1, 1)))
        ax.plot(s, ang, color=c, ls=ls, label=f"{sid}, {'E2 vertical' if tilt == 0 else 'tilted 12° to +Y'}")
ax.axhspan(0, 6, color=S.COL["orange"], alpha=0.25)
ax.text(0.01, 2.2, "star-tracker field of view (half-angle 6°)", fontsize=7.6, color=S.COL["orange"])
ax.axhline(25, color=S.COL["gold"], lw=1.2)
ax.text(0.01, 26.0, "baffle exclusion cone, 25°", fontsize=7.6, color=S.COL["gold"])
ax.set_xlabel("Distance along the zenith monopole from its root (m)")
ax.set_ylabel("Angle from tracker boresight (deg)")
ax.set_xlim(0, 0.47); ax.set_ylim(0, 95)
ax.legend(fontsize=7.4, loc="upper right")
S.save(fig, "fig_P2_3_4_fov")
