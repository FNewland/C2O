# CHANGES — Chapter 15

## 2026-12-01 — Draft pass 1

- Wrote `chapters/15_operations.md` (about 5 600 words): limit derivation rule, limits audit (WE15.1), rate and
  heater-power monitoring, imaging duty vs FPA readiness (WE15.2), preheat, safe mode and load shed rules,
  decontamination, heater FDIR, stuck-heater timeline (WE15.3), anomaly signatures behind CTG-004/EMG-006, seasonal
  trend and coating-degradation signature (WE15.4), hand-over package; 7 problems; figures 15.1–15.3.
- Scripts: `ch15_limits_audit.py`, `ch15_fpa_duty.py`, `ch15_stuck_heater.py`, `ch15_trends.py`, `ch15_problems.py`;
  figure scripts `fig_S2_15_1_limits.py`, `fig_S2_15_2_fpa_duty.py`, `fig_S2_15_3_stuck_heater.py`.
- Plan deviation: extra figure 15.3 and extra scripts (stuck heater, trends) for plan problems 2 and 5.

## Design-review findings raised (provisional IDs)

- **S2-DR-15a** — OBC MCS red-high +70 °C exceeds the iOBC +65 °C rating (series baseline finding owned by S2).
  Proposed red −20/+60, yellow −10…−15/+55.
- **S2-DR-15b** — Thermal limits written inconsistently across `mcs/limits.yaml`, S12 definitions, TCS event
  thresholds and the CTG-004 card (OBC +55 vs +60; battery +42/+45/+50; FPA −45/−15 vs −22/+14; TCS battery alarm
  −10/+50 outside red). Proposed: one derived source, as `fpa_envelope`.
- **S2-DR-15c** — Runaway rate threshold 2.0 °C/min exceeds the stuck-heater rate bound of battery (0.89) and OBC
  (0.76 K/min) and is exceeded by every catbed preheat (14.4 K/min).
- **S2-DR-15d** — Ground limit on total heater power 0x0411 (red 14 W) is below a routine preheat with the battery
  heater on (20 W); onboard S12 limit 24.5 W.
- **S2-DR-15e** — Thermally sustainable imaging duty (hot: 2.8 % at setpoint, 18.3 % ready; nominal 15.5 %/33.3 %)
  is far below the power-sustainable 77.9–83.7 %; planner needs a seasonal thermal imaging budget.
- **S2-DR-15f** — A stuck-on battery heater in the hot case passes red in 34 min and +50 °C in 86 min; no onboard
  action removes heater power (FDIR only commands the heater off, then TX off at 45 °C and payload off at 50 °C).
  Options: onboard line-5 shed; series mechanical thermostat; both.

- Final IDs (Appendix F): 15a → S2-DR-01 (merged with Ch 1 and Ch 12), 15b → S2-DR-14, 15c → S2-DR-15, 15d → S2-DR-16,
  15e → S2-DR-17, 15f → S2-DR-18. WE15.2 extended with Chapter 2's TM 90-min hot set; WE15.4 dates corrected (see
  CHANGES_ch13.md last-agent pass).
