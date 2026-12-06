# Scrub period for an SRAM alternative to the EOSAT-1 payload FPGA, with the radenv upset rate

*engineering estimate*

| case | λ /bit/day | L_e /day | days between | P(interrupt) per orbit | interrupts over life | P(none over life) |
|---|---|---|---|---|---|---|
| D1_low | 1.25e-10 | 0.00125 | 800 | 8.2e-05 | 1.37 | 0.254 |
| D1_high | 1.25e-09 | 0.0125 | 80 | 0.00082 | 13.7 | 1.13e-06 |
| simulator | 4.95e-09 | 0.0495 | 20.2 | 0.00324 | 54.2 | 2.78e-24 |
| ch7_sdram | 3.255e-09 | 0.03255 | 30.72 | 0.00213 | 35.7 | 3.24e-16 |
| ch7_gr712_sram | 4.15e-07 | 4.15 | 0.241 | 0.238 | 4.55e+03 | 0 |
| radenv_total | 5.022e-09 | 0.05022 | 19.91 | 0.00329 | 55 | 1.26e-24 |

| scrub period | U simplex | outage (s/yr) | P(TMR defeated, life), G = 1 | P(TMR defeated, life), G = 100 |
|---|---|---|---|---|
| 1 s | 2.91e-07 | 9.171 | 1.07e-05 | 1.07e-07 |
| 10 s | 2.91e-06 | 91.71 | 0.000107 | 1.07e-06 |
| 60 s | 1.74e-05 | 550.3 | 0.000639 | 6.4e-06 |
| 600 s | 0.000174 | 5503 | 0.00638 | 6.4e-05 |
| 3600 s | 0.00105 | 3.302e+04 | 0.0377 | 0.000384 |
| 86400 s | 0.0251 | 7.924e+05 | 0.602 | 0.00917 |

## Checks

- **FAIL** simplex unavailability within the limit: 1.74e-05 / 1e-05
- **pass** P(TMR defeated over life), G = 1, within the limit: 0.000639 / 0.001

## NUMBERS rows

