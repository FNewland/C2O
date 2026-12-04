# Appendix C — Tool validation cases

The drafting brief asks every C2O tool to reproduce published or independently derivable benchmark cases, and asks the volume that uses a tool to list those cases in a validation appendix. S6's plan proposed three tools: `seu-scrub` (upset rates and EDAC reliability), `obc-budget` (CPU, memory, bus and clock budgets) and `fpga-lab` (open-toolchain HDL examples). The C2O tool map has since placed the FPGA work in tool T17 `fpga_flow`, owned by S6, and the radiation environment in T10 `radenv`, owned by D3. None of these is built yet. The one C2O tool this volume calls directly is T5 `testlevels` (owner V1), for the OBC's environmental test levels in Chapter 14.

Section C.1 reports the benchmarks of `testlevels` that S6's numbers rest on, as the tool itself reports them. Sections C.2 to C.4 set out, as validation cases with expected values, every independent check the volume's analysis scripts already perform, so that each future tool starts with a ready-made test suite: a tool is accepted when it reproduces these values within the stated tolerance.

## C.1 `tools/testlevels` (T5), cases used by S6

**Table C.1** — `testlevels` benchmarks on which Chapter 14 rests, from `c2o-testlevels validate --report md` run on 2026-12-01. All pass.

| Case | Expected | Computed | Tolerance | Source of the expected value |
|---|---|---|---|---|
| SpaceX rideshare random MPE | 5.57 grms | 5.56782 | ±0.005 | SpaceX Rideshare Payload User's Guide v11, Table 4-6 (cited by V1 and S1) |
| GEVS component workmanship random level | 6.8 grms | 6.78924 | ±0.05 | [GEVS-B] Table 2.4-4 |
| EOSAT-1 protoflight random, envelope of MPE + 3 dB and workmanship | 8.19 grms | 8.1889 | ±0.005 | consistency with V1 H1.5 and S1 |
| GEVS generalized random, qualification, ≤ 22.7 kg | 14.1 grms | 14.1246 | ±0.05 | [GEVS-B] Table 2.4-3 |
| EOSAT-1 OBC protoflight TVAC cold plateau | −22.6 °C | −22.6 °C | ±10⁻⁹ | GEVS §2.6.1, consistency with V1 H3.2 |
| EOSAT-1 OBC protoflight TVAC hot plateau | +43.0 °C | +43.0 °C | ±10⁻⁹ | GEVS §2.6.1, consistency with V1 H3.2 |
| TVAC cycle, 65.6 K span, 1 K/min, 2 h dwell and 3 h test per plateau | 12.19 h | 12.1867 h | ±0.005 | consistency with V1 H4.7; Problem 14.2 |

## C.2 Cases for `fpga_flow` (T17)

These are the results of `analysis/ch12_fpga_flow.py` with the tool versions of Chapter 12 (Yosys 0.71, nextpnr 0.11, GHDL 4.1.0, Icarus Verilog 12.0, Verilator 5.020, cocotb 2.1.0, SymbiYosys with Z3). Resource counts and maximum frequencies depend on the tool versions and the placement seed; the logic results (proofs, error counts, bite times) do not.

**Table C.2** — Validation cases for the open-flow tool.

| Case | Expected result | Kind of check | Tolerance |
|---|---|---|---|
| Watchdog (VHDL, 30-cycle timeout, 5-cycle window), stimulus of `tb_wdt.vhd` | bites at cycles 74, 104 and 108 (the last an early-kick bite), identical to the Python cycle model | second implementation | exact |
| Watchdog proof P1 to P4, scaled and at 360 000 000 / 6 000 000 cycles | PASS (base case and induction, depth 4) | formal | exact |
| Watchdog with the timeout compare off by one | FAIL, counterexample in the base case at depth 40 | mutation | exact |
| TMR counter, single-event hypothesis / two copies per cycle | PASS / FAIL | formal | exact |
| SEC-DED (39,32): codeword of 0x0801C000 | 0x0500710012 | Chapter 5 model ([Hamming-1950]) | exact |
| SEC-DED: single and double errors | 7 839 corrected, 14 820 flagged, 0 failures | exhaustive against the Python model | exact |
| 32-bit parity on iCE40, default script / `-noabc` | 12 / 21 LUT4 (bound 11) | analytic bound | ±2 LUT across Yosys versions |
| 16-bit counter, simplex / TMR as written / TMR with preserved copies | 16 / 16 / 48 flip-flops | register count after synthesis | exact (the merge of unpreserved copies must be detected) |
| Watchdog at 30 s and 12 MHz | 29-bit counter, 31 flip-flops | analytic | exact |
| Scrub engine, 256 words, 10⁶ cycles, cases A, B, C | 287, 568, 1 097 uncorrectable against 266.9, 553.4, 1 106.9 from the exact-model Monte Carlo | statistical, second method | within 3√N of the Monte Carlo value |
| Ratio of uncorrectable probability per visit, period doubled | 3.96 (simulation), 3.87 (closed form) | $m^2$ law of Chapter 8 | within 10 % of 4 |

