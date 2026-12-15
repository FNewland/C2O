# S7 — Number log

Every computed or assumed number the volume rests on. Values are produced by the scripts in `analysis/`;
rerun them to reproduce. Baseline: `sim/configs/eosat1/` at C2O commit 2373ae0 (the O1 freeze recorded in
`books/O1-spacecraft-mission-operations/NUMBER_LOG.md`), read on 2026-12-01.

**Re-read of 15 December 2026.** The housekeeping rows (H1a, H1c to H1e and every row derived from them in chapters 1, 5 and 10) were recomputed against `sim/configs/eosat1/` as it stood on 2026-12-15, in which the PROP structure (SID 9) is 63 octets (59 at the 1 December read) and the parameter list holds 459 parameters. H1a moved from 1755.4 to 1759.4 bit/s. Scripts rerun: `00_baseline_check.py`, `ch01_budgets.py`, `ch05_link_overheads.py`, `ch10_store_fill.py`. The other rows keep the 1 December read; the inventory counts that have since moved are listed in `CHANGES.md`.

Labels: **C** calculated from configuration; **E** estimated (basis given); **A** assumed (`[ASSUMPTION: …]`).

Script: `analysis/00_baseline_check.py` (run 2026-12-01, Python 3, PyYAML; also imports the simulator's
`smo_common.telemetry.tm_builder` for the second route of H1). Output: `analysis/00_baseline_check.json`.

## Headline numbers

| # | Quantity | Value | Unit | Label | Inputs (config path: key = value) | Independent check | Result |
|---|---|---|---|---|---|---|---|
| H1a | Real-time HK generation, all 11 SIDs enabled | 1759.4 | bit/s | C | `telemetry/hk_structures.yaml` pack formats and `interval_s`; packet = 6 primary + 9 PUS TM secondary (3 + 6-octet CUC) + 2 SID + parameters + 2 CRC octets | Second route: each structure packed by the simulator's own `TMBuilder.build_hk_packet` and the emitted octets counted: 1759.4 bit/s | Agree to 0.1 bit/s. **Discrepancy with the configuration's own comments** (`simulation.yaml` l.68, `ttc.yaml` l.72), which state 1378.5 bit/s: the parameter octets alone come to 1409.8 bit/s, so the comment predates growth of the HK structures. Reported to the editor (Q2); this volume uses 1759.4. |
| H1b | HK generation of the application boot set (SIDs 1, 11) | 847.7 | bit/s | C | `simulation.yaml` `default_enabled_sids = [1, 11]` | Channel equivalent 976.4 bit/s = 97.6 % of the 1000 bit/s SAFE rung | Boot set just fits SAFE. Review correction (S7-DR-09, Ch. 5): SID 3 (50 octets every 60 s) still fits; every other SID does not. Limiting case worth a worked example in Ch. 5. |
| H1c | Channel rate needed for H1a after framing and RS | 2026.4 | bit/s | C | `rfsim.yaml` `tm_frame_length = 1115`, data field 1107 (6-octet header + 2-octet FECF, no OCF; `ttc.yaml` "1115/1107"), RS(255,223) per CCSDS 131.0-B-5 | Ratio 2026.4/1759.4 = 1.1518 = (1115/1107)(255/223); the configuration's stale pair 1588/1378.5 = 1.1520 gives the same overhead factor | Overhead model confirmed; only the input rate differs. The ASM (4 octets per 1279-octet CADU) is not included: with it the rate is 2032.8 bit/s (Ch. 5, Table 5.4). |
| H1d | Duty of the LOW rung (16 kbit/s) for real-time HK | 12.67 | % | C | `ttc.yaml` `tm_rate_tiers[LOW].bps = 16000` | HIGH duty 1.58 % = LOW duty / 8 (rung ratio 128/16) | OK. Stale comment says 9.9 %. |
| H1e | Duty of the SAFE rung (1 kbit/s) for all HK | 202.6 | % | C | `tm_rate_tiers[SAFE].bps = 1000` | Limiting case: above 100 % the backlog grows (O1 Ch. 3 states the oldest packets drop) | Consistent with O1. |
| H2 | Endurance of the circular HK packet store with all SIDs enabled | 2.17 | h | C | `mcs/pus_services.yaml` S15 store 1 `capacity_packets = 18000`; 2.3000 packets/s from H1a structures (sum of 1/interval; the first pass wrote 2.3083, corrected in review) | 1.38 orbits at 94.49 min (O1 NUMBER_LOG); byte check 18 000 × 153 octets (largest packet, SID 2) = 2.63 MiB ≤ 4 MiB `capacity_bytes` | OK. The store covers one orbit gap but not two: a Ch. 10 design point. |
| H3a | Nominal clock drift | 1.037 | s/day | C | `subsystems/obdh.yaml` `clock_drift_ppm_nominal = 12.0` | O1 Ch. 3 and the obdh.yaml comment say "about 1 s/day" | OK. **Manual inconsistency:** `manual/04_obdh.md` §8.1 says drift "less than 1 ms/day" (Q2). |
| H3b | Drift at +3σ unit spread | 2.074 | s/day | C | `clock_drift_sigma_ppm = 4.0` | Below 2.1 s/day bound used for NOM-008 cadence | OK |
| H3c | Time for nominal drift to reach the 1 s NOM-008 correction threshold | 23.1 | h | C | 1 s threshold (`procedures/nominal/clock_sync.md`, via O1 Ch. 3) | Equals 24 h / H3a exactly | OK |
| H3d | Drift of a failed oscillator | 43.2 | s/day | C | `clock_drift_failure_ppm = 500.0` | O1 Ch. 3 quotes about 43 s/day | OK |
| H3e | CUC fine resolution | 15.259 | µs | C | 2-octet fine field (CCSDS 301.0-B-4; `manual/12_time_and_clocks.md` §3) | 1/65 536 s | OK |
| H3f | CUC coarse roll-over date | 2136-02-07 | date | C | `mission.yaml` `time_epoch = 2000-01-01T12:00:00`, 4-octet coarse field | Closed form 2³² s = 136.10 Julian years → 2136.1 | OK. No roll-over risk in the mission; it matters for the design rule of ECSS-E-ST-70-11C on non-wrapping time (Ch. 7). |
| H4a | TC[6,2] MEM_LOAD packets to load a full application image | 1024 | packets | C | `memory/memory_map.yaml` `app_a.size = 0x80000` (524 288 B), `limits.max_load_bytes = 512` | 1024 × 512 = 524 288 exactly | OK |
| H4b | CLTU length per MEM_LOAD | 626 | octets | C | Application data 1 + 4 + 512 (memory id, address, data; `service_dispatch.py` MEM_LOAD); TC packet 528; TC frame 5 + 528 + 2 = 535 (CCSDS 232.0-B-4 §4.1.1); CLTU 2 + ⌈535/7⌉ × 8 + 8 (CCSDS 231.0-B-4) | Payload efficiency 512/626 = 0.818, inside the expected 0.75–0.85 for 7/8 BCH plus headers | OK |
| H4c | Uplink time for a full image, back-to-back, no retransmission | 1282 | s | C | `subsystems/ttc.yaml` `tc_uplink_rate_bps = 4000` | Lower bound: raw image at line rate 1049 s; overhead factor 1.223; = 2.25 passes of the 570 s longest pass from the propagator (Ch. 10, 11); 2.49 passes of the 514 s `ttc.yaml` comment value | OK. Real time is longer: service 1 reports, COP-1 waits and short passes (Ch. 11 problem). |
| H5a | Watchdog timeout | 30 | s | C | `obdh.yaml` `watchdog_period_ticks = 30`; `mission.yaml` `network.sim_tick_hz = 1.0` | Manual `04_obdh.md` §2.2 and §3.4 say 10 s | **Inconsistent.** Configs are authoritative (brief §2): the volume uses 30 s, flags the manual (Q2, extension E-5). |
| H5b | CPU margin to the yellow limit | 50.0 | percentage points | C | `obdh.yaml` `cpu_baseline_pct = 35.0`; `mcs/limits.yaml` yellow 85 % (O1 NUMBER_LOG) | Ratio 35/85 = 0.41. [ASSUMPTION: a 50 % processor margin at PDR, extension E-9] would require baseline ≤ 56.7 %: met | OK under the assumed policy. |
| H5c | SEU rate implemented in the OBDH model | 12.96 | upsets/day | C | `obdh_basic.py` `seu_prob = 0.00015 * dt` (hard-coded; no YAML key) | D1 Ch. 12 §12.3.2 range 1–10 upsets/day/GB, scaled to the 256 MB RAM of `manual/04_obdh.md` §2.1: 0.25–2.5/day | **Model is 5×–52× above the D1 range.** Proposed treatment in extension E-6 and Q3. |

## Inventory counts (read, not computed; for the text)

| Quantity | Value | Source |
|---|---|---|
| Telecommands in the catalogue | 220 (120 of them service 8 functions) | `commands/tc_catalog.yaml` (agrees with O1 Ch. 3) |
| S12 monitoring definitions | 38 | `monitoring/s12_definitions.yaml` (41 before the iodine change of 2026-12-04) |
| S19 event-action rules | 30 | `monitoring/s19_rules.yaml` (O1: 29 enabled) |
| Event types catalogued | 156 | `events/event_catalog.yaml` (155 before 2026-12-04) |
| OBCP capacity | 16 procedures × 32 steps | `mcs/pus_services.yaml` s18 |
| S11 schedule capacity | 256 commands | `mcs/pus_services.yaml` s11 `max_commands` |
| HK structures | 11 | `telemetry/hk_structures.yaml` |
| Per-SID packet sizes | SID 1 105 oct/1 s; 2 153/4 s; 3 50/60 s; 4 88/8 s; 5 75/8 s; 6 66/8 s; 7 101/4 s; 8 46/8 s; 9 59/8 s; 11 29/30 s; 12 59/8 s | script output `per_sid` |
| Simulator test files | 358 `test_*.py` | `sim/tests/` (count by `find`, 2026-12-01) |

