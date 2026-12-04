# S2 number log — Chapter 1 (Thermal control in the spacecraft lifecycle)

Drafting pass 1, 2026-12-01. Script: `analysis/ch01_aft_bands.py` → `ch01_aft_bands.json` (run 2026-12-01, < 1 s; needs PyYAML).
Labels: [Calc] script; [Cfg] configuration; [Sim] quoted from `docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md` §8.1; [X] extension.

## Inputs

| Quantity | Value | Source |
|---|---|---|
| Battery AFT | charge 0…+45 °C, discharge −20…+60 °C | [X1] BPX datasheet |
| OBC AFT | −25…+65 °C | [X1] iOBC brochure |
| Imager AFT | operating −10…+50 °C, survivable −25…+65 °C | [X1] TriScape100 datasheet |
| Uncertainty | 10 K pre-correlation, 5 K post | [X2] |
| ECSS margins | acceptance 5 K, qualification +5 K | [X2] (ECSS-E-ST-10-03C as read in D1) |
| GEVS margins | acceptance 5, protoflight 10, qualification 15 °C beyond AFT; fixed-setpoint heater cold margin 5 °C; system protoflight 15 °C beyond predictions | GEVS §2.6.1, §2.6.3.2.1.1 (read from the PDF 2026-12-01) |
| Simulator extremes | OBC +38.0 / −12.6 °C; battery hot max +26.9 °C; imager hot +37.9 °C, unpowered cold −26.7 °C | [Sim] |
| Thermostats | battery ON +5 / OFF +10 °C; OBC ON −10 / OFF −5 °C | [Cfg] `tcs.yaml` |
| Limits | OBC 0x0406 Y −10/+60, R −20/+70; battery 0x0407 Y +2/+40, R 0/+45 | [Cfg] `mcs/limits.yaml` |

## Results

| Number | Value | Method | Independent check |
|---|---|---|---|
| Battery charge calc. band (10 K / 5 K) | +10…+35 / +5…+40 °C | [Calc] AFT ∓ U | U = 0 returns AFT (script check) |
| Battery discharge calc. band (10 K / 5 K) | −10…+50 / −15…+55 °C | [Calc] | as above |
| OBC calc. band (10 K / 5 K) | −15…+55 / −20…+60 °C | [Calc] | as above |
| Imager operating band (10 K / 5 K) | 0…+40 / −5…+45 °C | [Calc] | as above |
| Imager non-op band (10 K / 5 K) | −15…+55 / −20…+60 °C | [Calc] | as above |
| ECSS acceptance / qualification, OBC | −30…+70 / −35…+75 °C | [Calc] | equals GEVS acceptance / protoflight (script check `ecss_qual_equals_gevs_pf` = True for all operating ranges) |
| ECSS acc / qual, battery charge | −5…+50 / −10…+55 °C | [Calc] | same check |
| GEVS qualification, OBC; battery charge | −40…+80; −15…+60 °C | [Calc] | dimensional (AFT ± 15) |
| Strict reading calc. band (battery charge, OBC, imager) | +20…+25; −5…+45; +10…+30 °C | [Calc] AFT ∓ (5+5+10) | widths 5, 50, 20 K |
| OBC hot margin vs 10 K band | 17.0 K | [Calc] 55 − 38.0 | arithmetic |
| OBC cold margin vs 10 K band | 2.4 K | [Calc] −12.6 − (−15) | arithmetic |
| Imager hot margin vs 10 K band | 2.1 K | [Calc] 40 − 37.9 | arithmetic |
| Imager unpowered vs survivable AFT | −1.7 K | [Calc] −26.7 − (−25) | arithmetic |
| Imager unpowered vs non-op 10 K band | −11.7 K | [Calc] | arithmetic |
| Battery hot margin vs 10 K band | 8.1 K | [Calc] 35 − 26.9 | arithmetic |
| Battery thermostat ON minus charge low | 5.0 K (meets GEVS 5 °C heater rule) | [Calc] | rule check in script |
| OBC red-high − AFT high; yellow-high − AFT high; red-low − AFT low | +5.0; −5.0; +5.0 K | [Calc] | read from `limits.yaml` by the script |
| Battery red limits − charge limits | 0.0 / 0.0 K | [Calc] | as above |
| Node mass sum (dry) | 11.23 kg | [Calc] tcs.yaml masses; battery 0.6, prop 1.15 dry | battery C 539.6 vs 540, prop C 1830.4 vs 1830 J/K reconstruct the configured capacitances |
| Unallocated mass | 0.77 kg, 6.42 % of 12.0 kg | [Calc] | matches EOSAT1_SERIES_BASELINE (0.77 kg) |
| Unallocated mass as Al capacitance | 689.9 J/K, 7.65 % of body 9013 J/K | [Calc] 0.77 × 896 | body C equals NUMBERS H4 (9013 J/K) |
| Total network C (with wings) | 10 939 J/K | [Calc] | THERMAL_MODEL.md "≈10.9 kJ/K" |
| GEVS system protoflight, OBC | −27.6…+53.0 °C | [Calc] Sim extremes ∓ 15 | inside unit protoflight −35…+75 |
| Battery heater authority (WE1.2) | 26.7 K | NUMBERS H5 (pass 0) | numeric 3-node steady state 26.67 K |
| Single-node slope dT/dP (§1.1.2) | 0.8 K/W | NUMBERS H4 | — |
