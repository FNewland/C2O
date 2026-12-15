#!/usr/bin/env python3
"""L1 Chapter 5 — Filing and licensing a space station: every computed number.

Run:  python3 books/L1-space-law-licensing-export/analysis/ch05_filing.py
Writes ch05_filing.json next to this file and prints a report.

Sections
  C5.1  Orbital data for the API / notification (period, semi-major axis, apogee/perigee)
  C5.2  Bandwidth to file: occupied bandwidths against the 2 200-2 290 MHz band and the
        5.00 MHz "per-mission allocation" quoted in ttc.yaml (CR/420 asks for specific data)
  C5.3  Resolution 32 (short-duration mission) eligibility test
  C5.4  ITU / ISED / RSSSA calendar from T-0 (extends NUMBERS.md H5) with a second
        date-arithmetic route, and the D19 test
  C5.5  The 18-month launch slip (Problem 5.7) and the No. 11.44 seven-year limit
  C5.6  Problem answers (latest API, earliest notification for other launch dates)

Inputs: sim/configs/eosat1/ (orbit.yaml, ttc.yaml, prop.yaml comment, eps.yaml) and
analysis/00_baseline_check.json (H2, H3).  Standard library + PyYAML.
"""
from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
BASE = json.loads((HERE / "00_baseline_check.json").read_text(encoding="utf-8"))

MU = 398600.4418           # km^3/s^2
RE = 6378.137              # km


def load(rel):
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


orbit = load("orbit.yaml")
ttc = load("subsystems/ttc.yaml")
eps = load("subsystems/eps.yaml")
out: dict = {}

# ---------------------------------------------------------------- C5.1 orbit data
n_rev_day = float(orbit["tle_line2"][52:63])
period_min = 1440.0 / n_rev_day
n_rad_s = n_rev_day * 2 * math.pi / 86400.0
a_kepler = (MU / n_rad_s ** 2) ** (1.0 / 3.0)
# Check: period from Kepler's third law with that a must return the same period
period_check = 2 * math.pi * math.sqrt(a_kepler ** 3 / MU) / 60.0
incl = float(orbit["tle_line2"][8:16])
ecc = float("0." + orbit["tle_line2"][26:33].strip())
# Apogee/perigee for the filing: the config's propagated geodetic range 503-530 km
h_min, h_max = 503.0, 530.0
out["C5.1"] = {
    "mean_motion_rev_day": n_rev_day, "period_min": round(period_min, 2),
    "period_check_kepler_min": round(period_check, 2),
    "a_kepler_km": round(a_kepler, 1), "a_minus_RE_km": round(a_kepler - RE, 1),
    "inclination_deg": incl, "tle_eccentricity": ecc,
    "filed_apogee_km": h_max, "filed_perigee_km": h_min, "config_mean_altitude_km": orbit["altitude_km"],
    "revs_per_day": n_rev_day,
}

# ---------------------------------------------------------------- C5.2 bandwidth to file
links = {L["link"]: L for L in BASE["H2"]["links"]}
band_hz = (2290.0 - 2200.0) * 1e6
alloc_hz = 5.00e6                                  # ttc.yaml comment: "5.00 MHz per-mission allocation"
bw = {k: v["occupied_bw_Hz"] for k, v in links.items() if k.startswith("S-band")}
widest = max(bw.values())
out["C5.2"] = {
    "occupied_bw_Hz": bw, "widest_Hz": widest,
    "widest_pct_of_band": round(100 * widest / band_hz, 3),
    "widest_pct_of_5MHz": round(100 * widest / alloc_hz, 2),
    "ratio_5MHz_to_widest": round(alloc_hz / widest, 1),
    "suggested_filed_bandwidth_kHz": 100.0,       # rounded up from 99.5 kHz (HIGH rung)
    "designators": {k: v["designator"] for k, v in links.items()},
}

# Spectral efficiency of each rung (CPC-2-6-02 s. 5.1.6 asks for >= 1 bit/s/Hz at edge of coverage)
bps = {"S-band SAFE": 1000, "S-band LOW": 16000, "S-band HIGH": 128000}
out["C5.2"]["bits_per_Hz"] = {k: round(bps[k] / bw[k], 2) for k in bw}
# Doppler at the filed frequency: maximum range rate on an overhead pass at 5 deg elevation,
# non-rotating Earth: rdot = v * (RE / (RE + h)) * cos(el)   (projection of v on the line of sight)
h_mean = float(orbit["altitude_km"])
v = math.sqrt(MU / (RE + h_mean))
rdot = v * RE / (RE + h_mean) * math.cos(math.radians(5.0))
f_dl = float(ttc["dl_freq_mhz"]) * 1e6
out["C5.2"]["doppler_max_kHz_5deg"] = round(f_dl * rdot / 299792.458 / 1e3, 1)
out["C5.2"]["range_rate_max_km_s_5deg"] = round(rdot, 2)
out["C5.2"]["check_doppler_limit_zenith_horizon_kHz"] = round(f_dl * v * RE / (RE + h_mean) / 299792.458 / 1e3, 1)

