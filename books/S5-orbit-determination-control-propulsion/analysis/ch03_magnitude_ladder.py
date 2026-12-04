#!/usr/bin/env python3
"""S5 Ch 3 numbers: perturbing accelerations on EOSAT-1 (worked example 3.2).

Each term is evaluated over one orbit of the TLE (osculating states from SGP4 at
t0) and its maximum and RMS reported. Independent checks: closed-form
leading-order magnitudes (J2: 3/2 J2 mu/r^2 (R/r)^2 at the equator and 3 J2 ... at
the pole; third body: 2 mu_b r / d^3 tidal maximum; drag: rho v^2 / 2B; SRP:
P C_R A/m); the lunar series is compared with astropy's built-in ephemeris
(optional; skipped if astropy is absent).
Run: python3 -I ch03_magnitude_ladder.py   (writes ch03_magnitude_ladder.json)
"""
from __future__ import annotations

import json
import math
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
import ch03_forces as Fz  # noqa: E402


def main():
    cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg); tf = A.tle_fields(cfg)
    aocs = cfg["aocs"]
    m = cfg["prop"]["sc_dry_mass_kg"] + cfg["prop"]["propellant_mass_kg"]
    a_k = A.a_kepler(tf["n_rev_day"])
    T = 86400 / tf["n_rev_day"]
    terms = {k: [] for k in ("central", "J2", "J3", "J4", "sun", "moon", "srp")}
    for k in range(0, int(T), 20):
        t = t0 + timedelta(seconds=k)
        r, v = A.teme_state(sat, t)
        rn = np.linalg.norm(r)
        terms["central"].append(A.MU / rn**2)
        terms["J2"].append(np.linalg.norm(Fz.acc_zonal(r, True, False, False)))
        terms["J3"].append(np.linalg.norm(Fz.acc_zonal(r, False, True, False)))
        terms["J4"].append(np.linalg.norm(Fz.acc_zonal(r, False, False, True)))
        s = Fz.sun_vector_km(t); mo = Fz.moon_vector_km(t)
        terms["sun"].append(np.linalg.norm(Fz.acc_third(r, s, Fz.MU_SUN)))
        terms["moon"].append(np.linalg.norm(Fz.acc_third(r, mo, Fz.MU_MOON)))
        lit = not Fz.in_shadow_cyl(r, s / np.linalg.norm(s))
        p = Fz.P_SUN_1AU * (Fz.AU_KM / np.linalg.norm(s - r)) ** 2
        terms["srp"].append(p * 1.5 * 0.34 / m * 1e-3 if lit else 0.0)
    out = {"r_used_km": a_k, "mass_kg": m}
    for k, vals in terms.items():
        vals = np.array(vals) * 1e3      # m/s^2
        out[f"{k}_max_m_s2"] = float(vals.max()); out[f"{k}_rms_m_s2"] = float(np.sqrt((vals**2).mean()))
    # SRP inputs from aocs.yaml disturbances
    dist = aocs.get("disturbances", {})
    out["aocs_disturbances"] = {k: dist[k] for k in dist if not isinstance(dist[k], dict)} if dist else {}
    out["srp_pressure_1AU_N_m2"] = Fz.P_SUN_1AU
    out["srp_closed_m_s2"] = Fz.P_SUN_1AU * 1.5 * 0.34 / m
    # drag, design case and geometry-based B (NUMBERS consistency item 1)
    v = math.sqrt(A.MU / (A.RE + 513.0)) * 1e3
    out["drag_design_m_s2"] = 6.45e-13 * v**2 / (2 * 77.9)
    out["drag_geomB_m_s2"] = 6.45e-13 * v**2 / (2 * 21.0)
    # closed-form checks
    r = a_k
    out["J2_equator_closed_m_s2"] = 1.5 * A.J2 * A.MU / r**2 * (A.RE / r) ** 2 * 1e3
    out["J2_pole_closed_m_s2"] = 3.0 * A.J2 * A.MU / r**2 * (A.RE / r) ** 2 * 1e3
    ds = np.linalg.norm(Fz.sun_vector_km(t0)); dm = np.linalg.norm(Fz.moon_vector_km(t0))
    out["sun_tidal_max_closed_m_s2"] = 2 * Fz.MU_SUN * r / ds**3 * 1e3
    out["moon_tidal_max_closed_m_s2"] = 2 * Fz.MU_MOON * r / dm**3 * 1e3
    out["moon_distance_t0_km"] = dm
    out["ratio_J2_to_central"] = out["J2_max_m_s2"] / out["central_max_m_s2"]
    # Moon series vs astropy built-in ephemeris (optional)
    try:
        from astropy.time import Time
        from astropy.coordinates import get_body, solar_system_ephemeris
        from astropy import units as u
        errs = []
        with solar_system_ephemeris.set("builtin"):
            for d in range(0, 30, 3):
                t = t0 + timedelta(days=d)
                mb = get_body("moon", Time(t)).cartesian.xyz.to(u.km).value   # GCRS
                ms = Fz.moon_vector_km(t)
                ang = math.degrees(math.acos(np.dot(mb, ms) / np.linalg.norm(mb) / np.linalg.norm(ms)))
                errs.append((ang, abs(np.linalg.norm(mb) - np.linalg.norm(ms))))
        errs = np.array(errs)
        out["moon_series_vs_astropy_max_angle_deg"] = float(errs[:, 0].max())
        out["moon_series_vs_astropy_max_range_km"] = float(errs[:, 1].max())
        out["moon_check_note"] = ("astropy GCRS vs series in equator-of-date: the angle includes "
                                  "~0.37 deg of precession since J2000")
    except ImportError:
        out["moon_check_note"] = "astropy not installed; check skipped"
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch03_magnitude_ladder.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
