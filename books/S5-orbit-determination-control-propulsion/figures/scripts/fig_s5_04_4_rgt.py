#!/usr/bin/env python3
"""Figure 4.4: repeat-ground-track solutions near EOSAT-1: repeat cycle D (days) against
the semi-major-axis change from the present orbit, coloured by equatorial grid spacing,
with the delta-v of the change on the top axis. Data: analysis/ch04_rgt_search.json.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save, VOL
import json


def main():
    apply_style()
    j = json.loads((VOL / "analysis" / "ch04_rgt_search.json").read_text())
    c = j["candidates"]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    sc = ax.scatter([x["da_km"] for x in c], [x["D"] for x in c], c=[x["grid_spacing_km"] for x in c],
                    cmap="viridis_r", s=60, zorder=3)
    for x in c:
        ax.annotate(f"{x['R']}/{x['D']}", (x["da_km"], x["D"]), xytext=(5, 3), textcoords="offset points", fontsize=7.5)
    ax.axvline(0, color=COLORS["grey"], lw=0.8)
    ax.text(0.1, 29.5, "present orbit", fontsize=8, color=COLORS["grey"])
    ax.set_xlabel("Change in semi-major axis (km)"); ax.set_ylabel("Repeat cycle D (days)")
    cb = fig.colorbar(sc, ax=ax); cb.set_label("Equatorial grid spacing (km)")
    k = 2 * 6871.93 / 7616.05   # km per (m/s)
    top = ax.secondary_xaxis("top", functions=(lambda da: da / k, lambda dv: dv * k))
    top.set_xlabel("Δv for the change (m/s; negative = retrograde burns)")
    save(fig, "fig_s5_04_4_rgt")


if __name__ == "__main__":
    main()
