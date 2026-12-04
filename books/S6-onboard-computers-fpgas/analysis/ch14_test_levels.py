#!/usr/bin/env python3
"""S6 Ch 14 -- unit test levels for the EOSAT-1 OBC (tools/testlevels, GEVS GSFC-STD-7000B) and
the statistics used to size radiation and fault-injection campaigns.

Test levels: tools/testlevels (MIT, C2O tool T5) -- protoflight random = envelope of MPE + 3 dB
(SpaceX MPE 5.57 grms, series baseline) and GEVS workmanship, 60 s per axis; GEVS thermal ranges
from the V1 predicted OBC range -12.6..+33 C; GEVS thermal-cycle counts and dwell.
Statistics (closed form, checked by Monte Carlo):
  zero-event upper bound on a cross section: sigma_UL = -ln(1 - CL) / Phi
  zero-failure demonstration of coverage p at confidence CL: n = ln(1 - CL) / ln(p)
  relative precision of a measured cross section with N events: 1 / sqrt(N)
"""
import json, math, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools" / "testlevels" / "src"))
from c2o_testlevels import PSD, random_level, workmanship, gevs_ranges, TempRange  # noqa
from c2o_testlevels import thermal  # noqa
R = {}
mpe = PSD.from_points([(20, .01), (50, .015), (700, .015), (800, .03), (925, .03), (2000, .00644)])
R["mpe_grms"] = mpe.grms()
pf = random_level(mpe, "protoflight", "gevs")
R["protoflight_grms"] = pf.grms
R["protoflight_duration_s_per_axis"] = pf.duration_s
R["workmanship_grms"] = workmanship("gevs").grms()
rng = gevs_ranges(TempRange.from_c(-12.6, 33.0))
R["obc_ranges_C"] = {k: [round(x, 1) for x in v.c] for k, v in rng.ranges.items()}
for key in ("total_minimum", "before_system", "subsystem_minimum", "system"):
    n, rule = thermal.cycles("gevs", key)
    R[f"gevs_cycles_{key}"] = n
# OBC unit rating against the protoflight range (E10/EXT ch13: -40..+85 C industrial parts)
lo, hi = rng["protoflight"].c
R["margin_to_unit_rating_cold_K"] = lo - (-40.0)
R["margin_to_unit_rating_hot_K"] = 85.0 - hi
R["margin_to_mcs_red_low_K"] = lo - (-20.0)
# radiation statistics
CL = 0.95
R["zero_event_factor_95"] = -math.log(1 - CL)
target_sigma = 1e-10       # cm^2 per device, illustrative SEL bound for a COTS SDRAM
R["fluence_for_sigma_UL_1e-10"] = -math.log(1 - CL) / target_sigma
# precision: 10 % relative (1 sigma) needs N = 100 events; device SEFI cross section 1e-10 cm^2
# [ASSUMPTION: illustrative value for a COTS SDRAM, not a measured figure]
sig_dev = 1e-10
R["events_for_10pct"] = 100
R["fluence_for_100_events"] = 100 / sig_dev
flux = 1e8                 # p/cm^2/s [ASSUMPTION: a typical proton-facility flux]
R["beam_seconds_at_1e8"] = R["fluence_for_100_events"] / flux
R["beam_hours_at_1e8"] = R["beam_seconds_at_1e8"] / 3600
# fault-injection demonstration
for p in (0.99, 0.999):
    R[f"n_zero_failure_p{p}"] = math.ceil(math.log(1 - CL) / math.log(p))
# Monte Carlo check of the zero-failure rule at p = 0.99, n = 299
rr = random.Random(5); n = R["n_zero_failure_p0.99"]; trials = 20000
passes = sum(all(rr.random() < 0.99 for _ in range(n)) for _ in range(trials))
R["mc_prob_pass_if_p_exactly_0.99"] = passes / trials
(HERE / "results_ch14_levels.json").write_text(json.dumps(R, indent=1))
print(json.dumps(R, indent=1))
