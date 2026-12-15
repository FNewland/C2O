# S6 — Number log

Every computed or assumed number in the volume, with its script, inputs and independent check. This first issue holds the baseline numbers from `analysis/00_baseline_check.py`, run on **2026-12-01** against the working tree of `sim/configs/eosat1/` (same configuration as O1 NUMBER_LOG baseline 2373ae0 for every file read). Full output: `analysis/baseline_output.txt`; machine-readable: `analysis/baseline_results.json`.

Labels: **C** calculated from configuration; **M** read from a subsystem manual (Markdown); **X** depends on an extension in `EOSAT1_EXTENSIONS.md`; **A** assumption.

Rerun: `python3 books/S6-onboard-computers-fpgas/analysis/00_baseline_check.py`

## Inputs read

| Input | Value | Source | Label |
|---|---|---|---|
| Orbit period | 5 669.3 s (94.49 min) | `orbit.yaml` TLE mean motion 15.24 rev/day | C |
| Simulator tick | 1.0 Hz | `mission.yaml network.sim_tick_hz` | C |
| Clock drift nominal / σ / failure | 12.0 / 4.0 / 500 ppm | `subsystems/obdh.yaml` | C |
| Clock-event threshold | 1.0 s | `obdh.yaml clock_jump_event_threshold_s` | C |
| Watchdog period | 30 ticks | `obdh.yaml watchdog_period_ticks` | C |
| CPU baseline | 35 % | `obdh.yaml cpu_baseline_pct` | C |
| OBC RAM | 256 MiB | `manual/04_obdh.md` §2.1 | M |
| OBC clock | 80 MHz | `manual/04_obdh.md` §2.1 | M |
| Watchdog timeout (manual) | 10 s | `manual/04_obdh.md` §2.2 | M |
| Auto-boot delay after reboot | 10 s | `manual/04_obdh.md` §3.1 | M |
| Image CRC check at boot | 10 s | `obdh_basic.py` (simulator constant) | C |
| SEU probability | 1.5×10⁻⁴ s⁻¹ | `obdh_basic.py seu_prob` (simulator constant) | C |
| Scrub progress | 5 % per min | `obdh_basic.py` (simulator constant) | C |
| Memory regions, S15 stores | see H5 | `subsystems/memory_map.yaml`, `mcs/pus_services.yaml` | C |
| OBC node | 0.35 kg, 900 J/(kg·K), 3.0 W, G = 0.6 W/K | `subsystems/tcs.yaml` | C |
| FDIR trips | `obdh.temp > 65`, `obdh.reboot_count > 4` | `subsystems/fdir.yaml` | C |
| EDAC code | (39,32) SEC-DED | E2 | X / A |
| SDRAM peak | 80 MHz × 4 B | `[ASSUMPTION: 32-bit bus, one word per clock]` | A |
| LEO TID rate | 1–3 krad(Si)/yr behind 2–3 mm Al | D1 Ch 12 §12.3.2, interim (E4) | X |
| Active life | 2 years | `orbit.yaml` comment "2-year active phase" | C |
| GR712RC TID / DMIPS | 300 krad(Si); 250 DMIPS at 100 MHz, 2 cores | [GR712RC], [ESA-uP] (E1) | X |
| CPU-load design target | 50 % | `[ASSUMPTION: margin policy TBC by author]` | A |

## Headline numbers

| ID | Quantity | Value | Unit | Label | Independent check | Result |
|---|---|---|---|---|---|---|
| H1a | OBC clock drift, nominal | 1.037 | s/day | C | Stepping the simulator's own rule `obc_time += dt(1+ppm·10⁻⁶)` for 86 400 one-second ticks gives 1.037 s; manual 12 §5 "~1 s/day" | pass |
| H1b | Drift, ±2σ unit spread | 0.35 to 1.73 | s/day | C | Linear in ppm; limits bracket H1a | pass |
| H1c | Drift, injected oscillator failure | 43.2 | s/day | C | Manual 12 §5 "~43 s/day" | pass |
| H1d | Time for nominal drift to reach the 1 s clock-event threshold | 23.1 | h | C | 1 s / 12×10⁻⁶ = 83 333 s; consistent with "sync once a shift" | pass |
| H1e | Manual 04 §8.1 drift claim vs configuration | 1 037 | ratio | C/M | Ratio of 1.037 s/day to 1 ms/day | **FLAG I1** |
| H2a | CUC fine-time resolution | 15.259 | µs | C | 1/65 536 s; manual 12 §3 "~15.26 µs" | pass |
| H2b | CUC 32-bit coarse rollover from J2000 | 2136-02-07 | date | C | 2³² s = 136.10 Julian years; `datetime` arithmetic agrees (year 2136) | pass |
| H3a | Simulated SEU rate | 12.96 | upsets/day | C | = 0.85 per 94.49-min orbit; code comment "~1 per orbit" (assumes 6 600 s orbit) | pass |
| H3b | Implied per-bit upset rate in 256 MiB SEC-DED memory | 4.95×10⁻⁹ | /bit/day | C/X | D1 rule 1–10 /day/GB = 1.3×10⁻¹⁰ to 1.3×10⁻⁹ /bit/day: simulator is 4× the top of the range (training rate, see E5) | pass (noted) |
| H3c | Full-memory scrub period (simulator) | 20.0 | min | C | 100 % ÷ 5 %/min; code comment "~20 min" | pass |
| H3d | Mean time between uncorrectable (double-bit) words, 20-min scrub | 1.58×10⁵ | years | C/X | (i) Pair-count approximation C(n,2)(λT)² gives 1.62×10⁵ yr, ratio n/(n−1) = 1.026 as expected from the Poisson form; (ii) Monte Carlo on a scaled memory (2×10⁵ words, 400 trials, λT = 2×10⁻³): P(≥2 hits/word) = 2.885×10⁻³ vs analytic 2.888×10⁻³ | pass |
| H3e | Expected uncorrectable words over 2 years with no scrubbing | 0.7 | words | C/X | With 20-min scrub the same period gives 1.3×10⁻⁵ words; ratio 5.3×10⁴ equals T_noscrub/T_scrub as the T² law predicts | pass |
| H3f | Scrub bandwidth as share of SDRAM peak | 0.070 | % | C/A | 224 kB/s against 320 MB/s | pass |
| H4a | Watchdog timeout, configuration | 30 | s | C | Manual 04 §2.2 says 10 s | **FLAG I2** |
| H4b | Loss of application after a watchdog bite (timeout + auto-boot delay + CRC) | ~~50 (config) / 30 (manual)~~ **40 (config) / 20 (manual)**, corrected 2026-12-04 | s | C/M | The auto-boot delay and the CRC window are one 10 s timer in `obdh_basic.py`, so the planning sum counted it twice (S6-DR-05, Ch 4 WE4.1; simulator run confirms 10 s) | corrected |
| H4c | Reboots before autonomous EMERGENCY | 5 | reboots | C | `fdir.yaml reboot_count > 4`; separate from manual's 3-consecutive-reset bootloader hold (I3) | pass (noted) |
| H5a | Non-volatile memory mapped | 14.0 | MiB | C | No overlaps; top address 0x00FC0000 < 16 MiB; S15 sizes equal `pus_services.yaml capacity_bytes` | pass |
| H5b | HK store bytes per packet slot | 233.0 | B | C | ≥ 153-octet largest HK packet: 52 % margin | pass |
| H5c | Application image slot | 512 | KiB | C | A and B equal | pass |
| H6a | OBC board rise above structure (conductive link) | 5.0 | K | C | Explicit Euler over 5τ reaches 4.97 K = analytic 5(1−e⁻⁵); `tcs.yaml` comment "~5 K" | pass |
| H6b | OBC node thermal time constant | 525 | s | C | = 0.09 orbit; stack follows orbit average | pass |
| H6c | FDIR OBC over-temperature trip | 65 | °C | C | Below `mcs/limits.yaml` red-high 70 °C, so the on-board trip acts first | pass |
| H7 | Radiation design margin, GR712RC vs 2-year TID | 50 to 150 (interim); 44 behind 2.5 mm, 12.2 behind 1 mm on the 3-year dose (Ch 7) | – | X | ECSS-E-ST-10-12C margin policy (RDM ≥ 2) met by a wide margin; processor is not the dose driver | pass (superseded by Ch 7) |
| H8 | CPU demand at baseline load, one core at 80 MHz | 35 | DMIPS | X/A | Core capacity 100 DMIPS (1.25 DMIPS/MHz); 143 % headroom to the 85 % yellow limit; within 50 % target | pass |

## Notes for chapter authors

- H3b, H3d, H3e rest on the simulator's training SEU rate. Chapter 8 must present them as "with the simulator's rate" and set them against the physics rate from the seu-scrub tool (to be added as H9 when the tool exists).
- H4a/H4b and H1e must not be quoted until the author rules on I1 and I2.
- H7 uses D1's interim dose rate; replace with the D3/seu-scrub dose–depth value for 513 km, 97.39°.
- Quote rounded values in the text (about 1 s per day; 15.3 µs; about 13 upsets a day in the simulator; 20-minute scrub; 5 K; about 9 minutes time constant) and keep the log value for checks.


## Chapter number logs

Merged on 2026-12-04 by the reviewer from `analysis/NUMBERS_ch01.md` … `NUMBERS_ch14.md`, which stay in place (the Chapter 5–8 files are regenerated by `analysis/ch05_08_numbers_md.py`). The headline numbers above are the planning baseline; where a chapter supersedes one (H4b, H7, the E2 code behind H3b–H3f), the chapter log governs. The reviewer's independent recomputations are in `analysis/review/independent_checks.py` and REVIEW.md.

### Chapter 1

### S6 — Number log, Chapter 1 (The on-board computer in the spacecraft)

Script: `analysis/ch01_hk_data_rate.py` (output `analysis/ch01_hk_data_rate_output.txt`), run 2026-12-01 against `sim/configs/eosat1/`. Labels: C calculated from configuration; M from a manual; X depends on an extension; A assumption. Other chapter-1 figures are quoted from Chapters 2–4 and from NUMBERS.md (H1a, H1d) and are logged there.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Packet overhead per HK packet | 19 | octets | C | 6 primary + 9 secondary (incl. 6-octet CUC) + 2 SID + 2 CRC (`ecss_packet.py`, `tm_builder.py`) | SID 2 packet = 153 octets, equal to Chapter 5 and the simulator's `TMBuilder`; the `pus_services.yaml` comment says 152 (S6-DR-10): pass |
| Per-SID packet size and rate | Table 1.2 | octets, bit/s | C | `hk_structures.yaml` pack formats and intervals | Sum of parameter sizes per struct; see below |
| HK rate, all 11 SIDs | 1 759.4 | bit/s | C | Table 1.2 | Packets/day × mean size: 198 720 × 95.6 B = 19.00 MB/day, same as rate route; equal to S7 H1a |
| HK volume, all SIDs | 19.00 | MB/day | C | as above | as above |
| HK rate, application SIDs (no beacon) | 1 729.5 | bit/s | C | Table 1.2 | sum check |
| HK rate, default SIDs [1, 11] | 847.7 | bit/s | C | `simulation.yaml housekeeping.default_enabled_sids` | 840.0 + 7.7 |
| Manual 04 §5 NOMINAL | 2 048.0 bit/s; 22.12 MB/day | — | M | 1 Hz × 256 B | ratio to config total 1.164 ("16 % higher") |
| Manual 04 §5 SAFE | 102.4 bit/s; 1.11 MB/day | — | M | 0.1 Hz × 128 B | dimensional |
| Manual 04 §5 boot loader | 5.1 bit/s; 0.06 MB/day | — | M | 0.01 Hz × 64 B | dimensional |
| Beacon rate ratio manual/config | 3.33 (rate), 2.2 (size) | — | C/M | 100 s vs 30 s; 64 vs 29 octets | arithmetic; S6-DR-01 |
| HK store history, all application SIDs (no beacon) | 2.21 h (132 min) | h | C | 18 000 packets / 2.267 packets/s | bytes used 1.66 MiB < 4 MiB partition |
| HK store history, all 11 SIDs (used in R-OBC-02; reviewer 2026-12-04) | 2.17 h (130 min) | h | C | 18 000 packets / 2.300 packets/s | = Ch 5 WE5.3 2.17 h; 1.64 MiB used |
| HK store history, default SIDs | 4.84 h | h | C | 18 000 / (1 + 1/30) | arithmetic |
| History vs longest contact gap | 1.64 (1.67 without beacon) | ratio | C | O1 NUMBER_LOG max gap 79.3 min | R-OBC-02 threshold 1.5 × 79.3 = 119 min |
| Worst-case store bytes | 2.75 | MB | C | 18 000 × 153 octets | < 4.19 MB partition |
| HK generated in one max gap | 1 042 | kB | C | 79.3 min × application SID byte rate | dimensional |
| Clock drift, time to 1 s | 1.037 s/day; 23.1 h | — | C | 12 ppm, 1.0 s threshold | = NUMBERS.md H1a, H1d (stepping check) |
| Orbit period | 5 669.3 | s | C | TLE mean motion 15.24 rev/day | = NUMBERS.md input |
| P1.3 TCS at 8 s | 50.0 bit/s; total 1 802.7 bit/s | — | C | SID 3 50 octets | arithmetic |
| P1.4 AOCS SIDs 2, 7 at 2 s | 2.767 packets/s; 1.81 h | — | C | +0.5 packets/s | 109 min < 119 min threshold |
| P1.7 beacons per 8-min pass | 16 (config); 4.8 (manual) | — | C/M | 480 s / 30 s; 480 s × 0.01 Hz | config comment "10–16 beacons" per pass |
| P1.8 +2σ unit time to 1 s | 13.9 | h | C | 20 ppm | 1/(20e-6)/3600 |

