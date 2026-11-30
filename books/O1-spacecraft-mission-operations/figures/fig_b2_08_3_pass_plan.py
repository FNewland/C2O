"""Figure 8.3 — Pass-plan timeline for a high EOSAT-1 pass over Svalbard (Chapter 8
§8.4.2). The pass is real: the Svalbard pass of about 9 min reaching about 41 deg,
AOS 20 Aug 2026 21:49:30 UTC, from the repository propagator (orbit.yaml TLE,
5 deg mask, 10 s step). Dump activity 360 s centred on mid-pass, starting 3 min
before it (planning/standard_plans.yaml, activity_types.yaml data_dump: the 330 s
window at HIGH plus set-up and restoration); HK collection 60 s
(housekeeping_collection). Placement of start-up and schedule check inside the
remaining time is illustrative."""
import numpy as np
from b2_common import *

NAME = "fig_b2_08_3_pass_plan"
acts = {a["name"]: a for a in load_yaml("planning/activity_types.yaml")["activity_types"]}
DUMP_S = acts["data_dump"]["duration_s"]
HK_S = acts["housekeeping_collection"]["duration_s"]
gate = next(t for t in load_yaml("subsystems/ttc.yaml")["tm_rate_tiers"] if t["name"] == "HIGH")["min_elevation_deg"]
p, t0, _ = propagator(stations=["Svalbard"])
wins = p.contact_windows(duration_s=24 * 3600, step_s=10)
ps = min((w for w in wins if 8.5 * 60 <= w["duration_s"] <= 9.5 * 60), key=lambda w: abs(w["max_elevation_deg"] - 40))
aos, los = iso(ps["aos"]), iso(ps["los"])
dur = (los - aos).total_seconds()
ts = np.arange(-30, dur + 31, 5.0)
el = np.array([p.station_geometry_at(aos + timedelta(seconds=float(t)), "Svalbard")["elevation_deg"] for t in ts])
mid = dur / 2
d0, d1 = mid - 180, mid - 180 + DUMP_S
above = ts[el >= gate]
fig = plt.figure(figsize=(W, 3.70))
a1 = fig.add_axes([0.33, 0.60, 0.64, 0.34])
a1.plot(ts / 60, el, color=BLUE, lw=1.5)
a1.axhline(5, color=GREY, lw=0.8, ls="--")
a1.axhline(gate, color=GREEN, lw=0.9, ls="--")
_sp = a1.axvspan(above[0] / 60, above[-1] / 60, color="#e6f2e6", lw=0, zorder=0)
_sp._no_contain = True
a1.text(ts[0] / 60 + 0.08, 44, f"- - {gate:.0f}° HIGH-rate gate", fontsize=FS_SMALL, ha="left", va="top",
        color=GREEN)
a1.text(ts[0] / 60 + 0.08, 37, "- - 5° mask", fontsize=FS_SMALL, ha="left", va="top", color=GREY)
a1.set_xlim(ts[0] / 60, ts[-1] / 60)
a1.set_ylim(0, 48)
a1.set_ylabel("Elevation (°)", fontsize=FS_SMALL)
a1.tick_params(labelsize=FS_SMALL)
a1.set_xticklabels([])
a1.text(mid / 60, ps["max_elevation_deg"] + 1.5, f"TCA, {ps['max_elevation_deg']:.0f}°", fontsize=FS_SMALL,
        ha="center", va="bottom")
fig.text(0.02, 0.965, f"Svalbard, AOS {aos:%d %b %Y %H:%M:%S} UTC, {dur / 60:.1f} min; "
         f"{(above[-1] - above[0]) / 60:.1f} min above {gate:.0f}°", fontsize=FS_SMALL, ha="left", va="center")
a2 = fig.add_axes([0.33, 0.13, 0.64, 0.43])
a2.set_xlim(ts[0] / 60, ts[-1] / 60)
rows = [("Station lock", [(0, 0.25, GREY, "")]),
        ("NOM-001 start-up, GO poll", [(0.25, d0 / 60, BLUE, "")]),
        (f"NOM-009 HK ({HK_S} s)", [(d0 / 60 - HK_S / 60, d0 / 60, GREY, "")]),
        (f"NOM-003 dump ({DUMP_S} s)", [(d0 / 60, d0 / 60 + 0.25, ORANGE, ""), (d0 / 60 + 0.25, d1 / 60 - 0.25,
                     GREEN, "one product at HIGH"), (d1 / 60 - 0.25, d1 / 60, ORANGE, "")]),
        ("Schedule check", [(d1 / 60, dur / 60 - 0.2, PURPLE, "")])]
for i, (nm, bars) in enumerate(rows):
    y = len(rows) - 1 - i
    for b0, b1, col, txt in bars:
        r_ = Rectangle((b0, y + 0.18), b1 - b0, 0.64, facecolor=col, edgecolor="white", lw=0.5)
        a2.add_patch(r_)
        if txt:
            a2.text((b0 + b1) / 2, y + 0.5, txt, fontsize=FS_SMALL, ha="center", va="center", color="white")
a2.set_yticks([i + 0.5 for i in range(len(rows))])
a2.set_yticklabels([r[0] for r in rows][::-1])
a2.tick_params(labelsize=FS_SMALL)
a2.tick_params(axis="y", length=0)
a2.set_ylim(0, len(rows))
for x in (0, dur / 60):
    a1.axvline(x, color=INK, lw=0.7, ls=":")
    a2.axvline(x, color=INK, lw=0.7, ls=":")
a1.text(0.05, 1.0, "AOS", fontsize=FS_SMALL, ha="left", va="bottom")
a1.text(dur / 60 + 0.05, 1.0, "LOS", fontsize=FS_SMALL, ha="left", va="bottom")
a2.set_xlabel("Minutes from AOS; orange: tier to HIGH, then back to LOW", fontsize=FS_SMALL)
a2.grid(False)
save(fig, NAME)