## Assumptions in force

- [ASSUMPTION: TM frames carry no operational control field (OCF), so the data field is 1107 octets.] Basis:
  the `ttc.yaml` comment "the 1115/1107 frame". If the CLCW is carried (needed for COP-1, Ch. 5), the data
  field drops to 1103 octets and H1c rises by 0.4 %.
- [ASSUMPTION: CPU margin policy of 50 % at PDR, 25 % at CDR, 10 % at launch.] Basis: none in the
  configuration; to be set by the author (extension E-9). It is labelled as an assumption wherever used.
- (Superseded in drafting.) The 514 s maximum pass was taken from a `ttc.yaml` comment; Chapters 10 and 11 computed the pass statistics with the simulator's propagator, longest pass 570 s, which the volume uses. O1's NUMBER_LOG gives contact statistics but not
  this value. Ch. 11 will compute the pass-length distribution with the simulator's propagator before use.

<!-- merged-review-2026-12-03 -->

---

# Chapter number logs

The headline numbers above were set at the planning stage. The logs below record every number computed in each chapter, by chapter, with its script, inputs and independent check. Where a chapter log corrects a headline entry (H2 packet rate, H4c pass length), the headline row has been corrected to match.

## Chapter 1

*Merged from `analysis/NUMBERS_ch01.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Script: `analysis/ch01_budgets.py` (run 2026-12-01; Python 3, PyYAML). Output: `analysis/ch01_budgets.json`.
Reads `sim/configs/eosat1/` and `analysis/00_baseline_check.json` (H1). Labels: C calculated from configuration,
A assumed (`[ASSUMPTION: …]`), E estimated.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Telecommands in catalogue | 220 | — | C | `commands/tc_catalog.yaml` | agrees with NUMBERS.md inventory and O1 |
| TCs per service | S2 49, S3 4, S5 2, S6 8, S8 120, S9 2, S11 6, S12 7, S13 4, S15 5, S17 1, S18 5, S19 5, S20 2 | — | C | `tc_catalog.yaml` | sum = 220 |
| Configured services / without TCs | 15 / 1 (S1) | — | C | `mcs/pus_services.yaml` | no TC service missing from configuration (script check passes) |
| S8 functions by subsystem | AOCS 24, Payload 20, TTC 20, EPS 17, OBC 15, TCS 13, Prop 11 | — | C | name-prefix grouping of S8 entries | sum = 120 |
| CPU load NOMINAL / SAFE / EMERGENCY | 35 / 25 / 55 | % | C | `obdh.yaml` `cpu_baseline_pct`; `obdh_basic.py` mode offsets 0, −10, +20 | margin to yellow 85 − 35 = 50 points = NUMBERS H5b |
| CPU load at +3σ, by mode | 41 / 31 / 61 | % | C | model noise σ = 2 points (`obdh_basic.py`) | — |
| CPU margin at +3σ, by mode | 59 / 69 / 39 | % | C | E-9 policy [ASSUMPTION: 50/25/10 % at PDR/CDR/launch] | EMERGENCY fails PDR step (S7-DR-02) |
| RAM consumers total | 4 227 984 (4.03 MiB) | octet | C + A | Table 1.6; stored-TC slot 1025 octets = 1017 (CCSDS 232.0-B-4 max TC packet in a 1024-octet frame) + 8 [ASSUMPTION]; kernel 2 MiB, 12 × 32 KiB stacks, 64-octet S12/S5 records, 16-octet parameter entries, 64-frame TM queue, 16-frame TC buffer [ASSUMPTIONS] | calculated part alone (stored-TC tables) = 820 000 octets; with all assumed items doubled 2.55 % of RAM |
| RAM used / margin | 1.58 / 98.42 | % of 256 MiB | C + A | — | assumed share of total 62.0 % |
| Kernel growth factor to reach 50 % PDR limit | 63.0 | — | C + A | (0.5 × 256 MiB − non-kernel) / 2 MiB | — |
| Non-volatile total | 14 548 992 (13.88 MiB) | octet | C | `memory_map.yaml` app_a, app_b, config; `pus_services.yaml` s15 capacity_bytes | stores alone 12.75 MiB |
| NV share of flash | 0.677 (0.727 if 2 × 10⁹ octets) | % | C | 2 GiB (`manual/04_obdh.md` §2.1 "2 GB") | both readings stated |
| Boot PROM | 128 | KiB | C | `boot_rom` + `boot_backup` | — |
| HK generation, all SIDs | 1759.4 | bit/s | C | = NUMBERS H1a | route 2: Σ 8 L/T recomputed = 1759.4; baseline script TMBuilder route = 1759.4 |
| Channel rate / overhead factor | 2026.4 / 1.1518 | bit/s / — | C | (1115/1107)(255/223) | = H1c |
| Duty SAFE / LOW / HIGH | 202.6 / 12.67 / 1.58 | % | C | rungs 1/16/128 kbit/s (`ttc.yaml`) | HIGH = LOW / 8 |
| Boot set generation / channel / SAFE duty | 847.7 / 976.4 / 97.6 | bit/s, bit/s, % | C | SIDs 1, 11 (`simulation.yaml`) | = H1b |
| SID 1 share of total | 47.7 | % | C | 840 / 1759.4 | — |
| P1.3: SID 2 at 1 s | 2677.4 / 3083.7 / 19.27 | bit/s, bit/s, % LOW | C | SID 2 153 octets | difference = 153 × 8 × (1 − 1/4) = 918 bit/s added |
| P1.4: spare generation at SAFE with boot set | 20.5 | bit/s | C | (1000 − 976.4)/1.1518 | only SID 3 (6.67 bit/s) fits; duty then 98.4 % |
| S7-DR-01: manual §5 rates | 2048 / 102.4 / 5.12 | bit/s | C | 256 B @1 Hz, 128 B @0.1 Hz, 64 B @0.01 Hz | config beacon SID 11: 29 octets / 30 s = 7.73 bit/s; NOMINAL +16.4 % vs config |
| P1.6: max NOMINAL baseline for EMERGENCY to meet PDR | 24 | % | C | 100 − 50 − 20 − 3 × 2 | — |
| P1.7: stored-command slots / saving | 800 / 762 400 (18.0 % of RAM total) | — / octet | C | 256 + 512 + 32 slots; 1025 vs 72 octets | 800 × 1025 = 820 000 = stored-TC total above |
| Full-image upload | 1282 s; 2.25 passes of 570 s | s | C | = NUMBERS H4c (not recomputed here); pass length corrected in review from the 514 s `ttc.yaml` comment to the 570 s propagator value (Ch. 10, 11) | 1282/570 = 2.249 |

## Chapter 2

*Merged from `analysis/NUMBERS_ch02.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Script: `analysis/ch02_criticality.py` (run 2026-12-01). Output: `analysis/ch02_criticality.json`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Fault cascades / cascade entries commanding safe mode | 9 / 7 | — | C (count) | `fdir/fault_propagation.yaml` | listed in JSON by fault_id and target |
| Steps of OBCP 2 and their S8 functions | 5; 83, 16, 20, 20, 0 | — | C (count) | `obcp/02_safe_mode_entry.yaml` | — |
| S19 rules / rules commanding a mode | 30 / 3 (ea 2004, 3003, 5004) | — | C (count) | `monitoring/s19_rules.yaml` action_func_id ∈ {0, 50} | rule comments name the modes (COARSE_SUN, SAFE, SAFE) |
| Components classified | 16 | — | A (engineering judgement per ECSS-Q-ST-80C Rev.2 consequence categories) | Table 2.1 | — |
| Category B / C / D / A | 9 / 6 / 1 / 0 | — | A | — | check: every safe-chain component is B (pass); no A (pass) |
| Share of components in category B | 56.2 | % | C | 9/16 | P2.7: 100 % if propagation rule applied to all |

## Chapter 3

