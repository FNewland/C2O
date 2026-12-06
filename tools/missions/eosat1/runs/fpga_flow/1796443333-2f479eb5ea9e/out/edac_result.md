# EOSAT-1 OBC SDRAM: EDAC with scrubbing (S6 Ch 8, WE8.1)

| case | scrub | upsets per day | uncorrectable words per year | MTBUE (yr) |
|---|---|---|---|---|
| simulator | 20 min | 12.96 | 6.348e-06 | 1.575e+05 |
| simulator | 24 h | 12.96 | 0.0004571 | 2188 |
| physics_quiet_LIS | 20 min | 13 | 6.386e-06 | 1.566e+05 |
| physics_quiet_LIS | 24 h | 13 | 0.0004598 | 2175 |
| physics_quiet_FF400 | 20 min | 6.328 | 1.513e-06 | 6.608e+05 |
| physics_quiet_FF400 | 24 h | 6.328 | 0.000109 | 9178 |
| physics_worst_week | 20 min | 302.7 | 0.003463 | 288.7 |
| physics_worst_week | 24 h | 302.7 | 0.2494 | 4.01 |

## Checks

- **pass** uncorrectable words per year (simulator) within the limit: 6.35e-06 / 0.001 /yr

## NUMBERS rows

| Label | Value | Unit | Kind | Tool | Version | Inputs SHA-256 | Date | Check |
|---|---|---|---|---|---|---|---|---|
| Uncorrectable words per year, simulator, scrub 20 min | 6.34831e-06 | 1/yr | calculated | c2o_fpga_flow | 0.1.0 | 285078542952 | 2026-12-05 | λ² T / 2W = 6.348e-06 |
| Mean time between uncorrectable words, simulator, scrub 20 min | 157522 | yr | calculated | c2o_fpga_flow | 0.1.0 | 285078542952 | 2026-12-05 | 1 / UE rate |
| Uncorrectable words per year, simulator, scrub 24 h | 0.000457078 | 1/yr | calculated | c2o_fpga_flow | 0.1.0 | 41bb9fe7ee60 | 2026-12-05 | λ² T / 2W = 0.0004571 |
| Mean time between uncorrectable words, simulator, scrub 24 h | 2187.81 | yr | calculated | c2o_fpga_flow | 0.1.0 | 41bb9fe7ee60 | 2026-12-05 | 1 / UE rate |
| Expected uncorrectable words without scrubbing, simulator, 2 yr | 0.667728 | words | calculated | c2o_fpga_flow | 0.1.0 | 5abc00325124 | 2026-12-05 | rate x duration with T = duration (T^2 law) |
| Expected uncorrectable words without scrubbing, simulator, 3 yr | 1.50232 | words | calculated | c2o_fpga_flow | 0.1.0 | e197c292fa68 | 2026-12-05 | rate x duration with T = duration (T^2 law) |
| Uncorrectable words per year, physics_quiet_LIS, scrub 20 min | 6.38568e-06 | 1/yr | calculated | c2o_fpga_flow | 0.1.0 | 65e734a972d8 | 2026-12-05 | λ² T / 2W = 6.386e-06 |
| Mean time between uncorrectable words, physics_quiet_LIS, scrub 20 min | 156600 | yr | calculated | c2o_fpga_flow | 0.1.0 | 65e734a972d8 | 2026-12-05 | 1 / UE rate |
| Uncorrectable words per year, physics_quiet_LIS, scrub 24 h | 0.000459769 | 1/yr | calculated | c2o_fpga_flow | 0.1.0 | 225c94673c91 | 2026-12-05 | λ² T / 2W = 0.0004598 |
| Mean time between uncorrectable words, physics_quiet_LIS, scrub 24 h | 2175.01 | yr | calculated | c2o_fpga_flow | 0.1.0 | 225c94673c91 | 2026-12-05 | 1 / UE rate |
| Expected uncorrectable words without scrubbing, physics_quiet_LIS, 2 yr | 0.671659 | words | calculated | c2o_fpga_flow | 0.1.0 | a009e7321ee0 | 2026-12-05 | rate x duration with T = duration (T^2 law) |
| Expected uncorrectable words without scrubbing, physics_quiet_LIS, 3 yr | 1.51116 | words | calculated | c2o_fpga_flow | 0.1.0 | ba46173c314e | 2026-12-05 | rate x duration with T = duration (T^2 law) |
| Uncorrectable words per year, physics_quiet_FF400, scrub 20 min | 1.51327e-06 | 1/yr | calculated | c2o_fpga_flow | 0.1.0 | 76fe5ca03013 | 2026-12-05 | λ² T / 2W = 1.513e-06 |
| Mean time between uncorrectable words, physics_quiet_FF400, scrub 20 min | 660819 | yr | calculated | c2o_fpga_flow | 0.1.0 | 76fe5ca03013 | 2026-12-05 | 1 / UE rate |
| Uncorrectable words per year, physics_quiet_FF400, scrub 24 h | 0.000108956 | 1/yr | calculated | c2o_fpga_flow | 0.1.0 | 8be7b3a9f8bd | 2026-12-05 | λ² T / 2W = 0.000109 |
| Mean time between uncorrectable words, physics_quiet_FF400, scrub 24 h | 9178.05 | yr | calculated | c2o_fpga_flow | 0.1.0 | 8be7b3a9f8bd | 2026-12-05 | 1 / UE rate |
| Expected uncorrectable words without scrubbing, physics_quiet_FF400, 2 yr | 0.159177 | words | calculated | c2o_fpga_flow | 0.1.0 | f77425f1795a | 2026-12-05 | rate x duration with T = duration (T^2 law) |
| Expected uncorrectable words without scrubbing, physics_quiet_FF400, 3 yr | 0.35814 | words | calculated | c2o_fpga_flow | 0.1.0 | f0e696e384ac | 2026-12-05 | rate x duration with T = duration (T^2 law) |
| Uncorrectable words per year, physics_worst_week, scrub 20 min | 0.0034635 | 1/yr | calculated | c2o_fpga_flow | 0.1.0 | f2df5853fc33 | 2026-12-05 | λ² T / 2W = 0.003463 |
| Mean time between uncorrectable words, physics_worst_week, scrub 20 min | 288.725 | yr | calculated | c2o_fpga_flow | 0.1.0 | f2df5853fc33 | 2026-12-05 | 1 / UE rate |
| Uncorrectable words per year, physics_worst_week, scrub 24 h | 0.249371 | 1/yr | calculated | c2o_fpga_flow | 0.1.0 | bda462f07f43 | 2026-12-05 | λ² T / 2W = 0.2494 |
| Mean time between uncorrectable words, physics_worst_week, scrub 24 h | 4.01009 | yr | calculated | c2o_fpga_flow | 0.1.0 | bda462f07f43 | 2026-12-05 | 1 / UE rate |
| Expected uncorrectable words without scrubbing, physics_worst_week, 2 yr | 363.533 | words | calculated | c2o_fpga_flow | 0.1.0 | 4b8c28f984b7 | 2026-12-05 | rate x duration with T = duration (T^2 law) |
| Expected uncorrectable words without scrubbing, physics_worst_week, 3 yr | 817.052 | words | calculated | c2o_fpga_flow | 0.1.0 | ce7fc32eaa00 | 2026-12-05 | rate x duration with T = duration (T^2 law) |
| Longest scrub period for 1e-3 /yr (physics_worst_week) | 0.0962418 | h | calculated | c2o_fpga_flow | 0.1.0 | 5f0c4488cc4d | 2026-12-05 | 2 W target / λ² = 0.09624 h |
| Expected uncorrectable words during worst_week, scrub 20 min | 6.63778e-05 | words | calculated | c2o_fpga_flow | 0.1.0 | ad0650ad22fe | 2026-12-05 | uncorrectable rate x duration |
| Expected uncorrectable words during worst_week, scrub 24 h | 0.00477919 | words | calculated | c2o_fpga_flow | 0.1.0 | 0568ecf86b11 | 2026-12-05 | uncorrectable rate x duration |
| RS(12,8) GF(16) uncorrectable words per year, simulator, scrub 20 min | 8.08331e-15 | 1/yr | estimated | c2o_fpga_flow | 0.1.0 | d2bafa8b97f9 | 2026-12-05 | binomial over symbols; per-bit rate from the word model (engineering estimate) |
| RS(12,8) GF(16) uncorrectable words per year, simulator, scrub 24 h | 4.19039e-11 | 1/yr | estimated | c2o_fpga_flow | 0.1.0 | d2bafa8b97f9 | 2026-12-05 | binomial over symbols; per-bit rate from the word model (engineering estimate) |
| RS(12,8) GF(16) uncorrectable words per year, physics_quiet_LIS, scrub 20 min | 8.1548e-15 | 1/yr | estimated | c2o_fpga_flow | 0.1.0 | d2bafa8b97f9 | 2026-12-05 | binomial over symbols; per-bit rate from the word model (engineering estimate) |
| RS(12,8) GF(16) uncorrectable words per year, physics_quiet_LIS, scrub 24 h | 4.22745e-11 | 1/yr | estimated | c2o_fpga_flow | 0.1.0 | d2bafa8b97f9 | 2026-12-05 | binomial over symbols; per-bit rate from the word model (engineering estimate) |
| RS(12,8) GF(16) uncorrectable words per year, physics_quiet_FF400, scrub 20 min | 9.40759e-16 | 1/yr | estimated | c2o_fpga_flow | 0.1.0 | d2bafa8b97f9 | 2026-12-05 | binomial over symbols; per-bit rate from the word model (engineering estimate) |
| RS(12,8) GF(16) uncorrectable words per year, physics_quiet_FF400, scrub 24 h | 4.87689e-12 | 1/yr | estimated | c2o_fpga_flow | 0.1.0 | d2bafa8b97f9 | 2026-12-05 | binomial over symbols; per-bit rate from the word model (engineering estimate) |
| RS(12,8) GF(16) uncorrectable words per year, physics_worst_week, scrub 20 min | 1.03009e-10 | 1/yr | estimated | c2o_fpga_flow | 0.1.0 | d2bafa8b97f9 | 2026-12-05 | binomial over symbols; per-bit rate from the word model (engineering estimate) |
| RS(12,8) GF(16) uncorrectable words per year, physics_worst_week, scrub 24 h | 5.33997e-07 | 1/yr | estimated | c2o_fpga_flow | 0.1.0 | d2bafa8b97f9 | 2026-12-05 | binomial over symbols; per-bit rate from the word model (engineering estimate) |
| RS(12,8) GF(16) uncorrectable words during worst_week, scrub 20 min | 1.97416e-12 | words | estimated | c2o_fpga_flow | 0.1.0 | d2bafa8b97f9 | 2026-12-05 | binomial over symbols; per-bit rate from the word model (engineering estimate) |
| RS(12,8) GF(16) uncorrectable words during worst_week, scrub 24 h | 1.0234e-08 | words | estimated | c2o_fpga_flow | 0.1.0 | d2bafa8b97f9 | 2026-12-05 | binomial over symbols; per-bit rate from the word model (engineering estimate) |
| Scrub engine minimum full pass | 3.35544 | s | calculated | c2o_fpga_flow | 0.1.0 | fea48d45498b | 2026-12-05 | W × cycles / f |
| Scrub engine gap for the period | 1426.51 | cycles | calculated | c2o_fpga_flow | 0.1.0 | fea48d45498b | 2026-12-05 | T f / W − cycles |
| Scrub engine duty | 0.27962 | % | calculated | c2o_fpga_flow | 0.1.0 | fea48d45498b | 2026-12-05 | pass / T |
| Scrub bandwidth | 223.696 | kB/s | calculated | c2o_fpga_flow | 0.1.0 | fea48d45498b | 2026-12-05 | bytes / T |
| Multiple-bit error rate (Poisson word model) | 2.08704e-13 | 1/day | calculated | c2o_fpga_flow | 0.1.0 | 5025c49eb12f | 2026-12-05 | SEU² t / N = 4.17e-13 /day |
| P(>=2) by Monte Carlo at x = 0.01 | 5.10375e-05 | - | calculated | c2o_fpga_flow | 0.1.0 | 12fd3d5a835f | 2026-12-05 | 1 − e^−x (1 + x) = 4.9668e-05 |