Assumptions used in Chapter 1 text (plain words there): CPU design target 50 % (R-OBC-01); survival range −30 to +80 °C (R-OBC-06); the six requirement thresholds of WE1.1 are proposals for the author.

### Chapter 2

### S6 — Number log, Chapter 2 (OBC architectures)

Scripts: `analysis/ch02_redundancy.py`, `analysis/ch02_trade_can_spw.py`, `analysis/ch02_bus_switchover_check.py` (outputs `*_output.txt`), run 2026-12-01.

Assumptions (A): λ = 2 000 FIT active; dormant factor k = 0.1; coverage c = 0.99; selection circuit 100 FIT; year = 8 766 h. Mission times 2 yr (`orbit.yaml` comment) and 3 yr (`eps.yaml design_life_years`, series baseline).

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| λt at 2 yr / 3 yr | 0.0351 / 0.0526 | — | A | arithmetic |
| R single, 2 / 3 yr | 0.96554 / 0.94876 | — | A | e^-x |
| R hot pair (c = 0.99), 2 / 3 yr | 0.99848 / 0.99689 | — | A | limiting case: standby formula with k = 1 equals hot (asserted) |
| R cold pair (k = 0.1, c = 0.99), 2 / 3 yr | 0.99900 / 0.99804 | — | A | Monte Carlo 2×10⁶: 0.99904 ± 0.00002 (−1.6σ) / 0.99803 ± 0.00003 (+0.1σ) |
| Q cold pair 3 yr | 1.9643×10⁻³ | — | A | small-x approximation 2.018×10⁻³ (+2.8 %) |
| R cold, c = 1 / k = 0 (3 yr) | 0.99853 / 0.99817 | — | A | c = 0 reduces to single (asserted) |
| R active parallel ideal (3 yr) | 0.99737 | — | A | hot formula with c = 1 (asserted) |
| R 2-out-of-3 (3 yr) | 0.99239 | — | A | crossover with single at ln2/λ = 39.5 yr |
| Unreliability ratio single/cold (2 / 3 yr) | 34.5 / 26.1 | — | A | arithmetic |
| Coverage sensitivity 3 yr: c = 0.95 / 0.90 | 0.99604 / 0.99356 | — | A | Q ratio c=0.95 vs 0.99 = 2.01 |
| Coverage floor (1−c)(1−e^-x), 3 yr | 5.12×10⁻⁴ (26 % of Q) | — | A | first term of expansion |
| Dormant sensitivity 3 yr: k = 0.3 / 1.0 | 0.99778 / 0.99689 | — | A | k = 1 equals hot |
| MTTF single / cold / 2oo3 | 57.0 / 108.4 / 47.5 | yr | A | cold MTTF by trapezoid integration 9.5000×10⁵ h = closed form |
| Order-of-magnitude: (λt)²/2 at 3 yr | 0.14 | % | A | brackets cold Q (0.20 %) from below |
| Selection circuit 100 FIT: R_sw 3 yr; pair × sw 2 / 3 yr | 0.99737; 0.99725 / 0.99541 (Q 4.59×10⁻³) | — | A | series product |
| P2.3 cold coverage matching hot (c = 0.99) at 3 yr | 0.9670 | — | A | bisection on closed form |
| CAN 8-byte frame bits, no stuffing / worst | 111 / 135 | bit | C | stuffable 98 bits, ⌊97/4⌋ = 24 stuff bits; Chapter 6 derives |
| CAN payload efficiency; capacity at 1 Mbit/s | 0.474–0.577; 474–577 kbit/s | — | C/X (E6) | 64/135, 64/111 |
| HK on CAN wire rate; load | 3 122–3 794 bit/s; 0.31–0.38 % | — | C/X | full-frame approximation 3 711 bit/s (exact slightly higher, short frames) |
| HK load on 100 Mbit/s SpaceWire | 0.0022 % | — | C | 10-bit data characters (ECSS-E-ST-50-12C) |
| Conductors: dual CAN / SpW 7 nodes redundant | 4 / 112 (56 non-redundant) | — | C/A (7 nodes) | 7 × 8 × 2 |
| SpW ports needed / available | 14 / 6 | — | C | [GR712RC] |
| Weighted scores CAN / SpW | 3.95 / 2.85 | — | A (weights, scores) | ±20 % one-at-a-time: 0 of 12 flips, min lead 0.98; FC weight break-even 0.48; Dirichlet(50) 100 % CAN; uniform 90.3 % |
| P2.6 HK load at 500 kbit/s | 0.62–0.76 % | — | C | ×2 of 1 Mbit/s case |
| Bus switchover check (simulator) | CAN-A failed, active bus stays A, can_bus_status = 0 after 30 s; OBC_SELECT_BUS 1 restores 1 | — | C (model run) | reading of `obdh_basic.py` 0x0A11 definition agrees; S6-DR-02 |

### Chapter 3

### S6 — Number log, Chapter 3 (Processors for small spacecraft)

Scripts: `analysis/ch03_cpu_budget.py`, `analysis/ch03_processor_trade.py` (outputs `*_output.txt`), run 2026-12-01. `tools/obc-budget` does not exist (`tools/TOOL_MAP.md`), so the budget is computed directly.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| DMIPS/MHz per GR712RC core | 1.25 | DMIPS/MHz | X (E1) | 250 DMIPS / (2 × 100 MHz) [ESA-uP] | between UT699 1.14 and LEON3 non-FT 1.4 |
| Capacity, one core at 80 MHz | 100 | DMIPS | X | manual 04 §2.1 | = NUMBERS.md H8 |
| Capacity, two cores at 80 MHz | 200 | DMIPS | X | — | arithmetic |
| Load by mode (boot, SAFE, NOMINAL, EMERGENCY) | 15, 25, 35, 55 | % | C | `obdh.yaml` 35 %; offsets −10/+20 and boot 15 parsed from `obdh_basic.py` | NOMINAL equals cpu_baseline_pct (asserted) |
| Margin to 50 % target | +35, +25, +15, −5 | points | C/A | target assumed 50 % | S6-DR-03 for EMERGENCY |
| Margin to yellow 85 % | +70, +60, +50, +30 | points | C | `mcs/limits.yaml` 0x0302 | absolute route: 85 DMIPS / 35 DMIPS = 2.43 |
| Growth allowed before yellow | 467, 240, 143, 55 | % | C | (85−u)/u | as above |
| Task split (NOMINAL) | Table 3.3, sum 35.0 DMIPS | DMIPS | A | representative split | sum asserted equal to baseline |
| 4 Hz loop | +18 DMIPS; NOMINAL 53 %, EMERGENCY 73 % | — | A | 6 of 10 AOCS DMIPS scale | arithmetic |
| One core at 100 MHz | 125 DMIPS; NOMINAL 28 % | — | X | — | arithmetic |
| One core at 66 MHz (P3.1) | 82.5 | DMIPS | X | — | arithmetic |
| WCET model, miss rate 0 / 0.02 / 0.10 | 3.50 / 4.50 / 8.50 ms (×1.00, 1.29, 2.43) | ms | A | N = 2e5, CPI0 1.4, P = 20, 80 MHz | dimensional |
| DMIPS per W (2 cores / 1 core) | 133 / 67 | DMIPS/W | X | 1.5 W at 80 MHz [GR712RC] | arithmetic |
| LEON DMIPS/MHz: UT699, LEON3FT-RTAX | 1.14, 0.80 | DMIPS/MHz | C | [ESA-uP] | arithmetic |
| TID screen margin on 6 krad | A 5 (est.), B 50, C TBD | — | X (E4) | Table 8-4; [GR712RC] | E4 requirement 12 krad |
| Weighted scores A / B / C | 3.80 / 3.95 / 3.25 | — | A | Table 3.5 | ±20 %: 1 of 12 flips (radiation ×0.8); radiation-weight break-even 0.211; Dirichlet(50) B 67.6 %, A 32.4 %, C 0.0 % |

### Chapter 4

### S6 — Number log, Chapter 4 (Inside the OBC board)

Script: `analysis/ch04_boot_timeline.py` (output `analysis/ch04_boot_timeline_output.txt`), run 2026-12-01. The script imports the simulator's `OBDHBasicModel` for the timeline check.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Watchdog timeout config / manual | 30 / 10 | s | C / M | `obdh.yaml` 30 ticks at 1 Hz; manual 04 §2.2 | = NUMBERS.md H4a |
| Auto-boot timer = CRC window | 10 | s | C | `obdh_basic.py` `boot_app_timer = 10.0` | simulator run: outage after reset 10 s |
| Hang to application, config / manual | 40 / 20 | s | C/M | timeout + 10 s | simulator: obc_crash reset tick 1, app tick 10; watchdog_reset reset tick 1, app tick 11. **Corrects H4b (50 / 30 s): S6-DR-05** |
| Boot loop period config / manual | 40 / 20 | s | C/M | — | arithmetic |
| 3rd reset, 5th reboot (config) | 110, 190 | s | C | first hang at 0 | arithmetic; manual: 50, 90 s |
| P4.2 (5 s run before each hang) resets | 30, 75, 120, 165, 210 | s | C | config | arithmetic |
| Boot steps on hardware: POR / copy / CRC / total | 200 / 9.8 / 52 / 262 | ms | A | 512 KiB, 6 cycles/word at 80 MHz; 10 instr/byte at 100 DMIPS | dimensional |
| Copy with 32 wait states (P4.5) | 55.7 | ms | A | 34 cycles/word | arithmetic |
| Longest kick gap at 85 % / 98 % | 3.01 / 3.10 | s | A | P_k 1 s, C_k 2 ms, B 2 s | B dominates; limiting case U→0 gives 3.002 s |
| Watchdog lower bound (factor 2) | 6.20 | s | A | — | ratios: 10 s → 1.61, 30 s → 4.84 |
| Lower bound with B = 5 s (P4.7) | 12.20 | s | A | gap 6.10 s | arithmetic |
| Stale wheel acceleration | 1.910 | °/s² | C | 0.002 N·m / 0.060 kg·m² (`aocs.yaml`) | dimensional |
| Stale wheel rate after 20 s / 40 s (unsaturated) | 38.20 / 76.39 | °/s | C | — | capped: wheel saturates after h/τ = 15 s; body-rate ceiling h_Z/I = 57.3 °/s |
| Stale MTQ acceleration | 0.076 | °/s² | C/A | 1.6 A·m² × 50 µT (assumed) / 0.060 | dimensional |
| Stale MTQ rate after 20 s / 40 s | 1.53 / 3.06 | °/s | C/A | — | arithmetic |
| Time to 0.5 °/s: wheel / MTQ | 0.26 / 6.5 | s | C/A | detumble exit 0.5 °/s (`aocs.yaml` comment) | outage/MTQ = 6.1 |
| Windowed watchdog jitter allowance | 0.5 early / 1.0 late | s | A | window 0.5–2.0 s, period 1 s | arithmetic |
| Hold-up capacitance 10 ms / 20 ms | 280 / 560 | µF | A | P_in 3.53 W (3 W / 0.85), V1 24.0 V (`eps.yaml` min), V2 18.0 V | energy check 35.3 mJ = 35.3 mJ |
| Hold-up with V2 = 12 V (P4.3) | 163 | µF | A | — | arithmetic |
| Brown-out window (example) | 3.135–3.234 V; threshold 3.18 V ±1 % = 3.148–3.212 V | V | A | device ±5 %, regulator ±2 % | inside window: True; 3.0 V threshold 0.135 V below device minimum |
| Heat telemetry at 35 % NOMINAL | 22.0 W vs 3.0 W (×7.3) | W | C | `obdh_basic.py` formula | option (a) 3.05 W; S6-DR-04 |

