#!/usr/bin/env python3
"""V2 Chapter 6 -- launch procurement plan, cash flow and schedule risk for EOSAT-1.

Computes:
  A  The published rideshare price point ([SOA26]: from about US$350k for
     about 50 kg) as a price per kg and its pro-rata value for EOSAT-1, and
     the assumed 6UXL slot price range used in the chapter.
  B  The milestone payment schedule and monthly cash flow (assumed payment
     fractions; milestones from RPUG Table G-3 and EXTENSION X7).
  C  A Monte Carlo of launch date: spacecraft readiness against the L-60 d
     delivery (X7), launch-vehicle slip, and rebooking onto the next
     rideshare flight.  Analytic check of the readiness probability.
  D  Numerical answers to the chapter problems.
All money is in US dollars of the contract year (no escalation).
Run: python3 ch06_procurement.py [--json ch06_results.json]
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

R = {}


def rec(k, v, unit="", note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


M_WET = 12.378          # kg, prop.yaml (H1a): 12.0 dry + 0.378 iodine
M_SLOT = 16.0           # kg, EXOpod Nova 6UXL allowance (X1)

# ---------------------------------------------------------------- A price
P_SOA, M_SOA = 350e3, 50.0          # [SOA26] 10.x Transporter price point
ppk = P_SOA / M_SOA
rec("A.price_per_kg_SOA26", round(ppk), "USD/kg", "350k / 50 kg")
rec("A.prorata_wet", round(ppk * M_WET, -2), "USD", "12.378 kg x price per kg")
rec("A.prorata_slot", round(ppk * M_SLOT, -2), "USD", "16.0 kg allowance x price per kg")
# [ASSUMPTION A6-1] integrated 6UXL dispenser slot price, including integrator
# services (dispenser, mission management, launch-site support): triangular
# 200k / 300k / 400k.  No open source gives a slot price; replace with a quote.
lo, mode, hi = 200e3, 300e3, 400e3
rec("A.slot_price_mean", round((lo + mode + hi) / 3, -2), "USD", "triangular mean")
rec("A.slot_over_prorata", round(mode / (ppk * M_WET), 1), "x", "mode slot price / pro-rata wet mass")

# ---------------------------------------------------------------- B payments
# [ASSUMPTION A6-2] milestone payment fractions (typical structure, not a quoted contract)
pay = [  # (milestone, L-x months, fraction)
    ("Signature of launch service agreement", -15, 0.10),
    ("Mission integration kick-off / ICD issue 1", -12, 0.20),
    ("Range-safety submission (L-6 M)", -6, 0.30),
    ("Licensing certificate and shipment (L-2 M)", -2, 0.30),
    ("Launch", 0, 0.10),
]
assert abs(sum(p[2] for p in pay) - 1) < 1e-12
cum = 0
sched = []
for name, m, f in pay:
    cum += f * mode
    sched.append((name, m, round(f * mode), round(cum)))
rec("B.payments", sched, "USD", "mode price 300k")
# Share paid before the spacecraft is shipped (what is at risk if the team misses delivery)
paid_before_ship = sum(f for _, m, f in pay if m < -2) * mode
rec("B.paid_before_L-2M", round(paid_before_ship), "USD", "at risk in a termination for customer delay")

# ---------------------------------------------------------------- C schedule Monte Carlo
rng = np.random.default_rng(20261201)
N = 200_000
# [ASSUMPTION A6-3] spacecraft readiness: planned ready at L-4 M (2 months of
# margin to the L-60 d delivery of X7); lateness lognormal, median 2.0 months,
# sigma_ln 0.8 (an outside-view allowance for a first-time university team,
# cf. [RANKIN19]); 35 % chance of zero lateness.
on_time = rng.random(N) < 0.35
late = np.where(on_time, 0.0, rng.lognormal(math.log(2.0), 0.8, N))
margin = 4.0 - 60 / 30.44                       # months between plan and delivery date
miss = late > margin
# [ASSUMPTION A6-4] rideshare cadence: a flight every 4 months; a missed
# delivery rebooks to the first later flight the spacecraft can meet.
cad = 4.0
n_rebook = np.where(miss, np.ceil((late - margin) / cad), 0)
# [ASSUMPTION A6-5] launch-vehicle slip of the booked flight: 50 % no slip,
# otherwise exponential, mean 1.5 months.
lv_slip = np.where(rng.random(N) < 0.5, 0.0, rng.exponential(1.5, N))
delay = n_rebook * cad + lv_slip
rec("C.P_meet_delivery", round(float(1 - miss.mean()), 3), "-", "Monte Carlo")
# analytic check: P(late <= m) = 0.35 + 0.65 Phi((ln m - ln 2)/0.8)
z = (math.log(margin) - math.log(2.0)) / 0.8
p_an = 0.35 + 0.65 * 0.5 * (1 + math.erf(z / math.sqrt(2)))
rec("C.check.P_meet_delivery_analytic", round(p_an, 3), "-", "lognormal CDF")
rec("C.check.MC_standard_error", round(math.sqrt(p_an * (1 - p_an) / N), 4), "-", "binomial")
rec("P6.2.sponsored_from_today", [3 + 20, 3 + 44], "months", "AoPO opens in 3 months")
rec("C.margin_months", round(margin, 2), "months")
for q in (50, 80, 95):
    rec(f"C.delay_P{q}", round(float(np.percentile(delay, q)), 1), "months")
rec("C.delay_mean", round(float(delay.mean()), 2), "months")
rec("C.P_rebooked", round(float((n_rebook > 0).mean()), 3), "-")
# Sensitivity: plan readiness at L-6 M instead of L-4 M
margin6 = 6.0 - 60 / 30.44
miss6 = late > margin6
rec("C.P_meet_delivery_plan_L-6M", round(float(1 - miss6.mean()), 3), "-")
d6 = np.where(miss6, np.ceil((late - margin6) / cad), 0) * cad + lv_slip
rec("C.delay_P80_plan_L-6M", round(float(np.percentile(d6, 80)), 1), "months")
# cumulative distribution for the figure
xs = np.linspace(0, 16, 161)
rec("C.cdf_x", [round(float(x), 1) for x in xs], "months")
rec("C.cdf_L4", [round(float((delay <= x).mean()), 4) for x in xs], "-")
rec("C.cdf_L6", [round(float((d6 <= x).mean()), 4) for x in xs], "-")

# ---------------------------------------------------------------- D problems
# P6.1 risk exposure of a 6-month slip: probability 0.3, standing team cost
# 15k/month plus a 10 % rebooking fee on the 300k price
p, months, team = 0.3, 6, 15e3
impact = months * team + 0.10 * mode
rec("P6.1.impact", round(impact), "USD")
rec("P6.1.exposure", round(p * impact), "USD")
# P6.3 50 % at signature, 25 % at L-6 M, 25 % at L-2 M, price 300k
rec("P6.3.payments", [0.5 * mode, 0.25 * mode, 0.25 * mode], "USD")
rec("P6.3.paid_by_L-6M", 0.75 * mode, "USD")
# P6.5 sponsored route timeline: AoPO open to proposal due 3 mo, selection 5 mo
# after proposals, launch 12-36 mo after selection, delivery 1-6 mo before launch
rec("P6.5.AoPO_to_launch", [3 + 5 + 12, 3 + 5 + 36], "months")
rec("P6.5.AoPO_to_delivery_latest_earliest", [3 + 5 + 12 - 6, 3 + 5 + 36 - 1], "months")
# P6.6 price per kg comparison: 3U 4.0 kg and 12U 24.0 kg at the SOA26 rate
rec("P6.6.prorata_3U_4kg", round(ppk * 4.0), "USD")
rec("P6.6.prorata_12U_24kg", round(ppk * 24.0), "USD")
# P6.7 probability both readiness and no LV slip
rec("P6.7.P_launch_on_booked_date", round(float((delay == 0).mean()), 3), "-")
rec("P6.7.check_product", round(float(1 - miss.mean()) * 0.5, 3), "-", "independence: P(meet) x 0.5")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    for k, v in R.items():
        if k.startswith("C.cdf"):
            continue
        print(f"{k:<36} {v['value']!s:>40} {v['unit']:<8} {v['note']}")
    if a.json:
        Path(a.json).write_text(json.dumps(R, indent=2))


if __name__ == "__main__":
    main()