*Merged from `analysis/NUMBERS_ch03.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Scripts: `analysis/ch03_rta.py` (output `ch03_rta.json`, `ch03_gantt.json`) and `analysis/ch03_inversion.py`
(output `ch03_inversion.json`), run 2026-12-01. Times in integer milliseconds for the RTA simulation (exact);
0.1 ms steps for the inversion simulation.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Periods RG-A / RG-1 / RG-S | 500 / 1000 / 10 000 | ms | C | `aocs.yaml` integration.h_s = 0.5; `mission.yaml` sim_tick_hz = 1.0; E-3 | harmonic |
| WCETs | 70 / 120 / 300 | ms | A | E-3 [ASSUMPTION] | sum of utilisations 0.29 + background ≈ 0.06 ≈ 35 % config baseline |
| U | 0.29 (0.14 + 0.12 + 0.03) | — | C | — | simulated busy fraction over hyperperiod 0.29 |
| Liu–Layland bound n = 2 / 3 / 1000 / limit | 0.828 / 0.7798 / 0.6934 / 0.6931 | — | C | closed form | n = 2 also derived analytically (2(√2 − 1)); limit by series expansion |
| Response times RG-A / RG-1 / RG-S | 70 / 190 / 490 | ms | C | RTA | discrete-time simulation over 10 s hyperperiod: 70 / 190 / 490 (identical) |
| R/T | 14.0 / 19.0 / 4.9 | % | C | — | — |
| Max C_A keeping RG-1 schedulable | 440 | ms | C | search | closed form (1000 − 120)/2 = 440; U_A + U_1 = 1.0 there |
| Max C_A keeping RG-S schedulable | 425 | ms | C | search | RG-S fails first |
| Breakdown factor / U | 3.448 / 0.9999 | — | C | uniform WCET scaling | harmonic set reaches U ≈ 1 (theory); first to fail RG-S |
| P3.5 factor for 90 % load (6 % background) | 2.897 | — | C | (90 − 6)/(100 × 0.29) | responses 202.8 / 753.1 / 3881.4 ms, all within deadlines |
| P3.1 four-task set U / bound / RTA | 0.80 / 0.7568 / 4, 14, 47, 95 ms | — | C | (20,4), (50,10), (100,25), (200,30) | simulation identical |
| P3.4 cyclic executive busiest frame | 370 ms (74.0 %) | ms | C | 500 ms minor, 20 frames | mean load over major frame 0.29 = U |
| Stack model at 35 % / 90 % CPU | 40.5 / 57.0 | % | C | `obdh_basic.py` 30 + 0.3 × cpu_load | — |
| Worst kick interval | 1130 (1070 if BCET = WCET) | ms | C + A | T_1 + R_1 − BCET; BCET 60 ms [ASSUMPTION: 50 % of WCET] | bounded by T_1 + R_1 = 1190 ms |
| Missed kicks tolerated | 25 | — | C | 30 000 // 1130 − 1 | — |
| Worst hang detection latency / AOCS cycles lost | 31.13 / 62 | s / — | C | 30 s + 1.13 s; / 0.5 s | — |
| Limiting cases C_A = 440 / 460 / 500 ms | U_A+U_1 = 1.00 / 1.04 / 1.12 | — | C | — | at 460 RG-1 completes every 1500 ms = 120/(1 − 0.92): kicks continue |
| P3.6 kick interval / ratio for 500 ms timeout | 140 / 3.57 | ms / — | C + A | 100 + 60 − 20 | — |
| Inversion: H response none / PIP / IPCP | 34.0 / 9.0 / 9.0 | ms | C | illustrative task set [ASSUMPTION] | closed form: C_H + B_H = 4 + 5 = 9; none: 4 + 5 + 25 = 34 |
| Inversion: M response none / PIP | 25.0 / 33.0 | ms | C | — | — |
| P3.8: M = 50 ms, H none / PIP | 59.0 / 9.0 | ms | C | — | 4 + 5 + 50 = 59 |

## Chapter 4

*Merged from `analysis/NUMBERS_ch04.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Scripts: `analysis/ch04_platform_trade.py`, `analysis/ch04_service_map.py`, `analysis/ch04_boot_timeline.py`
(run 2026-12-01; the last also runs the simulator from `sim/packages/*/src` as its independent check).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Trade weights | 25/20/15/10/10/10/10 | % | A (fixed before scoring) | Table 4.1 | sum 100 (assert) |
| Trade scores | Table 4.1 | 1–5 | A [ASSUMPTION: engineering judgement from SOA-2026, FREERTOS-BOOK, RTEMS-DOC, CFS-ETD] | — | — |
| Weighted scores bare metal / FreeRTOS / RTEMS / Linux | 3.40 / 3.55 / 4.25 / 2.80 | — | C | — | equal weights give column means 3.286 / 3.714 / 4.143 / 3.000 (script check) |
| RTEMS lead | 0.70 | — | C | — | — |
| ± 20 % one-at-a-time: winner changes / smallest lead | 0 / 0.604 | — | C | 14 cases | — |
| Dirichlet win shares (N = 20 000, seed 7) | 4.1 / 20.1 / 74.4 / 1.5 | % | C | flat Dirichlet weights | — |
| Service map fits, cFS | 8 full, 5 partial, 2 gap | — | A (mapping judgement from CFS, FPRIME-UM) | `pus_services.yaml` 15 services | every service once (script check) |
| Service map fits, F Prime | 6 full, 5 partial, 4 gap | — | A | — | — |
| TCs in gap services cFS / F Prime | 49 / 69 | — | C | `tc_catalog.yaml` | 69 = 49 + 8 + 7 + 5 |
| Separation timer | 1800 | s | C | `simulation.yaml` | — |
| Commanded boot / reboot to application (manual) | 10 | s | C | `obdh_basic.py` boot_app_timer; manual §3.1 | simulator engine: 10 s (run) |
| Single watchdog reset to application (30 s) | 41.13 | s | C | 1.13 + 30 + 10 | — |
| Persistent hang resets (30 s) | 31.13, 71.13, 111.13 | s | C | manual three-reset rule | closed form: Δkick + T_wd + 2(T_CRC + T_wd) |
| Persistent hang resets (manual 10 s) | 11.13, 31.13, 51.13 | s | C | — | — |
| CRC fail / with E-7 fallback | 10 / 20 | s | C | E-7 | — |
| Engine: worst time in boot loader after reset | 4768 | s | C | 79.3 min max gap (O1 NUMBER_LOG) + 10 s | simulator engine: 0 s in application in the 200 s after an injected watchdog reset |
| Model-only reboot cycle with 30 s hang / per orbit | 40 / 141.7 | s / — | C | 94.49 min orbit (O1 NUMBER_LOG) | model run with immediate re-injection: resets at 0, 11, 22 … s, 28 in 300 s, no lockout |
| P4.7 resets (20 s watchdog, 5 s CRC) / single reset | 21.13, 46.13, 71.13 / 26.13 | s | C | — | same closed form |

## Chapter 5