### Chapter 5

### S6 Chapter 5 — number log

Scripts (run 2026-12-01, Python 3, numpy/scipy/pyyaml): `analysis/ch05_secded.py`, `analysis/ch05_memory_map.py`, `analysis/ch05_problems.py`. Machine-readable output: the matching `.out.json` files. This file is regenerated by `analysis/ch05_08_numbers_md.py`.

Inputs: `subsystems/memory_map.yaml`, `memory/memory_map.yaml`, `mcs/pus_services.yaml`, `telemetry/hk_structures.yaml`, `simulation.yaml` (default SIDs [1, 11]); simulator protocol overheads (6 + 9 + 2 + 2 octets) and `MAX_TM_PACKET_OCTETS` 256; O1 NUMBER_LOG max contact gap 79.3 min; design life 3 yr (series baseline). Labels: C = from configuration; X = extension E2/E3; A = assumption.

Assumptions: `[ASSUMPTION: wear-out margin factor 2 on P/E cycles]`; `[ASSUMPTION: S1/S8 reports to store 1 neglected in retention]`; `[ASSUMPTION: config table rewritten once a day for the endurance illustration]`.

Independent checks (summary):
- SEC-DED: exhaustive enumeration of 7 839 single and 148 941 double errors over 201 words, zero failures; hand syndrome 53 = 20^21^22^34 matches the script's check bits 101011.
- CRC-16/CCITT-FALSE: standard check value 0x29B1 reproduced; second implementation `binascii.crc_hqx` agrees on every CRC quoted.
- Packet lengths: recomputed from formats and by the simulator's own `TMBuilder` (identical for all 11 SIDs).
- Retention: closed form N/r vs discrete-event ring simulation (4.8387 vs 4.8386 h).
- Endurance: slot model vs byte model with ideal wear levelling over 16 MiB (12 097 vs 1 241 cycles) brackets the design.
- Map: overlap test on both maps; alignment of every region start to min(size, 64 KiB).


#### All values

| Script | Quantity | Value | Unit | Check / note |
|---|---|---|---|---|
| ch05_secded | H74 data 1011 -> codeword p1p2d1p4d2d3d4 | 0110011 |  |  |
| ch05_secded | H74 syndrome after flipping position 5 | 5 |  | must equal 5 |
| ch05_secded | H74 all 16x7 single errors located | True |  |  |
| ch05_secded | SECDED data word | 0x0801C000 |  |  |
| ch05_secded | SECDED check bits c1 c2 c4 c8 c16 c32 | 101011 |  |  |
| ch05_secded | SECDED overall parity p0 | 0 |  |  |
| ch05_secded | SECDED codeword (39 bits, hex) | 0x0500710012 |  |  |
| ch05_secded | SECDED flip data bit 13: Hamming position | 19 |  |  |
| ch05_secded | SECDED flip data bit 13: syndrome | 19 |  | status corrected, corrected word 0x0801C000 |
| ch05_secded | SECDED flip data bits 13 and 20: status/syndrome | double/9 |  |  |
| ch05_secded | SECDED single errors tested | 7839 |  | all corrected |
| ch05_secded | SECDED double errors tested | 148941 |  | all detected |
| ch05_secded | SECDED failures in exhaustive test | 0 |  |  |
| ch05_secded | SECDED double patterns per word | 741 |  |  |
| ch05_secded | SECDED triple patterns | 9139 |  |  |
| ch05_secded | SECDED triple errors miscorrected (fraction) | 0.692855 |  | 2807 flagged by out-of-range syndrome |
| ch05_secded | SECDED code rate 32/39 | 0.820513 |  |  |
| ch05_secded | SECDED storage overhead 7/32 | 0.21875 |  |  |
| ch05_secded | SEC-DED check bits for k=8 | 5 | bits | SEC r=4; overhead 0.625 |
| ch05_secded | SEC-DED check bits for k=16 | 6 | bits | SEC r=5; overhead 0.375 |
| ch05_secded | SEC-DED check bits for k=32 | 7 | bits | SEC r=6; overhead 0.219 |
| ch05_secded | SEC-DED check bits for k=64 | 8 | bits | SEC r=7; overhead 0.125 |
| ch05_secded | SEC-DED check bits for k=128 | 9 | bits | SEC r=8; overhead 0.070 |
| ch05_secded | RS(12,8) over GF(2^4): t symbols | 2 | symbols | burst of up to 5 bits always inside t symbols |
| ch05_secded | RS(255,223) over GF(2^8): t symbols | 16 | symbols | burst of up to 121 bits always inside t symbols |
| ch05_secded | CRC check value '123456789' | 0x29B1 |  | standard check value 0x29B1 |
| ch05_secded | TC(17,1) octets before CRC | 18 01 C0 01 00 04 2F 11 01 |  |  |
| ch05_secded | TC(17,1) CRC | 0x5670 |  | binascii.crc_hqx gives 0x5670 |
| ch05_secded | CRC-16 undetected fraction of random long errors | 1.52588e-05 |  |  |
| ch05_memory_map | subsystem map regions | 11 |  |  |
| ch05_memory_map | subsystem map non-volatile total | 14 | MiB |  |
| ch05_memory_map | subsystem map RAM total | 384 | KiB |  |
| ch05_memory_map | subsystem map top of NV | 0x00FC0000 |  |  |
| ch05_memory_map | subsystem map overlaps | 0 |  |  |
| ch05_memory_map | PUS S6 map regions | 7 |  |  |
| ch05_memory_map | PUS S6 map overlaps | 0 |  |  |
| ch05_memory_map | regions only in subsystem map | HK Store, Event Store, Science Store, Alarm Store, Stack/Heap |  |  |
| ch05_memory_map | regions only in PUS S6 map | aocs_gains |  |  |
| ch05_memory_map | bytes reachable by S6 but absent from subsystem map | 12 | B |  |
| ch05_memory_map | subsystem-map bytes not reachable by S6 | 12.875 | MiB |  |
| ch05_memory_map | S6 patchable RAM window | 262156 | B |  |
| ch05_memory_map | S6 RAM window share of 256 MiB | 0.0976607 | % |  |
| ch05_memory_map | HK SID 1 EPS: payload/packet | 86/105 | octets | TMBuilder 105 interval 1.0 s |
| ch05_memory_map | HK SID 2 AOCS: payload/packet | 134/153 | octets | TMBuilder 153 interval 4.0 s |
| ch05_memory_map | HK SID 3 TCS: payload/packet | 31/50 | octets | TMBuilder 50 interval 60.0 s |
| ch05_memory_map | HK SID 4 Platform: payload/packet | 69/88 | octets | TMBuilder 88 interval 8.0 s |
| ch05_memory_map | HK SID 5 Payload: payload/packet | 56/75 | octets | TMBuilder 75 interval 8.0 s |
| ch05_memory_map | HK SID 6 TTC: payload/packet | 47/66 | octets | TMBuilder 66 interval 8.0 s |
| ch05_memory_map | HK SID 7 AOCS_DETERMINATION: payload/packet | 82/101 | octets | TMBuilder 101 interval 4.0 s |
| ch05_memory_map | HK SID 8 EPS Power Management: payload/packet | 27/46 | octets | TMBuilder 46 interval 8.0 s |
| ch05_memory_map | HK SID 9 PROP: payload/packet | 44/63 | octets | TMBuilder 63 interval 8.0 s |
| ch05_memory_map | HK SID 11 Beacon: payload/packet | 10/29 | octets | TMBuilder 29 interval 30.0 s |
| ch05_memory_map | HK SID 12 GPS_NAV: payload/packet | 40/59 | octets | TMBuilder 59 interval 8.0 s |
| ch05_memory_map | largest HK packet | 153 | octets | AOCS; configs/tests quote 152 |
| ch05_memory_map | HK store bytes per slot | 233.017 | B |  |
| ch05_memory_map | HK slot margin over largest packet | 52.2986 | % |  |
| ch05_memory_map | max_dump_bytes memory_map / pus_services | 1024 / 4096 |  |  |
| ch05_memory_map | TM(6,6) octets at max_dump_bytes | 1047 | octets | limit 256 (tm_builder MAX_TM_PACKET_OCTETS) |
| ch05_memory_map | largest dump that fits one 256-octet packet | 233 | B |  |
| ch05_memory_map | dumps to read one 512 KiB image at 233 B | 2251 |  |  |
| ch05_memory_map | checks to cover one 512 KiB image (max_check 1 MiB) | 1 |  |  |
| ch05_memory_map | checks to cover the 4 MiB HK store | 4 |  | if the store were mapped for S6 |
| ch05_memory_map | loads to patch one image at max_load 512 B | 1024 |  |  |
| ch05_memory_map | HK packets/s, default SIDs [1, 11] | 1.03333 | 1/s |  |
| ch05_memory_map | HK store retention, default SIDs | 4.83871 | h |  |
| ch05_memory_map | HK bytes/s, default SIDs | 105.967 | B/s |  |
| ch05_memory_map | HK store wraps per day, default SIDs | 4.96 | 1/day |  |
| ch05_memory_map | HK store P/E cycles over 3 yr, default SIDs | 5434.92 | cycles |  |
| ch05_memory_map | HK packets/s, all SIDs | 2.3 | 1/s |  |
| ch05_memory_map | HK store retention, all SIDs | 2.17391 | h |  |
| ch05_memory_map | HK bytes/s, all SIDs | 219.925 | B/s |  |
| ch05_memory_map | HK store wraps per day, all SIDs | 11.04 | 1/day |  |
| ch05_memory_map | HK store P/E cycles over 3 yr, all SIDs | 12097.1 | cycles |  |
| ch05_memory_map | discrete-event retention, default SIDs | 4.83861 | h |  |
| ch05_memory_map | retention / max contact gap (79.3 min), default | 3.66107 |  |  |
| ch05_memory_map | retention / max contact gap (79.3 min), all SIDs | 1.64483 |  |  |
| ch05_memory_map | endurance use default SIDs vs 1e+04 | 54.3492 | % |  |
| ch05_memory_map | endurance use all SIDs vs 1e+04 | 120.971 | % |  |
| ch05_memory_map | endurance use default SIDs vs 1e+05 | 5.43492 | % |  |
| ch05_memory_map | endurance use all SIDs vs 1e+05 | 12.0971 | % |  |
| ch05_memory_map | required endurance, all SIDs, margin x2 | 24194.2 | cycles |  |
| ch05_memory_map | config table cycles at one rewrite/day, 3 yr | 1095.75 | cycles |  |
| ch05_memory_map | cycles if HK wear levelled over 16 MiB (all SIDs, bytes model) | 1241.02 | cycles |  |
| ch05_problems | P5.1 syndrome | 7 |  |  |
| ch05_problems | P5.1 corrected | 1011010 |  |  |
| ch05_problems | P5.1 data d1d2d3d4 | 1010 |  |  |
| ch05_problems | P5.4 CRC 2F 11 | 0x09C7 |  |  |
| ch05_problems | P5.5 rate | 1.53333 | 1/s |  |
| ch05_problems | P5.5 retention | 3.26087 | h |  |
| ch05_problems | P5.6 rate | 0.950643 | 1/s |  |
| ch05_problems | P5.7 overlap | Configuration 131072 B |  |  |
| ch05_problems | P5.8 dumps | 5065 |  |  |
| ch05_problems | region starts aligned to min(size,64 KiB) | True |  |  |

