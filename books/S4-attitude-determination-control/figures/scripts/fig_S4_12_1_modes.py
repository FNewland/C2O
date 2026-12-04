"""Fig 12.1: EOSAT-1 AOCS mode graph. Transition labels T1-T14 refer to Table 12.2."""
import yaml
from _s4style import plt, save, C, REPO
from matplotlib.patches import FancyBboxPatch
cfg = yaml.safe_load(open(REPO / "sim/configs/eosat1/subsystems/aocs.yaml", encoding="utf-8"))
md = cfg["control"]["modes"]
pos = {"OFF": (0.0, 8.0), "SAFE_BOOT": (3.5, 8.0), "DETUMBLE": (7.0, 8.0), "COARSE_SUN": (11.0, 8.0),
       "INERTIAL": (4.0, 4.5), "NOMINAL": (9.0, 4.5), "FINE_POINT": (14.0, 4.5), "ECLIPSE": (14.0, 8.0),
       "SLEW": (5.5, 1.0), "DESAT": (11.5, 1.0)}
W, H = 2.6, 1.1
fig, ax = plt.subplots(figsize=(10.0, 6.0)); ax.set_axis_off(); ax.set_xlim(-1.6, 15.6); ax.set_ylim(-0.6, 9.0)
for n, (x, y) in pos.items():
    col = C["band_2"] if n in ("DETUMBLE", "COARSE_SUN", "SAFE_BOOT", "OFF") else C["band"]
    ax.add_patch(FancyBboxPatch((x - W / 2, y - H / 2), W, H, boxstyle="round,pad=0.05", fc=col, ec=C["ink"]))
    ax.text(x, y + 0.15, n, ha="center", va="center", fontsize=8.5, weight="bold")
    ax.text(x, y - 0.25, f"{md.get(n, {}).get('power_w'):g} W", ha="center", va="center", fontsize=7.5, color=C["grey"])
def edge(a, b):
    import math
    (x0, y0), (x1, y1) = pos[a], pos[b]
    dx, dy = x1 - x0, y1 - y0
    s = min((W / 2 + 0.12) / abs(dx) if dx else 1e9, (H / 2 + 0.12) / abs(dy) if dy else 1e9)
    return (x0 + dx * s, y0 + dy * s), (x1 - dx * s, y1 - dy * s)
def arr(a, b, lab, off=0.18, col=C["ink"], ls="-"):
    (xa, ya), (xb, yb) = edge(a, b)
    import math
    dx, dy = xb - xa, yb - ya; L = math.hypot(dx, dy); nx, ny = -dy / L * off, dx / L * off
    ax.annotate("", (xb + nx, yb + ny), (xa + nx, ya + ny), arrowprops=dict(arrowstyle="->", lw=1.1, color=col, ls=ls))
    ax.text((xa + xb) / 2 + 2.4 * nx, (ya + yb) / 2 + 2.4 * ny, lab, fontsize=8, ha="center", va="center", color=col,
            bbox=dict(fc="white", ec="none", pad=0.5))
arr("OFF", "SAFE_BOOT", "T1"); arr("SAFE_BOOT", "DETUMBLE", "T2"); arr("DETUMBLE", "COARSE_SUN", "T3")
arr("COARSE_SUN", "NOMINAL", "T4"); arr("NOMINAL", "COARSE_SUN", "T5", col=C["accent_2"])
arr("NOMINAL", "FINE_POINT", "T6"); arr("FINE_POINT", "NOMINAL", "T7")
arr("NOMINAL", "ECLIPSE", "T8"); arr("ECLIPSE", "NOMINAL", "T9"); arr("FINE_POINT", "ECLIPSE", "T8", off=0.0)
arr("NOMINAL", "SLEW", "T10"); arr("SLEW", "NOMINAL", "T11")
arr("NOMINAL", "DESAT", "T12"); arr("DESAT", "NOMINAL", "T13")
arr("NOMINAL", "INERTIAL", "T10"); arr("INERTIAL", "NOMINAL", "T11")
arr("NOMINAL", "DETUMBLE", "T14", col=C["accent_4"], ls="--", off=0.0)
ax.text(-1.4, -0.45, "Orange: start-up and safe chain.  T5: FDIR safe_mode_aocs from any operational mode.  "
        "T14: |ω| > 2 °/s from any wheel mode.", fontsize=7.5, color=C["grey"])
save(fig, "fig_S4_12_1_modes")
