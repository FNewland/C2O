#!/usr/bin/env python3
"""S8 Chapter 7: orbit-average transmitter power and the DC/RF bookkeeping check.

Runs sim/tools/power_budget.py --profile all --report json (read-only use of the
simulator's own tool) and extracts the contact statistics and the ttc_tx line
average for each profile at the worst-beta case. Then:

  * implied mean DC while transmitting = line average / TX duty (route 2 check
    against eps.yaml 5 W / 11 W);
  * orbit-average TX power and energy per orbit at 5 W and 11 W (duty x DC);
  * the bookkeeping finding: eps_basic bills ttc_tx at 11 W only when the TM rate
    exceeds 32 kbit/s, otherwise 5 W, while the link budget and ttc_basic set RF
    power by PA level (NOMINAL 2.0 W) independently of rate. At LOW with NOMINAL
    power the books imply 40 % DC-to-RF efficiency; at the 18.2 % efficiency the
    HIGH entry implies, the 2.0 W PA draws 11 W at any rate. Under-billing while
    transmitting at LOW = 6 W; orbit average = 6 W x TX duty if all TX time is LOW.
Run: python3 analysis/ch07_tx_energy.py  (writes ch07_tx_energy.json and keeps the
tool output in ch07_power_budget_run.json)
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE.with_suffix(".json")
RUN = HERE.parent / "ch07_power_budget_run.json"


def main():
    if not RUN.exists():
        out = subprocess.run([sys.executable, str(REPO / "sim" / "tools" / "power_budget.py"),
                              "--profile", "all", "--report", "json"],
                             capture_output=True, text=True, check=True, cwd=REPO)
        RUN.write_text(out.stdout)
    pb = json.loads(RUN.read_text())
    eps = yaml.safe_load(open(CFG / "subsystems" / "eps.yaml", encoding="utf-8"))
    ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
    cs = pb["contact_stats"]
    duty = cs["tx_duty_with_hold"]
    period_h = 94.74 / 60.0      # NUMBERS.md N5 (sphere); TLE period 94.49 min
    case = next(iter(pb["results"]))
    rows = []
    for prof in pb["results"][case]:
        tx = prof["line_avg_w"]["ttc_tx"]
        rows.append({"profile": prof["profile"], "ttc_tx_avg_w": tx,
                     "implied_dc_w": tx / duty, "ttc_rx_avg_w": prof["line_avg_w"]["ttc_rx"],
                     "margin_w": prof["margin_w"]})
    lo, hi = eps["transponder_power_w"], eps["transponder_hi_power_w"]
    prf = ttc["pa_nominal_power_w"]
    r = {"case": case, "contact": cs, "tx_duty": duty, "profiles": rows,
         "avg_at_5W": duty * lo, "avg_at_11W": duty * hi,
         "wh_orbit_5W": duty * lo * period_h, "wh_orbit_11W": duty * hi * period_h,
         "eff_implied_low_nominal": prf / lo, "eff_hi": prf / hi,
         "underbill_tx_w": hi - lo, "underbill_orbit_avg_w": duty * (hi - lo),
         "rx_avg_w": eps["transponder_rx_power_w"]}
    # option (a) of S8-DR-71: DC keyed to PA level, first approximation with the E9 breakdown
    # (3.0 W exciter + driver, final stage at a constant 25 % efficiency)
    r["dc_by_level_w"] = {str(p): 3.0 + p / 0.25 for p in (0.25, 1.0, 2.0, 5.0)}
    json.dump(r, open(OUT, "w"), indent=1)
    print("DC by PA level (W):", r["dc_by_level_w"])
    print(f"case {case}: passes/day {cs['passes_per_day']}, mean pass {cs['mean_pass_s']:.0f} s, "
          f"contact duty {100*cs['contact_duty']:.1f} %, TX duty {100*duty:.1f} %")
    for x in rows:
        print(f"  {x['profile']:22s} ttc_tx {x['ttc_tx_avg_w']:.2f} W -> implied DC {x['implied_dc_w']:.2f} W; margin {x['margin_w']:.1f} W")
    print(f"duty x 5 W = {r['avg_at_5W']:.2f} W ({r['wh_orbit_5W']:.2f} Wh/orbit); duty x 11 W = {r['avg_at_11W']:.2f} W ({r['wh_orbit_11W']:.2f} Wh/orbit)")
    print(f"implied efficiency LOW@NOMINAL {100*r['eff_implied_low_nominal']:.1f} % vs HIGH {100*r['eff_hi']:.1f} %; under-billing {r['underbill_tx_w']:.1f} W TX, {r['underbill_orbit_avg_w']:.2f} W orbit average")


if __name__ == "__main__":
    main()