### Chapter 6

### S6 Chapter 6 — number log

Scripts (run 2026-12-01, Python 3, numpy/scipy/pyyaml): `analysis/ch06_can_load.py`, `analysis/ch06_problems.py`. Machine-readable output: the matching `.out.json` files. This file is regenerated by `analysis/ch05_08_numbers_md.py`.

Inputs: `telemetry/hk_structures.yaml`, `simulation.yaml`; E6 (1 Mbit/s CAN, 2 Mbit/s RS-422); GR712RC 80 MHz (E1).

Assumptions: `[ASSUMPTION: each HK parameter byte crosses the bus once per structure cycle in 8-byte frames, plus a 1 Hz SYNC]`; `[ASSUMPTION: 5 ns/m cable, 150 ns one-way node delay]`; `[ASSUMPTION: 10 tq per bit, Prop_Seg 5 tq, SP 80 %]`; `[ASSUMPTION: 30 % bus-load ceiling]`; I2C VDD 3.3 V, VOL 0.4 V at 3 mA (UM10204 limits).

Independent checks (summary):
- Worst-case stuffing bound vs constructed frames with real CRC-15 and stuffing (20 000 frames, max 129 bits <= 135-bit bound); Fig 6.1 frame 60 bits <= 65 bound.
- Bus load: frame model vs direct byte sum; efficiency 0.46 below the 64/135 = 0.474 limit.
- Bus length: dimensional check (ns / (ns/m)); limiting case t_node -> 0 gives 50 m at 1 Mbit/s (250 ns / 5 ns per m).
- RMAP: header sizes per ECSS-E-ST-50-52C; efficiency bounded by 256/(12+256+1) on the reply path.
- I2C: Rp_max < Rp_min at 400 pF fast mode flags the infeasible case (consistent with UM10204 Fm+ purpose).


#### All values

| Script | Quantity | Value | Unit | Check / note |
|---|---|---|---|---|
| ch06_can_load | standard frame bits s=0 none/worst | 47/55 |  |  |
| ch06_can_load | standard frame bits s=1 none/worst | 55/65 |  |  |
| ch06_can_load | standard frame bits s=4 none/worst | 79/95 |  |  |
| ch06_can_load | standard frame bits s=8 none/worst | 111/135 |  |  |
| ch06_can_load | extended frame bits s=8 none/worst | 131/160 |  |  |
| ch06_can_load | random/structured search max stuffed bits, s=8 | 129 | bits | bound 135; search cannot exceed bound |
| ch06_can_load | all-zero frame s=8 stuffed bits | 127 | bits |  |
| ch06_can_load | CAN bits/s default SIDs stuffing none | 1257.8 | bit/s |  |
| ch06_can_load | CAN load at 1 Mbit/s default SIDs stuffing none | 0.12578 | % |  |
| ch06_can_load | CAN bits/s default SIDs stuffing worst | 1527 | bit/s |  |
| ch06_can_load | CAN load at 1 Mbit/s default SIDs stuffing worst | 0.1527 | % |  |
| ch06_can_load | CAN frames/s default SIDs | 12.0667 | 1/s |  |
| ch06_can_load | HK payload bytes/s default SIDs | 86.3333 | B/s | direct sum; efficiency check |
| ch06_can_load | CAN efficiency worst default SIDs | 0.452303 |  |  |
| ch06_can_load | CAN bits/s all SIDs stuffing none | 2526.44 | bit/s |  |
| ch06_can_load | CAN load at 1 Mbit/s all SIDs stuffing none | 0.252644 | % |  |
| ch06_can_load | CAN bits/s all SIDs stuffing worst | 3068.96 | bit/s |  |
| ch06_can_load | CAN load at 1 Mbit/s all SIDs stuffing worst | 0.306896 | % |  |
| ch06_can_load | CAN frames/s all SIDs | 23.7583 | 1/s |  |
| ch06_can_load | HK payload bytes/s all SIDs | 176.225 | B/s | direct sum; efficiency check |
| ch06_can_load | CAN efficiency worst all SIDs | 0.459374 |  |  |
| ch06_can_load | CAN load all SIDs worst at 125 kbit/s | 2.45517 | % |  |
| ch06_can_load | CAN load all SIDs worst at 250 kbit/s | 1.22758 | % |  |
| ch06_can_load | CAN load all SIDs worst at 500 kbit/s | 0.613792 | % |  |
| ch06_can_load | CAN load all SIDs worst at 1000 kbit/s | 0.306896 | % |  |
| ch06_can_load | payload efficiency limit 8-byte worst frame | 0.474074 |  |  |
| ch06_can_load | one worst 8-byte frame time at 1 Mbit/s | 135 | us |  |
| ch06_can_load | CAN max bus length at 1000 kbit/s | 20 | m | Prop_Seg 5 tq of 10, tq 100 ns |
| ch06_can_load | CAN max bus length at 500 kbit/s | 70 | m | Prop_Seg 5 tq of 10, tq 200 ns |
| ch06_can_load | CAN max bus length at 250 kbit/s | 170 | m | Prop_Seg 5 tq of 10, tq 400 ns |
| ch06_can_load | CAN sample point (1+5+2)/10 | 80 | % |  |
| ch06_can_load | GR712RC clocks per bit at 80 MHz, 1 Mbit/s | 80 |  | prescaler 8 -> 10 tq |
| ch06_can_load | SpW max data rate at 100 Mbit/s | 10 | MB/s | 10-bit data characters |
| ch06_can_load | RMAP read 256 B: command bits | 164 |  |  |
| ch06_can_load | RMAP read 256 B: reply bits | 2694 |  |  |
| ch06_can_load | RMAP read 256 B: link time (no latency) | 28.58 | us |  |
| ch06_can_load | RMAP read 256 B: efficiency | 71.6585 | % | payload bits / line bits both directions |
| ch06_can_load | RMAP read 256 B: reply-path efficiency | 95.026 | % |  |
| ch06_can_load | SpW link start-up rate | 10 | Mbit/s | ECSS-E-ST-50-12C |
| ch06_can_load | I2C Rp max standard 100 kbit/s Cb=100 pF | 11802.2 | ohm |  |
| ch06_can_load | I2C Rp max standard 100 kbit/s Cb=400 pF | 2950.55 | ohm |  |
| ch06_can_load | I2C Rp max fast 400 kbit/s Cb=100 pF | 3540.66 | ohm |  |
| ch06_can_load | I2C Rp max fast 400 kbit/s Cb=400 pF | 885.165 | ohm |  |
| ch06_can_load | I2C Rp min 3.3 V, VOL 0.4 V at 3 mA | 966.667 | ohm |  |
| ch06_can_load | I2C rise time 2.2 kohm 100 pF | 186.406 | ns |  |
| ch06_can_load | I2C bus-clear clocks | 9 |  | UM10204 bus clear |
| ch06_can_load | RS-422 2 Mbit/s 8N1 byte rate | 200 | kB/s |  |
| ch06_problems | P6.1 worst bits s=0..8 | [55, 65, 75, 85, 95, 105, 115, 125, 135] |  |  |
| ch06_problems | P6.1 check vs formula s=3 | 85 |  |  |
| ch06_problems | P6.2 Lmax 1000k | 20 | m |  |
| ch06_problems | P6.2 Lmax 500k | 70 | m |  |
| ch06_problems | P6.3 Rp max fast 200 pF | 1770.33 | ohm |  |
| ch06_problems | P6.3 Rp min | 966.667 | ohm |  |
| ch06_problems | P6.3 rise time with 1.5 kohm | 254.19 | ns |  |
| ch06_problems | P6.5 SpW data rate, 4-byte header + 64 B + EOP | 9.35673 | MB/s |  |
| ch06_problems | P6.6 bits P F d0..d7 | 1001011010 |  |  |
| ch06_problems | P6.6 D | 1001011010 |  |  |
| ch06_problems | P6.6 S | 0011110000 |  |  |
| ch06_problems | P6.7 babbling frames/s range | 7407-9009 |  |  |
| ch06_problems | P6.8 RS-422 byte time 8N1 2 Mbit/s | 5 | us |  |
| ch06_problems | P6.8 4 KiB transfer time | 20.48 | ms |  |

### Chapter 7

### S6 Chapter 7 — number log

Scripts (run 2026-12-01, Python 3, numpy/scipy/pyyaml): `analysis/ch07_radiation.py`, `analysis/ch07_problems.py`. Machine-readable output: the matching `.out.json` files. This file is regenerated by `analysis/ch05_08_numbers_md.py`.

Inputs: D3 `ch06_dose_depth.out.json` (AP-8 MIN, AE-8 MAX, ESP 95 %, 3 yr), D3 `ch06_sector.out.json`, D3 `ch07_see_rate.out.json` (LET spectra at OBC, generic SDRAM rates), D3 `data/ch06_spectra.json` (along-track series); [Sturesson-2011] sigma_sat 1.6e-8 cm2/bit over 432 128 bits, SEL-free to 118 MeV cm2/mg, 300 krad TID; simulator 1.5e-4 /s.

Assumptions: `[ASSUMPTION: GR712RC SRAM Weibull L0 = 1 (0.5, 3), W = 15, s = 1.5]` (E5); RDM 2 (ECSS-E-ST-10-12C policy, series value); check bits counted as sensitive (39/32).

Independent checks (summary):
- LET-to-charge 0.010365 pC/um vs D3's 96.48 MeV cm2/mg per pC/um (same physics, separate code).
- D3 generic-SDRAM GCR rate reproduced to 4 figures by this script's spectrum reconstruction and thin-RPP integral.
- Step cross-section closed form upper-bounds every Weibull rate (ratio 0.061 at L0 = 1).
- Device cross section from bit value 6.9e-3 cm2 vs published 6.6e-3 cm2/device.
- 2.5 mm dose 6.82 krad inside D1 rule 3-9 krad over 3 yr; electron share falls with depth (1 mm/4 mm ratio 7.8).
- SAA share and time fraction from the 1-day series (99.9 %, 6.5 %) vs D3 7-day values (99.8 %, 6.8 %).


#### All values