| Label | Value | Unit | Kind | Tool | Version | Inputs SHA-256 | Date | Check |
|---|---|---|---|---|---|---|---|---|
| Essential-upset rate (D1_low) | 0.00125 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | 6f57cc421237 | 2026-12-05 | N_c f_e lambda (engineering estimate) |
| Configuration upsets per day (D1_low) | 0.0125 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | 1e4b130d66d2 | 2026-12-05 | N_c lambda (engineering estimate) |
| Essential-upset rate (D1_high) | 0.0125 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | c76097979551 | 2026-12-05 | N_c f_e lambda (engineering estimate) |
| Configuration upsets per day (D1_high) | 0.125 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | 2b67b9493fd7 | 2026-12-05 | N_c lambda (engineering estimate) |
| Essential-upset rate (simulator) | 0.0495 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | bc0e34c385d4 | 2026-12-05 | N_c f_e lambda (engineering estimate) |
| Configuration upsets per day (simulator) | 0.495 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | ab3b02ae7f7d | 2026-12-05 | N_c lambda (engineering estimate) |
| Essential-upset rate (ch7_sdram) | 0.032549 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | 3426ac5ae69f | 2026-12-05 | N_c f_e lambda (engineering estimate) |
| Configuration upsets per day (ch7_sdram) | 0.32549 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | 366ac25a7fa9 | 2026-12-05 | N_c lambda (engineering estimate) |
| Essential-upset rate (ch7_gr712_sram) | 4.15 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | ad711f8f4090 | 2026-12-05 | N_c f_e lambda (engineering estimate) |
| Configuration upsets per day (ch7_gr712_sram) | 41.5 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | c016591b9db4 | 2026-12-05 | N_c lambda (engineering estimate) |
| Essential-upset rate (radenv_total) | 0.050219 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | ee3c4c0dae46 | 2026-12-05 | N_c f_e lambda (engineering estimate) |
| Configuration upsets per day (radenv_total) | 0.50219 | 1/day | estimated | c2o_fpga_flow | 0.1.0 | ce6632329157 | 2026-12-05 | N_c lambda (engineering estimate) |
| Simplex unavailability, scrub 1 s | 2.90619e-07 | - | estimated | c2o_fpga_flow | 0.1.0 | d8ab454e0bc7 | 2026-12-05 | L_e T / 2 (engineering estimate) |
| P(TMR defeated over life), scrub 1 s, G = 1 | 1.06613e-05 | - | estimated | c2o_fpga_flow | 0.1.0 | 6447c142a066 | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| P(TMR defeated over life), scrub 1 s, G = 100 | 1.06614e-07 | - | estimated | c2o_fpga_flow | 0.1.0 | 0773e7d372cb | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| Simplex unavailability, scrub 10 s | 2.90619e-06 | - | estimated | c2o_fpga_flow | 0.1.0 | 77cef13e7eb5 | 2026-12-05 | L_e T / 2 (engineering estimate) |
| P(TMR defeated over life), scrub 10 s, G = 1 | 0.000106608 | - | estimated | c2o_fpga_flow | 0.1.0 | 86461fc56a14 | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| P(TMR defeated over life), scrub 10 s, G = 100 | 1.06614e-06 | - | estimated | c2o_fpga_flow | 0.1.0 | c34b3b83d967 | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| Simplex unavailability, scrub 60 s | 1.74372e-05 | - | estimated | c2o_fpga_flow | 0.1.0 | df509904877c | 2026-12-05 | L_e T / 2 (engineering estimate) |
| P(TMR defeated over life), scrub 60 s, G = 1 | 0.000639477 | - | estimated | c2o_fpga_flow | 0.1.0 | 970ec8ba9e0d | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| P(TMR defeated over life), scrub 60 s, G = 100 | 6.3968e-06 | - | estimated | c2o_fpga_flow | 0.1.0 | dc0ef2c049c7 | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| Simplex unavailability, scrub 600 s | 0.000174372 | - | estimated | c2o_fpga_flow | 0.1.0 | b18d78ea2720 | 2026-12-05 | L_e T / 2 (engineering estimate) |
| P(TMR defeated over life), scrub 600 s, G = 1 | 0.0063764 | - | estimated | c2o_fpga_flow | 0.1.0 | eb26f8daae94 | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| P(TMR defeated over life), scrub 600 s, G = 100 | 6.39661e-05 | - | estimated | c2o_fpga_flow | 0.1.0 | 99e0756cb20f | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| Simplex unavailability, scrub 3600 s | 0.00104623 | - | estimated | c2o_fpga_flow | 0.1.0 | be9cf848ba35 | 2026-12-05 | L_e T / 2 (engineering estimate) |
| P(TMR defeated over life), scrub 3600 s, G = 1 | 0.0376537 | - | estimated | c2o_fpga_flow | 0.1.0 | 56a285223430 | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| P(TMR defeated over life), scrub 3600 s, G = 100 | 0.000383735 | - | estimated | c2o_fpga_flow | 0.1.0 | 3298486d1af1 | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| Simplex unavailability, scrub 86400 s | 0.0251095 | - | estimated | c2o_fpga_flow | 0.1.0 | 860b36af0636 | 2026-12-05 | L_e T / 2 (engineering estimate) |
| P(TMR defeated over life), scrub 86400 s, G = 1 | 0.601936 | - | estimated | c2o_fpga_flow | 0.1.0 | 2c6a3a914764 | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| P(TMR defeated over life), scrub 86400 s, G = 100 | 0.00916912 | - | estimated | c2o_fpga_flow | 0.1.0 | d5a8748b17a4 | 2026-12-05 | 1 - exp(-L_e² T t / 3G) (engineering estimate) |
| Scrub period for T_for_U_1e-05_s | 34.4093 | s | estimated | c2o_fpga_flow | 0.1.0 | 51f847a46f51 | 2026-12-05 | closed-form inversion (engineering estimate) |
| Scrub period for T_for_U_1e-06_s | 3.44093 | s | estimated | c2o_fpga_flow | 0.1.0 | f22e6e8932f5 | 2026-12-05 | closed-form inversion (engineering estimate) |
| Scrub period for T_for_Ptmr_0.001_G1_s | 93.8436 | s | estimated | c2o_fpga_flow | 0.1.0 | a7c962720a81 | 2026-12-05 | closed-form inversion (engineering estimate) |
| Scrub period for T_for_Ptmr_0.001_G100_s | 9384.36 | s | estimated | c2o_fpga_flow | 0.1.0 | f7da7e35647b | 2026-12-05 | closed-form inversion (engineering estimate) |
| Full configuration readback (configuration port) | 0.03125 | s | calculated | c2o_fpga_flow | 0.1.0 | ccef84b86ab9 | 2026-12-05 | 12.5 MB / 400 MB/s |
| Full blind scrub from external memory | 0.5 | s | calculated | c2o_fpga_flow | 0.1.0 | f31f90036c2a | 2026-12-05 | 12.5 MB / 25 MB/s |
| TMR law, Monte Carlo over analytic | 0.988049 | - | calculated | c2o_fpga_flow | 0.1.0 | 585971b95b76 | 2026-12-05 | P = 0.0790 against 0.0800, standard error 0.0019; first-order formula |

