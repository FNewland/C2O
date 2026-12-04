#!/usr/bin/env python3
"""L1 Chapter 13 -- operating under licence and closing out: the licence-driven calendar.

Run:  python3 books/L1-space-law-licensing-export/analysis/ch13_ops_calendar.py
Writes analysis/ch13_ops_calendar.json (used by fig_L1_13_1 and by ch14_compliance_case.py).

Every date is counted from T-0 (orbit.yaml t0_epoch) with the rules below, each tagged with
its source key and the date the rule was read (1 December 2026).
Assumptions (stated in the text and in NUMBERS_ch13.md):
  A1 commissioning ends, and the system is "operational" for RSSSR s.23(1), at T0 + 28 days
     (upper end of O1's two-to-four-week commissioning, O1 Ch 15).
  A2 planned end of operational life at T0 + 2 years: the 2-year active phase of prop.yaml's
     dV budget and D2's review schedule (D2 EOSAT1_EXTENSIONS X-07, X-08: ELR 2028-08-21); the
     third year of the 3-year EPS design life (series baseline) is design margin.
  A3 the end-of-life planning decision is taken 6 months before A2, so the ISED 6-month
     notice and the RSSSR s.12(f) notice go on the same day (this is earlier than D2's ELR).
  A4 disposal burns, passivation and the last emission take 14 days after A2 (six burns,
     NOM-014, then EOL-001/002 in one or two passes); "decommissioning" = last emission.
  A5 residual lifetimes from Chapter 12 (ch12_debris.json D1), counted from decommissioning.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
ch12 = json.loads((HERE / "ch12_debris.json").read_text(encoding="utf-8"))
base = json.loads((HERE / "00_baseline_check.json").read_text(encoding="utf-8"))

T0 = dt.datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00")).date()
D = dt.timedelta


def add_years(d, y):
    try:
        return d.replace(year=d.year + y)
    except ValueError:
        return d.replace(year=d.year + y, day=28)


def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    import calendar
    day = min(d.day, calendar.monthrange(d.year + y, mo + 1)[1])
    return dt.date(d.year + y, mo + 1, day)


def years_to_days(y):
    return D(days=round(y * 365.25))


OPS = T0 + D(days=28)                    # A1
EOO = add_years(T0, 2)                   # A2
D2_ELR = dt.date(2028, 8, 21)            # D2 EOSAT1_EXTENSIONS X-07
D2_MCR = dt.date(2028, 10, 16)
ELR = add_months(EOO, -6)                # A3
DECOM = EOO + D(days=14)                 # A4

ev = []


def add(date, what, rule, src, kind):
    ev.append({"date": date.isoformat(), "what": what, "rule": rule, "source": src, "kind": kind})


# Pre-launch tail of the calendar (the front end is Chapter 5 / ch14)
add(T0 - D(days=60), "ISED licence switched from pre-operational to operational", "N2 s.9: >= 60 days before launch", "ISED-N2", "ISED")
add(T0 - D(days=45), "RSSSA proposed-launch report (window, site, azimuth, vehicle, debris areas)", "RSSSR s.22: >= 45 days before launch", "CA-RSSSR", "RSSSA")
add(T0, "Launch and bringing into use (T-0)", "orbit.yaml t0_epoch", "orbit.yaml", "milestone")
add(OPS, "Commissioning complete; system operational [A1]", "assumption A1", "O1 Ch 15", "milestone")
add(OPS + D(days=21), "RSSSA report: satellite operational (launch, nodal period, i, apogee, perigee, performance deltas)", "RSSSR s.23(1): within 21 days", "CA-RSSSR", "RSSSA")
# annual cycle
annual = []
y = T0.year + 1
while dt.date(y, 3, 31) <= DECOM + D(days=366):
    d = dt.date(y, 3, 31)
    if d > T0:
        add(d, f"ISED annual report and licence fee ({y})", "N2 s.19.2 (report by 31 March); s.20 (fee in advance by 31 March)", "ISED-N2", "ISED")
        annual.append(d.isoformat())
    y += 1
# end of life
add(ELR, "End-of-life planning decision [A3]", "assumption A3", "O1 Ch 12, 19", "milestone")
add(D2_ELR, "End-of-life review (D2 schedule)", "D2 X-07", "D2", "milestone")
add(D2_MCR, "Mission close-out review (D2 schedule)", "D2 X-07", "D2", "milestone")
add(ELR, "ISED notice of decommissioning / de-orbit", "N2 s.19.3: >= 6 months before", "ISED-N2", "ISED")
add(ELR, "RSSSA notice of decision to discontinue operation", "RSSSR s.12(f): without delay", "CA-RSSSR", "RSSSA")
add(EOO, "End of operational life; five-year clock starts", "SMSE-009-26 D10; N2 s.15", "ISED-SMSE-009-26", "ISED")
add(DECOM, "Decommissioning: last emission (EOL-002) [A4]", "RR No. 22.1; IARU-CTRL", "ITU-RR-24", "ITU")
add(DECOM + D(days=60), "ISED final debris-mitigation report", "N2 s.19.3: within 60 calendar days", "ISED-N2", "ISED")
add(DECOM + D(days=365), "RSSSA command records may be discarded (last commands + 1 year)", "RSSSR s.16(1)", "CA-RSSSR", "RSSSA")
last_scene = EOO
add(add_months(last_scene, 12), "Earliest RSSSA notice of raw-data disposal for the last scenes", "RSSSR s.17(3): not before 12 of the 15 months", "CA-RSSSR", "RSSSA")
add(add_months(last_scene, 15), "Earliest disposal of the last raw data", "RSSSR s.17(1), (4)", "CA-RSSSR", "RSSSA")
re_mean = DECOM + years_to_days(ch12["D1"]["disposal_mean_yr"])
re_min = DECOM + years_to_days(ch12["D1"]["disposal_solmin_yr"])
limit = add_years(EOO, 5)
add(re_mean, "Predicted re-entry, mean solar activity", "Ch 12 D1", "ch12_debris.py", "prediction")
add(re_min, "Predicted re-entry, solar minimum", "Ch 12 D1", "ch12_debris.py", "prediction")
add(limit, "Five-year limit: re-entry no later than", "SMSE-009-26 D10", "ISED-SMSE-009-26", "ISED")
add(re_min, "Notice of removal to ISED; date to the registry for the UN register (Art. IV(3))", "N2 s.15; UN-REG Art. IV(3)", "ISED-N2", "UN")
ev.sort(key=lambda e: e["date"])

# yearly decay reviews by the tracking owner (EOL-003 Step 7) until the solar-minimum re-entry
reviews = []
d = add_years(DECOM, 1)
while d <= re_min:
    reviews.append(d.isoformat())
    d = add_years(d, 1)

# Problem support: PFD flight rule (E-5 caps) and the sixth-station amendment lead time
h3 = base["H3"]
station_date = dt.date(2027, 6, 1)
low_pa = {r["link"]: max(pt["excess_dB"] for pt in r["points"]) for r in h3["rows"] if r["pa"] == "LOW"}
prob = {
    "pfd_excess_at_PA_LOW_1W_dB": low_pa,
    "pfd_caps_W": h3["pa_cap_for_compliance_W"],
    "pfd_backoff_dB": h3["nominal_backoff_needed_dB"],
    "sixth_station_first_use": station_date.isoformat(),
    "rsssa_amendment_complete_by": (station_date - D(days=90)).isoformat(),   # RSSSR s.7: 90 days
    "ised_change_application_by_if_126d": (station_date - D(days=126)).isoformat(),
}

# Problem 1: a 20 dB attenuator step with the 1/2/5 W PA levels
att = 20.0
exc = {}
for r in h3["rows"]:
    exc.setdefault(r["link"], {})[r["pa"]] = max(pt["excess_dB"] for pt in r["points"])
prob["attenuator_20dB_margin_dB"] = {lk: {pa: round(att - v, 1) for pa, v in d_.items()} for lk, d_ in exc.items()}
# Problem 3: sixth station from 2028-03-01
s3 = dt.date(2028, 3, 1)
prob["p3_rsssa_by"] = (s3 - D(days=90)).isoformat()
prob["p3_ised_by"] = (s3 - D(days=126)).isoformat()
# Problem 6: late EOL decision
late = dt.date(2028, 5, 20)
prob["p6_notice_days"] = (EOO - late).days
prob["p6_six_months_days"] = (EOO - ELR).days
prob["p6_shortfall_days"] = (EOO - ELR).days - (EOO - late).days
prob["p6_disposal_earliest"] = add_months(late, 6).isoformat()
# Problem 7: raw data received 2028-08-20, catalogued 2028-08-22
cat = dt.date(2028, 8, 22)
prob["p7_notice_earliest"] = add_months(cat, 12).isoformat()
prob["p7_delete_earliest"] = max(add_months(cat, 15), add_months(add_months(cat, 12), 3)).isoformat()
R = {"T0": T0.isoformat(), "operational": OPS.isoformat(), "EOO": EOO.isoformat(), "ELR": ELR.isoformat(),
     "decommissioning": DECOM.isoformat(), "reentry_mean": re_mean.isoformat(), "reentry_solmin": re_min.isoformat(),
     "five_year_limit": limit.isoformat(),
     "margin_days_solmin_to_limit": (limit - re_min).days,
     "annual_reports": annual, "decay_reviews": reviews, "events": ev, "problems": prob,
     "check_EOO_minus_ELR_days": (EOO - ELR).days,
     "D2_ELR": D2_ELR.isoformat(), "D2_MCR": D2_MCR.isoformat(),
     "days_notice_before_D2_ELR": (D2_ELR - ELR).days,
     "days_D2_MCR_before_final_report_due": (DECOM + D(days=60) - D2_MCR).days,
     "check_final_report_days": (DECOM + D(days=60) - DECOM).days,
     "n_events": len(ev)}
out = HERE / "ch13_ops_calendar.json"
out.write_text(json.dumps(R, indent=1), encoding="utf-8")
for e in ev:
    print(e["date"], "|", e["kind"], "|", e["what"], "|", e["rule"])
print({k: v for k, v in R.items() if k not in ("events",)})
print("written", out.relative_to(REPO))
