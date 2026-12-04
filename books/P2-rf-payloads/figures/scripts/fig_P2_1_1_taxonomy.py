"""Fig 1.1 -- taxonomy of RF payloads: class, what is measured, small-satellite examples.
Schematic; examples from SOURCES.md rows (PRANAJAYA2009, NARHEIM2011, ERIKSEN2019,
ALMINDE2014, DELOVSKI2014, ANTHES2008, BLACKWELL2018, REISING2019, RUF2016, EOP-ICEYE)."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

import p2style as S

S.apply()
fig, ax = plt.subplots(figsize=(8.6, 4.9))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.6); ax.axis("off")

cols = [
    ("Receiver of\nopportunity", S.COL["blue"],
     "Someone else's signal:\ncontent, frequency,\ntime or angle of\narrival, path delay",
     "AIS: NTS, AISSat-1,\nNorSat-1/2\nADS-B: PROBA-V,\nGOMX-1\nGNSS-RO: COSMIC"),
    ("Passive\nradiometer", S.COL["green"],
     "Thermal emission:\nbrightness\ntemperature\nin a band",
     "TROPICS\n(90-206 GHz)\nTEMPEST-D\n(87-181 GHz)"),
    ("Bistatic radar", S.COL["orange"],
     "Someone else's signal\nafter reflection:\ndelay-Doppler map,\nreflectivity",
     "GNSS-R: CYGNSS"),
    ("Monostatic radar", S.COL["purple"],
     "Own pulse, own echo:\nbackscatter, range,\nphase (SAR, altimeter,\nscatterometer)",
     "SAR: ICEYE\n(X-band, ~85 kg)"),
]
x0, w, gap = 0.15, 2.3, 0.18
for i, (name, c, obs, ex) in enumerate(cols):
    x = x0 + i * (w + gap)
    ax.add_patch(FancyBboxPatch((x, 5.2), w, 1.15, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=c, ec="none"))
    ax.text(x + w / 2, 5.775, name, ha="center", va="center", color="white", fontsize=10, weight="semibold")
    ax.add_patch(FancyBboxPatch((x, 2.75), w, 2.25, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc="white", ec=c, lw=1.2))
    ax.text(x + 0.12, 4.85, "Measures", fontsize=8, color=c, weight="semibold", va="top")
    ax.text(x + 0.12, 4.55, obs, fontsize=8.0, va="top", color=S.COL["ink"], linespacing=1.3)
    ax.add_patch(FancyBboxPatch((x, 0.35), w, 2.2, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=S.COL["band"], ec="none"))
    ax.text(x + 0.12, 2.4, "Examples", fontsize=8, color=c, weight="semibold", va="top")
    ax.text(x + 0.12, 2.1, ex, fontsize=8.0, va="top", color=S.COL["ink"], linespacing=1.3)

ax.annotate("", xy=(7.41, 0.12), xytext=(0.15, 0.12),
            arrowprops=dict(arrowstyle="-", color=S.COL["grey"], lw=1))
ax.text(3.78, -0.08, "listen only: no transmit licence for the payload", ha="center", fontsize=8, color=S.COL["grey"])
ax.annotate("", xy=(9.89, 0.12), xytext=(7.59, 0.12),
            arrowprops=dict(arrowstyle="-", color=S.COL["grey"], lw=1))
ax.text(8.74, -0.08, "transmits: frequency assignment", ha="center", fontsize=8, color=S.COL["grey"])
S.save(fig, "fig_P2_1_1_taxonomy")