| Script | Quantity | Value | Unit | Check / note |
|---|---|---|---|---|
| ch07_radiation | 1 Gy in rad | 100 |  |  |
| ch07_radiation | charge per um for LET 1 MeV cm2/mg in Si | 0.0103652 | pC/um | D3 Ch 4: 96.48 MeV cm2/mg per pC/um |
| ch07_radiation | LET per pC/um | 96.4767 | MeV cm2/mg |  |
| ch07_radiation | D3 sector dose at OBC, 3 yr 95% | 2.90671 | krad(Si) |  |
| ch07_radiation | solid-sphere dose 1.0 mm Al, 3 yr 95% | 24.4853 | krad(Si) |  |
| ch07_radiation | solid-sphere dose 1.0 mm Al, 2 yr 95% | 17.0767 | krad(Si) |  |
| ch07_radiation | part rating for RDM 2 at 1.0 mm | 48.9706 | krad(Si) |  |
| ch07_radiation | GR712RC RDM at 1.0 mm | 12.2522 |  |  |
| ch07_radiation | RDM of 10 krad part at 1.0 mm | 0.408408 |  |  |
| ch07_radiation | RDM of 20 krad part at 1.0 mm | 0.816817 |  |  |
| ch07_radiation | RDM of 50 krad part at 1.0 mm | 2.04204 |  |  |
| ch07_radiation | solid-sphere dose 2.5 mm Al, 3 yr 95% | 6.82102 | krad(Si) |  |
| ch07_radiation | solid-sphere dose 2.5 mm Al, 2 yr 95% | 4.84599 | krad(Si) |  |
| ch07_radiation | part rating for RDM 2 at 2.5 mm | 13.642 | krad(Si) |  |
| ch07_radiation | GR712RC RDM at 2.5 mm | 43.9817 |  |  |
| ch07_radiation | RDM of 10 krad part at 2.5 mm | 1.46606 |  |  |
| ch07_radiation | RDM of 20 krad part at 2.5 mm | 2.93211 |  |  |
| ch07_radiation | RDM of 50 krad part at 2.5 mm | 7.33028 |  |  |
| ch07_radiation | solid-sphere dose 4.0 mm Al, 3 yr 95% | 3.15357 | krad(Si) |  |
| ch07_radiation | solid-sphere dose 4.0 mm Al, 2 yr 95% | 2.30747 | krad(Si) |  |
| ch07_radiation | part rating for RDM 2 at 4.0 mm | 6.30714 | krad(Si) |  |
| ch07_radiation | GR712RC RDM at 4.0 mm | 95.1303 |  |  |
| ch07_radiation | RDM of 10 krad part at 4.0 mm | 3.17101 |  |  |
| ch07_radiation | RDM of 20 krad part at 4.0 mm | 6.34202 |  |  |
| ch07_radiation | RDM of 50 krad part at 4.0 mm | 15.8551 |  |  |
| ch07_radiation | GR712RC RDM, sector dose | 103.209 |  |  |
| ch07_radiation | part rating for RDM 2, sector dose | 5.81342 | krad(Si) |  |
| ch07_radiation | RDM of 20 krad part, sector dose | 6.88063 |  |  |
| ch07_radiation | E4 interim requirement vs RDM2 at 2.5 mm | 0.879634 |  |  |
| ch07_radiation | D1 rule range over 3 yr | 3-9 | krad(Si) | D3 2.5 mm value 6.82 inside |
| ch07_radiation | dose share electrons at 2.5 mm | 72.1872 | % |  |
| ch07_radiation | dose share solar protons at 2.5 mm | 23.444 | % |  |
| ch07_radiation | dose ratio 1 mm / 4 mm | 7.76431 |  |  |
| ch07_radiation | check: D3 SDRAM GCR LIS rate reproduced | 3.25489e-09 | /bit/day | D3 value 3.2549e-09 |
| ch07_radiation | GR712RC SRAM GCR rate L0=0.5 LIS | 5.20783e-07 | /bit/day |  |
| ch07_radiation | GR712RC SRAM upsets/day L0=0.5 LIS | 0.225045 | /day |  |
| ch07_radiation | GR712RC SRAM GCR rate L0=0.5 FF400 | 1.12992e-07 | /bit/day |  |
| ch07_radiation | GR712RC SRAM upsets/day L0=0.5 FF400 | 0.048827 | /day |  |
| ch07_radiation | GR712RC SRAM GCR rate L0=1.0 LIS | 4.1478e-07 | /bit/day |  |
| ch07_radiation | GR712RC SRAM upsets/day L0=1.0 LIS | 0.179238 | /day |  |
| ch07_radiation | GR712RC SRAM GCR rate L0=1.0 FF400 | 8.53218e-08 | /bit/day |  |
| ch07_radiation | GR712RC SRAM upsets/day L0=1.0 FF400 | 0.03687 | /day |  |
| ch07_radiation | GR712RC SRAM GCR rate L0=3.0 LIS | 2.36093e-07 | /bit/day |  |
| ch07_radiation | GR712RC SRAM upsets/day L0=3.0 LIS | 0.102023 | /day |  |
| ch07_radiation | GR712RC SRAM GCR rate L0=3.0 FF400 | 4.17271e-08 | /bit/day |  |
| ch07_radiation | GR712RC SRAM upsets/day L0=3.0 FF400 | 0.0180315 | /day |  |
| ch07_radiation | upper bound step sigma L0=1 LIS | 6.76443e-06 | /bit/day | must exceed Weibull value |
| ch07_radiation | Weibull/step ratio L0=1 LIS | 0.0613177 |  |  |
| ch07_radiation | omni flux LET>1 at OBC LIS | 0.00474844 | cm^-2 s^-1 |  |
| ch07_radiation | omni flux LET>10 at OBC LIS | 7.34773e-05 | cm^-2 s^-1 |  |
| ch07_radiation | GR712RC device upsets per year L0=1 LIS | 65.4666 | /yr |  |
| ch07_radiation | Qcrit from L0=1 over 0.35 um | 3.62782 | fC |  |
| ch07_radiation | Qcrit from L0=1 over 1.35 um | 13.993 | fC |  |
| ch07_radiation | D3 quiet_upsets_per_day_256MB_LIS (data bits) | 10.6651 | /day |  |
| ch07_radiation | quiet_upsets_per_day_256MB_LIS incl. check bits x39/32 | 12.9981 | /day |  |
| ch07_radiation | D3 quiet_upsets_per_day_256MB_FF400 (data bits) | 5.19183 | /day |  |
| ch07_radiation | quiet_upsets_per_day_256MB_FF400 incl. check bits x39/32 | 6.32754 | /day |  |
| ch07_radiation | D3 sep_ww_upsets_per_day_256MB (data bits) | 248.381 | /day |  |
| ch07_radiation | sep_ww_upsets_per_day_256MB incl. check bits x39/32 | 302.715 | /day |  |
| ch07_radiation | simulator upsets/day | 12.96 | /day |  |
| ch07_radiation | simulator / physics LIS (codeword bits) | 0.997069 |  |  |
| ch07_radiation | simulator / physics FF400 (codeword bits) | 2.04819 |  |  |
| ch07_radiation | worst week / quiet LIS | 23.2892 |  |  |
| ch07_radiation | trapped share of quiet LIS rate | 34.4607 | % |  |
| ch07_radiation | trapped peak over mean along track | 116.316 |  |  |
| ch07_radiation | GCR polar over orbit mean | 2.8575 |  |  |
| ch07_radiation | 1-day series: share of >10 MeV flux in SAA box | 99.8811 | % | D3 7-day value 99.8 % |
| ch07_radiation | 1-day series: time with >10 MeV flux > 1 /cm2/s | 6.52778 | % | D3 7-day value 6.8 % |
| ch07_radiation | 1-day series: SAA passes (contiguous >1) | 10 | passes/day |  |
| ch07_radiation | COTS SDRAM SEL P(>=1) over 2 yr (2 devices, D3 assumption) | 4.42197 | % |  |
| ch07_radiation | COTS SDRAM SEL P(>=1) over 3 yr (2 devices, D3 assumption) | 6.55908 | % |  |
| ch07_radiation | GR712RC SEL test LET (no SEL) | 118 | MeV cm2/mg | Sturesson 2011, 125 C |
| ch07_problems | P7.1 5 krad in Gy | 50 | Gy |  |
| ch07_problems | P7.1 LET 37 in pC/um | 0.383512 | pC/um |  |
| ch07_problems | P7.1 0.1 pC/um in LET | 9.64767 | MeV cm2/mg |  |
| ch07_problems | P7.2 dose 3.0 mm 3 yr | 5.63345 | krad |  |
| ch07_problems | P7.2 dose 5.0 mm 3 yr | 1.95318 | krad |  |
| ch07_problems | P7.3 crude bound 0.5*sigma*F(>1) | 3.28212e-06 | /bit/day |  |
| ch07_problems | P7.4 SAA rate factor vs mean | 5.96269 |  |  |
| ch07_problems | P7.4 share of daily upsets in SAA | 38.7575 | % |  |
| ch07_problems | P7.5 RDM 20 krad at 2.5 mm | 2.93211 |  |  |
| ch07_problems | P7.5 RDM 20 krad at 1 mm | 0.816817 |  |  |
| ch07_problems | P7.6 threshold window | 65-200 | mA |  |
| ch07_problems | P7.8 device cross section from bit | 0.00691405 | cm2 | paper: 6.6e-3 cm2/device |

### Chapter 8

### S6 Chapter 8 — number log

Scripts (run 2026-12-01, Python 3, numpy/scipy/pyyaml): `analysis/ch08_mitigation.py`, `analysis/ch08_problems.py`. Machine-readable output: the matching `.out.json` files. This file is regenerated by `analysis/ch05_08_numbers_md.py`.

Inputs: W = 2^26 39-bit words (E2); rates from `ch07_radiation.out.json` and simulator 1.5e-4 /s; scrub 20 min (E2) and 24 h (D3 X-3); 3-yr design life, 2-yr active phase; `tcs.yaml` OBC 3 W; `eps.yaml` obc line unswitchable; battery 24.0-33.6 V (O1 NUMBER_LOG); `fdir.yaml` reboot_count > 4; `mcs/limits.yaml` seu_count 10/50.

Assumptions: `[ASSUMPTION: module 2000 FIT, voter 100 FIT]`; `[ASSUMPTION: MBU fraction 0.1 %/1 %]`; `[ASSUMPTION: flip-flop upset rate = GR712RC SRAM estimate 4.15e-7 /bit/day]`; `[ASSUMPTION: power tree 1.8 V 1.0 W, 3.3 V 1.6 W, efficiency 0.87; SDRAM branch 100 mA +/-30 %; SEL >= +200 mA; 47 uF; 1 ms soft start; 100 ohm bleed; 0.5 V holding; 10 us filter + 5 us switch]`; `[ASSUMPTION: isolated reboot rates 1/2/4 per year]`; SDRAM peak 320 MB/s (baseline assumption).

Independent checks (summary):
- Exact Poisson vs lambda^2 T/(2W): agree to 4 figures in every scrubbed case; ratio 24 h/20 min = 72 = period ratio (T^2 law).
- Monte Carlo (400 x 2e5 words, x = 1e-2): P(>=2) 5.10e-5 vs analytic 4.97e-5 (~4 000 events, 1.6 % statistical).
- Published benchmark [Sturesson-2011] MBE 4e-13 /device/day: pair term gives 2.1e-13, same expression without 1/2 gives 4.2e-13.
- 20-min simulator MTBUE 1.575e5 yr equals baseline H3d (1.58e5 yr); 2-yr no-scrub 0.668 equals H3e (0.7).
- TMR: beta -> 1 returns simplex; crossover ln2/lambda; R_TMR = 0.5 at crossover.
- SEL: I = C dV/dt dimensional; limiting case of zero spread; windows -91 mA (rail) vs +140 mA (branch).
- Poisson P(N>=5) computed by series; limiting case mean -> 0 gives 0.


#### All values