*Merged from `analysis/NUMBERS_ch05.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Script: `analysis/ch05_link_overheads.py` (run 2026-12-01; Python 3, PyYAML; imports the simulator's
`smo_common.protocol.ecss_packet.build_tc_packet`, `smo_common.telemetry.tm_builder.TMBuilder` and
`smo_rfsim.ccsds.tc_cltu/tm_frame` as second routes only). Output: `analysis/ch05_link_overheads.json`.
Labels: C calculated from configuration; A assumed.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 5-1 | TC[17,1] packet | `18 01 C0 01 00 04 20 11 01 7A 41`, 11 | octets | C | APID 1 (`mission.yaml`), seq 1 [A], TC sec. hdr 0x20/17/1 | Identical octets from simulator `build_tc_packet` |
| 5-2 | Packet data length field / CRC | 4 / 0x7A41 | — | C | CCSDS 133.0-B-2; CRC-16 0x1021 preset FFFF | Length identity $N = 6 + L + 1 = 11$ |
| 5-3 | TC frame (Type-AD), length field | 18 octets, 17 | — | C | SCID 1 (`rfsim.yaml`), VC 0, N(S)=0 [A]; CCSDS 232.0-B-4 §4.1 | Field = octets − 1 |
| 5-4 | FECF AD / BD | 0x432E / 0x053A | — | C | as 5-3 | Different bypass bit gives different FECF (expected) |
| 5-5 | CLTU | 34 octets, 3 fill, 3 codeblocks | octets | C | CCSDS 231.0-B-4 §3, §5 | Each codeblock divisible by g(x) after un-complementing (polynomial division) |
| 5-6 | BCH parity octets (CCSDS) | 0xC2, 0xEC, 0x58 | — | C | g(x)=x^7+x^6+x^2+1, complemented, filler 0 | Simulator gives 0x3D, 0x12, 0xA6: bits 7–1 complementary (S7-DR-05) |
| 5-7 | CLTU time at 4000 bit/s; efficiency | 68.0 ms; 0.324 | ms; — | C | `ttc.yaml tc_uplink_rate_bps` | 34×8/4000 |
| 5-8 | Simulator bridge CLTU of bare packet | 26 | octets | C | `bridge.py` passes the packet | 2+2×8+8 |
| 5-9 | HK packets / parameters / header share | 1759.4 / 1409.8 / 19.9 % | bit/s | C | `hk_structures.yaml` | H1a; TMBuilder route in 00_baseline_check |
| 5-10 | RS interleave depth; CADU | 5; 1279 | —; octets | C | 1115 = 5×223; ASM 4 | Exact division asserted in script |
| 5-11 | Channel rate: H1c / +ASM / +ASM+OCF | 2026.4 / 2032.8 / 2040.1 | bit/s | C | factors 1.1518 / 1.1554 / 1.1596 | Frame-count method 0.1994 frame/s × 1279 × 8 = 2040.1 |
| 5-12 | Duty SAFE / LOW / HIGH (ASM+OCF) | 204.01 / 12.75 / 1.59 | % | C | rungs 1/16/128 kbit/s | HIGH = LOW/8 |
| 5-13 | Packets per frame (avg) | 11.56 | — | C | 1103-octet data field | — |
| 5-14 | Boot set SAFE duty: baseline / +ASM / +ASM+OCF | 97.6 / 97.9 / 98.3 | % | C | 847.7 bit/s (H1b) | 847.7/862.4 = 98.3 % |
| 5-15 | SAFE packet capacity (ASM+OCF); spare | 862.4; 14.7 (17.8 no OCF) | bit/s | C | | SID 3 at 6.7 bit/s fits (H1b note too strict) |
| 5-16 | Simulator-paced boot duty; pacing optimism | 84.8; 15.5 | % | C | `engine._tick_rt_emission` paces packet octets | factor 1.1554 − 1 |
| 5-17 | Frame period SAFE / LOW / HIGH | 10.232 / 0.6395 / 0.0799 | s | C | 1279×8/rate | |
| 5-18 | MEM_LOAD(512) frame / CLTU / time | 535 / 626 / 1.252 s | octets | C | `memory_map.yaml max_load_bytes` | Equals H4b |
| 5-19 | Slant range 5°; RTT; nadir one-way | 2111.7 km; 14.09 ms; 1.71 ms | | C | 513 km (`mission.yaml`), R_E 6378.137 km | Nadir 513 km / c = 1.711 ms (rfsim.yaml `delay_ms: 1.71`) |
| 5-20 | FOP K_min SAFE / LOW / HIGH | 18 / 3 / 2 | frames | C | $t_{loop}=t_{CLTU}+t_{RT}+2\,t_{frame}$ | Limiting case: $t_{frame}\to0$ gives 2 |
| 5-21 | Max MEM_LOAD in one frame; its CLTU | 1001 octets; 1186 octets (2.372 s) | | C | 1024-octet frame maximum | Efficiency 0.844 vs 0.818; gap 2.6 points |
| 5-22 | APID-1 packet rate, all SIDs; seq wrap | 2.3000 /s; 1.98 h | | C | sum 1/interval | NUMBERS.md H2 text says 2.3083 (minor typo; script value 2.3000) |
| 5-23 | 118-octet event at SAFE | 0.944 s raw; 1.09 s coded | s | C | | ×1.1596 |
| 5-24 | Beacon SID 11 rate | 7.7 | bit/s | C | 29 octets / 30 s | |
| 5-25 | P(CLTU has ≥1 bit error), BER 1e-5 / 1e-6 | 0.049 / 5.0e-3 | — | C | 5008 bits | Binomial |
| 5-26 | P(≥2 errors in a codeblock / in CLTU), BER 1e-6 | 2.0e-9 / 1.6e-7 | — | C | C(64,2)p², 77 blocks | First-order approximation |
| 5-27 | SID 11 problem dump | `08 02 C0 01 00 16 10 03 19 32 9F 79 00 80 00 00 0B 0B 90 18 C4 00 00 02 00 00 01 3D 15` | — | C | TMBuilder, APID 2, CUC 849312000.5, 29.6 V, 63.4 % | Built by the simulator's own builder |
| 5-28 | APID plan problem: used / remaining; SID 1 wrap | 9 / 2038; 4.55 h | | C | 2047 usable APIDs | 16384 s |

## Chapter 6

*Merged from `analysis/NUMBERS_ch06.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Script: `analysis/ch06_pus_core.py` (run 2026-12-01; flies `smo_simulator.engine.SimulationEngine` as a
reference model; PyYAML; xml.etree). Output: `analysis/ch06_pus_core.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 6-1 | Catalogue: TCs / S8 / S2 on-off devices | 220 / 120 / 48 | — | C | `tc_catalog.yaml` | XTCE MetaCommands = 220 |
| 6-2 | WE6.1(a) reports | TM[1,1] 21, TM[1,3] 19, TM[1,8] 69 (code 0x0007), TM[5,2] 118 (0x030B) | octets | C | engine, phase 6, app, ttc_tx on, beacon off, antenna stowed | Code reading `ttc_basic._tier_refusal`; power-gate variant gives TM[1,2] 0x0004 |
| 6-3 | WE6.1(b) corrupted CRC | accepted (TM[1,1], [1,3], [1,7]) | — | C | last CRC octet inverted | Code reading: `crc_valid` never read on the TC path (S7-DR-10) |
| 6-4 | WE6.1(c) foreign APID 0x03F | accepted | — | C | | Code reading: no APID gate |
| 6-5 | S1 nominal octets per TC | 61 | octets | C | 21+19+21 | |
| 6-6 | S1 failure octets: no notice / WE6.1 / max | 23 / 69 / 184 | octets | C | notice ≤ 160 (FAILURE_REASON_MAX_BYTES) | 6+9+6+1+160+2 |
| 6-7 | Event max octets | 145 | octets | C | aux ≤ 120 | 6+9+2+1+4+1+120+2 |
| 6-8 | Failure codes shared | 50 | — | C | `pus_services.FAILURE_CODES` | — |
| 6-9 | Refusal + event at SAFE | 1.50 raw / 1.73 coded | s | C | 69+118 octets | ×1.1596 (ch05) |
| 6-10 | Request id example TM[1,1] / TM[1,3] | 0x0000402A / 0x002A | — | C | seq 42, APID 1 | (1≪14)|42 = 0x402A (S7-DR-12) |
| 6-11 | SID 2: params, octets now → new, saved | 76; 134→115 param, 153→134 packet; 19 octets, 38.0 bit/s, 2.16 % of HK | | C, A (sub-mode <16) | `hk_structures.yaml`, `parameters.yaml`, 10 AOCS modes | TMBuilder builds 153 octets |
| 6-12 | Gyro-bias S12 limits vs SID 2 range | ±0.5 vs −0.32768…+0.32767 | deg/s | C | int16, scale 100 000 | Range = 32767/1e5 (S7-DR-13) |
| 6-13 | XTCE: parameters 472 vs 459; HK containers for SIDs 1–6, 12; missing 7, 8, 9, 11 | — | — | C | `xtce/eosat1.xml` | All 459 YAML params present (S7-DR-14) |
| 6-14 | Problem 6.3: 64-octet beacon params; booleans | 45; 280 | octets; — | C | 19-octet overhead; SID 11 present 10 octets | |
| 6-15 | Problem 6.8 octets; SAFE time | 229; 1.83 s | | C | 21+19+71+118 | |

## Chapter 7

*Merged from `analysis/NUMBERS_ch07.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Script: `analysis/ch07_clock_budget.py` (run 2026-12-01; imports the simulator's `CucTime` and
`TCScheduler` as second routes). Output: `analysis/ch07_clock_budget.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 7-1 | Drift nominal / +3σ / failed | 1.037 / 2.074 / 43.2 | s/day | C | `obdh.yaml` 12, 4, 500 ppm | = H3a, H3b, H3d |
| 7-2 | Time to 1 s: nominal / +3σ / failed | 23.1 h / 11.57 h / 33.3 min | | C | | 24/1.037 = 23.1 |
| 7-3 | Time to 0.1 s: nominal / +3σ | 2.31 / 1.16 | h | C | | |
| 7-4 | Error after 7 days nominal / +3σ | 7.26 / 14.52 | s | C | | 7× daily |
| 7-5 | 8-h sync, +3σ error | 0.691 | s | C | | |
| 7-6 | CUC resolution; roll-over | 15.259 µs; 2136-02-07 (136.10 yr) | | C | 2 fine, 4 coarse octets; `mission.yaml` epoch | Closed form 2^32/(365.25×86400) |
| 7-7 | P-field level 2 / level 1 | 0x2E / 0x1E | — | C | CCSDS 301.0-B-4 §3.2 | Bit layout 0 010 11 10 |
| 7-8 | Example 2027-03-15T09:30:00.250 | coarse 858375000, fine 16384, `33 29 C3 58 40 00` | | C | | Simulator `CucTime.from_datetime` identical |
| 7-9 | 3-octet fine resolution | 59.6 | ns | C | 2^-24 | |
| 7-10 | Light time nadir / 5°; variation | 1.711 / 7.044; 5.333 | ms | C | slant 2111.7 km | rfsim.yaml 1.71 ms |
| 7-11 | Leap seconds since epoch; TAI−UTC 2000 / now | 5; 32 / 37 | s | C | IERS Bulletin C Leap_Second.dat (Bulletin 72) | IANA leap-seconds.list agrees |
| 7-12 | J2000.0 TT − mission epoch | 64.184 s (J2000.0 = 11:58:55.816 UTC) | s | C | TT−TAI 32.184 | |
| 7-13 | Epoch-label error along orbit | 488 | km | C | v = 7.605 km/s | |
| 7-14 | 0.1 s along ground track | 704 | m | C | 7.039 km/s | |
| 7-15 | WE7.3 offset after 3 days at 24 ppm | 6.22 closed form; 6.0 TCScheduler route | s | C | | Agree within 1 s tick |
| 7-16 | Reboot tag horizon | 26.92 | years | C | tag ≈ 849.3e6 s | |
| 7-17 | Clock-step cases (A,B,C due +2,+3,+4; inserted C,A,B) | none: 2,3,4; +5 s: all at tick 1, order C,A,B; −5 s: 7,8,9 | ticks | C | simulator TCScheduler | |
| 7-18 | S11 capacity declared / accepted | 256 / 300 of 300 | — | C | `pus_services.yaml` | |
| 7-19 | Holdover one orbit at +3σ; slew of 1 s at 100 ppm | 0.136 s; 2.78 h | | C | 94.49 min (O1) | |
| 7-20 | RTC through 3 orbits at 24 ppm | 0.408 | s | C | | |
| 7-21 | Problem 7.7 bounds | 1.497 to 2.136 (1.816 ± 0.320) | s | C, A (Δ = 0.850 s example; ≤1 frame queue) | LOW frame 0.6395 s | |
| 7-22 | Clock event example | 89 | octets | C | 64-char aux | |

## Chapter 8

*Merged from `analysis/NUMBERS_ch08.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Script: `analysis/ch08_autonomy.py` (run 2026-12-01; flies the simulator engine as reference model).
Output: `analysis/ch08_autonomy.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 8-1 | S12 defs / repetition-1 / delta | 38 / 36 / 0 | — | C | `s12_definitions.yaml` (iodine baseline; was 41 / 39 / 1) | NUMBERS.md 38 |
| 8-2 | S19 rules / enabled / event / param triggers | 30 / 29 / 10 / 20 | — | C | `s19_rules.yaml` | O1: 29 enabled |
| 8-3 | WE8.1 SoC trace; first below 10 %; latency | 10.3, 10.1, 9.9, 9.7, 9.5; cycle 3; 0 cycles | | C | engine; 0.2 %/s forced | Code reading of `_tick_once` order; sim test of rule 1001 |
| 8-4 | WE8.1 rules fired (order) | 1001, 1002, 1003, 8006 | — | C | event 0x0102 | Table order |
| 8-5 | OBCP 4 step times; total | 0, 2, 842, 962, 972, 982, 2302, 2307, 2309; 2309 s | s | C | `04_orbit_manoeuvre.yaml` (iodine, nine steps) | Engine: cycles 1, 2, 842 … 2309 |
| 8-6 | Set→arm; execute→disarm; disarm margin | 10; 1320; 53 | s | C | arm window 300 s; arc 60 s ignition + 1207 s firing (0.078 m/s × 12.378 kg / 0.80 mN, `prop.yaml`) | |
| 8-7 | Arc Δv in step data | 0.078 | m/s | C | 0x3D9FBE77 float32 | Comment says 0.078 |
| 8-8 | OBCP 2 total | 4 | s | C | `02_safe_mode_entry.yaml` | Engine: steps at cycles 1,1,2,3,4 |
| 8-9 | WE8.2 engine outcomes | OBCP 4: ARM refused 0x0B04, EXECUTE refused 0x0B11, COMPLETED, no STEP_FAILED; OBCP 2: AOCS step TM[1,2] 0x0004, COMPLETED, no STEP_FAILED | — | C | | S7-DR-19 |
| 8-10 | Rule graph edges; cycle | 3003→8005, 5004→8005; none | — | C | action→event table from code reading | DFS |
| 8-11 | Multi-monitor bindings | 3001 (0x0408: 14 / 17.5 °C), 8002 (0x0B04: 2 monitors, 105 / 110 °C) | — | C | | S7-DR-20 |
| 8-12 | False reports/day at 1 Hz, p=0.02, N=1…5 | 1693.4, 33.87, 0.677, 0.0135, 2.71e-4 | /day | C | $86400(1-p)p^N$ | Limiting case N→∞ → 0 |
| 8-13 | p=0.05, N=1…5 | 4104, 205.2, 10.26, 0.513, 0.0257 | /day | C | | |
| 8-14 | N for <1/yr at p=0.02; rate | 5; 0.099/yr | | C | | |
| 8-15 | Problem 8.1 per month, p=0.05, N=3/4/5 | 312.3 / 15.6 / 0.78 | /month | C | 30.44 days | |
| 8-16 | Problem 8.5 total | 452 | s | C | delays 0,30,120,1,300,1 | |

## Chapter 9

*Merged from `analysis/NUMBERS_ch09.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Run 2026-12-01: `python3 ch10_contacts.py` (first), then `python3 ch09_fdir_latency.py`. Configuration as in NUMBERS.md. Labels C calculated, E estimated, A assumed.

