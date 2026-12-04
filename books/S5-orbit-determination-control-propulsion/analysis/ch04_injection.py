#!/usr/bin/env python3
"""S5 Ch 4 numbers: injection dispersions, their LTAN cost and what EOSAT-1 can correct.

[ASSUMPTION: rideshare injection dispersion of +/-0.1 deg in inclination and +/-10 km in
altitude (3 sigma); the reference launcher's user guide value is to be read by V2.]
Sensitivities from SGP4's secular node rate (ch04_sso.json) and the J2 closed form
(ch03_j2_rates.json). Delta-v: plane change 2 v sin(di/2); altitude change v da/(2a)
(checked against the Hohmann expression); altitude bias that cancels the node-rate
error of an inclination offset; SMA/LTAN biasing line of prop.yaml (3.0 m/s)
expressed as the inclination error it can compensate.
Run: python3 -I ch04_injection.py   (writes ch04_injection.json)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402

MIN_PER_YR = 365.25 * 4.0


def main():
    cfg = A.load_cfg(); tf = A.tle_fields(cfg)
    sso = json.loads((HERE / "ch04_sso.json").read_text())
    j2 = json.loads((HERE / "ch03_j2_rates.json").read_text())
    a = A.a_kepler(tf["n_rev_day"])
    v = math.sqrt(A.MU / a) * 1e3
    dWdi = sso["dnode_di_sgp4_deg_day_per_deg"]          # deg/day per deg
    dWda = j2["dnode_da_deg_day_per_km"]                  # deg/day per km
    out = {"v_m_s": v, "dWdi": dWdi, "dWda": dWda}
    for di in (0.01, 0.05, 0.1):
        out[f"ltan_drift_di_{di}_min_per_yr"] = dWdi * di * MIN_PER_YR
        out[f"dv_plane_change_{di}_m_s"] = 2 * v * math.sin(math.radians(di) / 2)
        da = -dWdi * di / dWda                              # km of altitude bias
        out[f"alt_bias_to_cancel_di_{di}_km"] = da
        out[f"dv_alt_bias_di_{di}_m_s"] = v * abs(da) / (2 * a)
    for da in (1.0, 10.0):
        out[f"ltan_drift_da_{da}_min_per_yr"] = dWda * da * MIN_PER_YR
        out[f"dv_alt_{da}_m_s"] = v * da / (2 * a)
        at = a + da / 2
        out[f"dv_alt_{da}_hohmann_m_s"] = ((math.sqrt(A.MU * (2 / a - 1 / at)) - math.sqrt(A.MU / a))
                                           + (math.sqrt(A.MU / (a + da)) - math.sqrt(A.MU * (2 / (a + da) - 1 / at)))) * 1e3
    # what the 3.0 m/s SMA/LTAN line buys: altitude change and the inclination error it offsets
    da_line = 3.0 * 2 * a / v
    out["sma_ltan_line_m_s"] = 3.0
    out["sma_ltan_line_alt_km"] = da_line
    out["sma_ltan_line_offsets_di_deg"] = da_line * abs(dWda) / dWdi
    # capability comparison: plane change the whole 66.9 m/s would buy
    out["di_for_66p9_m_s_deg"] = math.degrees(2 * math.asin(66.9 / (2 * v)))
    # SSO inclination range and the altitude above which no SSO exists (first-order J2)
    from c2o_core import orbit as CO
    out["i_sso_200km_deg"] = math.degrees(CO.sso_inclination((A.RE + 200) * 1e3))
    out["i_sso_1200km_deg"] = math.degrees(CO.sso_inclination((A.RE + 1200) * 1e3))
    lo, hi = 1000.0, 10000.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        try:
            CO.sso_inclination((A.RE + mid) * 1e3); lo = mid
        except ValueError:
            hi = mid
    out["sso_max_alt_km"] = lo
    # S5-DR-02 option (c): plane change for the 2-year third-body drift
    tb = json.loads((HERE / "ch04_third_body_inclination.json").read_text())
    di2 = abs(tb["di_dt_annual_estimate_deg_yr"]) * 2
    out["third_body_di_2yr_deg"] = di2
    out["dv_correct_third_body_2yr_m_s"] = 2 * v * math.sin(math.radians(di2) / 2)
    # off-frozen altitude swing (a * TLE e)
    out["off_frozen_alt_km"] = a * tf["ecc"]
    # S5-DR-03: inclination window giving |LTAN error| <= 15 min over 2 years, third-body drift
    # included, i.e. d*(di0*t + 0.5*idot*t^2)*4 within +/-15 min for all t in [0, 730.5] days
    idot = tb["di_dt_annual_estimate_deg_yr"] / 365.25
    import numpy as np
    t = np.linspace(0, 730.5, 2001)
    ok = []
    for di0 in np.arange(-0.2, 0.2, 0.0005):
        err = dWdi * (di0 * t + 0.5 * idot * t**2) * 4
        if np.max(np.abs(err)) <= 15.0:
            ok.append(di0)
    out["window_15min_2yr_deg"] = [min(ok), max(ok)] if ok else None
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch04_injection.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