## Result

```yaml
inputs:
  config_bits: 100000000.0
  essential_fraction: 0.1
  orbit_period_s: 5669.291338582677
  life_days: 1095.75
  central: radenv_total
rates:
  D1_low:
    lambda_bit_per_day: 1.25e-10
    config_upsets_per_day: 0.012500000000000002
    config_upsets_life: 13.696875000000002
    le_per_day: 0.0012500000000000002
    mean_days_between: 799.9999999999999
    interrupts_life: 1.3696875000000002
    p_no_interrupt_life: 0.2541863803865195
    p_interrupt_per_orbit: 8.201763374528627e-05
  D1_high:
    lambda_bit_per_day: 1.2499999999999998e-09
    config_upsets_per_day: 0.125
    config_upsets_life: 136.96875
    le_per_day: 0.0125
    mean_days_between: 80.0
    interrupts_life: 13.696875
    p_no_interrupt_life: 1.1259594965343636e-06
    p_interrupt_per_orbit: 0.000819873693499182
  simulator:
    lambda_bit_per_day: 4.95e-09
    config_upsets_per_day: 0.49499999999999994
    config_upsets_life: 542.3962499999999
    le_per_day: 0.04949999999999999
    mean_days_between: 20.202020202020208
    interrupts_life: 54.23962499999999
    p_no_interrupt_life: 2.779906327127882e-24
    p_interrupt_per_orbit: 0.0032427623480932462
  ch7_sdram:
    lambda_bit_per_day: 3.2549e-09
    config_upsets_per_day: 0.32549
    config_upsets_life: 356.6556675
    le_per_day: 0.032549
    mean_days_between: 30.72291007404221
    interrupts_life: 35.66556675
    p_no_interrupt_life: 3.240717441666353e-16
    p_interrupt_per_orbit: 0.002133482039837529
  ch7_gr712_sram:
    lambda_bit_per_day: 4.1500000000000005e-07
    config_upsets_per_day: 41.5
    config_upsets_life: 45473.625
    le_per_day: 4.15
    mean_days_between: 0.24096385542168672
    interrupts_life: 4547.3625
    p_no_interrupt_life: 0.0
    p_interrupt_per_orbit: 0.23838165723800697
  radenv_total:
    lambda_bit_per_day: 5.0219e-09
    config_upsets_per_day: 0.50219
    config_upsets_life: 550.2746925
    le_per_day: 0.050219
    mean_days_between: 19.912782014775285
    interrupts_life: 55.027469249999996
    p_no_interrupt_life: 1.2643687450476917e-24
    p_interrupt_per_orbit: 0.003289786727914392
le_per_day_fe_range:
  '0.05': 0.0251095
  '0.3': 0.15065699999999999
scrub:
  1 s:
    period_s: 1.0
    U_simplex: 2.9061921296296295e-07
    outage_s_per_year: 9.171244875
    tmr_rate_G1: 1.1261270259094935e-13
    P_tmr_life_G1: 1.0661303037757262e-05
    P_tmr_orbit_G1: 6.38434219209457e-10
    tmr_rate_G100: 1.1261270259094935e-15
    P_tmr_life_G100: 1.0661359301529478e-07
    P_tmr_orbit_G100: 6.384342194112182e-12
  10 s:
    period_s: 10.0
    U_simplex: 2.9061921296296296e-06
    outage_s_per_year: 91.71244875
    tmr_rate_G1: 1.1261270259094934e-12
    P_tmr_life_G1: 0.00010660791567077503
    P_tmr_orbit_G1: 6.384342173752648e-09
    tmr_rate_G100: 1.1261270259094934e-14
    P_tmr_life_G100: 1.0661354186624734e-06
    P_tmr_orbit_G100: 6.384342193928761e-11
  60 s:
    period_s: 60.0
    U_simplex: 1.7437152777777777e-05
    outage_s_per_year: 550.2746925
    tmr_rate_G1: 6.756762155456961e-12
    P_tmr_life_G1: 0.0006394770395399651
    P_tmr_orbit_G1: 3.8306052431118524e-08
    tmr_rate_G100: 6.756762155456961e-14
    P_tmr_life_G100: 6.396795462328114e-06
    P_tmr_orbit_G100: 3.83060531574586e-10
  600 s:
    period_s: 600.0
    U_simplex: 0.00017437152777777777
    outage_s_per_year: 5502.7469249999995
    tmr_rate_G1: 6.756762155456961e-11
    P_tmr_life_G1: 0.006376399850754338
    P_tmr_orbit_G1: 3.830604582802776e-07
    tmr_rate_G100: 6.756762155456961e-13
    P_tmr_life_G100: 6.396611330004243e-05
    P_tmr_orbit_G100: 3.830605309142768e-09
  3600 s:
    period_s: 3600.0
    U_simplex: 0.0010462291666666667
    outage_s_per_year: 33016.48155
    tmr_rate_G1: 4.054057293274177e-10
    P_tmr_life_G1: 0.03765368233906548
    P_tmr_orbit_G1: 2.2983605486530695e-06
    tmr_rate_G100: 4.054057293274177e-12
    P_tmr_life_G100: 0.0003837353100797992
    P_tmr_orbit_G100: 2.2983631634753554e-08
  86400 s:
    period_s: 86400.0
    U_simplex: 0.0251095
    outage_s_per_year: 792395.5572
    tmr_rate_G1: 9.729737503858024e-09
    P_tmr_life_G1: 0.6019356059761827
    P_tmr_orbit_G1: 5.5159195232952355e-05
    tmr_rate_G100: 9.729737503858025e-11
    P_tmr_life_G100: 0.009169119810651962
    P_tmr_orbit_G100: 5.516070134378488e-07
targets:
  T_for_U_1e-05_s: 34.40928732153169
  T_for_U_1e-06_s: 3.440928732153169
  T_for_Ptmr_0.001_G1_s: 93.84359460679023
  T_for_Ptmr_0.001_G100_s: 9384.359460679025
port:
  bytes_per_s: 400000000.0
  config_bytes: 12500000.0
  t_pass_s: 0.03125
  duty_pct:
    1 s: 3.125
    10 s: 0.3125
    60 s: 0.052083333333333336
    600 s: 0.005208333333333333
    3600 s: 0.0008680555555555555
    86400 s: 3.616898148148148e-05
blind_scrub:
  bytes_per_s: 25000000.0
  config_bytes: 12500000.0
  t_pass_s: 0.5
  duty_pct:
    1 s: 50.0
    10 s: 5.0
    60 s: 0.8333333333333334
    600 s: 0.08333333333333333
    3600 s: 0.013888888888888888
    86400 s: 0.0005787037037037037
monte_carlo:
  p_mc: 0.079
  p_analytic: 0.07995558537067673
  ratio: 0.9880485476249519
  std_err: 0.0019073410811913008
  LT_over_3G: 0.004166666666666667
  seed: 1111
  runs: 20000
```
