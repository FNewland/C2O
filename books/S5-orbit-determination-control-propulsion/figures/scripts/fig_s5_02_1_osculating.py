#!/usr/bin/env python3
"""Figure 2.1: osculating semi-major axis and eccentricity of EOSAT-1 over one orbit
from SGP4, with the Kepler (TLE mean motion) and Brouwer (SGP4) mean values.
Data: analysis/ch02_osculating_series.npz and ch02_osculating_vs_mean.json
(run analysis/ch02_osculating_vs_mean.py first).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save, VOL
import json
import numpy as np


def main():
    apply_style()
    d = np.load(VOL / "analysis" / "ch02_osculating_series.npz")
    j = json.loads((VOL / "analysis" / "ch02_osculating_vs_mean.json").read_text())
    u = np.degrees(np.unwrap(d["u"]))
    u = u - 360.0 * np.round(u[0] / 360.0)      # start near 0 deg (ascending node)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
    a1.plot(u, d["a"], color=COLORS["accent"], label="osculating $a$ (SGP4)")
    a1.axhline(j["a_kepler_km"], color=COLORS["accent_2"], ls="--", lw=1.2,
               label=f"Kepler $a$ from $n$ = {j['a_kepler_km']:.1f} km")
    a1.axhline(j["a_brouwer_km"], color=COLORS["accent_3"], ls=":", lw=1.6,
               label=f"Brouwer mean $a$ = {j['a_brouwer_km']:.1f} km")
    a1.set_ylabel("Semi-major axis (km)"); a1.legend(fontsize=8, loc="lower right")
    a2.plot(u, d["e"] * 1e3, color=COLORS["accent"], label="osculating $e$ (SGP4)")
    a2.axhline(0.12, color=COLORS["accent_2"], ls="--", lw=1.2, label="TLE mean $e$ = 0.00012")
    a2.set_ylabel(r"Eccentricity ($\times 10^{-3}$)"); a2.set_xlabel("Argument of latitude from T-0 (deg)")
    a2.legend(fontsize=8, loc="upper right")
    a2.set_xticks(range(0, 361, 45))
    save(fig, "fig_s5_02_1_osculating")


if __name__ == "__main__":
    main()