| Quantity | Value | Unit | Label | Script | Inputs / note | Independent check |
|---|---|---|---|---|---|---|
| On-board cycle | 1.0 | s | C | `ch09_fdir_latency.py` | mission.yaml sim_tick_hz | mission.yaml sim_tick_hz = 1.0 |
| Repetition count, bus ALARM monitor | 1 | samples | C | `ch09_fdir_latency.py` | repetition (default 1) | default 1 (no field in s12_definitions.yaml) |
| Worst detection latency, R = 1 | 1.0 | s | C | `ch09_fdir_latency.py` | RT | Monte Carlo 20 000 phases: max 1.0 s |
| Mean detection latency (MC) | 0.502 | s | C | `ch09_fdir_latency.py` | uniform phase; closed form (R-1/2)T | closed form (R - 1/2)T = 0.5 s |
| EPS SAFE after crossing | 1.0 | s | C | `ch09_fdir_latency.py` | legacy rule acts in the detection tick | threshold rule acts in detection cycle (engine _tick_fdir) |
| Crossing to AOCS COARSE_SUN via OBCP 2 | 6.0 | s | C | `ch09_fdir_latency.py` | detection + 1 tick + sum(delays) | sum of delays 4 s + 1 tick + 1 s; inside manual's 10-60 s level-2 class |
| Worst ground-loop wait, routine network | 78.5 | min | C | `ch09_fdir_latency.py` | worst wait for the next contact, routine network (merged gaps) | merged-gap route of ch10_contacts.py; O1 convention gives 79.3 |
| Worst ground-loop wait, LEOP pair | 146.7 | min | C | `ch09_fdir_latency.py` | LEOP network | O1 pass count 40/48 h reproduced |
| False triggers/day, p = 0.02, R = 1 | 1690.0 | 1/day | C | `ch09_fdir_latency.py` | p = 0.02 | = 86400 x 0.98 x 0.02 = 1693.4 (3 s.f.) |
| False triggers/day, R = 3 | 0.677 | 1/day | C | `ch09_fdir_latency.py` | p = 0.02 | Monte Carlo 1e8 samples: 0.666/day (771 triggers, sd 3.6 %) |
| False triggers/day, R = 5 | 0.000271 | 1/day | C | `ch09_fdir_latency.py` | p = 0.02 | each extra sample divides by 1/p = 50: R4/R5 = 50 |
| Smallest R for < 1/year at p = 0.02 | 5 | samples | C | `ch09_fdir_latency.py` | p = 0.02 | R = 4 gives 4.95/year (row p2a) |
| Per-sample exceedance, 0.10 V margin, sigma 0.05 V | 0.0228 | - | A | `ch09_fdir_latency.py` | sigma 0.05 V | Q(2) = 0.02275 tabulated |
| Per-sample exceedance, 0.15 V margin | 0.00135 | - | A | `ch09_fdir_latency.py` | sigma 0.05 V | Q(3) = 0.00135 tabulated |
| Per-sample exceedance, 0.20 V margin | 3.17e-05 | - | A | `ch09_fdir_latency.py` | sigma 0.05 V | Q(4) = 3.17e-5 tabulated |
| Hang to boot-loader lock-up, 3 resets | 110.0 | s | C | `ch09_fdir_latency.py` | 3 x 30 + 2 x 10 | 1 s discrete trace gives 110 s; limit T_ab -> 0 gives 90 s |
| Hang to 5th reboot (model) | 190.0 | s | C | `ch09_fdir_latency.py` | 5th reboot: 5 x 30 + 4 x 10 | discrete trace 190 s |
| S19 rules | 30 | rules | C | `ch09_fdir_latency.py` |  | inventory agrees with NUMBERS.md (30) |
| S19 rules enabled | 29 | rules | C | `ch09_fdir_latency.py` |  | O1: 29 enabled |
| S19 rules recording a correction | 22 | rules | C | `ch09_fdir_latency.py` | at least one recorded defect | keyword census of comments; spot-checked by listing rule names |
| S19 rules that start an OBCP | 0 | rules | C | `ch09_fdir_latency.py` | action is always an S8 function id | schema: action_func_id only (S8) |
| Threshold rules in fdir.yaml | 17 | rules | C | `ch09_fdir_latency.py` | subsystems/fdir.yaml | count of rules list |
| P9.2(a) false triggers/year, R = 5 | 0.099 | 1/year | C | `ch09_fdir_latency.py` |  | closed form |
| P9.2(c) 4 s sampling, R = 5 | 0.0247 | 1/year | C | `ch09_fdir_latency.py` | 4 s sampling, p = 0.02 | closed form; R = 4 gives 1.24/year |
| P9.3 margin for < 1/year at R = 1 | 0.27 | V | C | `ch09_fdir_latency.py` |  | bisection on Q(k)(1-Q)N = 1; k = 5.41 |
| P9.3 R = 5 at 0.10 V margin | 0.19 | 1/year | C | `ch09_fdir_latency.py` |  | closed form |
| P9.4 starting states | 420 | states | C | `ch09_fdir_latency.py` |  | 5 x 3 x 2 x 2 x 7 |
| P9.8(b) lock-up with image fallback | 150.0 | s | C | `ch09_fdir_latency.py` | A twice, B twice | 4 x 30 + 3 x 10 |

### Assumptions in force

- [ASSUMPTION: bus-voltage telemetry noise 0.05 V 1 sigma] for the false-alarm illustration of WE9.1; the configuration states no noise figure.
- Per-sample exceedances independent (white noise); correlated noise gives clustered exceedances and is handled with delta checks or validity conditions.
- Worst-case hang immediately after each boot and just after a kick (WE9.2).
- FPGA watchdog 60 s per extension E-5 [ASSUMPTION].

## Chapter 10

