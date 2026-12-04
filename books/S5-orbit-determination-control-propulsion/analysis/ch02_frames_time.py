#!/usr/bin/env python3
"""S5 Ch 2 numbers: EOSAT-1 state at T-0 in TEME, ITRF and geodetic form; time scales.

Worked example 2.1. SGP4 (WGS-72, as the simulator) gives r, v in TEME at
t0 = 2026-08-20T12:00:00Z; TEME -> pseudo-Earth-fixed by the IAU-82 GMST (UT1 =
UTC, polar motion neglected); WGS-84 geodetic latitude/longitude/height; then the
same point in the simulator's convention (WGS-84 flattening on a 6371 km equatorial
radius) and on a true 6371 km sphere. Classical and equinoctial elements of the
osculating state. Time scales at t0 from the IERS leap-second table (TAI-UTC = 37 s
since 2017-01-01, Bulletin C 72): TAI, TT, GPS time, GPS week and seconds of week.
Independent check: astropy (if installed) TEME -> ITRS with its own IERS handling.
Run: python3 -I ch02_frames_time.py   (writes ch02_frames_time.json)
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402

TAI_UTC = 37.0           # s, IERS Bulletin C 72 (July 2026): no leap second since 2017-01-01
TT_TAI = 32.184          # s, definition
GPS_TAI = -19.0          # s, GPS time = TAI - 19 s (fixed at the GPS epoch 1980-01-06)


def main():
    cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg)
    r, v = A.teme_state(sat, t0)
    re, ve = A.teme_to_ecef(r, v, t0)
    lat, lon, h = A.ecef_to_geodetic(re)
    lat_s, lon_s, h_s = A.ecef_to_sim_lla(re)
    lat_c, lon_c, h_c = A.ecef_to_spherical(re)
    jd, fr = A.jd_of(t0)
    c = A.rv2coe(r, v); q = A.rv2equinoctial(r, v)
    out = {
        "t0_utc": t0.isoformat(), "jd_utc": jd + fr, "mjd_utc": jd + fr - 2400000.5,
        "gmst82_deg": math.degrees(A.gmst82(jd + fr)),
        "r_teme_km": r.tolist(), "v_teme_km_s": v.tolist(), "r_norm_km": float(np.linalg.norm(r)),
        "v_norm_km_s": float(np.linalg.norm(v)),
        "r_ecef_km": re.tolist(), "v_ecef_km_s": ve.tolist(), "v_ecef_norm_km_s": float(np.linalg.norm(ve)),
        "geodetic_lat_deg": math.degrees(lat), "lon_deg": math.degrees(lon), "h_wgs84_km": h,
        "sim_lat_deg": math.degrees(lat_s), "h_sim_convention_km": h_s,
        "geocentric_lat_deg": math.degrees(lat_c), "h_sphere6371_km": h_c,
        "osc_a_km": c["a"], "osc_e": c["e"], "osc_i_deg": math.degrees(c["i"]),
        "osc_raan_deg": math.degrees(c["raan"]), "osc_argp_deg": math.degrees(c["argp"]),
        "osc_u_deg": math.degrees(c["u"]), "osc_M_deg": math.degrees(c["M"]),
        "equinoctial": {k: float(v_) for k, v_ in q.items()},
    }
    out["lat_geodetic_minus_geocentric_deg"] = out["geodetic_lat_deg"] - out["geocentric_lat_deg"]
    # time scales
    tai = t0 + timedelta(seconds=TAI_UTC)
    tt = tai + timedelta(seconds=TT_TAI)
    gps = tai + timedelta(seconds=GPS_TAI)
    g0 = datetime(1980, 1, 6, tzinfo=timezone.utc)
    sec = (gps - g0).total_seconds()
    out.update({"tai": tai.isoformat(), "tt": tt.isoformat(), "gps_time": gps.isoformat(),
                "gps_minus_utc_s": TAI_UTC + GPS_TAI, "tt_minus_utc_s": TAI_UTC + TT_TAI,
                "gps_week": int(sec // 604800), "gps_week_mod1024": int(sec // 604800) % 1024,
                "gps_seconds_of_week": sec % 604800})
    # position error from neglecting the 18 s GPS-UTC offset (along-track)
    out["alongtrack_error_18s_km"] = 18 * float(np.linalg.norm(v))
    out["time_error_for_20m_ms"] = 20.0 / (float(np.linalg.norm(v)) * 1e3) * 1e3   # X3 definitive accuracy
    out["clock_drift_12ppm_s_per_day"] = 12e-6 * 86400
    out["alongtrack_from_drift_1day_km"] = 12e-6 * 86400 * float(np.linalg.norm(v))
    out["ground_rotation_error_1s_equator_m"] = A.OMEGA_E * A.RE * 1e3
    # astropy cross-check
    try:
        from astropy.utils import iers
        iers.conf.auto_download = False
        from astropy.time import Time
        from astropy.coordinates import TEME, ITRS, CartesianRepresentation, CartesianDifferential
        from astropy import units as u
        import warnings
        warnings.simplefilter("ignore")
        tm = Time(t0)
        teme = TEME(CartesianRepresentation(r * u.km, differentials=CartesianDifferential(v * u.km / u.s)),
                    obstime=tm)
        itrs = teme.transform_to(ITRS(obstime=tm))
        ra = itrs.cartesian.xyz.to(u.km).value
        out["astropy_itrs_km"] = ra.tolist()
        out["astropy_minus_ours_m"] = float(np.linalg.norm(ra - re) * 1e3)
        loc = itrs.earth_location
        out["astropy_geodetic_lat_deg"] = float(loc.lat.deg); out["astropy_h_km"] = float(loc.height.to(u.km).value)
        from astropy.coordinates import GCRS
        ex = TEME(CartesianRepresentation(np.array([7000.0, 0, 0]) * u.km), obstime=tm).transform_to(GCRS(obstime=tm))
        xg = ex.cartesian.xyz.to(u.km).value
        out["teme_x_vs_gcrs_angle_deg"] = float(np.degrees(np.arccos(xg[0] / np.linalg.norm(xg))))
        out["astropy_note"] = "astropy applies polar motion and UT1-UTC (predicted); ours neglects both"
    except ImportError:
        out["astropy_note"] = "astropy not installed; check skipped"
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch02_frames_time.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
