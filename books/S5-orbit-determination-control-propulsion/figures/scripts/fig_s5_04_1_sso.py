#!/usr/bin/env python3
"""Figure 4.1: Sun-synchronous inclination against altitude (J2 condition, a = R_E + h,
circular), with EOSAT-1 (513 km convention, Kepler a from the TLE, and the 97.39 deg
ruling) and Sentinel-2 (786 km, 98.62 deg, S2-MISSION) marked. Data: c2o_core.orbit
.sso_inclination; values from analysis/ch04_sso.json.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save, VOL
import json, math
import numpy as np
import ch02_astro as A
from c2o_core import orbit as CO


def main():
    apply_style()
    j = json.loads((VOL / "analysis" / "ch04_sso.json").read_text())
    h = np.arange(200, 1201, 10.0)
    inc = [math.degrees(CO.sso_inclination((A.RE + x) * 1e3)) for x in h]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(h, inc, color=COLORS["accent"], label="J$_2$ condition, circular, $a = R_E + h$")
    a_k = A.a_kepler(15.24) - A.RE
    ax.plot(513, j["i_sso_J2_h513_RE_deg"], "s", color=COLORS["accent_2"], label="EOSAT-1, $h$ = 513 km convention")
    ax.plot(a_k, j["i_sso_J2_kepler_a_deg"], "o", color=COLORS["accent_3"], label="EOSAT-1, Kepler $a$ from TLE")
    ax.plot(a_k, 97.39, "*", ms=12, color=COLORS["ink"], label="EOSAT-1 ruling 97.39° (SGP4, J$_2$+J$_4$)")
    ax.plot(786, 98.62, "D", color=COLORS["accent_4"], label="Sentinel-2 (published)")
    ax.set_xlabel("Altitude above equatorial radius (km)"); ax.set_ylabel("Inclination (deg)")
    ax.legend(fontsize=8, loc="upper left")
    ins = ax.inset_axes([0.6, 0.1, 0.36, 0.36])
    ins.plot(h, inc, color=COLORS["accent"])
    ins.plot(513, j["i_sso_J2_h513_RE_deg"], "s", color=COLORS["accent_2"])
    ins.plot(a_k, j["i_sso_J2_kepler_a_deg"], "o", color=COLORS["accent_3"])
    ins.plot(a_k, 97.39, "*", ms=10, color=COLORS["ink"])
    ins.set_xlim(480, 525); ins.set_ylim(97.33, 97.47); ins.tick_params(labelsize=7)
    save(fig, "fig_s5_04_1_sso")


if __name__ == "__main__":
    main()
