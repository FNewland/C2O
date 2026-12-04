# S7 Chapter 13 — number log

Scripts (run 2026-12-01, Python 3, numpy, scipy; GHDL 4.1.0 for the VHDL runs): `ch13_bch_golden.py`
(with `ch13_bch_enc.vhd`, `ch13_tb_bch.vhd`, vectors `ch13_bch_vectors.txt`), `ch13_coverage.py`,
`ch13_wd_formal.py`, `ch13_tmr_reliability.py`, `ch13_problems.py`. Outputs: the matching `.json` files.
Labels: C calculated, E estimated, A assumed.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Reference BCH codewords with zero syndrome | 10 006 / 10 006 | — | C | g(x)=x^7+x^6+x^2+1, complemented parity, filler 0 (CCSDS 231.0-B-4 §3); 6 edge + 10 000 random blocks, seed 20261201 | algebraic: codewords are multiples of g(x); Ch. 12 third implementation gives 0xFE for zero data |
| VHDL encoder vs reference vectors (GHDL) | 1 000 pass, 0 fail | — | C | first 1 000 vectors | second implementation (VHDL) independent of Python |
| Simulator encoder vs reference | 10 006 / 10 006 differ | — | C | `smo_rfsim.ccsds.bch` | Ch. 12 `ch12_reference_check` 0 of 1 000 agree; Ch. 5 WE5.1 three blocks differ |
| Parity, all-zero data | 0xFE ref / 0x01 sim | — | C | — | hand: ~0x00 & 0x7F << 1 = 0xFE |
| Simulator checker accepts standard blocks | 0 / 10 006 | — | C | — | consistent with mismatch |
| Simulator corrector on 500 standard blocks | 259 rejected, 241 accepted with wrong data | — | C | first 500 blocks | — |
| Simulator self-consistency | 10 006 / 10 006 pass | — | C | sim encoder + sim checker | — |
| Single-error correction | 12 600 / 12 600 | — | C | 63 positions × 200 blocks | d = 4 code corrects all single errors (g = (x+1)(x^6+x+1)) |
| Double-error detection | 390 600 detected, 0 miscorrected | — | C | 1 953 pairs × 200 blocks | limiting property of d = 4 |
| VHDL encoder vs simulator vectors | 0 pass, 1 000 fail | — | C | — | mirror of encoder mismatch |
| Coverage bins | 129 | — | C | 63×2 single + clean + double + filler | — |
| Tests to 95 % coverage (expected) | 748 | tests | C | P = 0.25/0.50/0.20/0.05 | seeded runs bracket it |
| Tests to 100 % (expected) | 1 363 | tests | C | exact integration | coupon collector for 126 bins: 1 365 |
| Tests to 100 % by seed 1–5 | 1 321, 852, 1 217, 1 712, 1 123 | tests | C | 4 000 tests per seed | mean 1 245, within spread of expectation |
| Failures in 20 000 coverage tests | 0 | — | C | — | — |
| k-induction depth, plain (w = 4…8, T = 2^w − 4) | 14/13, 30/29, 62/61, 126/125, 254/253 (eq / ge) | steps | C | explicit-state model | T+2 / T+1 explanation; limiting case T = 1, w = 3: ge 2, eq 3 |
| k with invariant cnt = mon | 1 | step | C | — | all rows |
| E-5 watchdog in clock cycles | 1.2×10^9 cycles, 31-bit counter | — | C | 60 s [A, E-5] × 20 MHz [A, E-1] | log2 |
| E-5 watchdog at 1 Hz tick | 6-bit counter, plain k = 61 | — | C | — | matches ge formula T+1 |
| Per-bit upset rate | 4.66×10^-10 /bit/day = 5.39×10^-15 /bit/s | — | E | E-6 (1/day over 256 MB) [ASSUMPTION: flip-flop rate = RAM cell rate] | dimensional |
| Design upsets/day, 2 000 flops | 9.31×10^-7 (E-6), 2.33×10^-6 (D1 upper), 1.21×10^-5 (sim training) | /day | E | N = 2 000 [A] | — |
| MTBU design | 2 940 / 1 176 / 227 | years | E | — | 1/(Nλ) |
| P(≥1 upset), design, 3 years | 1.02×10^-3 / 2.55×10^-3 / 1.31×10^-2 | — | E | 3-year design life (series baseline) | expectation Nλt = 1.02×10^-3 (small-p limit) |
| P(upset), watchdog 51 flops, simplex | 2.60×10^-5 / 6.51×10^-5 / 3.37×10^-4 | — | E | N = 51 (Ch. 12 Listing 12.4) | — |
| Same, TMR no refresh | 3.98×10^-11 / 2.49×10^-10 / 6.69×10^-9 | — | E | 3R²−2R³ | ≈ 51·3(λt)² |
| Same, TMR feedback voting | 2.10×10^-26 / 1.31×10^-25 / 3.53×10^-24 | — | E | 3λ²T_c, T_c = 50 ns | first-order |
| TMR MTTF with repair, check | 833.3, 2 500, 167 500, 500 833 h for μ = 0, 0.01, 1, 3 /h at λ = 10^-3 /h | h | C | closed form 5/(6λ)+μ/(6λ²) | Markov linear solve and numerical integration agree < 10^-7 relative; μ = 0 gives 5/(6λ) |
| TMR crossover | λt = ln 2 | — | C | R = 1/2 | Figure 13.3 |
| P13.1 randomiser period / periods per frame | 255 bits / 34.98 | — | C | LFSR | Ch. 12 period check |
| P13.3 tests for 95 % at p = 10^-3 | 2 995 | tests | C | ln 0.05 / ln(1−p) | — |
| P13.4 16-bit counter simplex / TMR | 8.16×10^-6 / 1.25×10^-11 | — | E | E-6 rate, 3 years | — |
| P13.6 essential upsets/day; unavailability 10/60/600 s; scrub for 10^-6 | 9.31×10^-4; 5.39×10^-8, 3.23×10^-7, 3.23×10^-6; 185.5 s | — | E | 20 Mbit, 10 % essential [A] | λT/2 |
| P13.7 counter bits / plain k | 14 / 10 001 | — | C | 10 s at 1 kHz | — |
