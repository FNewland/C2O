"""Fig 1.2 -- EOSAT-1/AIS accommodation sketch from geometry.yaml plus the E2 monopoles.
Two orthographic views: from +Y (X-Z plane) and from +X (Y-Z plane). To scale."""
import math

import matplotlib.pyplot as plt
import numpy as np
import yaml
from matplotlib.patches import Polygon, Rectangle

import p2style as S

S.apply()
geom = yaml.safe_load(open(S.REPO / "sim/configs/eosat1/geometry.yaml", encoding="utf-8"))
X, Y, Z = geom["bus"]["size_m"]
L = 299792458.0 / 161.975e6 / 4
MONO = {"VHF monopole X (E2)": (np.array([0.05, 0.0, -0.15]), np.array([1.0, 0, 0])),
        "VHF monopole Z (E2)": (np.array([-0.04, 0.09, 0.183]), np.array([0, 0, 1.0]))}
fig, axs = plt.subplots(1, 2, figsize=(8.2, 4.6), gridspec_kw={"width_ratios": [1.0, 1.25]})


def cone(ax, p, b, half, length, i, j, color, label=None):
    b = np.array(b, float) / np.linalg.norm(b)
    # perpendicular in the view plane
    d = np.array([b[i], b[j]]); n = np.array([-d[1], d[0]])
    if np.linalg.norm(d) < 1e-6:
        return
    d /= np.linalg.norm(d); n /= np.linalg.norm(n)
    t = math.tan(math.radians(half))
    p2 = np.array([p[i], p[j]])
    tip1 = p2 + length * (d + t * n); tip2 = p2 + length * (d - t * n)
    ax.add_patch(Polygon([p2, tip1, tip2], closed=True, fc=color, ec=color, alpha=0.18, lw=0.6, label=label))


for ax, (i, j, view) in zip(axs, ((0, 2, "View from +Y (X-Z plane)"), (1, 2, "View from +X (Y-Z plane)"))):
    w = (X, Y)[0 if i == 0 else 1]
    ax.add_patch(Rectangle((-w / 2, -Z / 2), w, Z, fc="#f2f2f2", ec=S.COL["ink"], lw=1.0))
    if i == 1:   # wings deployed along +-Y, 2 panels x 0.209 m, 0.342 m along Z
        for s in (1, -1):
            ax.add_patch(Rectangle((s * Y / 2 if s > 0 else -Y / 2 - 0.418, -0.171), 0.418, 0.342,
                                   fc=S.COL["band"], ec=S.COL["blue"], lw=0.8))
        ax.text(Y / 2 + 0.21, -0.2, "solar wing +Y", ha="center", va="top", fontsize=7.5, color=S.COL["blue"])
        ax.text(-Y / 2 - 0.21, -0.2, "solar wing -Y", ha="center", va="top", fontsize=7.5, color=S.COL["blue"])
    # imager FOV
    pl = geom["payload"]
    cone(ax, pl["position_m"], pl["boresight"], pl["fov_deg"] / 2, 0.30, i, j, S.COL["green"])
    # star trackers
    for st in geom["star_trackers"]:
        cone(ax, st["position_m"], st["boresight"], st["fov_deg"] / 2, 0.55, i, j, S.COL["orange"])
        cone(ax, st["position_m"], st["boresight"], geom["star_tracker_earth_exclusion_deg"], 0.55, i, j, S.COL["gold"])
    # S-band patches and UHF dipole
    for a in geom["antennas"]:
        p = a["position_m"]
        if a["kind"] == "patch":
            ax.plot([p[i] - 0.025, p[i] + 0.025], [p[j], p[j]], color=S.COL["purple"], lw=4, solid_capstyle="butt")
        else:
            b = a["boresight"]
            ax.plot([p[i], p[i] + a["length_m"] * b[i]], [p[j], p[j] + a["length_m"] * b[j]],
                    color=S.COL["teal"], lw=2)
    for name, (r, u) in MONO.items():
        ax.plot([r[i], r[i] + L * u[i]], [r[j], r[j] + L * u[j]], color=S.COL["blue"], lw=2.2)
        ax.plot(r[i], r[j], "o", color=S.COL["blue"], ms=3)
    ax.set_aspect("equal")
    ax.set_title(view)
    ax.set_xlabel(("X" if i == 0 else "Y") + " body (m)")
    ax.set_ylabel("Z body (m), +Z zenith")
    ax.grid(False)

axs[0].set_xlim(-0.33, 0.58); axs[0].set_ylim(-0.50, 0.72)
axs[1].set_xlim(-0.72, 0.72); axs[1].set_ylim(-0.50, 0.72)
axs[0].annotate("VHF monopole X\n(0.463 m, along +X)", xy=(0.35, -0.15), xytext=(0.18, -0.42),
                fontsize=7.5, color=S.COL["blue"], arrowprops=dict(arrowstyle="-", color=S.COL["blue"], lw=0.6))
axs[0].annotate("VHF monopole Z\n(along +Z)", xy=(-0.04, 0.5), xytext=(-0.31, 0.62),
                fontsize=7.5, color=S.COL["blue"], arrowprops=dict(arrowstyle="-", color=S.COL["blue"], lw=0.6))
axs[0].annotate("UHF beacon dipole\n(437.5 MHz)", xy=(-0.16, 0.15), xytext=(-0.32, 0.30),
                fontsize=7.5, color=S.COL["teal"], arrowprops=dict(arrowstyle="-", color=S.COL["teal"], lw=0.6))
axs[0].annotate("imager FOV", xy=(0.0, -0.38), xytext=(-0.30, -0.45), fontsize=7.5, color=S.COL["green"],
                arrowprops=dict(arrowstyle="-", color=S.COL["green"], lw=0.6))
axs[1].text(0.0, 0.69, "star-tracker FOV (orange)\nand 25° baffle cone (gold)", ha="center", va="top",
            fontsize=7.5, color=S.COL["orange"])
axs[1].annotate("S-band patch (purple)", xy=(0.0, -0.186), xytext=(0.23, -0.44), fontsize=7.5,
                color=S.COL["purple"], arrowprops=dict(arrowstyle="-", color=S.COL["purple"], lw=0.6))
S.save(fig, "fig_P2_1_2_accommodation")