## Result

```yaml
rates:
  simulator:
    upsets_per_day: 12.959999999999999
    scrub:
      20 min:
        ue_per_year: 6.348305929276398e-06
        approx_ue_per_year: 6.348305940628051e-06
        mtbue_years: 157522.33920994785
        x: 2.682209014892578e-09
      24 h:
        ue_per_year: 0.00045707796887824235
        approx_ue_per_year: 0.00045707802772521967
        mtbue_years: 2187.8105445646247
        x: 1.931190490722656e-07
    no_scrub:
      2 yr: 0.6677281967687787
      3 yr: 1.5023177963810301
  physics_quiet_LIS:
    upsets_per_day: 12.998093388643127
    scrub:
      20 min:
        ue_per_year: 6.385679986154571e-06
        approx_ue_per_year: 6.385679997606633e-06
        mtbue_years: 156600.39371972907
        x: 2.6900928444007882e-09
      24 h:
        ue_per_year: 0.00045976890046026505
        approx_ue_per_year: 0.00045976895982767756
        mtbue_years: 2175.005745275335
        x: 1.9368668479685675e-07
    no_scrub:
      2 yr: 0.6716590931706724
      3 yr: 1.5111616885267274
  physics_quiet_FF400:
    upsets_per_day: 6.327537339986103
    scrub:
      20 min:
        ue_per_year: 1.513272982027112e-06
        approx_ue_per_year: 1.5132729833482503e-06
        mtbue_years: 660819.304829222
        x: 1.3095507481003186e-09
      24 h:
        ue_per_year: 0.00010895564795229142
        approx_ue_per_year: 0.00010895565480107403
        mtbue_years: 9178.046469310812
        x: 9.428765386322294e-08
    no_scrub:
      2 yr: 0.1591769024186115
      3 yr: 0.35813980785897714
  physics_worst_week:
    upsets_per_day: 302.7147718377115
    scrub:
      20 min:
        ue_per_year: 0.003463498910447404
        approx_ue_per_year: 0.003463499055106271
        mtbue_years: 288.7253687257038
        x: 6.265002237378547e-08
      24 h:
        ue_per_year: 0.2493711820573789
        approx_ue_per_year: 0.24937193196765153
        mtbue_years: 4.010086457263156
        x: 4.510801610912554e-06
    no_scrub:
      2 yr: 363.53302974530396
      3 yr: 817.0516989454344
max_scrub_period_h:
  exact: 0.09624178671612356
  approx: 0.09624178555553427
  rate: physics_worst_week
events:
  worst_week:
    20 min: 6.63778025273972e-05
    24 h: 0.004779187609587001
symbol_code:
  name: RS(12,8) GF(16)
  rates:
    simulator:
      20 min: 8.083311116344533e-15
      24 h: 4.190387807478622e-11
    physics_quiet_LIS:
      20 min: 8.154798771713527e-15
      24 h: 4.2274470000479586e-11
    physics_quiet_FF400:
      20 min: 9.40759127241105e-16
      24 h: 4.876894931934112e-12
    physics_worst_week:
      20 min: 1.0300898557355206e-10
      24 h: 5.339965713424949e-07
  events:
    worst_week:
      20 min: 1.9741626256396013e-12
      24 h: 1.0234020532231249e-08
scrub_engine:
  min_full_pass_s: 3.3554432
  gap_cycles: 1426.511474609375
  duty: 0.0027962026666666666
  bandwidth_kB_s: 223.69621333333336
  share_of_bus_peak_pct: 0.06990506666666667
mbe_per_day:
  poisson: 2.0870404411648834e-13
  pair_bound: 4.1740808823529404e-13
monte_carlo:
  p_mc: 5.10375e-05
  p_analytic: 4.966791334026594e-05
  x: 0.01
  words: 200000
  trials: 400
  seed: 11
```
