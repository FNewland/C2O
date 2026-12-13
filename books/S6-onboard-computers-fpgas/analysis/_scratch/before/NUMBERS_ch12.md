# S6 Chapter 12 — number log

Script: `analysis/ch12_fpga_flow.py` (HDL in `analysis/hdl_ch12/`), results `analysis/results_ch12.json`; problem answers `analysis/ch12_problems.py` → `results_ch12_problems.json`. Run 2026-12-01. Tools: GHDL 4.1.0, Icarus Verilog 12.0, Verilator 5.020, cocotb 2.1.0, Yosys 0.71 and nextpnr 0.11 (YoWASP), icepack (YoWASP), SymbiYosys + Z3. Labels: C calculated, A assumption, T tool output.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Watchdog timeout in cycles | 360 000 000 | cycles | C | 30 s (`obdh.yaml`, I2) × 12 MHz (E9) | arithmetic |
| Watchdog window in cycles | 6 000 000 | cycles | C/A | 0.5 s [ASSUMPTION] × 12 MHz | arithmetic |
| Watchdog counter width | 29 | bits | C | ⌈log2 360e6⌉ | 2^28 < 360e6 < 2^29; synthesis shows 31 FF = 29 + 2 |
| GHDL bites (scaled 30/5) | cycles 74, 104, 108 (early) | – | T | `tb_wdt.vhd` | identical to Python cycle model; 73 − 43 = 30 = timeout |
| Watchdog proof, scaled and full | PASS | – | T | `wdt_small.sby`, `wdt_full.sby`, depth 4 | mutant (off-by-one) FAILS in base case (depth 40); cover reached |
| TMR proof single-event / two copies | PASS / FAIL | – | T | `tmr_single.sby`, `tmr_two.sby` | expected by the fault hypothesis |
| SEC-DED single errors corrected | 7 839 | cases | T | 201 words × 39 | arithmetic count; 0 failures |
| SEC-DED double errors flagged | 14 820 | cases | T | 20 words × 741 | 741 = 39·38/2 |
| Codeword of 0x0801C000 | 0x0500710012 | – | T | Ch 5 construction | equals `ch05_secded.out.json` |
| Icarus / Verilator run, 10^6 vectors | 98.24 / 0.53 | s | T | `tb_secded_speed.v` | machine-dependent; ratio 183.7 (≥ 100 on every rerun: 214, 367 in earlier runs) |
| Verilator build | 5.2 | s | T | | |
| Parity32 LUT4, default / -noabc / bound | 12 / 21 / 11 | LUT4 | T/C | | bound ⌈31/3⌉; -noabc matches Ch 10 |
| wdt_top LUT4 / FF / carry / LC / Fmax | 43 / 31 / 48 / 68 / 53.9 MHz | – | T | UP5K sg48, seed 1 | FF count analytic |
| secded_bist | 308 / 182 / 13 / 448 / 25.4 MHz | – | T | | meets 12 MHz |
| simplex_top | 16 / 16 / 14 / 19 / 102.5 MHz | – | T | | same as Ch 10/11 counter (16 LUT, 16 FF, 14 carry) |
| tmr_top (as written) | 32 / 16 / 14 / 35 / 78.4 MHz | – | T | | FF = simplex: copies merged by opt_merge |
| tmr_keep_top | 32 / 48 / 14 / 83 / 63.3 MHz | – | T | | FF = 3 × 16 |
| scrub_top | 390 / 117 / 104 / 418 / 20.9 MHz, 3 BRAM | – | T | | BRAM: 39-bit × 256 in 16-bit RAMs needs 3 |
| TMR overhead (keep vs simplex) LC / FF / LUT / Fmax | 4.37 / 3.0 / 2.0 / 0.62 | ratio | C | | Ch 11 handbook comparison |
| Scrubber slack at 12 MHz | 35.5 | ns | C | 83.3 − 47.8 | |
| Watchdog bitstream | 104 090 | bytes | T | icepack | device-sized |
| Scrub campaign A (m = 0.05) | 287 unc. / 266.9 MC / 302.3 closed | words | T/C | p = 12 500 ppm, T = 1 024 cycles, 10^6 cycles | +1.2σ vs MC |
| Scrub campaign B (m = 0.10, period ×2) | 568 / 553.4 / 584.9 | words | T/C | G = 4 | +0.6σ |
| Scrub campaign C (m = 0.10, rate ×2) | 1 097 / 1 106.9 / 1 169.7 | words | T/C | p = 25 000 ppm | −0.3σ |
| Per-visit ratio B/A | 3.96 sim, 3.87 closed | – | C | | m² law → 4 |
| Per-time ratio B/A | 1.98 | – | C | | T law → 2 |
| Case A corrections | 11 877 (12 451 of 12 482 upsets accounted) | – | T | | cancellations and read–write race |
| EOSAT-1 scrub: words / full pass at 80 MHz / gap for 20 min / duty | 67 108 864 / 3.36 s / 1 427 cycles / 0.28 % | – | C | 256 MiB, 4 cycles per visit | Ch 8 0.070 % × 4 cycles = 0.28 % |
| Problem answers | see `results_ch12_problems.json` | | C | | |