# ---------------------------------------------------------------- C5.3 Resolution 32 test
design_life_yr = float(next(v["design_life_years"] for v in eps.values() if isinstance(v, dict) and "design_life_years" in v))
active_phase_yr = 2.0                              # prop.yaml dV budget: "2-yr active phase + disposal"
n_sats = 1
res32 = {
    "limit_years": 3.0, "limit_sats": 10,
    "design_life_yr": design_life_yr, "active_phase_yr": active_phase_yr, "n_sats": n_sats,
    "years_margin_active": round(3.0 - active_phase_yr, 1),
    "years_margin_design_life": round(3.0 - design_life_yr, 1),
    "bands_not_subject_to_section_II": True,       # CR/420 for 2 GHz S-band non-GSO
    "eligible_on_numbers": active_phase_yr <= 3.0 and n_sats <= 10 and design_life_yr <= 3.0,
    "note": "design life sits exactly at the 3-year limit: no room for an extension",
}
out["C5.3"] = res32


# ---------------------------------------------------------------- C5.4 calendar
def add_years(d: dt.date, y: int) -> dt.date:
    try:
        return d.replace(year=d.year + y)
    except ValueError:                             # 29 Feb
        return d.replace(year=d.year + y, day=28)


def add_months(d: dt.date, m: int) -> dt.date:
    y, mo = divmod(d.month - 1 + m, 12)
    day = min(d.day, [31, 29 if (d.year + y) % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mo])
    return dt.date(d.year + y, mo + 1, day)


t0 = dt.datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00")).date()


def calendar(t0: dt.date, api_filed: dt.date | None = None) -> dict:
    op = t0 - dt.timedelta(days=60)                # N2: licence operational >= 60 days before launch
    app = op - dt.timedelta(days=126)              # CPC-2-6-02 service standard
    itu_after = app - dt.timedelta(days=183)       # filing <= 6 months before the application
    c = {
        "T0": t0,
        "API_earliest_RR9.1": add_years(t0, -7),
        "API_preferably_by_RR9.1": add_years(t0, -2),
        "notification_earliest_RR11.25": add_years(t0, -3),
        "RES32_notification_latest_(2 months after BIU)": add_months(t0, 2),
        "ISED_licence_operational_by_N2": op,
        "ISED_application_by_CPC": app,
        "ITU_filing_via_ISED_not_before": itu_after,
        "RSSSA_complete_application_by": op - dt.timedelta(days=180),
        "RSSSA_launch_report_by_(s.22, 45 d)": t0 - dt.timedelta(days=45),
        "ISED_decommissioning_notice_(6 months before)": None,
    }
    if api_filed:
        c["BIU_deadline_RR11.44_(7 yr from API)"] = add_years(api_filed, 7)
    return c


cal = calendar(t0, api_filed=add_years(t0, -2))
# second route for the day counts: ordinal arithmetic
checks = {
    "days_T0_minus_API_pref": (t0 - cal["API_preferably_by_RR9.1"]).days,
    "days_T0_minus_ISED_app": (t0 - cal["ISED_application_by_CPC"]).days,
    "days_T0_minus_ITU_window": (t0 - cal["ITU_filing_via_ISED_not_before"]).days,
    "ordinal_check_ISED_app": dt.date.fromordinal(t0.toordinal() - 186).isoformat(),
}
assert checks["days_T0_minus_ISED_app"] == 186
assert checks["ordinal_check_ISED_app"] == cal["ISED_application_by_CPC"].isoformat()
# the ISED application window: earliest is when the ITU filing goes in; latest from the service standard
window_days = (cal["ISED_application_by_CPC"] - cal["ITU_filing_via_ISED_not_before"]).days
d19 = {"header": add_years(dt.date(2026, 4, 1), 2), "metadata": add_years(dt.date(2026, 6, 23), 2)}
# 2-year active phase -> decommissioning; notice 6 months earlier (CPC-2-6-02 s. 8.3)
eol = add_years(t0, 2)
cal["ISED_decommissioning_notice_(6 months before)"] = add_months(eol, -6)
out["C5.4"] = {k: (v.isoformat() if v else None) for k, v in cal.items()}
out["C5.4"]["end_of_active_phase"] = eol.isoformat()
out["C5.4"]["checks"] = checks
out["C5.4"]["ITU_to_ISED_window_days"] = window_days
# Coupling of the RR "preferably two years" API date with CPC-2-6-02's six-month window:
api_pref = cal["API_preferably_by_RR9.1"]
app_if_api_pref = api_pref + dt.timedelta(days=183)
out["C5.4"]["ISED_application_by_if_API_on_preferred_date"] = app_if_api_pref.isoformat()
out["C5.4"]["days_earlier_than_service_standard_date"] = (cal["ISED_application_by_CPC"] - app_if_api_pref).days
out["C5.4"]["API_lead_if_filed_at_latest_coupled_date_yr"] = round((t0 - cal["ITU_filing_via_ISED_not_before"]).days / 365.25, 2)
out["C5.4"]["D19_binding_from"] = {k: v.isoformat() for k, v in d19.items()}
out["C5.4"]["EOSAT1_bound_by_D19"] = t0 >= min(d19.values())

