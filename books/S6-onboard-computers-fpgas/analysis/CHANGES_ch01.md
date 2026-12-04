# S6 — Change log, Chapters 1–4 drafting pass (2026-12-01)

This file covers Chapters 1 to 4 together (one agent, one pass); CHANGES_ch02.md to CHANGES_ch04.md point here.

## Files written

- Chapters: `chapters/01_obc_in_the_spacecraft.md` (7 263 words), `02_obc_architectures.md` (6 394), `03_processors.md` (6 247), `04_inside_the_obc_board.md` (6 984).
- Analysis: `ch01_hk_data_rate.py`, `ch02_redundancy.py`, `ch02_trade_can_spw.py`, `ch02_bus_switchover_check.py`, `ch03_cpu_budget.py`, `ch03_processor_trade.py`, `ch04_boot_timeline.py`, each with `*_output.txt`; JSON for figures (`ch02_redundancy.json`, `ch03_cpu_budget.json`, `ch04_boot_timeline.json`); `NUMBERS_ch01.md` to `NUMBERS_ch04.md`; `SOURCES_ch01.md` (one new reference, ECSS-E-ST-10-02C-R1); `EXTENSIONS_ch04.md` (E2 refinement and drafting assumptions).
- Figures (scripts in `figures/scripts/`, PNG 200 dpi in `figures/out/`): fig_S6_01_2_obc_context, fig_S6_01_1_function_map, fig_S6_02_1_architectures, fig_S6_02_2_redundancy_reliability, fig_S6_02_3_eosat1_obdh, fig_S6_03_1_pipelines, fig_S6_03_2_obc_power_tid, fig_S6_03_3_cpu_budget, fig_S6_04_1_board_blocks, fig_S6_04_2_boot_fsm, fig_S6_04_3_wd_timeline; shared helper `_s6style_ch01_04.py` (Montserrat static faces, DejaVu Sans fallback).

## Read

DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS; O1 Ch 5 (voice), O1 Ch 18 card list, O1 NUMBER_LOG (contact gap); configs `obdh.yaml`, `memory_map.yaml`, `fdir.yaml`, `eps.yaml`, `tcs.yaml`, `aocs.yaml`, `mission.yaml`, `orbit.yaml`, `simulation.yaml`, `telemetry/hk_structures.yaml`, `mcs/pus_services.yaml`, `mcs/limits.yaml`, `fdir/fault_propagation.yaml`; manuals 04 and 09; `obdh_basic.py`, `engine.py` (bus gating), `ecss_packet.py`. Skills loaded: systems-engineering, aerospace-finalyear-space-uk, aerospace-phd-space-uk; se-skill `methods/trade-studies.md`, `methods/verification-validation.md`. Re-read [GR712RC], [ESA-uP], [NOEL-V], [NASA-SOA-AVIONICS] pages for facts (SOURCES_ch01.md). `tools/TOOL_MAP.md`: no tool built, so all numbers come from the scripts above.

## Design-review findings (provisional numbers; the last agent of the volume renumbers)