*Merged from `analysis/NUMBERS_ch10.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Run 2026-12-01: `python3 ch10_contacts.py`, `python3 ch10_store_fill.py`, `python3 ch10_edac_scrub.py`.

| Quantity | Value | Unit | Label | Script | Inputs / note | Independent check |
|---|---|---|---|---|---|---|
| HK packet rate, all SIDs | 2.3 | packet/s | C | `ch10_store_fill.py` | sum 1/interval over 11 SIDs | sum of 1/interval = 2.3000 exactly; NUMBERS.md H2 inputs say 2.3083 (typo, endurance unchanged) |
| HK octet rate | 219.93 | octet/s | C | `ch10_store_fill.py` | = H1a/8 | x 8 = 1759.4 bit/s (H1a, two routes in 00_baseline_check) |
| HK store endurance, all SIDs | 2.17 | h | C | `ch10_store_fill.py` | 18000 packets / packet rate | = H2; byte route 219.93 B/s x 7826 s |
| in orbits | 1.38 | orbits | C | `ch10_store_fill.py` |  | 94.49 min period (O1) |
| HK store endurance, boot set | 4.84 | h | C | `ch10_store_fill.py` | boot set [1, 11] | 18000 / (1 + 1/30) |
| 18000 x largest packet | 2.63 | MiB | C | `ch10_store_fill.py` | 18000 x largest packet | <= 4 MiB partition (pus_services comment agrees: 2.7 MB) |
| Endurance if byte-limited | 5.30 | h | C | `ch10_store_fill.py` | if the store were limited by bytes instead of packet count | 4 MiB / 219.93 B/s |
| Packet octets per channel octet incl. ASM | 0.8655 | - | C | `ch10_store_fill.py` | 1107/1279 | 1107/1279 |
| ASM overhead not in H1c | 0.31 | % | C | `ch10_store_fill.py` | ASM not in H1c overhead | 4/1275 |
| Net playback at LOW | 1511.1 | octet/s | C | `ch10_store_fill.py` | minus real-time HK | 16000/8 x 0.8655 - 219.93 |
| Net playback at HIGH | 13628.4 | octet/s | C | `ch10_store_fill.py` | minus real-time HK | = 8 x LOW capacity - HK |
| Drain ratio LOW | 6.9 | - | C | `ch10_store_fill.py` | store seconds emptied per pass second | 1511.1 / 219.93 |
| Orbits of HK played in 570 s pass at LOW | 0.62 | orbits | C | `ch10_store_fill.py` | A10.1: 60 s set-up | 510 s x 6.9 / 5669 s |
| Peak fill, routine, all SIDs | 60.9 | % of 18000 | C | `ch10_store_fill.py` | 48 h, A10.1-A10.3 | below 100 %: consistent with max gap 1.31 h < 2.17 h |
| Peak fill, LEOP, all SIDs | 100.0 | % of 18000 | C | `ch10_store_fill.py` | 48 h, A10.1-A10.3 | limiting case: max gap 2.44 h > 2.17 h endurance, so 100 % expected |
| HK overwritten, LEOP, all SIDs, 48 h | 4.733 | h of HK overwritten | C | `ch10_store_fill.py` |  |  |
| Peak fill, LEOP, boot set | 61.8 | % of 18000 | C | `ch10_store_fill.py` | 48 h, A10.1-A10.3 | 2.44 h < 4.84 h endurance |
| Packets in longest LEOP gap | 20240 | packet | C | `ch10_store_fill.py` | > 18000: circular store overwrites during the longest LEOP gap with all SIDs on | 2.44 h x 3600 x 2.3 |
| TM(13,131) packet | 1045 | octet | C | `ch10_store_fill.py` | TM(13,131) packet | 6+9+2+2+1024+2 from service_dispatch.py |
| CLTU of TC(13,130) | 42 | octet | C | `ch10_store_fill.py` | CLTU of one TC(13,130) | 22-octet frame -> 4 codeblocks |
| S13 stop-and-wait, 4 MiB | 994.6 | s | C | `ch10_store_fill.py` | request, wait for block: CLTU + light time + one-frame latency + block | bracketed: raw 262.1 < streamed 309.1 < pipelined 344.1 < 994.6 |
| S13 pipelined | 344.1 | s | C | `ch10_store_fill.py` | requests streamed, uplink-bound |  |
| S13 on-board streaming | 309.1 | s | C | `ch10_store_fill.py` | spacecraft streams, ground NAKs | = raw x (1045/1024)/0.8655 |
| 4 MiB at 128 kbit/s raw | 262.1 | s | C | `ch10_store_fill.py` | ttc.yaml comment: 262.1 s | ttc.yaml comment 262.1 s |
| Mean passes, stop-and-wait | 2.56 | mean passes | C | `ch10_store_fill.py` |  |  |
| EDAC codewords in 256 MiB | 33554432 | codewords | C | `ch10_edac_scrub.py` | 256 MiB / 8 octets | 2^28 x 8 / 64 |
| Upsets per 20 min interval, 1/day | 0.01389 | upset | C | `ch10_edac_scrub.py` | lambda T over the array | 1/72 |
| Uncorrectable words/year, 1/day, 20 min | 7.56e-08 | words/year | E | `ch10_edac_scrub.py` | 20 min scrub | approx lambda^2 T / 2N agrees to 7.45e-9 rel. |
| Over 3 years | 2.27e-07 | words | C | `ch10_edac_scrub.py` | 3 years, 20 min scrub | x 3 |
| No scrub, 3 years, 1/day | 0.0179 | words | C | `ch10_edac_scrub.py` | no scrub, 3 years: expected words with >=2 upsets | limiting case |
| Uncorrectable words/year, training rate | 1.27e-05 | words/year | C | `ch10_edac_scrub.py` | 20 min scrub | ratio to flight = 168.0 = 12.96^2 |
| No scrub, 3 years, training rate | 3.0 | words | C | `ch10_edac_scrub.py` | no scrub, 3 years: expected words with >=2 upsets |  |
| Scrub period for 1e-3 per life, 1/day | 1470.0 | h | C | `ch10_edac_scrub.py` | closed form | closed form; ratio to 20 min = 4410 |
| Same, training rate | 8.75 | h | C | `ch10_edac_scrub.py` | closed form | /168 |
| MC double-upset words, mu = 0.02, N = 4096 | 0.802 | words/interval | C | `ch10_edac_scrub.py` | N=4096, mu=0.02, 400 trials | closed form 0.808 |
| Scrub bandwidth | 0.2133 | MiB/s | C | `ch10_edac_scrub.py` | 256 MiB per 20 min | 256 MiB / 1200 s |
| Scrub CPU share | 0.35 | % | A | `ch10_edac_scrub.py` | [ASSUMPTION: 10 cycles per word] at 80 MHz | [ASSUMPTION 10 cycles/word] |
| Rate needing 1 min scrub | 297.0 | upset/day | C | `ch10_edac_scrub.py` | same 1e-3 per life target | sqrt scaling; 1 GiB gives 594 |
| Y gain address | 0x20100004 |  | C | `ch10_edac_scrub.py` | aocs_gains start + offset 4 | memory_map.yaml start + 4 |
| TC(6,2) application data | 00201000043F800000 |  | C | `ch10_edac_scrub.py` | TC(6,2) application data | IEEE 754: 1.0 = 0x3F800000 |
| TM(6,10) CRC, gains 1,1,1 | 0xB0FA |  | C | `ch10_edac_scrub.py` | TM(6,10) CRC of gains 1,1,1 | CRC routine = simulator _crc16_ccitt (check value 0x29B1, ch12) |
| TM(6,10) CRC, gains 1,10,1 | 0x5BE8 |  | C | `ch10_edac_scrub.py` | TM(6,10) CRC of gains 1,10,1 |  |
| P10.1 capacity with 25 % margin | 25300 | packet | C | `ch10_store_fill.py` | with 25 % margin |  |
| P10.1 worst bytes | 3.69 | MiB | C | `ch10_store_fill.py` | x largest packet | < 4 MiB |
| P10.2 full store dump at LOW | 1139.0 | s | C | `ch10_store_fill.py` | net playback at LOW |  |
| P10.2 at HIGH | 126.0 | s | C | `ch10_store_fill.py` | net playback at HIGH |  |
| Passes in 48 h, routine | 103 | pass | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 NUMBER_LOG 103 |
| Mean pass, routine | 7.49 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 7.5 |
| Longest pass | 570.0 | s | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 9.5 min; ttc.yaml comment 514 s |
| Median gap, O1 convention | 33.3 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 33.3 |
| Max gap, O1 convention | 79.3 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 79.3 |
| Median gap, merged coverage, routine | 34.2 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | second convention |
| Max gap, merged coverage, routine | 78.5 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s |  |
| Passes in 48 h, Iqaluit + Troll | 40 | pass | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 40 |
| Median gap, LEOP pair | 84.3 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s |  |
| Max gap, LEOP pair | 146.7 | min | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | 2.44 h |
| Passes with max el >= 10 deg, routine | 42.5 | per day | C | `ch10_contacts.py` | smo_common OrbitPropagator, 48 h, 10 s | O1 42.5 |

### Assumptions in force

- A10.1 playback starts 60 s after AOS; A10.2 HIGH rung for passes with max elevation >= 10 deg, else LOW; A10.3 real-time HK continues during playback.
- [ASSUMPTION: SEC-DED (72,64) EDAC layout]; manual says only 'EDAC protected'.
- SEU rate 1/day for analysis (extension E-6, ESTIMATE); simulator training rate 12.96/day (H5c).
- [ASSUMPTION: target of 1e-3 expected uncorrectable words per 3-year mission] for illustration.
- Contact windows from smo_common OrbitPropagator (48 h, 10 s step) run read-only; O1 statistics reproduced (ch10_contacts.json check_vs_O1).

## Chapter 11

*Merged from `analysis/NUMBERS_ch11.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Run 2026-12-01: `python3 ch10_contacts.py`, then `python3 ch11_patch_uplink.py`.