| Script | Quantity | Value | Unit | Check / note |
|---|---|---|---|---|
| ch08_mitigation | rate simulator | 12.96 | /day |  |
| ch08_mitigation | UE/yr simulator scrub 20 min | 6.34831e-06 | /yr | T^2 approx 6.348e-06 |
| ch08_mitigation | MTBUE simulator scrub 20 min | 157522 | yr |  |
| ch08_mitigation | UE/yr simulator scrub 24 h | 0.000457078 | /yr | T^2 approx 4.571e-04 |
| ch08_mitigation | MTBUE simulator scrub 24 h | 2187.81 | yr |  |
| ch08_mitigation | expected UE words, no scrub, 2 yr, simulator | 0.667728 | words |  |
| ch08_mitigation | expected UE words, no scrub, 3 yr, simulator | 1.50232 | words |  |
| ch08_mitigation | rate physics quiet LIS | 12.9981 | /day |  |
| ch08_mitigation | UE/yr physics quiet LIS scrub 20 min | 6.38568e-06 | /yr | T^2 approx 6.386e-06 |
| ch08_mitigation | MTBUE physics quiet LIS scrub 20 min | 156600 | yr |  |
| ch08_mitigation | UE/yr physics quiet LIS scrub 24 h | 0.000459769 | /yr | T^2 approx 4.598e-04 |
| ch08_mitigation | MTBUE physics quiet LIS scrub 24 h | 2175.01 | yr |  |
| ch08_mitigation | expected UE words, no scrub, 2 yr, physics quiet LIS | 0.671659 | words |  |
| ch08_mitigation | expected UE words, no scrub, 3 yr, physics quiet LIS | 1.51116 | words |  |
| ch08_mitigation | rate physics quiet FF400 | 6.32754 | /day |  |
| ch08_mitigation | UE/yr physics quiet FF400 scrub 20 min | 1.51327e-06 | /yr | T^2 approx 1.513e-06 |
| ch08_mitigation | MTBUE physics quiet FF400 scrub 20 min | 660819 | yr |  |
| ch08_mitigation | UE/yr physics quiet FF400 scrub 24 h | 0.000108956 | /yr | T^2 approx 1.090e-04 |
| ch08_mitigation | MTBUE physics quiet FF400 scrub 24 h | 9178.05 | yr |  |
| ch08_mitigation | expected UE words, no scrub, 2 yr, physics quiet FF400 | 0.159177 | words |  |
| ch08_mitigation | expected UE words, no scrub, 3 yr, physics quiet FF400 | 0.35814 | words |  |
| ch08_mitigation | rate physics worst week | 302.715 | /day |  |
| ch08_mitigation | UE/yr physics worst week scrub 20 min | 0.0034635 | /yr | T^2 approx 3.463e-03 |
| ch08_mitigation | MTBUE physics worst week scrub 20 min | 288.725 | yr |  |
| ch08_mitigation | UE/yr physics worst week scrub 24 h | 0.249371 | /yr | T^2 approx 2.494e-01 |
| ch08_mitigation | MTBUE physics worst week scrub 24 h | 4.01009 | yr |  |
| ch08_mitigation | expected UE words, no scrub, 2 yr, physics worst week | 363.533 | words |  |
| ch08_mitigation | expected UE words, no scrub, 3 yr, physics worst week | 817.052 | words |  |
| ch08_mitigation | max scrub period for 1e-3 UE/yr at worst-week rate | 0.0962418 | h |  |
| ch08_mitigation | max scrub period for 1e-3 UE/yr at simulator rate | 52.5074 | h |  |
| ch08_mitigation | scrub bandwidth 20 min (256 MiB data) | 223.696 | kB/s |  |
| ch08_mitigation | scrub share of 320 MB/s peak | 0.0699051 | % |  |
| ch08_mitigation | scrub share of 320 MB/s peak, 24 h | 0.000970904 | % |  |
| ch08_mitigation | Monte Carlo P(>=2) scaled | 5.10375e-05 |  | analytic 4.9668e-05 |
| ch08_mitigation | expected UE words during one worst week, 20-min scrub | 6.63778e-05 | words |  |
| ch08_mitigation | expected UE words during one worst week, 24 h scrub | 0.00477919 | words |  |
| ch08_mitigation | GR712RC MBE rate, Poisson pair term | 2.08704e-13 | /device/day | published 4e-13 /device/day |
| ch08_mitigation | GR712RC MBE rate without the 1/2 | 4.17408e-13 | /device/day |  |
| ch08_mitigation | GR712RC test residual/corrected ratio (IU) | 0.000284175 |  |  |
| ch08_mitigation | UE/yr no interleave, MBU fraction 0.001 | 4.73364 | /yr | each 2-bit MBU in one word is uncorrectable |
| ch08_mitigation | UE/yr no interleave, MBU fraction 0.01 | 47.3364 | /yr | each 2-bit MBU in one word is uncorrectable |
| ch08_mitigation | UE/yr interleaved (random pairs only), sim, 20 min | 6.34831e-06 | /yr |  |
| ch08_mitigation | simplex R, 3 yr, 2000 FIT | 0.948763 |  |  |
| ch08_mitigation | TMR R (perfect voter) | 0.992393 |  |  |
| ch08_mitigation | TMR R with 100 FIT voter | 0.989787 |  |  |
| ch08_mitigation | TMR crossover time ln2/lambda | 39.5361 | yr |  |
| ch08_mitigation | voter rate that cancels TMR gain at 3 yr | 1709.65 | FIT |  |
| ch08_mitigation | TMR R with common-cause beta = 0.01 | 0.992016 |  | unreliability 0.0080; beta=1 returns simplex |
| ch08_mitigation | TMR R with common-cause beta = 0.05 | 0.990497 |  | unreliability 0.0095; beta=1 returns simplex |
| ch08_mitigation | TMR R with common-cause beta = 0.1 | 0.988572 |  | unreliability 0.0114; beta=1 returns simplex |
| ch08_mitigation | unreliability simplex / TMR | 6.73583 |  |  |
| ch08_mitigation | TMR register fail rate, voted every clock | 2.73026e-23 | /bit/yr | 3 lambda^2 Tclk |
| ch08_mitigation | simplex register upset probability, 3 yr, never rewritten | 0.000454633 |  |  |
| ch08_mitigation | TMR register (no refresh) failure probability, 3 yr | 6.19885e-07 |  |  |
| ch08_mitigation | TMR flip-flop overhead (3x + voter) | 3 | x | plus ~1 voter per protected bit |
| ch08_mitigation | 3.3 V rail current | 0.484848 | A |  |
| ch08_mitigation | 1.8 V rail current | 0.555556 | A |  |
| ch08_mitigation | OBC input current at 24.0 V | 0.125 | A |  |
| ch08_mitigation | OBC input current at 28.8 V | 0.104167 | A |  |
| ch08_mitigation | OBC input current at 33.6 V | 0.0892857 | A |  |
| ch08_mitigation | input-line current step for 200 mA SEL on 3.3 V | 26.4423 | mA |  |
| ch08_mitigation | input current span over 24-33.6 V | 35.7143 | mA |  |
| ch08_mitigation | 3.3 V rail: max normal (+30%) | 0.630303 | A |  |
| ch08_mitigation | 3.3 V rail: min normal + SEL | 0.539394 | A | overlap if < max normal |
| ch08_mitigation | SDRAM rail: max normal | 0.13 | A |  |
| ch08_mitigation | SDRAM rail: min normal + SEL | 0.27 | A |  |
| ch08_mitigation | SDRAM rail threshold chosen | 0.2 | A |  |
| ch08_mitigation | window whole 3.3 V rail (min SEL - max normal) | -90.9091 | mA |  |
| ch08_mitigation | window SDRAM branch (min SEL - max normal) | 140 | mA |  |
| ch08_mitigation | in-rush for 47 uF, 3.3 V in 1 ms | 155.1 | mA |  |
| ch08_mitigation | SDRAM rail current during soft start | 255.1 | mA | exceeds the 200 mA threshold: blank detection for the 1 ms ramp plus margin |
| ch08_mitigation | rail decay to 0.5 V (100 ohm bleed, 47 uF) | 8.86923 | ms |  |
| ch08_mitigation | response time budget: filter + switch | 15 | us |  |
| ch08_mitigation | time spent off per SEL event (off time 20 ms + reboot 50 s) | 50.02 | s |  |
| ch08_mitigation | P(>=5 reboots in 3 yr) at 1/yr | 0.184737 |  |  |
| ch08_mitigation | P(>=5 reboots in 3 yr) at 2/yr | 0.714943 |  |  |
| ch08_mitigation | P(>=5 reboots in 3 yr) at 4/yr | 0.9924 |  |  |
| ch08_mitigation | P(>=5 in any given 24 h) at 2/yr | 4.08562e-14 |  |  |
| ch08_mitigation | time for seu_count to reach yellow 10 (sim) | 18.5185 | h |  |
| ch08_mitigation | time for seu_count to reach red 50 (sim) | 3.85802 | day |  |
| ch08_mitigation | seu_count after 1 orbit (5669.3 s), sim | 0.850395 |  |  |
| ch08_mitigation | RS(12,8) UE per year, 20 min, simulator rate | 8.08331e-15 | /yr | reviewer check; analysis/review/independent_checks.py same value |
| ch08_mitigation | RS(12,8) UE per worst week, 20 min | 1.97416e-12 | per week |  |
| ch08_mitigation | RS(12,8) UE per worst week, 24 h | 1.0234e-08 | per week |  |
| ch08_problems | P8.1 T max for 1e-3/yr, sim | 3150.45 | min |  |
| ch08_problems | P8.1 T max for 1e-3/yr, worst week | 5.7745 | min |  |
| ch08_problems | P8.2 UE/yr 1% MBU no interleave | 47.3364 | /yr |  |
| ch08_problems | P8.3 crossover 2000 FIT | 39.5361 | yr |  |
| ch08_problems | P8.3 crossover 20000 FIT | 3.95361 | yr |  |
| ch08_problems | P8.5 ramp time to keep in-rush+max load below 90% of 200 mA | 3.102 | ms |  |

### Chapter 9

### S6 Chapter 9 — Number log (Time and clocks)

Scripts, run 2026-12-01 against the working tree of `sim/configs/eosat1/`:

- `analysis/ch09_clock_budget.py` → `ch09_clock_budget_output.txt`, `results_ch09_clock.json`
- `analysis/ch09_cuc.py` → `ch09_cuc_output.txt`, `results_ch09_cuc.json`

Rerun: `python3 books/S6-onboard-computers-fpgas/analysis/ch09_clock_budget.py; python3 books/S6-onboard-computers-fpgas/analysis/ch09_cuc.py`

Labels: C calculated from configuration; M manual; X extension; A assumption.

#### Inputs and assumptions

| ID | Input | Value | Source | Label |
|---|---|---|---|---|
| — | Oscillator offset nominal / σ / failure | 12 / 4 / 500 ppm | `obdh.yaml` (E7) | C |
| — | Clock-event threshold | 1.0 s | `obdh.yaml clock_jump_event_threshold_s` | C |
| — | SAFE_BOOT jump rule | 5 s | manual 12 §7 | M |
| — | `time_since_sync_s` limits | 12 h yellow, 24 h red | manual 12 §4 | M |
| — | Altitude, Earth radius | 513 km, 6 371 km | `orbit.yaml` | C |
| — | Pixel pitch, focal length | 5.5 µm, 84.5 mm | `payload.yaml` | C |
| — | CUC format, epoch | 4 + 2 octets, 2000-01-01T12:00:00 | manual 12 §3, `mission.yaml` | C |
| — | T-0 | 2026-08-20T12:00:00Z | `orbit.yaml t0_epoch` | C |
| — | Leap seconds 2006, 2009, 2012-07, 2015-07, 2017; TAI−UTC 32 s (2000), 37 s (after 2017) | — | [BIPM-LEAPTAB] (SOURCES_ch09.md) | C |
| A9.1 | Ground time-correlation error | 10 ms | [ASSUMPTION: EOSAT-1 ground segment; replace with MCS correlation accuracy] | A |
| A9.2 | GPS PPS error | 1 µs | [ASSUMPTION: receiver not selected] | A |
| A9.3 | Software time-stamping latency uncertainty | 1 ms | [ASSUMPTION: image line stamped on an interrupt] | A |
| A9.4 | Earth rotation neglected in ground-track speed | — | [ASSUMPTION: changes speed by < 7 % at 97.4° inclination] | A |
| A9.5 | Allan-deviation noise levels (TCXO 1e-9 white FM, 2e-11 RWFM, 1e-9/day drift; OCXO 1e-11, 2e-13, 1e-10/day; CSAC 3e-10, 1e-13, 1e-11/day) | — | [ASSUMPTION: illustrative, Figure 9.1 only] | A |
| A9.6 | TCXO ageing for the offset-vs-ageing comparison | 1e-9 per day | [ASSUMPTION: illustrative] | A |

#### Results

