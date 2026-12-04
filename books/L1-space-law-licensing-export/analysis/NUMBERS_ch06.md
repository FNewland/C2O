# L1 Chapter 6 — Numbers

Script: `analysis/ch06_beacon.py` (run 2026-12-03; output `ch06_beacon.json`). Inputs: `subsystems/ttc.yaml` `beacon` block and G/T de-rates, `orbit.yaml` altitude, `simulation.yaml` separation timer.

| Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|
| Beacon margin at 437.5 MHz: 29.09 / 32.41 / 38.65 / 43.83 at 5/10/30/90° | dB | C | 1 W, 0 dBi, G/T −8 dB/K (de-rated), losses 0.2 (cosec)/3.0/2.0 dB, 1 kbit/s, req 2.1 dB | Asserted equal to `sim/docs/LINK_BUDGET_AND_RATES.md` §9.3 (29.09 dB at 5°) |
| Margin at 401.5 MHz: 29.84 / 33.16 / 39.40 / 44.58 | dB | C | as above | Difference equals 20 log10(437.5/401.5) |
| ΔL_fs 0.75 | dB | C | frequencies | Same from the 5° budget rows (0.75) |
| Wavelengths 0.6852 / 0.7467 m; scale factor 1.09 | m | C | c/f | — |
| SID 11: 0.224 s every 30 s, duty 0.75 %, 0.013 W orbit-average DC, 2 880 emissions/day | — | C | 28 bytes (ttc.yaml comment), 1.8 W DC | ttc.yaml comment gives the same 0.75 % and 0.013 W |
| Separation timer 1 800 s = 30 min; CDS 2.4.5 45 min; shortfall 15 min; compliant timer 2 700 s | — | C/R | `simulation.yaml` phases.separation_timer_s; CDS-14.1 | — |
| Trade weights 0.35/0.20/0.10/0.20/0.15 and scores 1–5 | — | A | [ASSUMPTION: book's judgement, Table 6.2] | Weights sum to 1 (asserted) |
| Trade totals A 3.25, B 3.45, C 3.15 | — | C | weights × scores | Hand sum for B: 0.35·4+0.2·4+0.1·4+0.2·2+0.15·3 = 3.45 |
| Sensitivity at licensing weight 0.15: A 3.63, B 3.28, C 3.20; crossover A = B at 0.278 | — | C | others rescaled in proportion | Bisection; totals linear in the weight |
