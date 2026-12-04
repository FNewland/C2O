#!/usr/bin/env python3
"""Ch. 13 WE13.3 -- benefit of TMR on the user logic of EOSAT-1's companion FPGA (E-1).

Inputs
  * Upset rate per bit: E-6 gives 1 upset/day over the 256 MB EDAC RAM [ESTIMATE].
    [ASSUMPTION: a user flip-flop in the flash FPGA has the same per-bit upset rate as a
    RAM cell.] Sensitivity cases: D1's LEO range upper end, 10 upsets/day/GB, and the
    simulator's training rate, 12.96 upsets/day over 256 MB (NUMBERS H5c).
  * Flip-flop counts [ASSUMPTION, Ch. 13 text]: whole design 2000; watchdog and
    reconfiguration module 51, the Ch. 12 Listing 12.4 count (the part an upset can turn into an OBC reset or lock-out).
  * Mission: 3 years (series baseline design life). Clock 20 MHz (E-1).

Methods
  1. Simplex: Poisson, P(>=1 upset in t) = 1 - exp(-N lambda t).
  2. TMR without refresh, per bit: R_TMR = 3R^2 - 2R^3, R = exp(-lambda t); crossover at
     R = 1/2, t_c = ln 2 / lambda.
  3. TMR with repair (scrub or feedback voting) at rate mu: three-state Markov chain;
     closed form MTTF = 5/(6 lambda) + mu/(6 lambda^2) per triplet; checked by integrating
     the chain numerically. Limiting case mu = 0 gives 5/(6 lambda), below the simplex
     1/lambda.
  4. Per-clock feedback voting: failure needs two upsets in one triplet within one clock
     period T_c: rate ~ 3 lambda^2 T_c per triplet (first-order).
Writes ch13_tmr_reliability.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
DAY = 86400.0
YEAR = 365.25 * DAY
BITS_256MB = 256 * 2**20 * 8
CASES = {
    "estimate_E6": 1.0 / BITS_256MB,                 # upsets per bit per day
    "D1_upper_10_per_GB": 10.0 / (2**30 * 8),
    "simulator_training": 12.96 / BITS_256MB,
}
N_DESIGN = 2000
N_WATCHDOG = 51   # flip-flops of the watchdog listing in Ch. 12 (Listing 12.4)
MISSION_Y = 3.0
F_CLK = 20e6


def mttf_tmr_repair(lam, mu):
    return 5.0 / (6.0 * lam) + mu / (6.0 * lam**2)


def mttf_markov_numeric(lam, mu, t_end_factor=60.0):
    """Integrate P0' = -3l P0 + mu P1, P1' = 3l P0 - (2l+mu) P1; MTTF = int (P0+P1) dt."""
    a = np.array([[-3 * lam, mu], [3 * lam, -(2 * lam + mu)]])
    # MTTF = -[1 1] A^{-1} [1 0]^T (exact linear algebra) and a time integration check
    mttf_lin = float(-np.ones(2) @ np.linalg.solve(a, np.array([1.0, 0.0])))
    t_end = t_end_factor * mttf_lin
    sol = solve_ivp(lambda t, p: a @ p, (0, t_end), [1.0, 0.0], method="LSODA",
                    dense_output=True, rtol=1e-9, atol=1e-14)
    ts = np.linspace(0, t_end, 200001)
    ps = sol.sol(ts)
    mttf_int = float(np.trapezoid(ps[0] + ps[1], ts))
    return mttf_lin, mttf_int


def main():
    out = {"inputs": {"bits_256MB": BITS_256MB, "N_design": N_DESIGN,
                      "N_watchdog": N_WATCHDOG, "mission_years": MISSION_Y, "f_clk_Hz": F_CLK}}
    t_m = MISSION_Y * 365.25  # days
    for name, lam_day in CASES.items():
        lam_s = lam_day / DAY
        c = {"lambda_per_bit_per_day": lam_day,
             "lambda_per_bit_per_s": lam_s,
             "design_upsets_per_day": N_DESIGN * lam_day,
             "design_mtbu_years": 1.0 / (N_DESIGN * lam_day) / 365.25,
             "p_any_upset_design_mission": 1 - math.exp(-N_DESIGN * lam_day * t_m),
             "p_any_upset_watchdog_mission": 1 - math.exp(-N_WATCHDOG * lam_day * t_m),
             "expected_upsets_design_mission": N_DESIGN * lam_day * t_m,
             "tmr_no_refresh_crossover_years": math.log(2) / lam_day / 365.25}
        # TMR (no refresh) on the watchdog flops over the mission, versus simplex
        r = math.exp(-lam_day * t_m)
        r_tmr = 3 * r**2 - 2 * r**3
        c["p_fail_watchdog_simplex"] = 1 - r**N_WATCHDOG
        c["p_fail_watchdog_tmr_no_refresh"] = 1 - r_tmr**N_WATCHDOG
        # per-clock feedback voting
        tc = 1.0 / F_CLK
        rate_trip = 3 * lam_s**2 * tc
        c["feedback_voting_fail_rate_per_s_watchdog"] = N_WATCHDOG * rate_trip
        c["feedback_voting_p_fail_mission_watchdog"] = N_WATCHDOG * rate_trip * MISSION_Y * YEAR
        out[name] = c

    # Markov check at an exaggerated rate so the numbers are not all at the float limit
    lam = 1e-3   # per hour, illustrative
    checks = []
    for mu in (0.0, 1e-2, 1.0, 3.0):   # repair per hour (mu = 3/h ~ 20 min scrub)
        lin, integ = mttf_markov_numeric(lam, mu)
        checks.append({"lambda_per_h": lam, "mu_per_h": mu,
                       "closed_form_h": mttf_tmr_repair(lam, mu),
                       "markov_linear_h": lin, "markov_integrated_h": integ})
    out["markov_check"] = checks
    out["simplex_mttf_h_at_check_lambda"] = 1.0 / lam
    # Scrubbed TMR on a 20 min period with the estimate rate, per triplet
    lam_s = CASES["estimate_E6"] / DAY
    mu = 1.0 / (20 * 60)
    out["scrubbed_tmr_20min_mttf_years_per_triplet"] = mttf_tmr_repair(lam_s, mu) / YEAR
    # Area: flops and voters
    out["area_watchdog_tmr"] = {"flops_simplex": N_WATCHDOG, "flops_tmr": 3 * N_WATCHDOG,
                                "voters": N_WATCHDOG}
    out["area_counter16_tmr"] = {"flops_simplex": 16, "flops_tmr": 48, "voters": 16}
    (HERE / "ch13_tmr_reliability.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