| Quantity | Value | Unit | Script key | Independent check | Result |
|---|---|---|---|---|---|
| Drift, nominal | 1.0368 (1.04) | s/day | drift_nominal_s_per_day | Stepping `obc += dt(1+ppm·1e-6)` 86 400 times: 1.0368; S6 H1a | pass |
| Drift, ±2σ | 0.3456 to 1.728 | s/day | drift_2sig_* | Linear in ppm; brackets nominal; S6 H1b | pass |
| Drift, failed | 43.2 | s/day | drift_fail_s_per_day | manual 12 §5 "~43 s/day" | pass |
| Failed / nominal | 41.67 | – | fail_over_nominal | 500/12 | pass |
| Time to 1 s: nominal / +2σ / −2σ / failed | 23.15 h / 13.89 h / 69.44 h / 33.33 min | – | t_to_1s_* | 1 s / (ppm·1e-6); S6 H1d | pass |
| Offset at 12 h and 24 h since sync | 0.5184 / 1.0368 | s | offset_at_yellow_s / red | Linear | pass |
| Offset after 3 days / 10 min | 3.1104 s / 7.2 ms | – | offset_3day_s / offset_10min_s | manual 12 §5 example "3 s after 3 days" | pass |
| Offset after 8 h at +2σ | 0.576 | s | offset_8h_2sig_hi_s | 20e-6 × 28 800 | pass |
| Holdover to 100 ms: nominal / +2σ | 2.315 / 1.389 | h | holdover_100ms_* | 0.1/y | pass |
| Free-run time to 5 s jump: nominal / +2σ / failed | 4.823 d / 2.894 d / 2.778 h | – | t_safeboot_* | 5/y | pass |
| Frequency-estimate error, 2 points 24 h apart, 10 ms each | 0.1637 | ppm | rate_est_err_ppm_24h | √2·σ/Δt; dimensional | pass |
| Orbital speed / ground-track speed | 7.609 / 7.042 | km/s | v_orbit_km_s / v_ground_km_s | payload.yaml comment: v_ground 7.06 km/s at 513 km (different R_E) | pass (0.3 %) |
| GSD | 33.39 | m | gsd_m | payload.yaml comment: 33.4 m at 513 km | pass |
| Clock error per GSD | 4.741 | ms | t_per_gsd_ms | GSD / v_ground | pass |
| Holdover to 1 GSD at 12 ppm | 395.1 | s | holdover_1gsd_s | 4.741 ms / 12e-6 | pass |
| Slant range at 5° / light time | 2 110.8 km / 7.041 ms | – | slant_range_5deg_km / light_time_5deg_ms | Law of cosines gives 2 110.84 km | pass |
| Light time at zenith | 1.711 | ms | light_time_zenith_ms | 513 km / c | pass |
| Budget, GPS-disciplined | 1.009 ms → 7.10 m (0.21 GSD) | – | budget_gps_disciplined | Linear sum of terms; dimensional | pass |
| Budget, GPS holdover 10 min | 8.209 ms → 57.8 m (1.73 GSD) | – | budget_gps_holdover_10min | > 1 GSD consistent with 395 s holdover limit | pass |
| Budget, ground set 8 h | 356.6 ms → 2 511 m (75 GSD) | – | budget_ground_8h | — | pass |
| Budget, ground set 24 h | 1 048 ms → 7 379 m (221 GSD) | – | budget_ground_24h | — | pass |
| Ground post-correction residual / budget | 17.07 ms; 18.08 ms → 127 m (3.8 GSD) | – | postcorr_residual_ms / budget_ground_postcorrected | 10 ms + 0.164 ppm × 12 h | pass |
| Strip start shift, tag 1 day after correlation | 7.301 | km | strip_early_km_1day | 1.0368 s × 7.042 km/s | pass |
| Timeline offset at 30 h / 66 h | 1.305 / 1.037 | s | timeline_offset_* | 10 ms + 12e-6 × 30 h; 12e-6 × 24 h | pass |
| CUC 4+2 resolution | 15.259 | µs | res_4p2_us | S6 H2a | pass |
| CUC 4-octet span / rollover | 136.10 yr / 2136-02-07 | – | span_4_years / wrap_4p2 | S6 H2b | pass |
| CUC 3+1: resolution / span / rollover | 3.906 ms / 194.18 d / 2000-07-13 | – | field_table | 2^-8, 2^24 s | pass |
| CUC 4+3 resolution | 59.60 | ns | res_4p3_ns | 2^-24 s | pass |
| CUC 2-octet coarse span | 18.20 | h | span_2_hours | 65 536 s | pass |
| P-field 4+2 agency / 1958 epoch | 0x2E / 0x1E | – | pfield_* | Bit layout per CCSDS 301.0-B-4 §3.2 | pass |
| WE9.1 coarse / fine / octets | 840 499 200 / 16 384 / 32 19 00 00 40 00 | – | example_* | Round-trip error 0; `struct.pack('>IH')` agrees | pass |
| Problem 9.5 decode 3A 1B 2C 4D 80 00 | 974 859 341 s → 2030-11-22T14:15:41.5 | – | dump_* | Hand: 0x3A1B2C4D = 974 859 341; 0x8000 = 0.5 s | pass |
| Leap seconds epoch → T-0 / TAI count at T-0 | 5 / 840 499 205 s | – | leaps_epoch_to_t0 / elapsed_si_s | TAI−UTC 37 − 32 = 5 | pass |
| TT − UTC at J2000 | 64.184 | s | tt_minus_tai + tai_minus_utc_2000 | J2000.0 = 11:58:55.816 UTC | pass |
| ADEV white-FM check: σ(1 s) / slope | 9.96e-10 / −0.5001 | – | adev_whitefm_* | Expected 1e-9 / −0.5 | pass |
| ADEV drift check ratio | 1.0000 | – | adev_drift_ratio | σ = Dτ/√2 | pass |
| Offset vs ageing term after 1 d / 30 d | 1.0368 s vs 43.2 µs / 31.10 s vs 38.88 ms | – | x_offset_* / x_ageing_* | y0T vs DT²/2 | pass |
| Problem 9.2 offset after 3 days at +2σ | 5.184 | s | p2_offset_3day_2sig_s | 20e-6 × 259 200 | pass |
| Problem 9.7 rate / uncertainty | 312.5 / 1.964 | ppm | p7_rate_ppm / p7_rate_unc_ppm | 2.25 s / 7 200 s | pass |
| Problem 9.8 jump of first sync after reboot at T-0 | 26.63 | yr | p8_jump_years | 840 499 200 s / Julian year | pass |

### Chapter 10

### S6 Chapter 10 — Number log (FPGA technology for space)

Script, run 2026-12-01: `analysis/ch10_fpga_trade.py` → `ch10_fpga_trade_output.txt`, `results_ch10.json`.
HDL: `analysis/hdl_ch10/parity32.v`, `analysis/hdl_ch11/tmr_counter.v`. Synthesis: Yosys 0.71 (YoWASP build `yowasp-yosys`), `synth_ice40 -noabc` (the YoWASP build has no ABC binary; recorded as a tool setting).

Rerun: `python3 books/S6-onboard-computers-fpgas/analysis/ch10_fpga_trade.py` (uses cached `.stat` files if Yosys is absent).

#### Inputs and assumptions

