"""Fig 10.2 -- tangent-point locations of one day of EOSAT-1 occultations
(aft setting and fore rising, +-45 deg azimuth), from ch10_occultation_count.py.
Equirectangular latitude-longitude axes; no coastlines are drawn."""
from figstyle_ch09_12 import apply_style, save, load_json, C, GREY
import matplotlib.pyplot as plt

apply_style()
d = load_json("ch10_occultation_count.json")
fig, ax = plt.subplots(figsize=(7.0, 3.6))
for ev, col, lab in ((d["aft_events"], C[0], "aft antenna, setting"),
                     (d["fore_events"], C[1], "fore antenna, rising")):
    ax.scatter([e["lon"] for e in ev], [e["lat"] for e in ev], s=7, color=col,
               label=f"{lab} ({len(ev)})", lw=0)
ax.set_xlim(-180, 180); ax.set_ylim(-90, 90)
ax.set_xticks(range(-180, 181, 60)); ax.set_yticks(range(-90, 91, 30))
ax.set_xlabel("Longitude (deg)"); ax.set_ylabel("Latitude (deg)")
ax.grid(color="#e0e0e0", lw=0.5)
ax.legend(fontsize=7.5, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
save(fig, "fig_P2_10_2_occ_tracks")
