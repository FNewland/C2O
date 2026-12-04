# Appendix C — Tool Validation Cases

The series asks every engineering tool that a volume uses to reproduce open, citable benchmark cases, and asks the owning volume to print those cases with their results (drafting brief §8). This volume planned four C2O tools: `linkbudget-fsw` for packet, frame and uplink budgets; `rtsched` for schedulability analysis; `hdlkit` for the VHDL reference designs and their verification; and `fswlab` for software-in-the-loop testing between an open framework and the simulator (TOOLS.md). The C2O tool map has since grouped the flight-software helpers into one planned package, T18 `fsw_kit`, and the FPGA flow into T17 `fpga_flow` owned by S6, *On-board Computers and FPGAs*, both at priority P3 (`tools/TOOL_MAP.md`). None of them has been built for this edition.

The benchmark cases therefore exist as checks in the volume's analysis scripts, and this appendix lists them in the form the tools will report them: the case, its open source, the expected value, the value the scripts reproduce and the script that does it. When a tool is built, its `validate` command must reproduce every row, and the table becomes its validation report. A case with no published benchmark is marked "internal" and checked by a second method instead, as the drafting brief requires.

## C.1 Link and uplink budgets (`linkbudget-fsw`, part of T18)

**Table C.1** — Benchmark cases for packet, frame, coding and uplink budgets.

| Case | Source of the expected value | Expected | Reproduced | Script |
|---|---|---|---|---|
| CLTU structure: start 2, codeblock 8 with 7 information octets, tail 8 | CCSDS 231.0-B-4 §3, §5 | as stated | as stated | `ch05_link_overheads.py` |
| TC frame header 5 octets, maximum frame 1 024 octets | CCSDS 232.0-B-4 §4.1 | 5; 1 024 | 5; 1 024 | `ch05_link_overheads.py`, `ch11_patch_uplink.py` |
| RS(255,223) code rate | CCSDS 131.0-B-5 | 223/255 | 0.8745 | `00_baseline_check.py` |
| TC[17,1] packet octets, against the simulator's `build_tc_packet` | simulator library (second route) | `18 01 C0 01 00 04 20 11 01 7A 41` | identical | `ch05_link_overheads.py` (WE5.1) |
| TC[17,1] CLTU length | closed form $2 + 8\lceil F/7\rceil + 8$, $F = 18$ | 34 octets | 34 | `ch05_link_overheads.py`, `ch16_sdls_overhead.py` |
| MEM_LOAD 512 CLTU length (H4b) | closed form, $F = 535$ | 626 octets | 626 | `00_baseline_check.py`, `ch11_patch_uplink.py` |
| Full-image upload, back to back (H4c) | line-rate bound 1 048.6 s × overhead factor 1.223 | 1 282 s | 1 282.0 s | `ch11_patch_uplink.py`, `ch16_sdls_overhead.py` |
| HK generation, all SIDs (H1a) | second route: simulator `TMBuilder` packet lengths | 1 755.4 bit/s | 1 755.4 bit/s | `00_baseline_check.py` |
| Channel rate for H1a (H1c) | identity $(1115/1107)(255/223) = 1.1518$ | 2 021.8 bit/s | 2 021.8 bit/s | `00_baseline_check.py`, `ch05_link_overheads.py` |
| Same with ASM and CLCW | second method by frame counting | 2 035.5 bit/s | 2 035.5 bit/s | `ch05_link_overheads.py` |
| SDLS-authenticated MEM_LOAD frame stays within 1 024 octets | CCSDS 232.0-B-4, CCSDS 355.0-B-2 | ≤ 1 024 | 557 | `ch16_sdls_overhead.py` |

*[Source: scripts in `analysis/`, run 2026-12-01; NUMBERS.md and NUMBERS_chNN.md.]*

## C.2 Schedulability (`rtsched`, part of T18)

**Table C.2** — Benchmark cases for schedulability analysis.

| Case | Source of the expected value | Expected | Reproduced | Script |
|---|---|---|---|---|
| Liu–Layland bound for $n = 3$ | closed form $3(2^{1/3}-1)$ | 0.7798 | 0.7798 | `ch03_rta.py` |
| Limit of the bound as $n \to \infty$ | closed form $\ln 2$ | 0.6931 | 0.6931 ($n = 1000$: 0.6934) | `ch03_rta.py` |
| Response times of the E-3 task set | exhaustive event simulation over the 10 s hyperperiod (second method; internal) | 70, 190, 490 ms | 70, 190, 490 ms | `ch03_rta.py` |
| Total utilisation of E-3 | $\sum C_i/T_i$ | 0.29 | 0.29 | `ch03_rta.py` |
| Priority inversion, Pathfinder-like set | qualitative behaviour reported in PATHFINDER: high-priority task misses without inheritance, meets with it | miss / meet | 34.0 ms (miss, deadline 10 ms) / 9.0 ms (meet) with inheritance or ceiling | `ch03_inversion.py` |