## C.3 Cases for `obc-budget` and its successor

**Table C.3** — Validation cases for the budget tool, from the volume's analysis scripts.

| Case | Expected | Independent route | Script |
|---|---|---|---|
| OBC clock drift at 12 ppm | 1.037 s/day | stepping the simulator's clock rule 86 400 times | `00_baseline_check.py` (H1a) |
| Time to 1 s at 12 ppm | 23.1 h | 1 s / 12 × 10⁻⁶ | `00_baseline_check.py` (H1d) |
| Injected 500 ppm drift over 3 600 s on the simulator | 1.800 s gained (500.0 ppm) | closed form 1.8 s | `ch14_injection_campaign.py` |
| CUC 4 + 2 octets: resolution, rollover | 15.259 µs, 2136-02-07 | `datetime` arithmetic | `00_baseline_check.py`, `B_codes.py` |
| CRC-16/CCITT-FALSE check value | 0x29B1 | `binascii.crc_hqx` | `ch05_secded.py`, `B_codes.py` |
| PUS S6 memory check, 65 535 bytes of image B with a patch | 0x578A on board and on the ground | independent CRC implementation and rebuilt image | `ch14_memory_check.py` |
| Requests to check a 512 KiB image with a 16-bit length | 9 | ceiling division | `ch14_memory_check.py` |
| Board power, core LDO / core buck | 3.46 W / 2.49 W | energy balance | `ch13_derating.py` |
| OBC board rise over structure | 5.0 K, τ = 525 s | explicit integration of the node equation | `ch13_junction_temp.py` |

## C.4 Cases for `seu-scrub`, `radenv` and the reliability models

**Table C.4** — Validation cases for upset, scrub and reliability calculations.

| Case | Expected | Independent route | Script |
|---|---|---|---|
| Probability of ≥ 2 upsets in a word per scrub interval, λT = 2 × 10⁻³ | analytic 2.888 × 10⁻³ | Monte Carlo 2.885 × 10⁻³ (2 × 10⁵ words, 400 trials) | `00_baseline_check.py` (H3d) |
| Cold-standby pair, 1 500 FIT, $d$ = 0.1, 3 years | 0.99917 | D4 H2 (independent volume) | `ch13_parts_count.py` |
| Cold-standby pair, 2 528 FIT, $d$ = 0.1, 3 years | 0.99768 | Monte Carlo of 400 000 histories, 0.99768 ± 0.00008 | `ch13_parts_count.py` |
| Zero-failure demonstration, 99 % coverage at 95 % | 299 trials | Monte Carlo pass probability 0.0491 at exactly 99 % | `ch14_test_levels.py` |
| Zero-event cross-section bound at 95 % | 3.00 / Φ | Poisson | `ch14_test_levels.py` |
| Simulator SEU rate | 12.96 upsets/day | $1.5 \times 10^{-4}\,\mathrm{s^{-1}} \times 86\,400$ s | `00_baseline_check.py` (H3a) |

The radiation-environment benchmarks proper (upset rates from a Weibull curve against an orbit's LET spectrum, dose–depth curves) belong to D3's `radenv` and are reported in Chapter 7's number log; ECSS-E-HB-10-12A's worked examples are the intended published benchmark for them [ECSS-E-HB-10-12A].
