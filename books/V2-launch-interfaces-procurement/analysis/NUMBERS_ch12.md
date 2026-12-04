# V2 Chapter 12 — numbers log

Script: `analysis/ch12_campaign.py` (run 2026-12-03; Python 3, numpy, scipy, sgp4 2.27, PyYAML). Inputs from `sim/configs/eosat1/` unless stated. Every value below is printed by the script and matches the chapter text.

## Assumptions

- [ASSUMPTION A8-1, A8-2] storage drain from Chapter 8 (1 %/month self-discharge, 20 µA quiescent): 2.8 % in 60 days.
- [EXTENSION X7] campaign timeline; final charge through an access window at close-out (L-30).
- [ASSUMPTION] GSE charge current 1 A for an access-window recharge.
- Separation-SoC floor 84 % from `ch13_separation.py` (F.SoC_req_first[LEOP] = 83.3 %, rounded up).

## Values

| Key | Value | Unit | Inputs / note | Independent check |
|---|---|---|---|---|
| A.ship_day | -60 | d | X7 | Day count from X7 by hand |
| A.team_on_site_days | 26 | d | arrival L-56 to close-out L-30 | Day count from X7 by hand |
| A.closeout_to_launch | 30 | d | X7: dispenser handed over at L-30 | Day count from X7 by hand |
| A.ship_to_launch | 60 | d | X7 | Day count from X7 by hand |
| B.drain_60d | 2.8 | % SoC | Ch 8: self-discharge 1 %/month + 20 uA (A8-1, A8-2) | Ch 8 hand check 1.97 + 0.83 = 2.8 % |
| B.drain_rate | 0.0467 | %/day | linear | 2.8/60 |
| B.drain_power_equiv | 1.94 | mW | average power equivalent | dimensional: %/day x Wh |
| B.SoC_final[X5] | 90 | % | X5 as written | dimensional: %/day x Wh |
| B.SoC_final[DR09] | 93 | % | V2-DR-09 option 1 (92.8 % rounded up) | dimensional: %/day x Wh |
| B.SoC_sep_nominal[X5] | 88.6 | % | 30 days from close-out to launch | hand: 93 - 0.0467 x 30 = 91.6 |
| B.SoC_sep_60d[X5] | 87.2 | % | at the X5 storage limit | dimensional: %/day x Wh |
| B.SoC_sep_nominal[DR09] | 91.6 | % | 30 days from close-out to launch | hand: 93 - 0.0467 x 30 = 91.6 |
| B.SoC_sep_60d[DR09] | 90.2 | % | at the X5 storage limit | dimensional: %/day x Wh |
| C.SoC_floor_calc | 83.3 | % | ch13: battery-only to worst-case first Iqaluit/Troll pass |  |
| C.SoC_floor_rule | 84 | % | rounded up |  |
| C.days_to_floor[X5,x1] | 129 | d | storage days from a 90.0 % final charge to the 84 % floor, drain x1 | inverse scaling with drain multiplier (193/96/64) |
| C.days_to_floor[X5,x2] | 64 | d | storage days from a 90.0 % final charge to the 84 % floor, drain x2 | inverse scaling with drain multiplier (193/96/64) |
| C.days_to_floor[X5,x3] | 43 | d | storage days from a 90.0 % final charge to the 84 % floor, drain x3 | inverse scaling with drain multiplier (193/96/64) |
| C.days_to_floor[DR09,x1] | 193 | d | storage days from a 93 % final charge to the 84 % floor, drain x1 | inverse scaling with drain multiplier (193/96/64) |
| C.days_to_floor[DR09,x2] | 96 | d | storage days from a 93 % final charge to the 84 % floor, drain x2 | inverse scaling with drain multiplier (193/96/64) |
| C.days_to_floor[DR09,x3] | 64 | d | storage days from a 93 % final charge to the 84 % floor, drain x3 | inverse scaling with drain multiplier (193/96/64) |
| D.SoC_sep[X5,slip 14 d,x1] | 87.9 | % | storage 44 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 14 d,x2] | 85.9 | % | storage 44 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 45 d,x1] | 86.5 | % | storage 75 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 45 d,x2] | 83 | % | storage 75 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 75 d,x1] | 85.1 | % | storage 105 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 75 d,x2] | 80.2 | % | storage 105 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 100 d,x1] | 83.9 | % | storage 130 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 100 d,x2] | 77.9 | % | storage 130 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 14 d,x1] | 90.9 | % | storage 44 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 14 d,x2] | 88.9 | % | storage 44 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 45 d,x1] | 89.5 | % | storage 75 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 45 d,x2] | 86 | % | storage 75 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 75 d,x1] | 88.1 | % | storage 105 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 75 d,x2] | 83.2 | % | storage 105 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 100 d,x1] | 86.9 | % | storage 130 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 100 d,x2] | 80.9 | % | storage 130 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| P4.drain_0p3mA | 0.24 | %/day | self-discharge (Ch 8) + 0.3 mA at 28.8 V | 0.3 mA x 28.8 V x 24 h = 0.207 Wh/d + 0.033 %/d self-discharge |
| P4.days_to_floor_0p3mA[DR09] | 37 | d | from 93 % |  |
| P4.uA_equiv_of_drain | 68 | uA | total drain expressed as an equivalent current |  |
| D.check.E_lost_75d | 3.5 | Wh | drain x 100 Wh x 75 d |  |
| E.recharge_energy[X5] | 6 | Wh | 84 % -> 90.0 % |  |
| E.recharge_time_1A[X5] | 0.22 | h | CC at 1 A, 28.8 V, charge efficiency 0.94; CV taper ignored | 9.0/(0.94 x 28.8) = 0.33 h |
| E.recharge_energy[DR09] | 9 | Wh | 84 % -> 93 % |  |
| E.recharge_time_1A[DR09] | 0.33 | h | CC at 1 A, 28.8 V, charge efficiency 0.94; CV taper ignored | 9.0/(0.94 x 28.8) = 0.33 h |
