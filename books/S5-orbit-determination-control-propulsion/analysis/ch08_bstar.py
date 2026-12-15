#!/usr/bin/env python3
"""S5 Ch 8 -- what EOSAT-1's TLE says about drag, against the configuration's ballistic coefficient.

S1  Decode the drag-related TLE fields of orbit.yaml: ndot/2 (rev/day^2) and B* (1/earth radii).
S2  Ballistic coefficient implied by B*: C_D A / m = 2 B* / rho0 with rho0 = 0.15696615 kg/m^2/ER
    (SGP4 reference density, [VALLADO-2006] code), so B = m/(C_D A) = rho0 / (2 B*).
S3  Decay of the SGP4 mean semi-major axis (sgp4 attribute am, earth radii) over 30 days with the
    TLE as given: da/dt in m/day. Also the decay implied by the ndot/2 field:
    da/dt = -(2/3) a (ndot / n) with ndot = 2 x (ndot/2).
S4  The configuration's decay at the design density: da/dt = -rho sqrt(mu a)/B = -37.49 m/day
    (ch05_density_error_alongtrack.py E1).
S5  B* that makes SGP4 decay at 37.49 m/day at epoch (SGP4 decay is linear in B* for small B*:
    checked by running the scaled value).
S6  Along-track difference after 1, 3, 7 days between SGP4 with the configured TLE and SGP4 with the
    S5 B*: the size of the inconsistency in the simulator's predictions.

Run: python3 -I ch08_bstar.py
"""
from __future__ import annotations

import math
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
from sgp4.api import Satrec, WGS72

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch07_odlib as O  # noqa: E402

RHO0 = 0.15696615      # kg/m^2/ER
M_WET = 12.378   # prop.yaml since 2026-12-04 (12.0 kg dry allocation + 0.378 kg iodine)


def make(sat0, bstar):
    s = Satrec()
    s.sgp4init(WGS72, "i", sat0.satnum, sat0.jdsatepoch - 2433281.5 + sat0.jdsatepochF, bstar,
               sat0.ndot, sat0.nddot, sat0.ecco, sat0.argpo, sat0.inclo, sat0.mo, sat0.no_kozai, sat0.nodeo)
    return s


def decay_m_day(sat, days=30):
    am = []
    for d in range(days + 1):
        O.sgp4_state(sat, O.T0 + timedelta(days=d))
        am.append(sat.am * 6378.135e3)
    return np.polyfit(np.arange(days + 1), am, 1)[0]


def main():
    l1, l2, _ = O.load_tle()
    sat = Satrec.twoline2rv(l1, l2)
    ndot2 = float(l1[33:43])
    print(f"S1 TLE line 1: ndot/2 = {ndot2:.8f} rev/day^2, B* = {sat.bstar:.3e} 1/ER")
    cda_m = 2 * sat.bstar / RHO0
    print(f"S2 C_D A/m = {cda_m:.3e} m^2/kg -> B = {1/cda_m:.0f} kg/m^2 (configuration 77.9); "
          f"drag area at C_D 2.2 and {M_WET} kg = {cda_m*M_WET/2.2*1e4:.1f} cm^2")
    r = decay_m_day(sat)
    a_km = 6871.93
    n = 15.24
    r_ndot = -(2 / 3) * a_km * 1e3 * (2 * ndot2 / n)
    print(f"S3 SGP4 mean-a decay with the TLE as given: {r:.3f} m/day; implied by ndot/2: {r_ndot:.3f} m/day")
    target = -37.49
    print(f"S4 configuration decay at the design density: {target:.2f} m/day (ratio to SGP4 {target/r:.0f})")
    b_eq = sat.bstar * target / r
    r_chk = decay_m_day(make(sat, b_eq))
    print(f"S5 equivalent B* = {b_eq:.4e} 1/ER; SGP4 decay with it {r_chk:.2f} m/day; implied B from it "
          f"{RHO0/(2*b_eq):.1f} kg/m^2")
    s2 = make(sat, b_eq)
    for d in (1, 3, 7):
        t = O.T0 + timedelta(days=d)
        r1, v1 = O.sgp4_state(sat, t)
        r2, _ = O.sgp4_state(s2, t)
        C = O.ric_matrix(r1, v1)
        print(f"S6 day {d}: SGP4(configured TLE) - SGP4(equivalent B*) RIC = {np.round(C @ (r1 - r2) / 1e3, 3)} km")


if __name__ == "__main__":
    main()
