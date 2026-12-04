#!/usr/bin/env python3
"""S5 Ch 4 check: solar and lunar inclination drift from the averaged tidal potential.

For a circular orbit, averaging the third-body tidal potential over the satellite
orbit gives <R> = mu_b a^2 / (4 d^3) (1 - 3 sin^2 beta_b), with sin beta_b = h_hat . s_hat.
Lagrange's equation for i (circular orbit, omega term absent) then gives
  di/dt = (3 mu_b / (2 n d^3 sin i)) sin(beta_b) d(sin beta_b)/dOmega.
This script averages that rate over the same 60 days as the Cowell run of
ch04_sso.py and over a whole year (Sun), and over the 60 days for the Moon, as the
independent route to the -0.05 deg/yr drift.
Run: python3 -I ch04_third_body_inclination.py   (writes ch04_third_body_inclination.json)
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


def rate(t, raan, i, n, body):
    if body == "sun":
        s = Fz.sun_vector_km(t); mu = Fz.MU_SUN
    else:
        s = Fz.moon_vector_km(t); mu = Fz.MU_MOON
    d = np.linalg.norm(s); sh = s / d
    h = np.array([math.sin(i) * math.sin(raan), -math.sin(i) * math.cos(raan), math.cos(i)])
    dh = np.array([math.sin(i) * math.cos(raan), math.sin(i) * math.sin(raan), 0.0])
    sb = h @ sh; dsb = dh @ sh
    return 3 * mu / (2 * n * d**3 * math.sin(i)) * sb * dsb      # rad/s


def main():
    cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg); tf = A.tle_fields(cfg)
    a = sat.a * sat.radiusearthkm
    n = math.sqrt(A.MU / a**3)
    i = math.radians(tf["inc_deg"]); W0 = math.radians(tf["raan_deg"]); Wd = sat.nodedot / 60
    out = {}
    for tag, body, days, step in (("sun_60d", "sun", 60, 0.25), ("sun_365d", "sun", 365.25, 0.25),
                                  ("moon_60d", "moon", 60, 0.05)):
        vals = []
        for k in np.arange(0, days, step):
            t = t0 + timedelta(days=float(k))
            vals.append(rate(t, W0 + Wd * k * 86400, i, n, body))
        out[f"di_dt_{tag}_deg_day"] = math.degrees(np.mean(vals)) * 86400
    out["di_dt_sun_moon_60d_deg_yr"] = (out["di_dt_sun_60d_deg_day"] + out["di_dt_moon_60d_deg_day"]) * 365.25
    out["di_dt_sun_365d_deg_yr"] = out["di_dt_sun_365d_deg_day"] * 365.25
    # mission estimate: annual Sun + 60-day Moon, and the LTAN error it builds in 1 and 2 years
    sso = json.loads((HERE / "ch04_sso.json").read_text())
    dWdi = sso["dnode_di_sgp4_deg_day_per_deg"]
    di = out["di_dt_sun_365d_deg_day"] + out["di_dt_moon_60d_deg_day"]
    out["di_dt_annual_estimate_deg_yr"] = di * 365.25
    for yrs in (1, 2):
        td = yrs * 365.25
        out[f"ltan_error_{yrs}yr_min_annual_estimate"] = 0.5 * dWdi * di * td**2 * 4.0
    # inclination bias that centres the drift on the SSO value over 2 years, and the
    # largest LTAN error that remains (at mid-mission)
    out["inclination_bias_deg"] = -di * 365.25
    out["ltan_error_max_with_bias_min"] = -0.5 * dWdi * di * 365.25**2 * 4.0
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch04_third_body_inclination.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
