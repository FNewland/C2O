"""Figure 19.2 — EOSAT-1's disposal (Chapter 19 §19.5, Table 19.3). Perigee during
the iodine arc campaign (about 460 arcs over about 30 days; 2026-12-04, was six burns) and residual lifetimes as printed in Table 19.3 and §19.5.1,
which quote subsystems/prop.yaml (decay method results: natural decay from 513 km
5.0 y mean / 14.2 y solar minimum; 513 x 390 km disposal orbit 1.5 y / 4.2 y;
F10.7 = 70 sustained upper bound 7.2 y). Limits: ISED five years; IADC 25 years."""
import numpy as np
from b2_common import *

NAME = "fig_b2_19_2_disposal"
proc_txt = (CFG / "procedures" / "nominal" / "eol_disposal.md").read_text(encoding="utf-8")
assert "~1.5 years (mean solar activity), ~4.2 years (solar minimum)" in proc_txt
assert "513 -> ~470 after 10 days -> ~430 after 20 -> 390 km" in proc_txt
DAYS = [0, 10, 20, 30.1]                            # NOM-014 Step 1 (daily plan); 30.1 days from the design note §5
PERIGEE = [513, 470, 430, 390]
APOGEE = 513
LIFE = {("Natural decay\nfrom 513 km", "mean"): 5.0, ("Natural decay\nfrom 513 km", "solar min."): 14.2,
        ("Disposal orbit\n513 × 390 km", "mean"): 1.5, ("Disposal orbit\n513 × 390 km", "solar min."): 4.2}
UPPER = 7.2

fig = plt.figure(figsize=(W, 2.85))
a1 = fig.add_axes([0.11, 0.22, 0.36, 0.66])
a1.plot(DAYS, PERIGEE, "-", color=BLUE, lw=1.6)
a1.plot(DAYS, PERIGEE, "o", color=BLUE, ms=3.5)
a1.axhline(APOGEE, color=GREY, lw=0.9, ls="--")
a1.text(30.0, APOGEE + 3, "apogee ≈ 513 km", fontsize=FS_SMALL, ha="right", va="bottom", color=GREY)
for b, p in zip(DAYS[1:], PERIGEE[1:]):
    a1.text(b + 0.6, p + 2, f"{p}", fontsize=FS_SMALL, ha="left", va="bottom", color=BLUE)
a1.set_xlim(-1, 33)
a1.set_ylim(380, 530)
a1.set_xticks([0, 10, 20, 30])
a1.set_xlabel("Day of the arc campaign", fontsize=FS_SMALL)
a1.set_ylabel("Perigee altitude (km)", fontsize=FS_SMALL)
a1.tick_params(labelsize=FS_SMALL)
a1.set_title("Perigee during the arcs", fontsize=FS_SMALL, loc="left")

a2 = fig.add_axes([0.60, 0.22, 0.38, 0.66])
cases = ["Natural decay\nfrom 513 km", "Disposal orbit\n513 × 390 km"]
xs = np.array([0, 1])
wbar = 0.34
for k, (act, col) in enumerate((("mean", BLUE), ("solar min.", ORANGE))):
    vals = [LIFE[(c, act)] for c in cases]
    bars = a2.bar(xs + (k - 0.5) * wbar, vals, wbar, color=col, label=act)
    for x, v in zip(xs + (k - 0.5) * wbar, vals):
        a2.text(x, v / 1.06, f"{v:.1f}", fontsize=FS_SMALL, ha="center", va="top", color="white",
                fontweight="bold")
a2.errorbar([1 + 0.5 * wbar], [LIFE[(cases[1], "solar min.")]], yerr=[[0], [UPPER - LIFE[(cases[1], "solar min.")]]],
            fmt="none", ecolor=INK, capsize=3, lw=0.9)
a2.set_yscale("log")
a2.set_ylim(0.8, 60)
a2.axhline(5, color=SEV_R_EDGE, lw=1.2)
a2.axhline(25, color=GREY, lw=1.0)
a2.text(-0.45, 5.4, "ISED 5 y", fontsize=FS_SMALL, ha="left", va="bottom", color=SEV_R_EDGE)
a2.text(-0.45, 27, "IADC 25 y", fontsize=FS_SMALL, ha="left", va="bottom", color=GREY)
a2.set_xticks(xs)
a2.set_xticklabels(cases, fontsize=FS_SMALL)
a2.set_xlim(-0.5, 1.65)
a2.set_yticks([1, 2, 5, 10, 20, 50])
a2.set_yticklabels(["1", "2", "5", "10", "20", "50"])
a2.tick_params(labelsize=FS_SMALL)
a2.set_ylabel("Residual lifetime (years)", fontsize=FS_SMALL)
a2.set_title("Residual lifetime", fontsize=FS_SMALL, loc="left")
a2.legend(fontsize=FS_SMALL, loc="upper right", bbox_to_anchor=(1.02, 1.02), handlelength=1.0, ncol=2,
          columnspacing=0.8)
a2.grid(axis="x", visible=False)
fig.text(0.02, 0.015, f"Whisker: F10.7 held at 70 for the whole decay gives {UPPER} years (an upper bound).",
         fontsize=FS_SMALL, ha="left",
         va="bottom", color=GREY, style="italic")
save(fig, NAME)
