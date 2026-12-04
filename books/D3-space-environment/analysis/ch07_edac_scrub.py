#!/usr/bin/env python3
"""D3 Chapter 7 -- EDAC and scrubbing for the EOSAT-1 OBC SDRAM.

Generalises analysis/00_baseline_check.py H5.  Memory: 256 MB per OBC
(manual/04_obdh.md) organised as W = 2^26 codewords of 32 data bits + 16 check
bits (GR712RC Reed-Solomon SDRAM EDAC, EXTENSION X-2/X-3).  Conservative model:
a codeword is lost when two or more upsets land in it between scrubs (two upsets
in the same 4-bit symbol would still be corrected; ignoring that is pessimistic).

Expected uncorrectable codewords per year, scrub period T, upset rate lam (whole
memory): U = lam^2 T Y / (2 W)  (Poisson pairs, lam T << W).
Checked by Monte Carlo (upsets thrown at random codewords).
Rates: the Chapter 7 quiet-time rate (GCR LIS bound + trapped protons), the
force-field case, the CREME96 worst-week rate, and the simulator constant.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DAY = 86400.0
YEAR = 365.25 * DAY
W = 256 * 2**20 // 4          # codewords (32 data bits each)


def U_per_year(lam_s, T_s):
    return lam_s**2 * T_s * YEAR / (2 * W)


def mc_interval(lam_s, T_s, trials, rng):
    """Mean number of codewords with >=2 upsets in one scrub interval."""
    tot = 0
    for _ in range(trials):
        n = rng.poisson(lam_s * T_s)
        w = rng.integers(0, W, n)
        _, c = np.unique(w, return_counts=True)
        tot += int(np.sum(c >= 2))
    return tot / trials


def main():
    see = json.loads((HERE / "ch07_see_rate.out.json").read_text())
    rates = {
        "quiet_LIS": see["quiet_upsets_per_day_256MB_LIS"] / DAY,
        "quiet_FF400": see["quiet_upsets_per_day_256MB_FF400"] / DAY,
        "worst_week": see["sep_ww_upsets_per_day_256MB"] / DAY,
        "simulator": 1.5e-4,
    }
    periods = {"1 h": 3600.0, "24 h": DAY, "7 d": 7 * DAY, "30 d": 30 * DAY}
    res = {"W_codewords": W, "rates_per_s": rates, "rates_per_day": {k: v * DAY for k, v in rates.items()}}
    for k, lam in rates.items():
        res[k] = {p: U_per_year(lam, T) for p, T in periods.items()}
        res[k]["no_scrub_2yr_expected"] = (lam * 2 * YEAR) ** 2 / (2 * W)
        res[k]["T_max_for_1e-3_per_yr_h"] = 2 * W * 1e-3 / (lam**2 * YEAR) / 3600
    # worst week alone, daily scrub: uncorrectable words expected during the week
    lam = rates["worst_week"]
    res["worst_week_daily_scrub_expected_in_week"] = U_per_year(lam, DAY) * 7 / 365.25
    res["worst_week_no_scrub_expected_in_week"] = (lam * 7 * DAY) ** 2 / (2 * W)
    # Monte Carlo checks (quiet LIS rate)
    rng = np.random.default_rng(11)
    lam = rates["quiet_LIS"]
    T = 30 * DAY
    mc = mc_interval(lam, T, 20000, rng)
    res["mc_30d_per_interval"] = {"mc": mc, "analytic": (lam * T) ** 2 / (2 * W), "trials": 20000}
    mc2 = mc_interval(lam, 2 * YEAR, 4000, rng)
    res["mc_no_scrub_2yr"] = {"mc": mc2, "analytic": res["quiet_LIS"]["no_scrub_2yr_expected"], "trials": 4000}
    # scrub duty: 20 min per full scrub (obdh_basic.py)
    res["scrub_duty_daily_pct"] = 20 * 60 / DAY * 100
    (HERE / "ch07_edac_scrub.out.json").write_text(json.dumps(res, indent=1))
    for k, v in res.items():
        print(k, v)


if __name__ == "__main__":
    main()
