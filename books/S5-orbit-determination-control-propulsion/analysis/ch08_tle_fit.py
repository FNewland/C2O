#!/usr/bin/env python3
"""S5 Ch 8 -- the simulator's post-burn TLE re-fit (OrbitPropagator.apply_delta_v, _fit_satrec).

F1  Apply 0.85 m/s prograde (planning/activity_types.yaml orbit_manoeuvre default) at t0 + 6 h through the
    simulator's own apply_delta_v: fit residual (guard 1 m), semi-major axis before/after, delta a, and the
    new TLE. Check: delta a against 2 a dv / v (Gauss, tangential, circular) with the WGS-72 mu.
F2  Accuracy of the fitted TLE: SGP4 of the new elset against a numerical (J2-J4) propagation of the
    exact post-burn state, at +1 orbit, +6 h, +24 h (RIC). Reference: the same comparison for the
    original TLE and an unburned numerical propagation (the SGP4 theory error on its own).
F3  Cost of not re-fitting: along-track offset at +24 h between the old and the new elset; compared
    with the linear rule 3 pi (da/a) a per orbit.
F4  Single-point fit and B*: the new elset inherits B* = 1.0e-5 from the old one (_satrec_from_params).

Run: python3 -I ch08_tle_fit.py
"""
from __future__ import annotations

import math
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
from sgp4.api import Satrec

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-common" / "src"))
import ch07_odlib as O  # noqa: E402
from smo_common.orbit.propagator import OrbitPropagator  # noqa: E402

DV = 0.85
TB = timedelta(hours=6)


def main():
    l1, l2, orbit = O.load_tle()
    prop = OrbitPropagator(l1, l2, [], orbit["earth_radius_km"])
    prop.reset(O.T0)
    old = Satrec.twoline2rv(l1, l2)
    tb = O.T0 + TB
    rb, vb = O.sgp4_state(old, tb)
    dv_eci = vb / np.linalg.norm(vb) * DV
    res = prop.apply_delta_v(dv_eci / 1e3, tb)
    el = prop.get_elset()
    print(f"F1 fit residual {res['fit_residual_m']*1e3:.3f} mm, {res['fit_residual_mm_s']:.4f} mm/s; a before "
          f"{res['a_before_km']:.4f} km, after {res['a_after_km']:.4f} km, da {res['da_km']*1e3:.1f} m")
    a = res["a_before_km"] * 1e3
    mu72 = 398600.8e9
    print(f"F1 check 2 a dv / v (circular, WGS-72 mu): {2*a*DV/math.sqrt(mu72/a):.1f} m")
    print(f"F1 new TLE:\n    {el['tle_line1']}\n    {el['tle_line2']}")
    new = Satrec.twoline2rv(el["tle_line1"], el["tle_line2"])
    # F2: fitted TLE vs numerical from exact post-burn state
    rb2, vb2 = O.sgp4_state(new, tb)
    for label, sat, y0 in (("new elset vs numerical post-burn", new, np.concatenate([rb, vb + dv_eci])),
                           ("old elset vs numerical unburned", old, np.concatenate([rb, vb]))):
        for dt in (5669.3, 6 * 3600.0, 86400.0):
            Xn = O.propagate(y0, np.array([0.0, dt]), drag=False)[-1]
            rs, vs = O.sgp4_state(sat, tb + timedelta(seconds=dt))
            C = O.ric_matrix(rs, vs)
            print(f"F2 {label}: +{dt/3600:.2f} h RIC {np.round(C @ (rs - Xn[:3]), 1)} m")
    # F3: not re-fitting
    t = tb + timedelta(days=1)
    r_o, v_o = O.sgp4_state(old, t)
    r_n, v_n = O.sgp4_state(new, t)
    C = O.ric_matrix(r_n, v_n)
    d = C @ (r_o - r_n)
    da = res["da_km"] * 1e3
    rule = 3 * math.pi * da * 86400 / 5669.3
    print(f"F3 old minus new elset at +24 h: RIC {np.round(d/1e3, 3)} km; linear rule 3 pi da x orbits = {rule/1e3:.2f} km; "
          f"time offset {abs(d[1])/7605.4:.1f} s")
    print(f"F4 B* old {old.bstar:.2e}, new {new.bstar:.2e}; epoch of new elset {new.jdsatepoch + new.jdsatepochF:.5f} "
          f"(burn at JD {2461273.0 + 0.25:.5f})")


if __name__ == "__main__":
    main()