| Quantity | Value | Unit | Label | Script | Inputs / note | Independent check |
|---|---|---|---|---|---|---|
| MEM_LOADs for 512 KiB | 1024 | TC | C | `ch11_patch_uplink.py` | H4a | = H4a; 1024 x 512 = 524288 |
| CLTU per 512-octet MEM_LOAD | 626 | octet | C | `ch11_patch_uplink.py` | H4b | = H4b; simulator encode_cltu gives 626 (sim_cltu_len) |
| TC packet | 528 | octet | C | `ch11_patch_uplink.py` |  | simulator build_tc_packet gives 528 |
| Streamed upload | 1282.0 | s | C | `ch11_patch_uplink.py` | H4c | = H4c; line bound 1048.6 s x 1.223 |
| Raw image at 4 kbit/s | 1048.6 | s | C | `ch11_patch_uplink.py` | raw image at line rate | 524288 x 8 / 4000 |
| Stop-and-wait upload | 2964.4 | s | C | `ch11_patch_uplink.py` | stop-and-wait on TM(1,1) | difference to streamed = 1024 x 1.643 = 1682.4 s |
| Stop-and-wait penalty per TC | 1.643 | s | C | `ch11_patch_uplink.py` |  | 1 s tick + 0.6395 s CADU + 3.4 ms light time |
| Max MEM_LOAD data in 1024-octet frame | 1001 | octet | C | `ch11_patch_uplink.py` | 1024 - 5 - 2 - 11 - 5 | 1024-5-2-11-5 |
| Best data length | 999 | octet | C | `ch11_patch_uplink.py` | highest image/CLTU efficiency within one frame | 1022-octet frame = 146 x 7 |
| Efficiency at best length | 0.848 | - | C | `ch11_patch_uplink.py` |  |  |
| Streamed at best length | 1236.5 | s | C | `ch11_patch_uplink.py` |  | 3.55 % below 512 |
| Stop-and-wait at best length | 2099.0 | s | C | `ch11_patch_uplink.py` | stop-and-wait at the best length | 29.2 % below 512 |
| Longest pass | 570.0 | s | C | `ch11_patch_uplink.py` | ch10_contacts.json; ttc.yaml comment says 514 s | O1 NUMBER_LOG 9.5 min |
| Passes if all longest | 2.25 | passes | C | `ch11_patch_uplink.py` | if every pass were the longest |  |
| Passes, routine, streamed | 4 | passes | C | `ch11_patch_uplink.py` | A11.1 60 s set-up per pass | walk of real pass list |
| Elapsed, routine, streamed | 1.29 | h | C | `ch11_patch_uplink.py` | from T-0 to last octet |  |
| Passes, routine, stop-and-wait | 9 | passes | C | `ch11_patch_uplink.py` | A11.1 60 s set-up per pass |  |
| Elapsed, routine, stop-and-wait | 2.82 | h | C | `ch11_patch_uplink.py` | from T-0 to last octet |  |
| Passes, LEOP, streamed | 3 | passes | C | `ch11_patch_uplink.py` | A11.1 60 s set-up per pass | fewer passes than routine because routine's first passes are short; elapsed longer |
| Elapsed, LEOP, streamed | 1.9 | h | C | `ch11_patch_uplink.py` | from T-0 to last octet |  |
| Passes, LEOP, stop-and-wait | 7 | passes | C | `ch11_patch_uplink.py` | A11.1 60 s set-up per pass |  |
| Elapsed, LEOP, stop-and-wait | 5.93 | h | C | `ch11_patch_uplink.py` | from T-0 to last octet |  |
| 4 KiB patch streamed | 10.02 | s | C | `ch11_patch_uplink.py` |  | 8 x 1.252 s |
| 4 KiB patch stop-and-wait | 23.16 | s | C | `ch11_patch_uplink.py` |  | 8 x 2.895 s |
| MEM_CHECKs for image | 16 | TC(6,9) | C | `ch11_patch_uplink.py` | 32 KiB slices, each representable in uint16 | uint16 length field |
| Full dump-and-compare at LOW | 309.7 | s | C | `ch11_patch_uplink.py` | whole image read back at LOW | 512 x 1047-octet TM(6,6) |
| At HIGH | 38.7 | s | C | `ch11_patch_uplink.py` | at HIGH | = LOW / 8 |
| CRC-16 undetected random error | 1.53e-05 | - | C | `ch11_patch_uplink.py` | random error pattern | 2^-16 |
| P11.5 CFDP streamed | 1249.9 | s | A | `ch11_patch_uplink.py` | streamed, no retransmission | [ASSUMPTION 16-octet PDU overhead in problem] |
| P11.7 stop-and-wait at 10 Hz | 2043.0 | s | C | `ch11_patch_uplink.py` | 0.1 s processing cycle | 1024 x (1.252+0.1+0.6395+0.0034) |

### Assumptions in force

- A11.1 60 s of each pass lost to acquisition and first commands; A11.2 every pass usable for uplink; A11.3 CLTU acquisition sequences and idle time ignored.
- Stop-and-wait: TC processed in the 1 Hz on-board cycle; TM(1,1) carried in the next LOW-rung CADU.
- TM frames carry no OCF (NUMBERS.md assumption), hence no CLCW for COP-1 streaming.

## Chapter 12

*Merged from `analysis/NUMBERS_ch12.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Run 2026-12-01: `python3 ch12_encoder_timing.py`, `python3 ch12_reference_check.py` (needs GHDL and Icarus Verilog for the HDL runs; GHDL 4.1.0, Icarus Verilog 12.0 used).

| Quantity | Value | Unit | Label | Script | Inputs / note | Independent check |
|---|---|---|---|---|---|---|
| RS interleave depth | 5 | - | C | `ch12_encoder_timing.py` | 1115 / 223 | 1115 = 5 x 223 exactly; allowed depths 1,2,3,4,5,8 |
| CADU length | 1279 | octet | C | `ch12_encoder_timing.py` | ASM + codeblock | 4 + 1115 + 160 |
| Clocks per bit at HIGH | 156.25 | cycles | C | `ch12_encoder_timing.py` | 128000 bit/s | 20e6/128e3 |
| CADU time at HIGH | 79.94 | ms | C | `ch12_encoder_timing.py` |  | 10232 bits / 128 kbit/s |
| Frames per second at HIGH | 12.51 | 1/s | C | `ch12_encoder_timing.py` |  |  |
| Encoder busy time per CADU | 63.95 | us | C | `ch12_encoder_timing.py` |  | 1279 clocks at 20 MHz |
| Encoder duty at HIGH | 0.0008 | - | C | `ch12_encoder_timing.py` | fraction of a CADU period the encoder is busy |  |
| Limiting case 1 Mbit/s | 20.0 | cycles | C | `ch12_encoder_timing.py` | limiting case 1 Mbit/s |  |
| CADU time at SAFE | 10232.0 | ms | C | `ch12_encoder_timing.py` |  | = 128 x HIGH value |
| Clocks per TC bit | 5000.0 | cycles | C | `ch12_encoder_timing.py` | 4000 bit/s |  |
| Max CLTU time | 2.372 | s | C | `ch12_encoder_timing.py` |  | 1186 octets at 4 kbit/s |
| Single-counter watchdog width | 31 | bits | C | `ch12_encoder_timing.py` | single counter | 2^31 = 2.15e9 > 1.2e9 |
| Prescaler width | 15 | bits | C | `ch12_encoder_timing.py` | divide 20 MHz to 1 kHz (20 000) |  |
| ms counter width | 16 | bits | C | `ch12_encoder_timing.py` | count 60 000 ms |  |
| Flip-flops in Listing 12.4 | 51 | flip-flops | C | `ch12_encoder_timing.py` | state 2 + prescaler 15 + ms 16 + key 16 + reset count 2 |  |
| Synchroniser MTBF (illustrative) | 407.0 | log10 years | A | `ch12_encoder_timing.py` | one flip-flop; tau 50 ps, Tw 100 ps [ASSUMPTION] | device constants assumed |
| MTBF with 0.5 ns slack (illustrative) | 86.0 | s | A | `ch12_encoder_timing.py` | if only 0.5 ns of slack were left |  |
| CRC-16 of '123456789', LFSR | 0x29B1 |  | C | `ch12_reference_check.py` | LFSR, one bit per step | published check value 0x29B1; table route and simulator agree; GHDL and Icarus pass |
| CRC residue | 0x0000 |  | C | `ch12_reference_check.py` | CRC over message+CRC is zero | property of CRC without final XOR |
| Randomiser first octets | FF480EC09A |  | C | `ch12_reference_check.py` | reference implementation | CCSDS 131.0-B-5 printed 40 bits; GHDL run of Listing 12.3 |
| Simulator randomiser first octets | FF5AEAB269 |  | C | `ch12_reference_check.py` | smo_rfsim.ccsds.scrambler | differs from octet index 1 |
| BCH parity octet, zero information | 0xFE |  | C | `ch12_reference_check.py` | all-zero information: parity 0x7F complemented, filler 0 | all codewords divisible by g(x); Ch. 13 reaches 0xFE independently |
| Simulator BCH agreement | 0 |  | C | `ch12_reference_check.py` | random codeblocks | sim parity = reference with parity uncomplemented (1000/1000) |
| Degree of RS g(x) | 32 |  | C | `ch12_reference_check.py` |  |  |
| Distinct constant multipliers | 15 |  | C | `ch12_reference_check.py` | constant multipliers needed with sharing | palindromic g |
| XORs in shared multipliers | 316 |  | C | `ch12_reference_check.py` | 2-input XORs, 15 shared constant multipliers | unshared count 668 |
| RS register flip-flops | 256 |  | C | `ch12_reference_check.py` | parity register flip-flops | 32 x 8 |
| Codeword vanishes at roots | True |  | C | `ch12_reference_check.py` | codeword vanishes at all 32 roots (second method) | defining property of the code |
| Simulator RS codeword satisfies CCSDS roots | False |  | C | `ch12_reference_check.py` | does the simulator codeword satisfy the CCSDS code? |  |
| Watchdog GHDL test (3 checks) | True |  | C | `ch12_reference_check.py` |  |  |
| Long randomiser alignment (P12.1 hint) | 2 |  | C | `ch12_reference_check.py` | printed bits = a_(k+offset) of the recurrence a_(k+17) = a_(k+14) xor a_k from the initial state | printed bits found in recurrence output |
| P12.5 software RS load at HIGH | 16.7 | % | A | `ch12_encoder_timing.py` |  | [ASSUMPTION 30 cycles per symbol per check symbol] |
| P12.9 rate at 10 % encoder duty | 16.0 | Mbit/s | C | `ch12_encoder_timing.py` |  |  |

### Assumptions in force

- [ASSUMPTION: 20 MHz FPGA system clock] (extension E-1).
- FPGA watchdog 60 s and unit switch after 3 resets (E-5 and EXTENSIONS_ch12.md).
- Metastability constants tau = 50 ps, Tw = 100 ps are illustrative only; S6 supplies device values.
- Byte-serial RS encoder at one octet per clock.

## Chapter 13

*Merged from `analysis/NUMBERS_ch13.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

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

