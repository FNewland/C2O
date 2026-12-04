# NUMBERS — Chapter 15 (operations)

Run 2026-12-01. Scripts: `ch15_limits_audit.py`, `ch15_stuck_heater.py`, `ch15_fpa_duty.py`, `ch15_trends.py`,
`ch15_problems.py` (reads the others).

## WE15.1 limits audit (`ch15_limits_audit.py`, reads configuration at run time)

| Number | Value | Check |
|---|---|---|
| Stuck-heater rate P/C: battery / OBC / catbed | 0.89 / 0.76 / 14.4 K/min | adiabatic upper bound |
| Onboard response time | 68 s (60 s HK + 8 s check) | [Cfg] hk_structures SID 3, limits check_interval_s |
| Ground response | 90 min | [ASSUMPTION] one contact gap |
| Rise in 68 s: OBC / battery | 0.86 / 1.01 K | |
| Rise in 90 min: OBC / battery | 68.6 / 80.0 K | |
| OBC red margin to AFT (cold / hot) | +5 / −5 K | fails check A (red-high 70 > 65) |
| Battery red margin | 0 / 0 K | |
| Rule-of-15.1.2 OBC red / yellow | −20/+60, −15/+55 | |
| Rate monitor 2.0 °C/min fires for: | catbed only | |
| Heater power: MCS yellow/red high; S12 high; installed; battery+catbed | 12.5 / 14 W; 24.5 W; 24 W; 20 W | |
| Unmonitored temperatures | 0x0400–0x0405 (0x0409 mirrored at 0x0B05) | |
| Battery other definitions: S12 0x0407 WARNING; TCS warn/alarm; CTG-004 | −10/45; 0/40, −10/50; 2/42 | FDIR heater-off at >42 (fdir.yaml) |
| FPA CTG-004 yellow vs MCS | −45/−15 vs −22/+14 | |

## WE15.2 FPA duty (`ch15_fpa_duty.py`)

| Number | Value | Check |
|---|---|---|
| UA, ηP | 0.833 W/K, 3.45 W | [Cfg] 100/120; 0.23 × 15 |
| Floor at sink +12 °C idle / imaging | −20.35 / −19.24 °C | tcs.yaml comment: −20.35 / −19.24: exact |
| Sink max for −15 °C hold (imaging) / ready (−10 °C) | +16.51 / +21.83 °C | brentq on floor |
| d = 1, hot loads: imager mean / max, floor max | +38.03 / +38.97 °C, +6.14 °C | [Sim] +37.9 °C, FPA +5.1 mean (+6.0 max) |
| Hot env: d_max hold / ready | 2.77 % (2.62 min) / 18.3 % (17.31 min) | bisection, 8 halvings |
| Nominal env: d_max hold / ready | 15.5 % (14.69 min) / 33.3 % (31.48 min) | |
| Power-sustainable duty | 77.9–83.7 % | O1 NUMBER_LOG |
| Floor slope | 2–3 K per 10 % duty | sweep |

## WE15.3 stuck battery heater (`ch15_stuck_heater.py`)

| Case | Before | to +40 / +45 / +50 | final orbit mean / max |
|---|---|---|---|
| Nominal (network) | +9.7 °C | 113 / 316 min / not reached | +43.2 / +45.9 °C |
| Hot (network) | +21.8 °C | 23.5 / 33.6 / 85.6 min | +58.6 / +61.3 °C |
| Hot single node (τ 1800 s, T∞ +48.5 °C) | | 34.4 / 61.2 min / not reached | second method; slower because mounts held fixed |
| OBC stuck, hot | +32.3 °C | not reached (final max +46.9 °C) | |

## Catbed preheat (`ch15_problems.py`)

τ 1199 s; from +8 °C: T∞ 295.8 °C, 20.0 min, 4.0 Wh; from −11.7 °C: 24.1 min, 4.8 Wh. Check: authority 12/0.0417 = 288 K (tcs.yaml).

## WE15.4 seasons and degradation (`ch15_trends.py`)

| Number | Value | Check |
|---|---|---|
| Dates (NUMBER_LOG days 345, 95 from epoch 2026-08-20) | 2027-07-31 (β −31.2°), 2026-11-23 (β −20.8°) | Ch. 2: 30 July, 22 November |
| S on those dates | 1320.4 / 1395.7 W/m² | e = 0.0167, perihelion day 3 |
| −Y orbit-average July / November | +9.86 / +9.15 °C (Δ +0.71 K) | sun on −Y ∝ |sin β|; S lower in July: opposing drivers |
| Other panels Δ / structure Δ | −1.0 … −2.2 / −1.36 K | weaker Sun dominates where β matters little |
| Sensitivity per 0.01 Δα(white): −Z, imager / other panels | 0.20 / 0.11–0.15 K | −Z 85 % white: largest |
| Δα 0.05: −Y / −Z / +Y | 0.69 / 0.98 / 0.56 K | |
| Battery Δ between dates | 0.07 K | thermostat-held |

## WE15.2 addition — TM 90-min hot set (1407.6 / 0.321 / 244)

d_max hold 10.0 % (9.4 min), ready 26.9 % (25.4 min).
