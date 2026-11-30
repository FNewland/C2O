"""Figure 2.3 — One day of EOSAT-1 contacts and eclipses (Chapter 2 §2.10).
Computed with the repository's own propagator (smo_common OrbitPropagator,
orbit.yaml TLE and stations, 5 deg masks), 24 h from t0, 10 s step — the same
method as NUMBER_LOG.md (Contacts). Eclipse = the propagator's umbra flag."""
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, Normalize
from b2_common import *

NAME = "fig_b2_02_3_contact_day"
HOURS = 24
p, t0, orbit = propagator()
wins = p.contact_windows(duration_s=HOURS * 3600, step_s=10)
period_min = 1440.0 / float(orbit["tle_line2"][52:63])

# eclipse intervals (minutes from t0)
ecl, prev, st = [], False, 0
for k in range(0, HOURS * 3600 + 10, 10):
    e = p.propagate_to(t0 + timedelta(seconds=k)).in_eclipse
    if e and not prev:
        st = k
    if prev and not e:
        ecl.append((st / 60, k / 60))
    prev = e
p.reset(t0)

def m(s):
    return (iso(s) - t0).total_seconds() / 60

# merged contact intervals -> gaps
iv = sorted((m(w["aos"]), m(w["los"])) for w in wins)
merged = []
for a, b in iv:
    if merged and a <= merged[-1][1]:
        merged[-1][1] = max(merged[-1][1], b)
    else:
        merged.append([a, b])
gaps = [(merged[i + 1][0] - merged[i][1], merged[i][1], merged[i + 1][0]) for i in range(len(merged) - 1)]
gmax = max(gaps)

order = ["Svalbard", "Inuvik", "Iqaluit", "Troll", "O'Higgins"]
counts = {s: sum(1 for w in wins if w["gs_name"] == s) for s in order}
cmap = LinearSegmentedColormap.from_list("el", ["#c9d8ea", BLUE, "#0b2540"])
norm = Normalize(5, 90)

fig = plt.figure(figsize=(W, 4.1))
ax = fig.add_axes([0.20, 0.50, 0.70, 0.43])
lanes = order + ["Eclipse"]
for i, s in enumerate(order):
    y = len(lanes) - 1 - i
    for w in wins:
        if w["gs_name"] != s:
            continue
        a, b = m(w["aos"]), m(w["los"])
        ax.add_patch(Rectangle((a / 60, y - 0.34), (b - a) / 60, 0.68,
                               facecolor=cmap(norm(w["max_elevation_deg"])), edgecolor="none", zorder=3))
for a, b in ecl:
    ax.add_patch(Rectangle((a / 60, -0.34), (b - a) / 60, 0.68, facecolor=INK, edgecolor="none", zorder=3))
k = 0
while k * period_min <= HOURS * 60:
    ax.axvline(k * period_min / 60, color=GREY_L, lw=0.5, zorder=1)
    k += 1
ax.set_xlim(0, HOURS)
ax.set_ylim(-0.6, len(lanes) - 0.4)
ax.set_yticks(range(len(lanes)))
ax.set_yticklabels(["Eclipse"] + [f"{s} ({counts[s]})" for s in order[::-1]], fontsize=FS)
ax.set_xticks(range(0, HOURS + 1, 3))
ax.tick_params(axis="x", labelsize=FS)
ax.set_xlabel("Hours from epoch (20 Aug 2026 12:00 UTC);\nvertical gridlines one orbit (94.5 min) apart", fontsize=FS_SMALL)
ax.grid(False)
ax.spines["left"].set_visible(False)
ax.tick_params(axis="y", length=0)
# longest gap
g, ga, gb = gmax
ax.annotate("", xy=(gb / 60, 5.62), xytext=(ga / 60, 5.62), annotation_clip=False,
            arrowprops=dict(arrowstyle="<|-|>", color=ORANGE, lw=1.0, mutation_scale=6, shrinkA=0, shrinkB=0))
w48 = propagator()[0].contact_windows(duration_s=48 * 3600, step_s=10)
# same gap definition as scripts/number_log.py (consecutive windows by AOS)
g48 = max((iso(y["aos"]) - iso(x["los"])).total_seconds() / 60 for x, y in zip(w48, w48[1:]))
ax.text((ga + gb) / 120 - 3.2, 5.70, f"longest gap of the day {g:.1f} min ({g48:.0f} min over 48 h)", fontsize=FS_SMALL, color=ORANGE, ha="center",
        va="bottom", clip_on=False)
best = max(wins, key=lambda w: w["max_elevation_deg"])
bx = m(best["aos"]) / 60
# colour bar
cax = fig.add_axes([0.925, 0.56, 0.018, 0.30])
cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax)
cb.set_ticks([5, 30, 60, 90])
cb.ax.tick_params(labelsize=FS_SMALL, length=2)
cb.outline.set_linewidth(0.5)
fig.text(0.94, 0.885, "max\nelev. (°)", fontsize=FS_SMALL, ha="center", va="bottom")

# ---------------------------------------------------------------- inset: one high pass
p2, _, _ = propagator(stations=[best["gs_name"]])
a_dt, b_dt = iso(best["aos"]), iso(best["los"])
ts = np.arange(-60, (b_dt - a_dt).total_seconds() + 61, 5)
el = [p2.station_geometry_at(a_dt + timedelta(seconds=float(t)), best["gs_name"])["elevation_deg"] for t in ts]
ax2 = fig.add_axes([0.20, 0.115, 0.70, 0.175])
ax2.plot(ts / 60, el, color=BLUE, lw=1.4)
ax2.axhline(5, color=GREY, lw=0.8, ls="--")
ax2.text(ts[-1] / 60, 7, "5° mask", fontsize=FS_SMALL, color=GREY, ha="right", va="bottom")
it = int(np.argmax(el))
tca = ts[it] / 60
dur = (b_dt - a_dt).total_seconds() / 60
for x, t in ((0, "AOS"), (tca, "TCA"), (dur, "LOS")):
    ax2.axvline(x, color=ORANGE, lw=0.8, ls=":")
    ax2.text(x + (-0.08 if t == "LOS" else 0.08), 98, t, fontsize=FS_SMALL, color=ORANGE,
             ha="right" if t == "LOS" else "left", va="top")
ax2.set_xlim(ts[0] / 60, ts[-1] / 60)
ax2.set_ylim(0, 100)
ax2.set_yticks([0, 30, 60, 90])
ax2.tick_params(labelsize=FS_SMALL)
ax2.set_ylabel("Elevation (°)", fontsize=FS_SMALL)
hh = a_dt.strftime("%H:%M")
ax2.set_xlabel("Minutes from AOS", fontsize=FS_SMALL)
fig.text(0.02, 0.315, f"Highest pass of the day (outlined above): {best['gs_name']}, AOS {hh} UTC, "
         f"{dur:.1f} min, max elevation {best['max_elevation_deg']:.0f}°", fontsize=FS_SMALL, ha="left",
         va="bottom")
yb_ = len(lanes) - 1 - order.index(best["gs_name"])
ax.add_patch(Rectangle((bx - 0.12, yb_ - 0.46), 0.24 + dur / 60, 0.92, facecolor="none", edgecolor=ORANGE,
                       lw=1.0, zorder=4))

save(fig, NAME)
