# NUMBERS — Chapter 16, Environment specification, verification and space-weather operations

Run 2026-12-01: `python3 ch16_swx_attribution.py; python3 ch16_problems.py; python3 ch16_spec_table.py`.
Inputs: ch07_see_rate.out.json and ch07_edac_scrub.out.json (Chapter 7), ch13_mtq_authority.out.json,
ch14_storm_drag.out.json; obdh_basic.py (SEU constant, scrub model), s12_definitions.yaml (0x031E limit 5),
s19_rules.yaml (OBC_MEMORY_SCRUB, function 51). `[ASSUMPTION: Ch. 7 one-day rate profile repeated daily]`,
`[ASSUMPTION: day 4 SEP day at the Ch. 7 worst-week rate, high-latitude shape]`. Labels: C unless marked.

| ID | Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R16.1 | Quiet upsets/day from the Ch. 7 one-day profile; Ch. 7 orbit average (LIS) | 9.73; 10.67 | day⁻¹ | ch16_swx_attribution.py | ch07_see_rate.out.json series_rate, bits 2³¹ | Within Ch. 7 range 5.2–10.7 ✓ |
| R16.2 | Simulator upsets/day; Ch. 7 worst week | 12.96; 248 | day⁻¹ | ch16_swx_attribution.py | obdh_basic.py 1.5e-4 /s | H5 ✓ |
| R16.3 | SAA mask: time share; rate share | 2.29 %; 34.4 % | — | ch16_swx_attribution.py | trapped rate > 10× mean | Ch. 7 trapped share 34 % ✓ |
| R16.4 | Polar mask: time share; rate share | 29.5 %; 51.2 % | — | ch16_swx_attribution.py | GCR rate > 2× mean | — |
| R16.5 | Synthetic week: events physical / expected; uniform / expected | 309 / 306.8; 96 / 90.7 | — | ch16_swx_attribution.py | seed 16; day 4 SEP scaled ×40.0 on GCR part [ASSUMPTION] | Poisson ✓ |
| R16.6 | Daily counts physical; uniform | [4, 7, 8, 259, 13, 11, 7]; [15, 11, 10, 16, 14, 19, 11] | — | ch16_swx_attribution.py |  | — |
| R16.7 | Day-4 / quiet-day mean; day-4 polar share | 31.1; 84.2 % | — | ch16_swx_attribution.py |  | — |
| R16.8.attr_saa_physical | Attribution quiet days, SAA, physical: in-mask / N; share; z | 15 / 50; 30.0 %; 13.1 | — | ch16_swx_attribution.py | binomial vs time share | Null case |z| < 1 ✓ |
| R16.8.attr_saa_sim | Attribution quiet days, SAA, uniform: in-mask / N; share; z | 1 / 80; 1.2 %; -0.6 | — | ch16_swx_attribution.py | binomial vs time share | Null case |z| < 1 ✓ |
| R16.8.attr_polar_physical | Attribution quiet days, polar, physical: in-mask / N; share; z | 27 / 50; 54.0 %; 3.8 | — | ch16_swx_attribution.py | binomial vs time share | Null case |z| < 1 ✓ |
| R16.8.attr_polar_sim | Attribution quiet days, polar, uniform: in-mask / N; share; z | 24 / 80; 30.0 %; 0.1 | — | ch16_swx_attribution.py | binomial vs time share | Null case |z| < 1 ✓ |
| R16.9.sim | FDIR replay (sim): upsets/day; scrubs/day | 12.27; 4.03 | day⁻¹ | ch16_swx_attribution.py | s12 0x031E >5; −3 per 20-min scrub | ~1 scrub per 3 upsets ✓ |
| R16.9.quiet | FDIR replay (quiet): upsets/day; scrubs/day | 9.23; 3.03 | day⁻¹ | ch16_swx_attribution.py | s12 0x031E >5; −3 per 20-min scrub | ~1 scrub per 3 upsets ✓ |
| R16.9.sep | FDIR replay (sep): upsets/day; scrubs/day | 246.67; 37.67 | day⁻¹ | ch16_swx_attribution.py | s12 0x031E >5; −3 per 20-min scrub | ~1 scrub per 3 upsets ✓ |
| R16.10 | Scrub duty: SEP; quiet; simulator | 52.3 %; 4.2 %; 5.6 % | — | ch16_problems.py | 20 min per scrub | Arithmetic ✓ |
| R16.11 | Worst week, expected uncorrectable words: daily scrub; no scrub | 0.0032; 0.023 | per week | ch16_problems.py | ch07_edac_scrub.out.json | Ch. 7 ✓ |
| R16.12 | P16.4 binomial tail P(X ≥ 5), n = 12, p = SAA time share; Ch. 7 expectation | 4.4e-06; 4.1 | — | ch16_problems.py |  | — |
| R16.13 | Analogue storm days G1+ / G3+; mean interval G1+ | 74 / 3; 9.9 d | — | ch16_problems.py | ch13_mtq_authority.out.json | — |
| R16.14 | Appendix D: lines; from scripts; quoted from text | 45; 18; 24 | — | ch16_spec_table.py | all chapter outputs | — |
