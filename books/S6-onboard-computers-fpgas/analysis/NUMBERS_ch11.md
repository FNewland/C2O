# S6 Chapter 11 — Number log (Designing FPGAs to survive radiation)

Scripts, run 2026-12-01:

- `analysis/ch11_fpga_scrub.py` → `ch11_fpga_scrub_output.txt`, `results_ch11_scrub.json`
- `analysis/ch11_tmr_overhead.py` → `ch11_tmr_overhead_output.txt`, `results_ch11_tmr.json`; Yosys and nextpnr logs in `analysis/hdl_ch11/` (`*.stat`, `*_s1.pnr` … `*_s5.pnr`)

Tools: Yosys 0.71 and nextpnr-ice40 in their YoWASP builds (`yowasp-yosys`, `yowasp-nextpnr-ice40`, installed with pip on 2026-12-01); `synth_ice40 -noabc`; target iCE40 UP5K SG48 [E9]; clock constraint 12 MHz; seeds 1–5.

## Inputs and assumptions

| ID | Input | Value | Source | Label |
|---|---|---|---|---|
| A10.1 | Configuration bits $N_c$ | 1.0e8 | [ASSUMPTION, NUMBERS_ch10] | A |
| A11.1 | Essential-bit fraction $f_e$ | 0.10 (bracket 0.05–0.30) | [ASSUMPTION: replace with the tool's essential-bit report] | A |
| — | Per-bit upset rate, central | 1.25e-9 /bit/day | D1 rule top (S6 NUMBERS H3b) | C/X |
| — | Other cases | 1.25e-10 (D1 low), 4.95e-9 (simulator), 3.2549e-9 (Ch 7 D3 SDRAM), 4.15e-7 (Ch 7 GR712RC SRAM) /bit/day | H3b; Chapter 7 WE7.2 | C/X |
| — | Orbit period | 5 669.3 s | `orbit.yaml` mean motion | C |
| — | Design life | 3 years (1 095.75 d) | EOSAT1_SERIES_BASELINE | C |
| A11.2 | Configuration port | 32 bit at 100 MHz | [ASSUMPTION: internal configuration port class] | A |
| A11.3 | External blind scrub interface | quad SPI, 50 MHz | [ASSUMPTION] | A |
| A11.4 | Device fault-injection rate | 1 000 /s | [ASSUMPTION] | A |
| A11.5 | Design-level functional cross section of the TMR design | 1e-6 cm² | [ASSUMPTION, beam-planning example] | A |
| — | Per-bit heavy-ion saturation cross section (order of magnitude) | 1.6e-8 cm²/bit | [Sturesson-2011] (GR712RC on-chip SRAM) | C |

## Results: scrubbing (ch11_fpga_scrub.py)

| Quantity | Value | Unit | Script key | Independent check | Result |
|---|---|---|---|---|---|
| Essential-upset rate, central | 0.0125 /day; one per 80 days | – | Le_per_day_D1_high / mean_days_between_D1_high | N_c f_e λ | pass |
| Same, D1 low / simulator | 0.00125 (800 d) / 0.0495 (20.2 d) | 1/day | Le_per_day_* | linear in λ | pass |
| P(interrupt per orbit), central | 8.20e-4 | – | P_interrupt_per_orbit_D1_high | 1 − e^{−ΛT} ≈ ΛT = 8.20e-4 | pass |
| Interrupts over life: low / central / simulator | 1.37 / 13.7 / 54.2 | – | interrupts_life_* | Λ × life | pass |
| P(no interrupt over life), central / low | 1.13e-6 / 0.254 | – | P_no_interrupt_life_* | e^{−13.7}, e^{−1.37} | pass |
| Simplex unavailability T = 1 / 10 / 60 / 600 / 3 600 / 86 400 s | 7.23e-8 / 7.23e-7 / 4.34e-6 / 4.34e-5 / 2.60e-4 / 6.25e-3 | – | U_simplex_T* | Linear in T (ΛT/2) | pass |
| Outage per year at the same T | 2.28 / 22.8 / 137.0 / 1 370 / 8 218 / 197 235 s | – | outage_per_year_T* | U × 3.156e7 s | pass |
| P(TMR defeated, 3 yr), G = 1, same T | 6.61e-7 / 6.61e-6 / 3.96e-5 / 3.96e-4 / 2.38e-3 / 5.55e-2 | – | P_tmr_fail_life_T*_G1 | Linear in T while small; Monte Carlo below | pass |
| Same, G = 100 | 6.61e-9 / 6.61e-8 / 3.96e-7 / 3.96e-6 / 2.38e-5 / 5.71e-4 | – | P_tmr_fail_life_T*_G100 | ÷100 while small | pass |
| T for U = 1e-5 / 1e-6 | 138.2 / 13.82 | s | T_for_U* | 2U/Λ | pass |
| T for P(TMR, life) = 1e-3, G = 1 | 0.421 | h | T_for_Ptmr1e-3_G1_h | invert formula | pass |
| Essential-upset rate at f_e 0.05 / 0.30 | 0.00625 / 0.0375 | 1/day | Le_per_day_fe* | linear | pass |
| Monte Carlo of TMR law (Λ = 1e-3/s, T = 50 s, G = 4, 2e4 s, 20 000 runs) | 0.0776 vs analytic 0.0800 (ratio 0.970) | – | mc_tmr_* | Standard error 0.0019; difference 1.3 σ | pass |
| Ch 7 D3-SDRAM rate: Λ_e / U(60 s) / P_TMR(60 s, G=1) / T for 1e-3 | 0.0325 /d / 1.13e-5 / 2.69e-4 / 223 s | – | *_ch7_sdram | same formulas | pass |
| Ch 7 GR712RC-SRAM rate: Λ_e / U(60 s) / P_TMR(60 s, G=1) / T for 1e-3 | 4.15 /d / 1.44e-3 / 0.987 / 13.7 ms | – | *_ch7_gr712_sram | same formulas | pass |
| Configuration port rate / size / full readback | 400 MB/s / 12.5 MB / 31.25 ms | – | cfg_port_MB_s / cfg_bytes_MB / t_full_readback_ms | 12.5e6/4e8 | pass |
| Port duty at T = 1 / 10 / 60 s | 3.125 / 0.3125 / 0.0521 | % | port_duty_T* | t_read/T | pass |
| Blind scrub over quad SPI 50 MHz | 0.5 | s | t_blind_spi_quad_s | 12.5e6 / 25e6 B/s | pass |
| Zero-failure injections, 95 %, p = 0.01 / 0.001 | 299 / 2 995 | – | n_zero_fail_95_* | ≈ 3/p (rule of three) | pass |
| Injections for ±1 % at 95 % | 9 604 | – | n_prop_1pct | 1.96² × 0.25 / 0.01² | pass |
| 95 % half-width at n = 4 000 | 1.55 | % points | fi_halfwidth_4000 | — | pass |
| Exhaustive injection of 1e7 essential bits at 1 000/s | 2.78 | h | t_exhaustive_ess_h | 1e4 s | pass |
| Beam: events for ±10 % / fluence for bit cross section | 100 / 62.5 ions/cm² | – | beam_events_10pct / beam_fluence_bit_cm2 | 1/√N; 100/(1.6e-8 × 1e8) | pass |
| Beam: upsets per unit fluence / flux limit / time | 1.6 / 2.0 ions/(cm² s) / 31.25 s | – | beam_* | 0.1/(1.6 × 0.03125) | pass |
| Beam: design-level fluence / time at flux limit | 1e8 ions/cm² / 578.7 d | – | beam_fluence_design_cm2 / beam_time_design_days | 1e8 / 2 / 86 400 | pass |
| Poisson 95 % upper limit, k = 0 / 7 | 2.996 / 13.148 | events | poisson_upper95_k* | k = 0: −ln 0.05 = 2.996; k = 7 table value 13.15 | pass |
| Problem 11.1 | 0.02 /day; 50 d | – | p1_* | 2e8 × 0.08 × 1.25e-9 | pass |
| Problem 11.2 | 0.125 s; 2.5 % | – | p2_* | 12.5 MB / 100 MB/s | pass |
| Problem 11.5 SEC-DED storage | 43.875 | kbit | p5_secded_kbit | 36 × 39/32 | pass |
| Problem 11.7 σ / upper / fluence for 100 events | 1.4e-6 / 2.63e-6 cm² / 7.14e7 ions/cm² | – | p7_* | 7/5e6; 13.148/5e6 | pass |

## Results: TMR overhead and fault injection (ch11_tmr_overhead.py)

| Quantity | Simplex | Local TMR | Global TMR | Independent check | Result |
|---|---|---|---|---|---|
| Flip-flops (SB_DFF) | 16 | 48 | 48 | 3 × 16 | pass |
| LUT4 | 16 | 32 | 112 | 16 + 16; 3 × 16 + 4 × 16 | pass (exact) |
| Carry cells | 14 | 14 | 42 | 1 × 14; 3 × 14 | pass (exact) |
| LUT ratio to simplex | 1.0 | 2.0 | 7.0 | — | — |
| Logic cells after placement | 19 | 83 | 117 | ratio 4.37 / 6.16 | — |
| Median Fmax, seeds 1–5 | 102.46 MHz | 58.68 MHz | 71.45 MHz | ratio 0.573 / 0.697; spread LTMR 52.7–63.1, GTMR 71.5–73.5 | — |
| Fault injection, 4 000 per design: masked / corrected / failure | 6.1 / 0 / 93.9 % | 4.9 / 59.6 / 35.5 % | 7.4 / 84.2 / 8.5 % | Checks in script: golden count reproduced; single-domain FF upset corrected in both TMR forms; failure shares below the share of single-point sites (2/5 and 1/10) | pass |

Note: the first synthesis attempt (all copies in one module with `(* keep *)` on the registers) merged the triplicated registers back to 16 flip-flops; the version on disk keeps each copy in a `(* keep_hierarchy *)` module. Recorded in Chapter 11 §11.3.3 as a method step.