# ---------------------------------------------------------------- C5.5 18-month slip
api_actual = cal["API_preferably_by_RR9.1"]       # API filed on the preferred date
t0_slip = add_months(t0, 18)
slip = calendar(t0_slip, api_filed=api_actual)
out["C5.5"] = {
    "T0_slipped": t0_slip.isoformat(),
    "API_filed": api_actual.isoformat(),
    "BIU_deadline_11.44": add_years(api_actual, 7).isoformat(),
    "years_used_of_7": round((t0_slip - api_actual).days / 365.25, 2),
    "years_left_after_slip": round((add_years(api_actual, 7) - t0_slip).days / 365.25, 2),
    "new_ISED_application_by": slip["ISED_application_by_CPC"].isoformat(),
    "new_ISED_operational_by": slip["ISED_licence_operational_by_N2"].isoformat(),
    "new_RSSSA_application_by": slip["RSSSA_complete_application_by"].isoformat(),
    "bound_by_D19_header_date": t0_slip >= d19["header"],
    "days_before_D19_header": (d19["header"] - t0_slip).days,
    "max_slip_before_D19_months_header": None,
}
# largest whole-month slip that still launches before the earliest D19 date
mths = 0
while add_months(t0, mths + 1) < d19["header"]:
    mths += 1
out["C5.5"]["max_slip_before_D19_months_header"] = mths

# ---------------------------------------------------------------- C5.6 problem 5.2
probs = {}
for lab, d in (("2027-03-15", dt.date(2027, 3, 15)), ("2028-11-30", dt.date(2028, 11, 30))):
    c = calendar(d)
    probs[lab] = {"API_earliest": c["API_earliest_RR9.1"].isoformat(),
                  "API_preferably_by": c["API_preferably_by_RR9.1"].isoformat(),
                  "notification_earliest": c["notification_earliest_RR11.25"].isoformat(),
                  "ISED_application_by": c["ISED_application_by_CPC"].isoformat(),
                  "bound_by_D19": d >= d19["header"]}
out["C5.6"] = probs

# ---------------------------------------------------------------- C5.7 ISED fees, fee year 2026-27
# Amounts read on 2026-12-15 from ISED's "Spectrum and telecommunications fees" page (SOURCES.md, ISED-FEES-26).
# Rules (minimum applies when the per-MHz fee is lower) from SMSE-008-22, Decision D16.
FEE_PER_MHZ = 136.13        # $ per MHz of assigned space station spectrum
FEE_MIN_BAND = 327.13       # $ minimum per assigned frequency band (also the flat developmental / amateur fee)
ES_FEE_PER_MHZ_1_3G4 = 109.04   # $ per MHz, site-approved earth station, > 1 GHz and <= 3.4 GHz
ES_FEE_MIN = 174.47         # $ earth station minimum / developmental / amateur
def ss_fee(mhz):
    return round(max(FEE_PER_MHZ * mhz, FEE_MIN_BAND), 2)
out["C5.7"] = {
    "fee_year": "2026-27",
    "breakeven_MHz": round(FEE_MIN_BAND / FEE_PER_MHZ, 3),
    "per_MHz_fee_100kHz": round(FEE_PER_MHZ * 0.1, 2),
    "band_fee_100kHz": ss_fee(0.1),
    "band_fee_500kHz": ss_fee(0.5),
    "band_fee_5MHz": ss_fee(5.0),
    "ratio_5MHz_to_minimum": round(ss_fee(5.0) / FEE_MIN_BAND, 2),
    "space_station_3_bands": round(3 * FEE_MIN_BAND, 2),     # assumed: S uplink, S downlink, UHF beacon
    "space_station_2_bands": round(2 * FEE_MIN_BAND, 2),     # if the S-band pair counts once
    "earth_station_per_MHz_fee_100kHz": round(ES_FEE_PER_MHZ_1_3G4 * 0.1, 2),
    "earth_station_minimum": ES_FEE_MIN,
}
assert out["C5.7"]["band_fee_100kHz"] == out["C5.7"]["band_fee_500kHz"] == FEE_MIN_BAND
assert abs(out["C5.7"]["breakeven_MHz"] * FEE_PER_MHZ - FEE_MIN_BAND) < 0.05

# PFD figures for the API sheet (from H3), at NOMINAL and with the E-5 caps
h3 = BASE["H3"]
out["API_PFD"] = {
    "max_pfd_nominal_SAFE_nadir_dBWm2_4kHz": [p for r in h3["rows"] if r["pa"] == "NOMINAL" and r["link"] == "S-band SAFE"
                                              for p in r["points"] if p["el_deg"] == 90.0][0]["pfd"],
    "E5_caps_W": h3["pa_cap_for_compliance_W"],
    "E5_caps_dBW": {k: round(10 * math.log10(v), 1) for k, v in h3["pa_cap_for_compliance_W"].items()},
    "worst_excess_dB": h3["worst_excess_dB"],
}

(HERE / "ch05_filing.json").write_text(json.dumps(out, indent=2, default=str), encoding="utf-8")
print(json.dumps(out, indent=1, default=str))