*[Source: Chapter 3; analysis/ch03_rta.json, ch03_inversion.json.]*

## C.3 HDL reference designs (`hdlkit`; flow in T17 `fpga_flow`)

**Table C.3** — Benchmark cases for the VHDL designs of Chapters 12 and 13. GHDL 4.1.0 on the build machine.

| Case | Source of the expected value | Expected | Reproduced | Script |
|---|---|---|---|---|
| CRC-16/CCITT-FALSE check value for "123456789" | published check value of the CRC catalogue; three implementations | `0x29B1` | `0x29B1` (bitwise, table and the simulator's `crc16_ccitt`) | `ch12_reference_check.py` |
| CRC residue over message and CRC | algebraic property | `0x0000` | `0x0000` | `ch12_reference_check.py` |
| Pseudo-randomiser first octets | CCSDS 131.0-B-5 §10.4.3, note | `FF 48 0E C0 9A` | `FF 48 0E C0 9A` (reference); simulator `FF 5A EA B2 69` | `ch12_reference_check.py` |
| Pseudo-randomiser period | $h(x) = x^8+x^7+x^5+x^3+1$, primitive | 255 bits | 255 | `ch12_reference_check.py`, `ch13_problems.py` |
| BCH parity of all-zero information block | CCSDS 231.0-B-4 §3: complemented remainder, filler 0 | `0xFE` | `0xFE` (reference, VHDL); simulator `0x01` | `ch12_reference_check.py`, `ch13_bch_golden.py` |
| BCH codewords divisible by $g(x)$ | algebraic property | all | 10 006 of 10 006 | `ch13_bch_golden.py` |
| VHDL BCH encoder against the reference, 1 000 vectors | reference model from CCSDS 231.0-B-4 | 1 000 pass | 1 000 pass, 0 fail | `ch13_bch_golden.py` with `ch13_bch_enc.vhd`, `ch13_tb_bch.vhd` |
| BCH decoder, all single-bit errors | distance-4 code corrects every single error | 12 600 of 12 600 | 12 600 | `ch13_bch_golden.py` |
| BCH decoder, all double-bit errors | distance-4 code detects every double error | 390 600 detected | 390 600, 0 miscorrected | `ch13_bch_golden.py` |
| RS(255,223) generator | CCSDS 131.0-B-5: degree 32, symmetric coefficients | degree 32, palindromic | as expected | `ch12_reference_check.py` |
| Watchdog reset property | formal property; explicit-state check (internal) | holds; 1-induction with invariant | holds for $w = 4$–8; $k = 1$ with invariant | `ch13_wd_formal.py` |
| TMR with repair, mean time to failure | closed form $5/(6\lambda) + \mu/(6\lambda^2)$ against Markov chain (second method) | agreement | agreement to better than $10^{-7}$ relative | `ch13_tmr_reliability.py` |

*[Source: Chapters 12 and 13; analysis/ch12_reference_check.json, ch13_bch_golden.json, ch13_wd_formal.json, ch13_tmr_reliability.json.]*

Two rows carry design-review findings: the simulator's pseudo-randomiser and BCH codeblock do not follow CCSDS 131.0-B-5 and 231.0-B-4 (S7-DR-05, Appendix F); Chapter 12 found the same for the simulator's RS codec, whose codewords fail the CCSDS generator roots. A tool validated against the simulator's link layer would inherit both errors, which is why the HDL benchmarks are taken from the standards and the simulator is compared with them, never the reverse.

## C.4 Software-in-the-loop harness (`fswlab`, part of T18)

**Table C.4** — Validation cases planned for the SIL harness.

| Case | Source | Pass criterion | Status |
|---|---|---|---|
| Framework reference application builds and runs | cFS sample application [CFS]; F Prime reference deployment and tutorials [FPRIME-UM] | framework's own tests pass on the host | specified (Appendix E, Lab 1) |
| Bridge round trip | simulator TC/TM ports 8001/8002 (`mission.yaml`) | a TC[17,1] sent from the MCS produces TM[1,1], TM[1,7] and TM[17,2] through the bridge | specified (Lab 3) |
| Acceptance tests unchanged | `sim/tests/test_acceptance/` | identical verification reports and checked telemetry with and without the framework in the loop | specified (Chapter 15 WE15.3, Lab 6) |

None of these has been run for this edition, because the harness does not exist yet; the laboratory exercises of Appendix E build a minimal version.
