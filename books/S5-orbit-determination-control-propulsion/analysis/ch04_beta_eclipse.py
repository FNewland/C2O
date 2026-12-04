#!/usr/bin/env python3
"""S5 Ch 4 numbers: beta angle and eclipse over a year for LTAN 10:00 (example 4.3).

Uses tools/c2o_core (orbit.beta_series_for with the SGP4 secular node rate,
eclipse_duration cylindrical and conical) on the EOSAT-1 TLE, with r = a from the
TLE mean motion. Checks: O1 NUMBER_LOG (sim/tools/power_budget.py, SGP4 and conical
shadow): beta -31.2 to -20.8 deg, eclipse 33.2-35.2 min; c2o_core's numerical
eclipse fraction (independent 3-D sampling) at the two extreme betas.
Also: beta range for an LTAN 20 min earlier (the 2-year third-body drift case of
ch04_sso.py) and for LTAN 10:30; beta* (no-eclipse limit) at this altitude.
Run: python3 -I ch04_beta_eclipse.py   (writes ch04_beta_eclipse.json, ..._series.npz)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
from c2o_core import eosat1, orbit as CO  # noqa: E402


def main():
    cfg = eosat1.load()
    ob = cfg.orbit
    a = A.a_kepler(ob.mean_motion_rev_day)
    alt_m = (a - A.RE) * 1e3
    out = {"a_km": a, "ltan_epoch_h": CO.ltan_from_raan(ob.raan_rad, ob.epoch)}
    days, beta = CO.beta_series_for(ob, days=365.0, step_days=0.25)
    bdeg = np.degrees(beta)
    out["beta_min_deg"] = float(bdeg.min()); out["beta_max_deg"] = float(bdeg.max())
    out["beta_min_day"] = float(days[np.argmin(bdeg)]); out["beta_max_day"] = float(days[np.argmax(bdeg)])
    for model in ("cylindrical", "conical"):
        ec = np.array([CO.eclipse_duration(alt_m, b, model) for b in beta]) / 60
        out[f"eclipse_{model}_min_min"] = float(ec.min()); out[f"eclipse_{model}_max_min"] = float(ec.max())
        out[f"eclipse_fraction_{model}_range"] = [float(ec.min() * 60 / CO.period(a * 1e3)),
                                                  float(ec.max() * 60 / CO.period(a * 1e3))]
    for b in (out["beta_min_deg"], out["beta_max_deg"]):
        out[f"eclipse_fraction_numerical_beta_{b:.1f}"] = CO.eclipse_fraction_numerical(alt_m, math.radians(b))
    out["beta_star_cyl_deg"] = math.degrees(CO.beta_star(alt_m))
    out["period_min"] = CO.period(a * 1e3) / 60
    # other LTANs: shift RAAN by 15 deg/h
    series = {"days": days, "ltan_10_00": bdeg}
    for tag, dh in (("ltan_09_40", -20 / 60), ("ltan_10_30", 0.5), ("ltan_06_00", -4.0 - 0.0776)):
        ra = ob.raan_rad + math.radians(15 * dh)
        sat_rate = None
        from sgp4.api import Satrec, WGS84
        s = Satrec.twoline2rv(ob.tle1, ob.tle2, WGS84)
        d2, b2 = CO.beta_series(ra, ob.inc_rad, ob.epoch, ob.epoch, 365.0, 0.25, raan_dot=s.nodedot / 60)
        b2 = np.degrees(b2)
        series[tag] = b2
        out[f"{tag}_beta_range_deg"] = [float(b2.min()), float(b2.max())]
        ec = np.array([CO.eclipse_duration(alt_m, math.radians(x), "conical") for x in b2]) / 60
        out[f"{tag}_eclipse_conical_range_min"] = [float(ec.min()), float(ec.max())]
        out[f"{tag}_fraction_of_days_with_eclipse"] = float(np.mean(ec > 0))
    np.savez(HERE / "ch04_beta_series.npz", **series)
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch04_beta_eclipse.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
