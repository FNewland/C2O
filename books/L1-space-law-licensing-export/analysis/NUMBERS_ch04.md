# L1 — Numbers, Chapter 4 (Radio regulations for spacecraft engineers)

Script: `analysis/ch04_radio.py` (run 2026-12-01; outputs `analysis/ch04_radio.json`, `analysis/ch04_pfd_sweep.npz`). Inputs: `ttc.yaml` (dl 2200.0 MHz; PA 1/2/5 W; sc_gain_dbi 3.0; tm_rate_tiers; frame 1115/1107 and α 0.35 from the comment), `orbit.yaml` 513 km, R_E 6 378.137 km; RR (2024) Table 21-4 (2 200–2 300 MHz), Appendices 1–3; link margins from `sim/tools/link_budget_ladder.py` (run as a subprocess). The script asserts agreement with `00_baseline_check.json` (H2 designators, H3 excesses) and with O1's 26.0 dB worst-case margin.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| R_s SAFE / LOW / HIGH | 2 303.5 / 36 856.4 / 73 712.7 | symbol/s | C | overhead chain | H2 identical |
| (1+α)R_s | 3 110 / 49 756 / 99 512 | Hz | C | α 0.35 | ttc.yaml comment 3.1 / 50 / 100 kHz |
| 99 % power bandwidth | 2 687 / 42 999 / 85 997 | Hz | C | RC spectrum integral (H2) | 1.167 R_s < (1+α)R_s |
| Designators | 3K11G1D / 49K8G1D / 99K5G1D | – | C | App. 1 | formatter passes all 8 App. 1 examples (+5 more) |
| η₄ (exact integration) | 1.00000 / 0.10853 / 0.05426 | – | C | RC spectrum | equals min(1, 4000/R_s) |
| Slant range 5° / 10° / 25° / 45° / 90° | 2 111.7 / 1 726.8 / 1 055.9 / 700.3 / 513.0 | km | C | quadratic | sim tool prints 2 111.7 at 5°; H3 |
| Spreading loss at nadir / 5° | 125.19 / 137.48 | dB(m²) | C | 10log(4πd²) | hand |
| Worst excess, NOMINAL: SAFE / LOW / HIGH (all at δ = 90°) | 24.8 / 15.2 / 12.2 | dB | C | continuous sweep 5–90°, 0.1° | H3 five-point values within 0.05 dB (asserted); hand nadir −119.18 dB(W/m²) |
| Worst excess, PA 1 W | 21.8 / 12.2 / 9.2 | dB | C | as above | −3.01 dB from NOMINAL |
| Worst excess, PA 5 W | 28.8 / 19.2 / 16.1 | dB | C | as above | +3.98 dB from NOMINAL (rounding) |
| Excess at 5°, NOMINAL | 22.5 / 12.9 / 9.9 | dB | C | as above | – |
| SAFE − LOW excess | 9.6 | dB | C | – | 10 log(36 856.4/4000) = 9.6 (limiting case) |
| Power cap (exact) | 6.6 / 60.4 / 120.5 | mW | C | 2 W × 10^(−excess/10) | H3 / E-5 identical |
| Margin at 5°, NOMINAL, worst station (Troll) | 48.5 / 36.5 / 26.0 | dB | R | sim/tools/link_budget_ladder.py | O1 NUMBER_LOG worst 26.0 (asserted) |
| Margin after exact cap (HIGH) | 13.8 | dB | C | 26.0 − 12.2 | H3 |
| Whole-dB steps / powers | 25 / 16 / 13 dB; 6.3 / 50.2 / 100.2 | dB; mW | C | ceil(excess) | – |
| Margin at 5° after steps | 23.5 / 20.5 / 13.0 | dB | C | margin − step | – |
| Single 25 dB step on HIGH: margin at 5° | 1.0 | dB | C | 26.0 − 25 | below the tool's 3 dB criterion |
| Pattern n = 0 / 1 / 2: nadir gain; gain at δ = 5° | 3.01 / 6.02 / 7.78; 3.01 / 1.90 / −0.46 | dBi | C | G = 2(n+1)cosⁿθ | n = 0 ⇒ 3.01 dBi (hemispherical directivity 2) |
| SAFE worst excess for n = 0 / 1 / 2 | 24.8 / 27.8 / 29.6 | dB | C | as above | n = 0 reproduces config case |
| Off-nadir angle at δ = 5° | 67.2 | deg | C | sin θ = R_E/(R_E+h) cos δ | – |
| Spreading: min chip rate; occupied bw; fraction of 5 MHz; SAFE processing gain | 1.212 Mchip/s; 1 637 kHz; 0.327; 27.2 dB | – | C | nadir-limited | equals P4.3 minimum R_s |
| P4.2 UHF beacon PFD nadir / 5° (1 W, 0 dBi) | −125.19 / −137.48 | dB(W/m²) | C | – | no Table 21-4 row below 1 518 MHz |
| P4.6 LOW with 16 dB step: excess / margin at 5° | −0.8 / 20.5 | dB | C | – | – |
| P4.1 X-band limit relief; FSPL 8 200 vs 2 200 MHz | 4.0; 11.4 | dB | R; C | Table 21-4 8 025–8 500 row | 20 log(8200/2200) |
| App. 2 tolerance at 2 200 MHz | ±44.0 | kHz | C | 20 ppm | 0.884 × LOW occupied bw |
| App. 3 spurious at 1 / 2 / 5 W | 43.0 / 46.0 / 50.0 dBc; −43.0 dBW (50 µW) each | – | C | 43 + 10log P vs 60 dBc | 43 + 10 log P − 10 log P = 43 constant |
