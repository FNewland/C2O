"""Figure 3.3 — The EOSAT-1 clock offset over time (schematic) (Chapter 3 §3.6).
Drift 12 ppm (subsystems/obdh.yaml clock_drift_ppm_nominal), i.e. about 1 s/day;
NOM-008 thresholds 1 s (correct) and 10 s (anomaly) (§3.6.4, clock_sync.md);
reboot restarts the clock at its epoch, 1 Jan 2000 (§3.6.5). The sequence of
events (which day the clock is set, when GPS is lost, when the reboot happens)
is illustrative."""
import numpy as np
from b2_common import *

NAME = "fig_b2_03_3_clock_offset"
obdh = load_yaml("subsystems/obdh.yaml")
ppm = float(obdh["clock_drift_ppm_nominal"])
rate = ppm * 1e-6 * 86400.0          # s/day
orbit = load_yaml("orbit.yaml")
t0 = iso(orbit["t0_epoch"].replace("Z", "+00:00"))
years_back = (t0 - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / (365.25 * 86400)

# schematic event sequence (days)
T_SET1, T_GPS, T_LOSS, T_BOOT, T_SYNC, T_END = 1.0, 1.55, 2.05, 2.45, 2.62, 3.0
segs = []        # (t0, t1, offset at t0, slope, kind)
segs.append((0.0, T_SET1, 0.0, rate, "GROUND"))
segs.append((T_SET1, T_GPS, 0.0, rate, "GROUND"))
segs.append((T_GPS, T_LOSS, 0.0, 0.0, "GPS"))
segs.append((T_LOSS, T_BOOT, 0.0, rate, "HOLDOVER"))
segs.append((T_SYNC, T_END, 0.0, rate, "GROUND"))

fig = plt.figure(figsize=(W, 3.45))
ax = fig.add_axes([0.13, 0.36, 0.84, 0.55])
axb = fig.add_axes([0.13, 0.17, 0.84, 0.11])
cols = {"GROUND": BLUE, "GPS": GREEN, "HOLDOVER": ORANGE}
for a, b, o, s, k in segs:
    t = np.linspace(a, b, 50)
    ax.plot(t, o + s * (t - a), color=cols[k], lw=1.8, solid_capstyle="butt")
# steps back to zero
for tt in (T_SET1, T_GPS):
    top = rate * (tt - (0.0 if tt == T_SET1 else T_SET1))
    ax.plot([tt, tt], [top, 0], color=INK, lw=0.9, ls=":")
ax.axhspan(1.0, 1.6, color=SEV_Y, alpha=0.6, lw=0)
ax.axhline(1.0, color=GOLD, lw=0.9)
ax.text(0.03, 1.06, "1 s: correct with TC[9,128]", fontsize=FS_SMALL, color=INK, va="bottom")
ax.text(0.03, 1.55, "10 s and above: anomaly (off scale)", fontsize=FS_SMALL, color=SEV_R_EDGE,
        va="top")
ax.set_xlim(0, T_END)
ax.set_ylim(-0.25, 1.6)
ax.set_xticks([0, 1, 2, 3])
ax.set_xticklabels([])
ax.set_ylabel("On-board time − UTC (s)", fontsize=FS_SMALL)
ax.tick_params(labelsize=FS_SMALL)
ax.spines["bottom"].set_visible(False)
ax.tick_params(axis="x", length=0)
# annotations
ax.text(0.50, rate * 0.5 + 0.12, f"drift {ppm:.0f} ppm\n≈ {rate:.1f} s/day", fontsize=FS_SMALL,
        color=BLUE, ha="center", va="bottom")
ax.text(T_SET1 + 0.03, 0.78, "NOM-008:\nTC[9,128]", fontsize=FS_SMALL, ha="left", va="center")
ax.text(T_GPS + 0.03, 0.36, "GPS sync", fontsize=FS_SMALL, ha="left", va="bottom", color=GREEN)
ax.text((T_GPS + T_LOSS) / 2, 0.06, "GPS-disciplined", fontsize=FS_SMALL, ha="center", va="bottom",
        color=GREEN)
ax.text(T_LOSS + 0.02, 0.45, "fix lost:\nHOLDOVER", fontsize=FS_SMALL, ha="left", va="bottom",
        color=ORANGE)
ax.text(T_BOOT - 0.01, 0.72, "reboot", fontsize=FS_SMALL, ha="right", va="bottom", color=SEV_R_EDGE)
ax.plot([T_BOOT, T_BOOT], [rate * (T_BOOT - T_LOSS), -0.25], color=SEV_R_EDGE, lw=1.0, ls="--")
ax.text(T_SYNC + 0.02, 0.30, "LEOP-006 /\nNOM-008\nresync", fontsize=FS_SMALL, ha="left",
        va="bottom")
ax.plot([T_SYNC, T_SYNC], [-0.25, 0], color=INK, lw=0.9, ls=":")
# lower panel: the reset to the epoch
axb.plot([T_BOOT, T_SYNC], [0, 0], color=SEV_R_EDGE, lw=1.8)
axb.plot([T_BOOT, T_BOOT], [0, 1.0], color=SEV_R_EDGE, lw=1.0, ls="--")
axb.plot([T_SYNC, T_SYNC], [0, 1.0], color=INK, lw=0.9, ls=":")
axb.set_xlim(0, T_END)
axb.set_ylim(-0.6, 1.0)
axb.set_yticks([0])
axb.set_yticklabels([f"−{years_back:.1f} years"])
axb.tick_params(labelsize=FS_SMALL)
axb.spines["top"].set_visible(False)
axb.text(T_BOOT - 0.05, 0.0, "after the reboot the clock restarts at its\nepoch (J2000); time reference NONE",
         fontsize=FS_SMALL, color=SEV_R_EDGE, va="center", ha="right")
axb.set_xticks([0, 1, 2, 3])
axb.set_xlabel("Days (UTC)", fontsize=FS_SMALL)
axb.grid(False)
# axis-break marks
for a_ in (ax, axb):
    pass
fig.text(0.13, 0.325, "//", fontsize=FS_SMALL, ha="center", va="center", color=INK)
fig.text(0.01, 0.015, "Schematic: the timing of events is illustrative", fontsize=FS_SMALL, ha="left",
         va="bottom", style="italic", color=GREY)
# legend
from matplotlib.lines import Line2D
hs = [Line2D([], [], color=cols[k], lw=1.8) for k in ("GROUND", "GPS", "HOLDOVER")]
ax.legend(hs, ["time reference GROUND", "GPS", "HOLDOVER"], fontsize=FS_SMALL, loc="lower right",
          bbox_to_anchor=(1.0, 1.0), ncol=3, frameon=False, handlelength=1.5, columnspacing=1.0)
save(fig, NAME)
