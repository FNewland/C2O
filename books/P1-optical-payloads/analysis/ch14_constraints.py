#!/usr/bin/env python3
"""P1 Ch. 14 -- imaging constraints handed to planning, cooler energy per image,
the payload commissioning timeline, and the radiometric trend analysis.

  C1  Orbit period from the TLE mean motion; the configured imaging limits as
      fractions of an orbit (thermal 30 min/orbit, power 77 %, continuous 10 min);
      strip length and duration of a default capture; cooler lead and energy per
      imaging activity (15 W configured, 4.81 W physical option, Ch. 12);
      downlink time of one courseware image against the mean pass.
  C2  Commissioning timeline: active durations of COM-009, -010, -012, -011
      estimated from the cards' timed steps [ASSUMPTION: planning estimates].
  C3  Trend: slope uncertainty of a least-squares degradation fit to n
      equally spaced lunar views over T years with per-view noise sigma;
      closed form sigma / sqrt(sum (t - tbar)^2) checked by Monte Carlo; the
      number of years of monthly views needed to detect 0.5 %/yr at 2 sigma.
Writes ch14_constraints.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim/configs/eosat1"
orb = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
pay = yaml.safe_load(open(CFG / "subsystems/payload.yaml", encoding="utf-8"))
act = yaml.safe_load(open(CFG / "planning/activity_types.yaml", encoding="utf-8"))
plan = yaml.safe_load(open(CFG / "planning/planner.yaml", encoding="utf-8"))
RNG = np.random.default_rng(1414)

rev = float(orb["tle_line2"].split()[7])
period_min = 1440.0 / rev
img = next(a for a in act["activity_types"] if a["name"] == "imaging_pass") if "activity_types" in act \
    else next(a for a in act if isinstance(a, dict) and a.get("name") == "imaging_pass")
lines, rate = 2048, float(pay["line_rate_hz"])
GSD = 513e3 * 5.5e-6 / 84.5e-3
strip_s = lines / rate
along = lines * 7042.3 / rate / 1e3          # km: 2048 samples at v_g / line rate (28.9 m)
c1 = {"period_min": round(period_min, 2),
      "thermal_limit_fraction": round(30.0 / period_min, 3),
      "power_duty_limit": 0.77, "continuous_limit_min": 10.0,
      "capture_s": round(strip_s, 2), "strip_km": round(along, 1),
      "activity_booked_s": img["duration_s"], "cooler_lead_s": 480,
      "solar_elevation_min_deg": plan["imaging"]["default_min_solar_elevation_deg"],
      "max_off_nadir_deg": plan["imaging"]["max_off_nadir_deg"],
      "cooler_energy_per_activity_Wh_15W": round(15.0 * img["duration_s"] / 3600, 2),
      "cooler_energy_per_activity_Wh_4.81W": round(4.81 * img["duration_s"] / 3600, 2),
      "battery_fraction_15W": round(15.0 * img["duration_s"] / 3600 / 100.0, 4),
      "image_MiB_dump_s_with_allowance": round(4 * 2 ** 20 * 8 / 128000 / 0.8, 1),
      "mean_pass_s_manual": 445, "fraction_of_mean_pass": round(4 * 2 ** 20 * 8 / 128000 / 0.8 / 445, 2)}

# C2 [ASSUMPTION] active durations (min) from the cards' timed steps
cards = {"COM-009 payload power-on": 25, "COM-010 cooler activation": 50,
         "COM-012 first light (excl. site wait)": 40, "COM-011 calibration (excl. site wait)": 75}
c2 = {"active_min": cards, "total_active_h": round(sum(cards.values()) / 60, 2),
      "cooldown_to_ready_s": 377, "settle_min": 10}

# C3 trend
def slope_sigma(n, years, sigma):
    t = np.linspace(0, years, n, endpoint=False) if n > 1 else np.array([0.0])
    return sigma / math.sqrt(float(np.sum((t - t.mean()) ** 2)))
c3 = {}
for n, yrs in ((12, 1.0), (24, 2.0), (36, 3.0)):
    s_cf = slope_sigma(n, yrs, 1.0)
    t = np.linspace(0, yrs, n, endpoint=False)
    sl = [np.polyfit(t, RNG.normal(0, 1.0, n), 1)[0] for _ in range(4000)]
    c3[f"{n} views over {yrs:g} yr"] = {"slope_sigma_pct_per_yr": round(s_cf, 3),
                                         "mc": round(float(np.std(sl)), 3),
                                         "detects_0.5_at_2sigma": 2 * s_cf <= 0.5}
months = 12
while 2 * slope_sigma(months, months / 12.0, 1.0) > 0.5:
    months += 1
c3["months_monthly_for_0.5pct_2sigma"] = months
c3["views_per_year_for_0.5pct_2sigma_in_1yr"] = next(n for n in range(12, 400) if 2 * slope_sigma(n, 1.0, 1.0) <= 0.5)
c3["sigma_per_view_pct"] = 1.0
out = {"C1": c1, "C2": c2, "C3": c3}
with open(HERE / "ch14_constraints.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