## Chapter 14

*Merged from `analysis/NUMBERS_ch14.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Scripts (run 2026-12-01): `ch14_saturation.py` (calls the simulator's `TMBuilder`), `ch14_gps_plausibility.py`,
`ch14_p10_review.py` (ast parse of `service_dispatch.py`), `ch14_problems.py`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| HK structures / fields | 11 / 335 | — | C | `telemetry/hk_structures.yaml` | 11 = NUMBERS inventory |
| Fields by format | H 116, h 75, B 112, I 20, i 12 | — | C | same | sum 335 |
| 0x0217 range / resolution | 0–655.35 / 0.01 | deg | C | H, scale 100 | 65535/100 |
| 0x0217 range at historical scale 1 000 | 0–65.535 | deg | C | tm_builder comment | — |
| Packed 700 / 1e9 | 655.35 | deg | C | TMBuilder | saturation at format limit |
| Packed NaN / +inf / −inf / −1 | 0.00 | deg | C | TMBuilder | reproduced directly; Python int(round(nan)) raises, handler packs 0 |
| Drift nominal / +3σ / failed | 1.0368 / 2.0736 / 43.2 | s/day | C | 12, 4, 500 ppm (`obdh.yaml`) | NUMBERS H3a, H3b, H3d |
| Holdover to a 5 s step, nominal / +3σ | 4.82 / 2.41 | days | C | 5 s (manual §7) | 5/1.0368, 5/2.0736 |
| Failed oscillator to 5 s | 2.78 | h | C | — | — |
| Bound B(t_h) at 1 h, 1 orbit, 12 h, 1 d, 3 d, 7 d | 1.086, 1.136, 2.037, 3.074, 7.221, 15.515 | s | C | (12+12) ppm·t + 1 s [A: e0 = 1 s] | B(0) = e0 |
| Failed osc. offset after 1 h | 1.8 | s | C | — | above bound 1.086 |
| Failed osc. exceeds bound after | 2 101 | s | C | e0/(500−24 ppm) | — |
| service_dispatch.py lines / functions / >60 lines | 3 438 / 69 / 19 | — | C | ast | `wc -l` |
| Longest function | 253 | lines | C | `_route_payload_cmd` | — |
| `_handle_s6` / `_decode_mem_request` / `_crc16_ccitt` | 107 / 30 / 11 | lines | C | ast | — |
| Broad except handlers / asserts / while loops | 5 / 0 / 0 | — | C | ast | — |
| Explicit failure reports in S6 path | 13 | — | C | calls to generate_s1_exec_fail | — |
| CRC-16 implementations in sim packages | 3 | — | C | regex `def _?crc16` | — |
| P14.2 S11 static storage | 1 023 octets × 256 = 261 888 octets (255.75 KiB) | octets | C | 6 + (1024 − 5 − 2) | — |
| P14.3 voted failure, independent / correlated / ratio | 3.00×10^-6 / 2.0×10^-4 / 66.7 | — | C | p = 10^-3, 0.1, 0.5 [A] | first order 3p² |
| P14.4 shift / scaled / resolution | 1 / 20 000 / 2 | — | C | 40 000 into int16 | — |
| P14.7 best integer scale / resolution | 364 / 0.00275 deg | — | C | 65535/180 | max 180.04 deg |

## Chapter 15

*Merged from `analysis/NUMBERS_ch15.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Scripts (run 2026-12-01): `ch15_coverage_example.py`, `ch15_test_inventory.py`, `ch15_problems.py`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| S12 decision vectors total / feasible | 32 / 24 | — | C | D = E∧V∧(L∨H)∧C, ¬(L∧H) | 32 − 8 infeasible (L = H = 1) |
| Independence pairs E, V, L, H, C | 2, 2, 1, 1, 2 | — | C | unique-cause MC/DC | — |
| Minimal MC/DC set | 6 | tests | C | exhaustive subset search | lower bound n + 1 = 6 |
| P15.1 minimal set (4 conditions) / exhaustive | 5 / 16 | tests | C | A∧(B∨C)∧¬F | n + 1 = 5 |
| Test files | 358 | — | C | `sim/tests/` | NUMBERS inventory 358 |
| Test functions (`def test_`) | 5 355 | — | C | regex | parametrised cases expand at run time |
| Layers unit / content / integration / acceptance (files) | 294 / 38 / 15 / 11 | — | C | directory classification (author) | sum 358 |
| Shares (files) | 82.1 / 10.6 / 4.2 / 3.1 | % | C | — | sum 100 |
| Layers (functions) | 4 389 / 416 / 241 / 309 | — | C | — | sum 5 355 |
| Shares (functions) | 82.0 / 7.8 / 4.5 / 5.8 | % | C | — | — |
| P15.5 files mentioning S11 / S11 or scheduling | 36 / 83 (10.1 / 23.2 %) | — | C | regex over test text | — |
| P15.8 MC/DC vs exhaustive, n = 5, 10, 20 | 6/32, 11/1 024, 21/1 048 576 | tests | C | n + 1, 2^n | — |
| Coverage policy (Table 15.3) | B 100/100/MC/DC on FDIR chain; C 100/90; D 80 | % | A | this volume's policy | categories from `ch02_criticality.json` |

## Chapter 16

*Merged from `analysis/NUMBERS_ch16.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Scripts (run 2026-12-01): `ch16_sdls_overhead.py`, `ch16_threats.py`, `ch16_problems.py`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| SDLS octets per frame, EOSAT-1 profile | 22 (SPI 2, SN 4, MAC 16) | octets | A | E-8 / Ch. 16 Table 16.3 [EXTENSION]; ranges CCSDS 355.0-B-2 table 6-1 | inside ranges |
| Comparison AEAD profile | 30 (SPI 2, IV 12, MAC 16) | octets | A | — | — |
| MEM_LOAD frame plain / auth / AEAD | 535 / 557 / 565 | octets | C | 5 + S + 528 + 2 | NUMBERS H4b 535 |
| MEM_LOAD CLTU plain / auth / AEAD | 626 / 650 / 658 | octets | C | 2 + 8⌈F/7⌉ + 8 | H4b 626; 77 vs 80 codeblocks |
| Full-image upload plain / auth / AEAD | 1 282.0 / 1 331.2 / 1 347.6 | s | C | 1 024 loads, 4 000 bit/s | H4c 1 282 s |
| Increase auth / AEAD | 3.8 / 5.1 | % | C | — | 24/626 = 3.8 % |
| Passes of 570 s (longest pass) | 2.25 / 2.34 / 2.36 | — | C | 570 s from the propagator (O1 NUMBER_LOG 9.5 min; Ch. 11 replaces the 514 s `ttc.yaml` comment) | H4c/570 = 2.25 |
| TC[17,1] CLTU plain / auth / AEAD | 34 / 58 / 66 | octets | C | packet 11 | Ch. 5 WE5.1 34 octets |
| S8 function, 3 octets app data, CLTU | 34 / 66 / 74 | octets | C | func id u8 + 2 args (engine reads `data_field[0]`) | — |
| Largest memory load in one frame plain / auth / AEAD | 1 001 / 979 / 971 | octets | C | 1024 − 5 − S − 2 − 6 − 3 − 2 − 5 | Ch. 11 L_max_frame 1 001 |
| Forgery probability per attempt (16-octet MAC) | 10^-38.5 | — | C | 2^-128 | — |
| Attempts per 570 s pass / per-pass probability | 4 914 / 10^-34.8 | — | C | 58-octet CLTU at 4 kbit/s | — |
| Truncated 8-octet MAC per attempt | 10^-19.3 | — | C | 2^-64 | — |
| SN lifetime, 4 octets at 10 000 frames/day | 1 176 | years | C | 2^32/10 000/365.25 | — |
| Boot-loader allowlist entries | 22 | — | C | engine `in_bootloader` gate: S17.1, S9.128, S3 ×5, S20 ×2, S8 ×13 | manual §3.2 lists the same set |
| Classes read / denial / integrity / resource / irreversible | 7 / 8 / 4 / 2 / 1 | — | C | classification (this chapter) | sum 22; harmful 15 |
| Narrow unauthenticated set | 5 (all "read") | — | C | — | — |
| Threat-model TC paths / without mitigation | 8 / 0 | — | C | Table 16.1 | — |
| P16.2 run of W losses at p = 0.01, W = 4, 8, 16 | 10^-8, 10^-16, 10^-32 | — | C | p^W | — |
| P16.5 added uplink per day (200 short TCs) | 9.6 s (1.7 % of a 570 s pass) | s | C | (58 − 34) × 8 × 200 / 4 000 | — |
| P16.7 2-octet SN roll-over at 10 000/day | 6.55 | days | C | 65 536/10 000 | — |
| Anti-replay window | 8 | frames | A | Ch. 16 Table 16.3 | tolerates 7 lost frames |
| Maximum-length TC frame CLTU time (used in §16.4.2) | 2.37 (1 186-octet CLTU) | s | C | taken from Ch. 5 `ch05_link_overheads.json` memload_max | 1186 × 8 / 4000 |