| ID | Input | Value | Source | Label |
|---|---|---|---|---|
| — | Pixels, bands, bits, line rate, lines per strip | 8 192, 4, 12, 244 Hz, 2 048 | `payload.yaml` | C |
| — | Configured image size, payload store | 4 MB, 20 000 MB | `payload.yaml` | C |
| — | Payload imaging power | 5.5 W | `eps.yaml payload_power_w` | C |
| — | OBC capacity | 100 DMIPS (1.25 DMIPS/MHz × 80 MHz) | E1 | X |
| — | CPU baseline | 35 % | `obdh.yaml` | C |
| — | CAN, RS-422 rates | 1 Mbit/s, 2 Mbit/s | E6 | X |
| — | FPGA power | 1.5 W | E8 | X/A |
| A10.1 | SRAM FPGA configuration memory | 1.0e8 bit | [ASSUMPTION: mid-range device; replace with selected bitstream size] | A |
| — | Per-bit upset rates | 1.25e-10, 1.25e-9 (D1 rule), 4.95e-9 /bit/day (simulator) | S6 NUMBERS H3b | C/X |
| — | Design life | 3 years | EOSAT1_SERIES_BASELINE | C |
| A10.2 | Trade weights and scores | Table 10.2 | [ASSUMPTION: author's engineering judgement, weights set before scoring] | A |

#### Results

| Quantity | Value | Unit | Script key | Independent check | Result |
|---|---|---|---|---|---|
| Pixel rate | 7.995 | Mpixel/s | pixel_rate_Mpix_s | 8 192 × 4 × 244 | pass |
| Bit rate | 95.94 | Mbit/s | bit_rate_Mbit_s | `payload.yaml data_rate_mbps 96` | pass |
| Byte rate | 11.99 | MB/s | byte_rate_MB_s | /8 | pass |
| Readout of 4 MB frame | 0.3335 | s | readout_4MB_s | payload.yaml comment "~0.33 s" | pass |
| Physical frame / readout | 100.66 MB / 8.393 s | – | physical_frame_MB / readout_physical_s | 2 048 / 244 Hz = 8.393 s; payload.yaml "100.7 MB" | pass |
| Raw images in store | 5 000 | – | store_images_raw | payload.yaml comment "~5000" | pass |
| OBC free capacity | 65 | DMIPS | obc_dmips_free | 100 × 0.65 | pass |
| Instructions per pixel: free / whole core / 3× processor | 8.130 / 12.51 / 24.39 | – | instr_per_pixel_* | DMIPS / pixel rate | pass |
| Stream vs CAN / RS-422 | 95.9× / 48.0× | – | can_ratio / rs422_ratio | bit rate / link rate | pass |
| FPGA share of imaging power | 27.3 | % | fpga_share_of_payload | 1.5/5.5 | pass |
| Configuration upsets per day: D1 low / high / simulator | 0.0125 / 0.125 / 0.495 | 1/day | cfg_upsets_per_day_* | N_c × λ | pass |
| Configuration upsets over 3 yr | 13.7 / 137.0 / 542.4 | – | cfg_upsets_3yr_* | × 1 095.75 d | pass |
| Trade totals A / B | 3.90 / 3.35 | – | trade.totals | Hand sum of weight × score | pass |
| One-at-a-time ±20 % weight flips | none | – | trade.oat_flips | 12 cases enumerated | pass |
| Break-even weight on upset handling | 0.143 | – | trade.breakeven_upset_weight | Analytic solution 1/7 = 0.1429 (note below) | pass |
| Monte Carlo A wins (Dirichlet, concentration 50) | 98.7 | % | trade.mc_A_wins_fraction | 20 000 draws | pass |
| Monte Carlo A wins (uniform weights) | 46.6 | % | trade.mc_uniform_A_wins_fraction | 20 000 draws | pass |
| 32-bit parity, Yosys -noabc | 21 | LUT4 | yosys_parity32 | Lower bound ⌈31/3⌉ = 11 | pass (tool above bound) |
| 16-bit counter, Yosys -noabc | 16 LUT4, 16 DFF, 14 carry | – | yosys_counter16 | One LUT and one FF per bit; carry chain 14 | pass |
| Problem 10.1: 64-bit parity bound | 21 LUT4 / 13 LUT6 | – | p1_lut4_64 / p1_lut6_64 | ⌈63/3⌉, ⌈63/5⌉ | pass |
| Problem 10.6: instructions per pixel at 400 DMIPS | 50.0 | – | p6_instr_per_pixel_400dmips | 400e6/7.995e6 | pass |

Break-even check: with upset weight $x$ and the other weights scaled by $(1-x)/0.7$, $A-B = 3x + (1-x)/0.7 \times (-0.35) = 3x - (1-x)(0.35/0.7) = 3x - 0.5(1-x)$, zero at $x = 1/7 = 0.1429$.

### Chapter 11

### S6 Chapter 11 — Number log (Designing FPGAs to survive radiation)

Scripts, run 2026-12-01:

- `analysis/ch11_fpga_scrub.py` → `ch11_fpga_scrub_output.txt`, `results_ch11_scrub.json`
- `analysis/ch11_tmr_overhead.py` → `ch11_tmr_overhead_output.txt`, `results_ch11_tmr.json`; Yosys and nextpnr logs in `analysis/hdl_ch11/` (`*.stat`, `*_s1.pnr` … `*_s5.pnr`)

Tools: Yosys 0.71 and nextpnr-ice40 in their YoWASP builds (`yowasp-yosys`, `yowasp-nextpnr-ice40`, installed with pip on 2026-12-01); `synth_ice40 -noabc`; target iCE40 UP5K SG48 [E9]; clock constraint 12 MHz; seeds 1–5.

#### Inputs and assumptions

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

#### Results: scrubbing (ch11_fpga_scrub.py)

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

#### Results: TMR overhead and fault injection (ch11_tmr_overhead.py)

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

### Chapter 12

### S6 Chapter 12 — number log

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

### Chapter 13

### S6 Chapter 13 — number log

Scripts: `ch13_junction_temp.py`, `ch13_derating.py`, `ch13_parts_count.py`, `ch13_heat_telemetry.py`, `ch13_problems.py`; results `results_ch13_*.json`. Run 2026-12-01.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| GR712RC core power, typ / max, one core, 80 MHz | 0.83 / 1.25 | W | C | 10 / 15 mW/MHz + 30 / 50 mW [GR712RC-DS] | plus 0.25 W I/O [A] = 1.08 / 1.50 W; product page 1.5 W |
| Board rise over structure; τ | 5.0; 525 | K; s | C | 3 W, 0.6 W/K, 0.35 kg × 900 J/(kg·K) (`tcs.yaml`) | explicit Euler 4.9998 K; `tcs.yaml` comment "~5 K"; H6a/H6b |
| Derated Tj limit | 110 | °C | C | min(110, 150 − 40, 0.8·150) | D4 Ch 10 same |
| Tj at +70 °C board, θcb 3 / 8 / 20 K/W | 80.5 / 88.0 / 106.0 | °C | C | P 1.5 W, θjc 4 K/W [GR712RC-DS], θcb [A] | limiting case θcb = 0: 76.0 °C |
| Tj at +60 °C, same | 70.5 / 78.0 / 96.0 | °C | C | | D4 90 °C at 20 K/W lumped lies between |
| Tj at +33 / +43 / +65 °C (pad 8 K/W) | 51.0 / 61.0 / 83.0 | °C | C | | |
| Largest θjb at +33/+43/+60/+65/+70 °C | 51.3 / 44.7 / 33.3 / 30.0 / 26.7 | K/W | C | (110 − Tb)/1.5 | |
| Board temp at Tj limit, leads only / pad | 74.0 / 92.0 | °C | C | | |
| Case margin to +125 °C (worst) | 25.0 | K | C | | |
| Protoflight range | −22.6 / +43.0 | °C | T | `tools/testlevels` GEVS ±10 K on −12.6/+33.0 | testlevels benchmark v1-obc-pf |
| Core current | 0.694 | A | C | 1.25 W / 1.8 V | |
| LDO dissipation | 1.04 | W | C | 1.5 V × 0.694 A | |
| Board input, LDO / buck core | 3.46 / 2.49 | W | C | η 0.85 [A], other loads 0.65 W [A] | energy balance; difference 0.97 W |
| LDO Tj at +70 °C | 101.3 (margin 8.8 K) | °C | C | θjb 30 K/W [A] | |
| Stress ratios (Table 13.1) | 0.54, 0.68, 0.57, 0.85, 0.94, 0.81, 0.94, 0.77, 0.46, 0.17, 0.26, 0.13, 0.54 | – | C | 34.0 V (`mcs/limits.yaml` 0x0105) | 63 V × 0.6 = 37.8 V > 34.0 V (D4 result) |
| Rail trip current | 1.29 | A | C | 2 × 0.643 A | |
| Heat telemetry 0x031F formula NOMINAL/SAFE/EMERG | 22.0 / 17.5 / 29.0 | W | C | `obdh_basic.py`, cpu 35 % | engine run 300 s: 22.05 / 17.51 / 28.98 W |
| Ratio to board / line / spacecraft load | 7.33 / 3.67 / 0.764 | – | C | 3 W, 6 W, 28.8 W | |
| Parts-count λ one OBC | 2.528 per 10^6 h = 2 528 FIT | – | C | MIL-HDBK-217F N2 App. A, S_F, parts list [A] | MTBF 45.1 y |
| R(3 y) single | 0.9357 | – | C | 26 298 h | exp(−0.0665) |
| Cold pair d = 0.1, c = 1 / 0.99 | 0.99768 / 0.99706 | – | C | | MC 0.99768 ± 0.00008; 1 500 FIT gives D4's 0.99917 |
| Contributors: ceramic caps / resistors / SDRAM / TCXO IC / each flash / processor | 28.2 / 19.2 / 13.1 / 6.7 / 4.7 / 1.9 | % | C | | sum check in script |
| Passives share; count | 47.5 %; 236 | – | C | 140 + 90 + 6 | |
| FIT if memories Class B / passives level S | 2 015 / 1 339 | FIT | C | | |
| Unit rating margins to PF range | 17.4 cold / 42.0 hot | K | C | −40…+85 °C [EXTENSION] | |
| Problem answers | see `results_ch13_problems.json` (13.7: 0.99851) | | C | | |

### Chapter 14

### S6 Chapter 14 and appendices — number log

Scripts: `ch14_injection_campaign.py` (simulator, seed 20260731, BreakpointManager restore per case), `ch14_memory_check.py`, `ch14_test_levels.py` (uses `tools/testlevels`), `ch14_problems.py`, `A_datasheet.py`, `B_codes.py`; results `results_ch14_*.json`. Run 2026-12-01.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| MPE / workmanship / protoflight random | 5.57 / 6.79 / 8.19 | grms | T | SpaceX RPUG v11 breakpoints; GEVS | testlevels benchmarks (App. C) |
| PF random duration | 60 | s/axis | T | GEVS | |
| OBC thermal ranges acc / PF / qual | −17.6…+38.0 / −22.6…+43.0 / −27.6…+48.0 | °C | T | predicted −12.6…+33.0 [V1-X06] | V1 H3.2 |
| PF cold vs MCS red-low | −2.6 | K | C | −20 °C (`mcs/limits.yaml`) | V1 H3.4 |
| GEVS cycles total / before system / system | 12 / 8 / 4 | – | T | testlevels standard file | |
| Zero-event factor 95 % | 3.00 | – | C | −ln 0.05 | |
| Fluence for σ_UL 1e-10 cm² | 3.00e10 | /cm² | C | | |
| Fluence and beam time for 100 events at 1e-10 cm², 1e8 /cm²/s | 1e12; 1e4 s = 2.78 h | – | C/A | illustrative σ and flux | |
| Zero-failure n, 99 % / 99.9 % at 95 % | 299 / 2 995 | – | C | | MC pass prob 0.0491 at p = 0.99 |
| Campaign: watchdog_reset NOMINAL | bootloader at 1 s, cause 2, no auto-boot in 60 s | – | T | | control run: no change |
| Campaign: boot cmd → application | 10 | s | T | | CRC window 10 s (Ch 4) |
| Campaign: watchdog_reset SAFE | no reboot in 120 s | – | T | | confirms S6-DR-07 |
| Campaign: memory_corruption | reboot, cause 3, mem_errors +10, no 0x0302 event | – | T | | |
| Campaign: segment fail | mem_errors +1, mmm_used +6.25 points | – | T | | |
| Campaign: bus A | emergency, no switch; with OBC_SELECT_BUS B: recovered | – | T | | confirms S6-DR-02 |
| Campaign: five crashes | reboot_count 1–5, emergency on 5th; sw_image 0,1,0,1,0; auto-boot from bootloader 10 s | – | T | | |
| Campaign: clock drift 500 ppm, 3 600 s | 500.0 ppm, 1.800 s | – | T | | closed form 1.8 s |
| MEM_CHECK CRC on board / ground | 0x578A / 0x578A | – | T/C | 65 535 bytes, patch at 0x00180100 | binascii.crc_hqx; one-bit flip → 0xCFE6 |
| Checks per 512 KiB image (u16 length) | 9 | – | C | | |
| MEM_LOAD commands per image | 1 024 | – | C | 512 B max | |
| CRC-16 primitive factor, order | 0xF01F, 32 767 | – | C | | |
| HD-4 data length | 32 751 bits (4 093 bytes) | – | C | order − 16 | |
| Undetected double pairs in 65 535 B | 3 932 168 (2.86e-5) | – | C | pairs k·32 767 apart | demonstration flip: CRC unchanged; CRC-32 detects |
| Bring-up current at 24 V | 0.104 | A | C | 2.49 W | |
| Problem answers | `results_ch14_problems.json` (14.2: 12.19 h per cycle, 48.7 h; 14.6: 2 302) | | C | | testlevels 12.19 h benchmark |
| App. B vectors (SEC-DED, CRC, CUC) | Tables B.4–B.7 | – | C | `B_codes.py` | crc_hqx; ch05 codeword assertion |

## Review of 15 December 2026 (GenCube research and owner rulings)

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| S6-DR-23: board rise over structure at 0.6 / 0.30 / 0.05 W/K | 5.0 / 10.0 / 60.0 | K | C | 3 W (`tcs.yaml`); conduction only | `ch13_junction_temp.py`, block S6_DR_23; hand 3/G |
| S6-DR-23: node time constant at the same conductances | 525 / 1 050 / 6 300 | s | C | 0.35 kg × 900 J/(kg·K) | 315/G |
| S6-DR-23: predicted hot board; pad-and-vias junction; margin to 110 °C | 33.0 / 38.0 / 88.0; 51.0 / 56.0 / 106.0; 59.0 / 54.0 / 4.0 | °C; °C; K | C | structure at 28 °C (33 − 5); P 1.5 W, θjc 4, θcb 8 K/W | Table 13.2 row at +33 °C gives 51.0 °C |
| S6-DR-23: configured conductance over measured values | 12 (0.05 W/K); 48 (0.0125 W/K per spacer) | – | C | 0.6 W/K (`tcs.yaml`); [PATADIA], [MINXSS-TB] | 0.6/0.05; 0.6/0.0125 |
| Published joint values quoted, not computed | 0.26 W/K per screw; about 0.04 W/K two-board stack; 0.05 and 0.011 W/K | W/K | external | [NASA-SOA-THERMAL] Table 7-6; [PATADIA]; [MINXSS-TB] | read by the series research, not re-opened |
| CAN-H to CAN-L, unpowered, with 2 / 3 / 4 terminators of 120 Ω | 60 / 40 / 30 | Ω | C | parallel resistors | 120/n |
| I²C pull-ups 2.4, 3.3 and 1.5 kΩ in parallel; sink current to reach 0.4 V at 3.3 V | 721; 4.0 | Ω; mA | C | §6.9.2 | below the 967 Ω bound of §6.3.1; 2.9 V/721 Ω |
| Problem 6.9: 2.2, 2.4 and 4.7 kΩ in parallel; current; pairs | 922; 3.1; 1 148 / 1 499 / 1 589 | Ω; mA; Ω | C | – | hand, Python one-liner 2026-12-15 |
| Stack pins fixed by ISO 17981 (stacked style) / left free; pins passed by GC-A | 10 / 94; 16 | – | C | 4 ground + 2 + 2 supply + 2 I²C of 104; GC-A adds 2 CAN, 2 I²C, 2 battery | count of `gc-a.yaml` pins |
| GC-A limits printed in Table 6.5 | battery 6.0–8.4 V; 5 V ± 5 %; 3.3 V ± 5 %; 2.0 A per pin | – | external | `gc-a.yaml`, 15 December 2026 (tolerances and pin current marked assumed there) | – |
| Battery classes of §6.8.2 | 3–4.2; 6–8.4; 12–16.8; 24.0–33.6 | V | C | 3.0 to 4.2 V per lithium-ion cell × 1, 2, 4, 8 | `eps.yaml` gives 24.0–33.6 V for EOSAT-1 |
| Wet mass | 12.378 | kg | CFG | `prop.yaml` since 2026-12-04 (was quoted as 12.40) | series baseline |

No other number of the volume changed in that pass.

**Housekeeping rate, 15 December 2026 (second pass).** The rate with all eleven structures enabled is 1 759.4 bit/s, the figure S7 records as H1a. The earlier 1 737.0 bit/s counted the SID as one octet; the simulator packs it in two (`tm_builder.py`), which Chapter 5 already used (153-octet AOCS packet). The propulsion structure (SID 9) also grew from 40 to 44 data octets in `hk_structures.yaml`. `analysis/ch01_hk_data_rate.py` and `analysis/ch02_trade_can_spw.py` were corrected and rerun; the rows of the Chapter 1 and Chapter 2 blocks above carry the new values. The `ch05_*` and `ch06_*` scripts were rerun on 15 December 2026 after the ruling of that day (all exit 0), and their rows above were regenerated: SID 9 is now 44/63 octets, the all-structures housekeeping figures rose by 0.5 B/s (219.925 B/s with packet overhead, 176.225 B/s of data), and the CAN figures for all structures follow (23.76 frames/s, 2 526 to 3 069 bit/s). The default-structure rows and the problem answers did not change. Figures 5.3 and 6.2 were not redrawn; the change is below their line width.
