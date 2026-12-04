"""Figure 2.4: position and depth of the |B| minimum at 513 km from IGRF-14, 1900-2030,
from analysis/ch02_igrf_track.out.json. Coastlines: Natural Earth 110 m."""
import json
import matplotlib.pyplot as plt
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS, coastlines

apply_style()
R = json.loads((ANALYSIS / "ch02_igrf_track.out.json").read_text())
d = R["saa_drift"]
fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 3.2), gridspec_kw={"width_ratios": [1.5, 1]})
coastlines(a)
a.plot([x["lon"] for x in d], [x["lat"] for x in d], "-o", color=C["orange"], ms=3)
for x in d:
    if x["year"] in (1900, 1950, 2000, 2030):
        a.annotate(str(x["year"]), (x["lon"], x["lat"]), xytext=(0, 6), textcoords="offset points",
                   fontsize=7, ha="center")
a.set_xlim(-90, 0); a.set_ylim(-45, 5); a.set_aspect("equal")
a.set_xlabel("Longitude (°)"); a.set_ylabel("Latitude (°)")
b.plot([x["year"] for x in d], [x["B_uT"] for x in d], "-o", color=C["blue"], ms=3)
b.set_xlabel("Year"); b.set_ylabel("Minimum |B| at 513 km (µT)")
save(fig, "fig_d3_02_4_saa_drift")