| ID | Chapter | Finding | Options and recommendation |
|---|---|---|---|
| S6-DR-01 | 1 §1.3.2 | Boot-loader beacon: manual 04 §3.2/§5 says 0.01 Hz, 64 octets; `hk_structures.yaml` SID 11 is 30 s, 28 octets (rate ×3.33) | Correct the manual to the configuration (recommended) or change the configuration |
| S6-DR-02 | 2 §2.3.2 | A CAN-A failure with CAN-B healthy satisfies the emergency rule `obdh.can_bus_status < 1`: the parameter reports the active bus only and no autonomous switchover exists, contrary to manual 04 §3.6. Confirmed by running the model (`ch02_bus_switchover_check.py`) | Autonomous switchover ahead of the rule and redefine the parameter (recommended); or rule action = bus switch; or document |
| S6-DR-03 | 3 §3.5.1 | EMERGENCY CPU load 55 % exceeds the assumed 50 % design target | Mode-specific 70 % target for this edition (recommended), with workload shedding as S7 design rule; or second core for FDIR |
| S6-DR-04 | 4 §4.1 | Heat-dissipation telemetry 0x031F ≈ 22 W at baseline (formula 12 W + 0.2 W/% + mode, clamp 5–35 W) vs 3 W board in `tcs.yaml`/`eps.yaml` | Rescale model to the 3 W board (recommended), remove, or document as training value |
| S6-DR-05 | 4 §4.4.4 | NUMBERS.md H4b (50 s / 30 s) double-counts the 10 s boot window; the auto-boot delay and the CRC window are one timer. Correct: 40 s / 20 s (simulator run confirms the 10 s outage) | Correct H4b; check O1 Ch 17 §17.8 |
| S6-DR-06 | 4 §4.4.5 | No actuator command timeout: a stale wheel torque reaches 0.5 °/s in 0.26 s (body-rate ceiling ≈ 57 °/s at wheel saturation), stale MTQ in 6.5 s; the watchdog cannot be shorter than 6.2 s | Command timeout in wheel and MTQ drivers plus boot-loader zeroing (recommended); S4 owns the interface |
| S6-DR-07 | 4 §4.4.5 | Watchdog held in SAFE and EMERGENCY (`obdh_basic.py`; manual 04 §3 for EMERGENCY): a hang in safe mode is never reset | Keep armed in all application modes with a supervisory kick (recommended) |

Configuration inconsistencies I1 (drift), I2 (watchdog) and I3 (consecutive vs total resets) are used as the series baseline directs: 12 ppm, 30 s, and both mechanisms explained (Ch 4 §4.4.3; the simulator implements only the total-count rule).

## Extension change

E2 refined from device data: the GR712RC protects SDRAM with a 16-bit Reed–Solomon code (32 + 16 bits), not (39,32) Hamming (`EXTENSIONS_ch04.md`). NUMBERS.md H3b, H3d–H3f use 39 stored bits per word and should be recomputed by the Chapter 8 author.

## Plan deviations

- Chapter slugs chosen as above (PLAN.md gives titles only).
- Analysis scripts named `chNN_<topic>.py` as the task instruction asks, not `NN_<topic>.py` as PLAN.md lists.
- Figure F3.2: PLAN.md asked for throughput vs power from manufacturer pages; no verified source gives both for enough processors, so the figure plots board power against claimed TID from NASA SST-SOA Table 8-4 (`fig_S6_03_2_obc_power_tid.py`), data embedded in the script with the source.
- F1.2 data embedded in the script instead of `figures/data/ch01_functions.yaml` (no write access outside the named folders was needed).
- Word counts: Ch 1 above plan (7 263 vs 6 000); Ch 2 and Ch 3 below plan (6 394 vs 7 500; 6 247 vs 8 000); all inside the 5 000–9 000 band.
- Problems: 9, 10, 9, 9 (plan 6, 7, 8, 7).
- WE2.1 uses both the 2-yr active phase and the 3-yr design life (series baseline sizing case); the plan named 2 years.
- WE4.1 result is 40 s / 20 s, not the plan's 50 s / 30 s (S6-DR-05).
- §2.5 and Chapter 3 rely on NASA SST-SOA Table 8-4 for commercial processor data; no Arm document was verified, so Cortex-R lock-step is described generically without product figures.

## Style pass

Reread all four chapters against brief §6: removed reversal frames ("not A but B", "shown, not assumed", "does not show X; it shows Y"), announced counts without lists, the words "landscape" and "robust" (non-technical); em dashes now appear only in the chapter headings and figure captions the brief prescribes; `[ASSUMPTION]` tags in prose replaced by plain words.

## Not resolved

- The 50 % CPU design target, the reliability inputs (2 000 FIT, k, c) and the brown-out/hold-up values are assumptions awaiting the author's margin policy, D4's parts-count value and S3's bus transient specification.
- No dose–depth curve yet (E4 interim) for R-OBC-05.
- tools/obc-budget not built; WE3.1 and the CAN load should be rerun through it when it exists.
