# S7 — Changes

## 2026-12-01 — Research plan, first pass

Written: `PLAN.md` (16 chapters in five parts, five appendices, ≈120 000 words; outcomes, sections to ###,
EOSAT-1 worked examples with config inputs, figures with scripts, analysis scripts, problems, source keys,
interfaces with every other volume, eight open questions), `SOURCES.md` (67 references: 55 fetched or confirmed
from the ECSS list pages on 2026-12-01, 12 carried from earlier volumes' verified lists and marked for re-fetch;
two closed items as further reading only), `TOOLS.md` (simulator modules used; four proposed C2O tools:
`linkbudget-fsw`, `rtsched`, `hdlkit`, `fswlab`), `EOSAT1_EXTENSIONS.md` (E-1 to E-9), `analysis/00_baseline_check.py`
and its output `analysis/00_baseline_check.json`, `NUMBERS.md`.

Inputs read: `books/kit/DRAFTING_BRIEF.md`, `books/README.md`, O1 front and back matter, O1 Ch. 3, D1 Ch. 12 and 18,
`sim/configs/eosat1/` (subsystems/obdh.yaml, ttc.yaml, memory/memory_map.yaml, mcs/pus_services.yaml, telemetry/,
commands/, events/, monitoring/, obcp/, fdir/, rfsim.yaml, mission.yaml, simulation.yaml, manual/04_obdh.md,
08_fdir.md, 12_time_and_clocks.md), O1 NUMBER_LOG, simulator source (`ecss_packet.py`, `tm_builder.py`,
`service_dispatch.py`, `obdh_basic.py`, `smo_rfsim/ccsds/`), the three skills named in the brief and the SE and
aerospace reference files listed in the task.

Findings for the editor (not fixed here; this volume does not edit `sim/`):
- HK generation from `hk_structures.yaml` is 1755.4 bit/s (two independent routes agree); comments in
  `simulation.yaml` and `ttc.yaml` still state 1378.5 bit/s, 1588 bit/s channel and 9.9 % LOW duty (now 12.6 %).
- Watchdog timeout: 30 s in `obdh.yaml` (30 ticks at 1 Hz) vs 10 s in `manual/04_obdh.md` §2.2, §3.4.
- Clock drift: 12 ppm (≈1 s/day) in `obdh.yaml` vs "< 1 ms/day" in `manual/04_obdh.md` §8.1.
- SEU rate hard-coded in `obdh_basic.py` (12.96/day) is 5–52× above D1's LEO range for 256 MB.
- No telecommand selects application image B (needed for in-flight update; extension E-7).

Limits of this pass: the shared web-search budget ran out early in the session, so verification relied on direct
fetches of known URLs and on URLs already verified for O1, D1 and O2. Items not found are listed at the end of
`SOURCES.md`. No chapter has been drafted.

<!-- merged-review-2026-12-03 -->

---

# Chapter drafting passes (2026-12-01 to 2026-12-02)

Each chapter author logged the drafting pass, the inputs read, the scripts written and the findings raised. Provisional finding numbers are replaced by the final identifiers of Appendix F.

## Chapter 1

*Merged from `analysis/CHANGES_ch01.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft

Written: `chapters/01_role_and_requirements.md` (about 7 200 words); `analysis/ch01_budgets.py` and `ch01_budgets.json`;
`analysis/NUMBERS_ch01.md`; figures `fig_s7_01_1_context`, `fig_s7_01_2_layers`, `fig_s7_01_3_hk_per_sid` (scripts in
`figures/scripts/`, shared helper `_s7fig.py`).

Worked examples: 1.1 function allocation (15 services, each with one on-board owner); 1.2 resource budget (CPU 35/25/55 %
by mode; RAM 4.03 MiB of 256 MiB; flash 13.88 MiB of 2 GiB); 1.3 HK budget (1755.4 bit/s, 12.64 % of LOW, boot set 97.6 % of SAFE).

Design-review findings (provisional numbers; the last agent of the volume renumbers):
- **S7-DR-01** OBDH manual §5 (and §3.5) telemetry table (2048 / 102.4 / 5.12 bit/s, 0.1 Hz SAFE rate) disagrees with
  `hk_structures.yaml` (1755.4 bit/s; beacon SID 11, 29 octets / 30 s) and with the 1378.5 bit/s config comments; no
  configured SAFE-mode HK reduction exists although the full set is 202 % of the SAFE rung.
- **S7-DR-02** EMERGENCY mode adds +20 points of CPU load (`obdh_basic.py`): 61 % at +3σ, margin 39 %, fails the
  assumed E-9 PDR step (50 %); NOMINAL and SAFE pass.

Plan deviations: problem 6 of the plan (comparison with D1 Table 12.3.4) replaced by a margin problem (1.6), because this pass
did not verify D1's table; problems 1.7 (stored-command slot sizing) and 1.8 (boot-loader command set) added. Script name
`ch01_budgets.py` instead of reusing only `00_baseline_check.py`; H1 values are reused from the baseline JSON and re-derived.
RAM consumer sizes are assumptions (62 % of the RAM total); the conclusion (RAM is not a driver) holds with them doubled.

Sources: no new references added; every citation is a key already in SOURCES.md. Re-checked on 2026-12-01 by direct fetch: NPR-7150 Appendix D (class titles; Class C examples include 'CubeSat mission software; SmallSat mission software') and FPRIME-UM (standard Svc component list, including CCSDS TcDeframer/TmFramer, SpacePacketFramer, CfdpManager and SDLS components). No new EOSAT-1 extensions; assumptions are labelled in NUMBERS_chNN.md. Not edited: PLAN.md, SOURCES.md, NUMBERS.md, EOSAT1_EXTENSIONS.md (outside this pass's file list); sim/ untouched. Style pass: books/kit/style/ai_tells_scan.py over chapters 1-4 reports zero hits in categories A-I and K; the single J hit is the word 'robust' inside a deliberately vague example requirement (Problem 1.2c). Prose em dashes outside the mandated heading and caption formats: none.

## Chapter 2

*Merged from `analysis/CHANGES_ch02.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft

Written: `chapters/02_software_engineering.md` (about 5 900 words); `analysis/ch02_criticality.py` and JSON;
`analysis/NUMBERS_ch02.md`; figures `fig_s7_02_1_vmodel`, `fig_s7_02_2_class_map`, `fig_s7_02_3_cm`.

Worked examples: 2.1 criticality classification (16 components: 9 B, 6 C, 1 D; every safe-mode-chain component B; adds
AOCS control law and EPS load shed to the E-4 category B list, with reasons); 2.2 tailored review plan (four merged review
pairs, entry products per review); 2.3 reuse assessment of RTEMS and cFS against the ECSS-Q-HB-80-01A question groups.

Plan deviations: the plan listed no analysis script for Ch. 2; `ch02_criticality.py` was added so the counts drawn from
`fault_propagation.yaml`, OBCP 2 and `s19_rules.yaml` are scripted. E-4 is extended in the text (AOCS control law, EPS load
shed in category B); the editor should reflect this in EOSAT1_EXTENSIONS.md E-4 if accepted. The point that the absence of
memory partitioning pulls category C code to category B rules is raised as an open question for Ch. 4/14, not as a finding.
ECSS-Q-ST-80C coverage percentages per category are deliberately not stated (left to Ch. 15, which should quote them from
the standard after reading it).

Sources: no new references added; every citation is a key already in SOURCES.md. Re-checked on 2026-12-01 by direct fetch: NPR-7150 Appendix D (class titles; Class C examples include 'CubeSat mission software; SmallSat mission software') and FPRIME-UM (standard Svc component list, including CCSDS TcDeframer/TmFramer, SpacePacketFramer, CfdpManager and SDLS components). No new EOSAT-1 extensions; assumptions are labelled in NUMBERS_chNN.md. Not edited: PLAN.md, SOURCES.md, NUMBERS.md, EOSAT1_EXTENSIONS.md (outside this pass's file list); sim/ untouched. Style pass: books/kit/style/ai_tells_scan.py over chapters 1-4 reports zero hits in categories A-I and K; the single J hit is the word 'robust' inside a deliberately vague example requirement (Problem 1.2c). Prose em dashes outside the mandated heading and caption formats: none.

## Chapter 3

*Merged from `analysis/CHANGES_ch03.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft

Written: `chapters/03_real_time.md` (about 6 100 words); `analysis/ch03_rta.py` (RTA, hyperperiod simulation, limits,
watchdog analysis, problem numbers) and `analysis/ch03_inversion.py` (priority inversion simulation); JSON outputs;
`analysis/NUMBERS_ch03.md`; figures `fig_s7_03_1_llbound`, `fig_s7_03_2_gantt`, `fig_s7_03_3_inversion`.

Worked examples: 3.1 schedulability of E-3 (U = 0.29; R = 70/190/490 ms; simulation identical; breakdown factor 3.448, harmonic
set to U ≈ 1); 3.2 priority inversion (H response 34.0 ms without protocol, 9.0 ms with PIP or IPCP; closed-form check);
3.3 watchdog period check (worst kick interval 1.13 s; 25 missed kicks tolerated; 31.13 s blind interval; overload with
C_A = 460 ms misses RG-1 deadlines without tripping the watchdog).

Design-review finding (provisional number):
- **S7-DR-03** `obdh_basic.py` arms the watchdog only in mode 0 (NOMINAL): it is held in SAFE and EMERGENCY, so a hang in
  SAFE (the mode after every reboot and FDIR action) is never detected by the processor watchdog. Options: arm in all modes
  with a health-monitor kick; rely on the E-5 FPGA watchdog; hold only in EMERGENCY with a timeout; document as training.

Plan deviations: worked examples renumbered in order of appearance (plan WE3.3 inversion is now 3.2; plan WE3.2 watchdog is
now 3.3); figures renumbered likewise (bound is Fig 3.1, Gantt Fig 3.2). `tools/rtsched` does not exist (TOOL_MAP lists a
planned `fsw_kit`, T18); the chapter's own scripts provide the RTA and the event simulation. Liu–Layland bound derived for
n = 2 from first principles; general n stated with the limit derived. Pathfinder task timings are illustrative and labelled so.

Sources: no new references added; every citation is a key already in SOURCES.md. Re-checked on 2026-12-01 by direct fetch: NPR-7150 Appendix D (class titles; Class C examples include 'CubeSat mission software; SmallSat mission software') and FPRIME-UM (standard Svc component list, including CCSDS TcDeframer/TmFramer, SpacePacketFramer, CfdpManager and SDLS components). No new EOSAT-1 extensions; assumptions are labelled in NUMBERS_chNN.md. Not edited: PLAN.md, SOURCES.md, NUMBERS.md, EOSAT1_EXTENSIONS.md (outside this pass's file list); sim/ untouched. Style pass: books/kit/style/ai_tells_scan.py over chapters 1-4 reports zero hits in categories A-I and K; the single J hit is the word 'robust' inside a deliberately vague example requirement (Problem 1.2c). Prose em dashes outside the mandated heading and caption formats: none.

## Chapter 4

*Merged from `analysis/CHANGES_ch04.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft

Written: `chapters/04_os_frameworks.md` (about 6 100 words); `analysis/ch04_platform_trade.py`, `ch04_service_map.py`,
`ch04_boot_timeline.py` (the last runs the simulator engine and the OBDH model as its check); JSON outputs;
`analysis/NUMBERS_ch04.md`; figures `fig_s7_04_1_trade`, `fig_s7_04_2_cfs`, `fig_s7_04_3_fprime`, `fig_s7_04_4_boot`.

Worked examples: 4.1 platform trade (RTEMS 4.25 vs FreeRTOS 3.55; robust to ± 20 % weights; 74.4 % of Dirichlet draws);
4.2 PUS service mapping (cFS 8 full / 5 partial / 2 gaps, F Prime 6 / 5 / 4; neither provides S1); 4.3 boot timeline
(single watchdog reset 41.13 s; lockout at 111.13 s by the manual; engine worst case 4768 s in the boot loader).

Design-review finding (provisional number):
- **S7-DR-04** Three different post-reset behaviours: manual (auto-boot after 10 s, lockout after three consecutive
  watchdog resets); OBDH model (auto-boot always, no consecutive-reset counter: endless 40 s cycle, 141.7 resets per orbit
  under a persistent 30 s hang; 28 resets in 300 s in the injection test); full engine (any reboot reverts to
  BOOTLOADER_OPS and cancels the pending boot: waits for ground, up to 79.3 min + 10 s with no AOCS). Recommended: auto-boot
  with a non-volatile consecutive-reset counter for watchdog/exception resets, ground-only for commanded reboots.

Plan deviations: worked examples and figures renumbered in order of appearance (trade study first, in §4.1); script names
`ch04_*` replace `04_boot_timeline.py`; the plan's check "simulator run of test_obc_startup_bootloader.py scenario" is
replaced by a direct engine run (the test file is cited for the S19 boot-loader guard). Problem 4.5 proposes that MEM_LOAD
and MEM_CHECK be accepted in the boot loader (restricted to image regions) to make E-7's double-CRC-failure case
recoverable; this belongs with E-7 / Ch. 11.

Sources: no new references added; every citation is a key already in SOURCES.md. Re-checked on 2026-12-01 by direct fetch: NPR-7150 Appendix D (class titles; Class C examples include 'CubeSat mission software; SmallSat mission software') and FPRIME-UM (standard Svc component list, including CCSDS TcDeframer/TmFramer, SpacePacketFramer, CfdpManager and SDLS components). No new EOSAT-1 extensions; assumptions are labelled in NUMBERS_chNN.md. Not edited: PLAN.md, SOURCES.md, NUMBERS.md, EOSAT1_EXTENSIONS.md (outside this pass's file list); sim/ untouched. Style pass: books/kit/style/ai_tells_scan.py over chapters 1-4 reports zero hits in categories A-I and K; the single J hit is the word 'robust' inside a deliberately vague example requirement (Problem 1.2c). Prose em dashes outside the mandated heading and caption formats: none.

## Chapter 5

*Merged from `analysis/CHANGES_ch05.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft

Written: `chapters/05_space_link.md` (about 7731 words); `analysis/ch05_link_overheads.py` and its JSON;
`analysis/NUMBERS_ch05.md`; `analysis/EXTENSIONS_ch05.md` (E-10 TC link parameters, E-11 CLCW in every
frame); figures `fig_s7_05_1_nesting`, `fig_s7_05_2_farm`, `fig_s7_05_3_duty` (scripts in figures/scripts/).

Worked examples: WE5.1 TC[17,1] to a 34-octet CLTU by hand (packet identical to the simulator's; BCH checked by
polynomial division; simulator parity octets differ); WE5.2 HK channel budget 2021.8 / 2028.1 / 2035.5 bit/s
(baseline / +ASM / +ASM+OCF), LOW duty 12.72 %; WE5.3 boot set at SAFE 98.3 %, capacity 862.4 bit/s.
Additional: FOP window K_min 18 / 3 / 2 by rung; largest MEM_LOAD in one frame 1001 octets.

Design-review findings (provisional numbers; last agent renumbers):
- **S7-DR-05** Simulator BCH: parity not complemented, filler bit not zero (same finding as Ch. 13 WE13.1; merge).
- **S7-DR-06** No TC transfer-frame layer in the simulator (CLTU wraps the bare packet): no FARM-1, CLCW, SCID or VC check.
- **S7-DR-07** TM first-header-pointer special values 0x7FE/0x7FF exchanged; frame tails filled with 0xFE instead of an idle packet.
- **S7-DR-08** Master channel frame count kept per virtual channel (one TMFrameBuilder per VC).
- **S7-DR-09** Simulator paces real-time TM on packet octets (frame/RS/ASM factor 1.1554 omitted); NUMBERS H1c omits
  the ASM (+0.31 %); the H1b check note "any further SID does not [fit SAFE]" is too strict: SID 3 (6.7 bit/s) fits.

Notes for NUMBERS.md (not edited, outside this pass): H1c/H1d/H1e exclude the 4-octet ASM (with it 2028.1 bit/s, LOW
12.68 %, SAFE 202.81 %); H2 inputs quote 2.3083 packets/s where the sum of 1/interval is 2.3000 (the JSON is right).

Plan deviations: script named `ch05_link_overheads.py` (plan: `05_link_overheads.py`); `tools/linkbudget-fsw` does
not exist (TOOL_MAP T18 `fsw_kit` not built), so the volume's own script is used. The plan's WE5.1 check "simulator
build_tc_packet and tc_cltu.py produce the same octets" holds for the packet only; the CLTU differs (S7-DR-05, -52).
Problem 5.5 (APID plan) uses a plan invented for the problem because `mission.yaml` has no `hk_apids` key.
Style: books/kit/style/ai_tells_scan.py zero hits in A–K after the pass; no prose em dashes.

## Chapter 6

*Merged from `analysis/CHANGES_ch06.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft

Written: `chapters/06_pus_core.md` (about 6595 words); `analysis/ch06_pus_core.py` (flies the simulator engine) and its
JSON; `analysis/NUMBERS_ch06.md`; figures `fig_s7_06_1_s1`, `fig_s7_06_2_sid2`, `fig_s7_06_3_db`.

Worked examples: WE6.1 acceptance pipeline (TTC_SET_DATA_RATE HIGH with antenna stowed → TM[1,1], [1,3], [1,8] code
0x0007 with notice, event 0x030B; plus a corrupted-CRC and a foreign-APID TC, both executed); WE6.2 SID 2 re-pack
153 → 134 octets, 38.0 bit/s (2.16 % of HK), and the S12-limit vs HK-range check; WE6.3 database consistency (220 = 220
commands; all 458 parameters in XTCE; HK containers missing for SIDs 7, 8, 9, 11).

Design-review findings (provisional):
- **S7-DR-10** TC acceptance checks neither the packet CRC nor the destination APID (demonstrated by engine run).
- **S7-DR-11** Secondary-header octet 0: TC 0x20, TM 0x10 (TMBuilder) and 0x12 (SecondaryHeader); against PUS-C the TM value reads as version 1; decoder reads version from the low nibble.
- **S7-DR-12** S1 request identifier: 32-bit (APID≪14)|seq in TM[1,1/2/7/8], 16-bit sequence count in TM[1,3/4/5].
- **S7-DR-13** Gyro-bias S12 limits ±0.5 deg/s outside the SID 2 representable range ±0.32767 deg/s.
- **S7-DR-14** XTCE has no containers for HK SIDs 7, 8, 9, 11 (including the beacon).

Plan deviations: script `ch06_pus_core.py` (plan: `06_hk_packing.py`) covers all three worked examples. WE6.2's plan
check "saturation behaviour for the 0x0217 example" is left to Ch. 14 (`ch14_saturation.py`), which owns field ranges;
Ch. 6 adds the S12-limit range check instead. Sources: no new references.

## Chapter 7

*Merged from `analysis/CHANGES_ch07.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft

Written: `chapters/07_time.md` (about 5714 words); `analysis/ch07_clock_budget.py` (uses the simulator's CucTime and
TCScheduler as second routes) and its JSON; `analysis/NUMBERS_ch07.md`; `analysis/SOURCES_ch07.md` (IERS-LS, verified
by download 2026-12-01); figures `fig_s7_07_1_cuc`, `fig_s7_07_2_offset`, `fig_s7_07_3_s11`.

Worked examples: WE7.1 drift budget (1.037 / 2.074 / 43.2 s/day; 23.1 h / 11.57 h to 1 s); WE7.2 CUC (15.259 µs,
roll-over 2136-02-07, P-field 0x2E, encoded instant checked against CucTime); WE7.3 missed NOM-008, 6.22 s early (6.0 s
by TCScheduler route). Also: correlation budget, leap seconds, clock-step behaviour of S11.

Design-review findings (provisional):
- **S7-DR-15** S11: whole-second tags; capacity 256 not enforced (300 of 300 accepted); due activities released in insertion order; no time-shift or expiry.
- **S7-DR-16** Autonomous GPS re-acquisition steps the clock with no AOCS 5 s guard and no event threshold; the guard's event reuses 0x020F (catalogued AOCS_MODE_RESTORED, INFO). The time manual §7 also names 0x020F for the forced SAFE_BOOT.
- **S7-DR-17** Wire epoch labelled J2000 is 12:00 UTC, 64.184 s after J2000.0 (TT); CUC arithmetic ignores the 5 leap seconds since the epoch; time scale undeclared.
- **S7-DR-18** Reboot resets the clock to the epoch; the S11 schedule survives the reboot and fires overdue activities in one burst at the next set.

Plan deviations: script `ch07_clock_budget.py` (plan: `07_clock_budget.py`); WE7.3's plan check "sign convention of O1
Ch. 3 §3.6.4" is met through the time manual §10 and O1 Ch. 3; the WE numbering follows the plan.

## Chapter 8

*Merged from `analysis/CHANGES_ch08.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft

Written: `chapters/08_autonomy.md` (about 5994 words); `analysis/ch08_autonomy.py` (flies the simulator engine for
WE8.1 and WE8.2) and its JSON; `analysis/NUMBERS_ch08.md`; figures `fig_s7_08_1_chain`, `fig_s7_08_2_rulegraph`,
`fig_s7_08_3_obcp`.

Worked examples: WE8.1 battery-critical chain (rules 1001, 1002, 1003, 8006 fire in the cycle that first sees SoC < 10 %;
latency 0 cycles); WE8.2 OBCP 4 timing (1349 s; arm 10 s after set-burn, 88 s disarm margin) and engine runs showing
refused steps do not raise OBCP_STEP_FAILED; WE8.3 rule graph (edges 3003→8005, 5004→8005; no cycle; two rules bound
to multi-monitor parameters). Also the repetition-number false-alarm formula and table.

Design-review findings (provisional):
- **S7-DR-19** OBCP step outcome after the acceptance pre-check is not returned to the interpreter; refused steps
  neither fail nor abort the procedure, which reports COMPLETED. The comments of obcp/02 and obcp/04 claim the opposite.
- **S7-DR-20** S19 parameter triggers bind to a parameter (event 0x9000|param), not to a monitoring definition: 3001
  fires on the FPA warning at 14 °C; 8002 aborts a burn on any of three tank-pressure monitors, either side.
- **S7-DR-21** S19 actions bypass acceptance and S1 reporting and run synchronously without a depth bound; rules
  sharing a trigger run in file order.
Minor (in text, not numbered): duplicate battery under/over-temperature monitors on 0x0102 both trip below −5 °C;
momentum-envelope monitor low limit −1 on a non-negative quantity.

Plan deviations: one script `ch08_autonomy.py` replaces `08_obcp_timing.py` and `08_rule_graph.py`. The rule graph's
action→event table is from reading the simulator source (listed in the script), not generated. WE8.2's plan check
"interlock behaviour if bed cold" became an engine run of the shipped OBCP 4, in which PROP_ARM was refused for the
AOCS-mode interlock (0x0B04); the conclusion (procedure continues and reports success) holds for any interlock.

## Chapter 9

*Merged from `analysis/CHANGES_ch09.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft (agent S7c)

Written: `chapters/09_fdir.md` (about 8 700 words); `analysis/ch09_fdir_latency.py` (+ json), `NUMBERS_ch09.md`;
figures `fig_s7_09_1_hierarchy`, `fig_s7_09_2_safe`, `fig_s7_09_3_latency` (scripts in `figures/scripts/`).
Depends on `analysis/ch10_contacts.py` (ground-loop gaps). Inputs read: subsystems/fdir.yaml, obdh.yaml,
monitoring/s12_definitions.yaml, s19_rules.yaml, obcp/02_safe_mode_entry.yaml, fdir/fault_propagation.yaml,
fdir/procedures/safe_mode_entry.yaml, manual/04_obdh.md, manual/08_fdir.md; simulator engine.py
(_tick_fdir, _tick_fdir_advanced, boot-loader gate), obcp.py, models/obdh_basic.py.

Plan deviations: WE9.1 also computes the ground-loop alternative because OBCP 2 cannot be started on board;
WE9.2 compares the documented three-reset rule with the model's behaviour; WE9.3 uses the configuration's comment
history as SFMECA field evidence. Section 9.8 (watchdog recovery) added to hold WE9.2 and two findings.

Design-review findings (provisional numbers; last agent renumbers):
- **S7-DR-22** No single on-board path executes the manual's eight-step safe-mode sequence: four partial
  implementations (threshold rules, phase-6-gated cascade procedure, OBCP 2, subsystem logic); no S19 rule can
  start OBCP 2 (actions are S8 function ids only). Options: one safe-mode function (recommended); S19 action as
  any TC incl. TC(18,3); document per trigger.
- **S7-DR-04** The three-consecutive-watchdog-reset rule (OBDH-02) is not implemented in `obdh_basic.py`; the
  model auto-boots after every reset; the only backstop is `reboot_count > 4 -> spacecraft_emergency`, counting
  all reboots. Documented lock-up 110 s vs model's fifth reboot at 190 s, continuing. Options: implement in FPGA
  watchdog with E-7 fallback (recommended); correct manual.
- **S7-DR-03** The software watchdog is held (timer zeroed) in SAFE as well as EMERGENCY in the model; manual says
  only EMERGENCY holds it. Options: keep armed in all application modes (recommended); rely on FPGA watchdog.

Notes for the editor: fdir.yaml holds 17 threshold rules (not 18). The S19 census is a keyword search of comments
and is labelled as such in the text.

## Chapter 10

*Merged from `analysis/CHANGES_ch10.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft (agent S7c)

Written: `chapters/10_storage_memory.md` (about 7 100 words); `analysis/ch10_contacts.py`, `ch10_store_fill.py`,
`ch10_edac_scrub.py` (+ json), `NUMBERS_ch10.md`; figures `fig_s7_10_1_memmap`, `fig_s7_10_2_storefill`,
`fig_s7_10_3_scrub`.

Plan deviations: worked examples renumbered in text order (10.1 store endurance, 10.2 S13 transfer [new],
10.3 gain patch, 10.4 EDAC). Contact windows computed with the simulator's propagator (read-only library use, as
`sim/tools/pass_gap_analysis.py`); O1 statistics reproduced. A second gap convention (merged coverage) is
reported beside O1's.

Corrections to volume files (for the editor, not edited here):
- NUMBERS.md H2 gives the HK packet rate as 2.3083 packet/s; the sum over the 11 SIDs is exactly 2.3000. The
  endurance (2.17 h, 1.38 orbits) is unchanged.
- The packet fraction including the 4-octet ASM is 1107/1279 = 0.8655; H1c's (1107/1115)(223/255) = 0.8682 omits
  it (0.31 %). No conclusion changes.
- `ttc.yaml` comments (0.82 orbits played per 514 s pass) predate the HK growth; with 1755.4 bit/s and the 570 s
  longest pass, a LOW dump plays back 0.62 orbits.

Design-review findings (provisional):
- **S7-DR-23** HK store (18 000 packets, 2.17 h at all SIDs) cannot bridge the longest Iqaluit + Troll gap
  (2.44 h, 20 240 packets); 4.727 h of HK overwritten in 48 h in simulation. Options: 25 300 packets (fits the
  existing 4 MiB partition, recommended); reduce stored set during commissioning; add a station.
- **S7-DR-24** Ground-driven S13 with one TC per 1024-octet block: 994.6 s stop-and-wait (2.56 mean passes),
  344.1 s pipelined, 309.1 s if streamed on board. Options: pipeline on ground; on-board-driven block-range mode
  (recommended); CFDP.
- **S7-DR-25** S6 limits declared twice and inconsistent: `memory_map.yaml` max_dump_bytes 1024 vs
  `pus_services.yaml` s6.max_dump_bytes 4096; max_check_bytes 1 MiB cannot be expressed in TC(6,9)'s uint16
  length. Options: single declaration + consistency test (recommended); 32-bit length fields.

Assumptions: SEC-DED (72,64) layout; target 1e-3 uncorrectable words per mission; 10 cycles per scrubbed word.

## Chapter 11

*Merged from `analysis/CHANGES_ch11.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft (agent S7c)

Written: `chapters/11_maintenance.md` (about 6 100 words); `analysis/ch11_patch_uplink.py` (+ json),
`NUMBERS_ch11.md`, `EXTENSIONS_ch11.md`; figures `fig_s7_11_1_chain`, `fig_s7_11_2_images`,
`fig_s7_11_3_segment` (figure numbers 11.2/11.3 swapped relative to the plan to follow text order).

Plan deviations: worked examples renumbered in text order (11.1 ops-card skeleton, 11.2 full image at line rate
= H4, 11.3 realistic upload with real passes). H4c reproduced (1282.0 s); the 514 s maximum pass of the
`ttc.yaml` comment is replaced by the propagator's 570 s (O1 NUMBER_LOG 9.5 min), as NUMBERS.md asked.
Stop-and-wait discipline added because EOSAT-1's TM frames carry no CLCW (no COP-1 streaming without an OCF).
The simulator's encode_cltu and build_tc_packet confirm the 626/528-octet figures.

Design-review findings (provisional):
- **S7-DR-26** The only on-board image integrity check is MEM_CHECK's CRC-16 over at most 65 535 octets
  (16 requests for an image, 1.53e-5 miss probability per slice); boot-loader CRC algorithm unspecified.
  Options: E-7 CRC-32 at boot plus a CRC-32 check subtype (recommended).
- **S7-DR-27** The boot loader's command subset (manual §3.2; engine boot-loader gate) contains no S6, yet the
  manual's crash-recovery workflow (§3.4) and the memory_map comment assume uploads in the boot loader. With two
  bad images the spacecraft cannot be recovered by upload. Options: admit S6 load/dump/check for app_a/app_b/config
  in the boot loader, with an arm step (recommended); document the limitation.

Open question Q4 of the plan (OBC_SELECT_IMAGE): written as [EXTENSION] per E-7, with details in EXTENSIONS_ch11.md.

## Chapter 12

*Merged from `analysis/CHANGES_ch12.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft (agent S7c)

Written: `chapters/12_fpga_hdl.md` (about 8 500 words); `analysis/ch12_encoder_timing.py`,
`ch12_reference_check.py` (+ json, `ch12_vhdl_listings.json` holding the exact listings), `NUMBERS_ch12.md`,
`EXTENSIONS_ch12.md`; figures `fig_s7_12_1_fpga`, `fig_s7_12_2_cdc`, `fig_s7_12_3_rs`, `fig_s7_12_4_wdfsm`
(CDC and RS figure numbers swapped relative to the plan to follow text order).

Verification run: every listing (CRC-16 VHDL and Verilog, short randomiser VHDL, watchdog VHDL with test benches)
compiled and simulated by the script with GHDL 4.1.0 and Icarus Verilog 12.0; all checks pass. CCSDS 131.0-B-5
(§4.3 RS, §9 ASM, §10.4 randomisers incl. printed first 40 bits) and CCSDS 231.0-B-4 (§3 BCH complemented parity
and zero filler, §5 start/tail sequences) were re-fetched on 2026-12-01 to confirm the definitions used; no new
references added.

Plan deviations: worked examples renumbered in text order (12.1 CRC-16, 12.2 RS resources, 12.3 encoder timing).
A watchdog VHDL listing and a TC-decoder register map (Table 12.1) were added. Verilog twin given for the CRC only.

Design-review finding (provisional):
- **S7-DR-05** Three of the simulator's link-layer models do not follow CCSDS: the randomiser sequence differs
  from the standard from the second octet (FF 5A EA ... vs FF 48 0E ...); the BCH encoder omits the parity
  complement and does not hold the filler bit at 0 (0 of 1000 codeblocks agree); the RS codec uses reedsolo's
  default field 0x11D and roots, no dual basis (codewords fail the CCSDS roots). CRC-16 is correct. The models
  cannot be golden references for `tools/hdlkit` (TOOLS.md assumption). Chapter 13 found the BCH part
  independently; the two chapters should share one register entry. Options: correct models + standard-property
  tests (recommended); document as training approximation; selectable coding.

Notes for the editor: Chapter 13 quotes 40 flip-flops for the watchdog; Listing 12.4 has 51 (binary state).
The series should decide whether EOSAT-1 flies the short or the long CCSDS randomiser (EXTENSIONS_ch12.md E-1b).

## Chapter 13

*Merged from `analysis/CHANGES_ch13.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft (agent S7d, last agent of the volume)

Written: `chapters/13_hdl_verification.md`; `analysis/ch13_bch_golden.py` with `ch13_bch_enc.vhd` (bit-serial BCH
encoder, VHDL-2008), `ch13_tb_bch.vhd` (self-checking testbench) and `ch13_bch_vectors.txt`; `ch13_coverage.py`,
`ch13_wd_formal.py`, `ch13_tmr_reliability.py`, `ch13_problems.py` (+ json); `NUMBERS_ch13.md`, `EXTENSIONS_ch13.md`;
figures `fig_s7_13_1_cocotb`, `fig_s7_13_2_coverage`, `fig_s7_13_3_tmr` (scripts use the shared `_s7fig.py`).

Worked examples: WE13.1 BCH encoder/decoder against a CCSDS 231.0-B-4 reference and against the simulator model
(VHDL 1 000/1 000 pass under GHDL 4.1.0; 12 600/12 600 single errors corrected; 390 600/390 600 double errors detected;
simulator encoder differs on 10 006/10 006 blocks, its corrector turns 241/500 standard blocks into wrong data);
WE13.2 watchdog reset property, plain k-induction depth T+1 (ge) / T+2 (eq), 1 with the invariant cnt = mon;
WE13.3 TMR benefit at the E-6 rate: 1.02e-3 expected upsets in 2 000 user flip-flops over 3 years; selective TMR on the
51 watchdog flip-flops.

Design-review finding: BCH non-conformance, merged with Ch. 5 S7-DR-51 and Ch. 12 S7-DR-38 as final **S7-DR-05**.

Plan deviations: cocotb and SymbiYosys are not installed on the build machine. WE13.1 uses a VHDL self-checking
testbench run with GHDL (the cocotb test is shown as a listing); WE13.2 performs the bounded check and k-induction by
explicit-state enumeration in Python, with the SymbiYosys property shown as a listing. Fig 13.2 is drawn from the
Python model's coverage run (no `hdlkit` exists). Watchdog flip-flop count changed from 40 to 51 after reading Ch. 12
Listing 12.4 (editor's note in CHANGES_ch12.md).

Sources: no new references. Checked by direct fetch on 2026-12-01: CCSDS 231.0-B-4 §3.2.2, §3.2.3, §3.3.1–3.3.2,
§3.4, §5.2.2.2, §5.2.4.1 (complemented parity, filler bit zero, fill pattern, start and tail sequences).
Style: `books/kit/style/ai_tells_scan.py` zero hits A–K; no prose em dashes outside headings and captions.

## Chapter 14

*Merged from `analysis/CHANGES_ch14.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft (agent S7d)

Written: `chapters/14_fault_tolerance.md`; `analysis/ch14_saturation.py` (calls the simulator's TMBuilder),
`ch14_gps_plausibility.py`, `ch14_p10_review.py` (ast parse of service_dispatch.py), `ch14_problems.py` (+ json);
`NUMBERS_ch14.md`; figures `fig_s7_14_1_chain`, `fig_s7_14_2_rb`, `fig_s7_14_3_cases`.

Design-review findings (final numbers):
- **S7-DR-28** Non-finite values are packed as zero in every integer HK field (NaN/inf attitude error reads 0.00 deg).
- **S7-DR-29** Fixed 5 s GPS-step threshold for forcing AOCS SAFE_BOOT misclassifies legitimate steps after a long
  holdover (2.41 days at +3 sigma) and passes implausible smaller ones. Complements S7-DR-16 (Ch. 7 S7-DR-72).
- **S7-DR-30** An exception in any service handler is reported as TM[1,7] completion (broad handler in
  `_dispatch_inner`, engine `_dispatch_tc`).
Minor review observations in Table 14.3 (not numbered): dual wire format in `_decode_mem_request`; three CRC-16
implementations; overlapping failure-code vocabularies (FAILURE_CODES vs MEMORY_FAILURE_CODES).

Plan deviations: WE14.1–14.3 as planned, with WE14.2 extended to a classification (hold and persistence) instead of a
reject-only check. Problem 14.4 recast as a generic conversion exercise because the open Ariane 501 source (press
release) does not describe the conversion; nothing is drawn from the scanned full report. Ariane, Schiaparelli facts
re-fetched from the ESA pages on 2026-12-01.

Sources: no new references. Style scan zero hits A–K.

## Chapter 15

*Merged from `analysis/CHANGES_ch15.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft (agent S7d)

Written: `chapters/15_vv.md`; `analysis/ch15_coverage_example.py`, `ch15_test_inventory.py`, `ch15_problems.py`
(+ json); `NUMBERS_ch15.md`; figures `fig_s7_15_1_levels`, `fig_s7_15_2_cov`, `fig_s7_15_3_sil`.

Worked examples: WE15.1 minimal unique-cause MC/DC set for the S12 decision with coupled limit conditions: 6 tests
(= n + 1); WE15.2 test pyramid of `sim/tests/`: 358 files, 5 355 test functions, 82.1 % unit, 10.6 % content,
4.2 % integration, 3.1 % acceptance (files); WE15.3 SIL acceptance test with F Prime through `fswlab`, specified with
pass criteria, **not executed** (fswlab not built).

Coverage policy (Table 15.3) is the volume's own policy on the Ch. 2 categories (B 9, C 6, D 1); it is not presented
as a quotation of ECSS-Q-ST-80C Rev.2, whose coverage table was not re-read in this pass.

Plan deviations: Figures 15.2 and 15.3 swapped to follow text order (`fig_s7_15_2_cov`, `fig_s7_15_3_sil`; plan names
were 15_2_sil and 15_3_cov). WE15.3 not run. No design-review finding.

Sources: no new references. Style scan zero hits A–K.

## Chapter 16

*Merged from `analysis/CHANGES_ch16.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

### 2026-12-01 — first draft (agent S7d)

Written: `chapters/16_security.md`; `analysis/ch16_sdls_overhead.py`, `ch16_threats.py`, `ch16_problems.py` (+ json);
`NUMBERS_ch16.md`, `EXTENSIONS_ch16.md`; figures `fig_s7_16_1_threats`, `fig_s7_16_2_sdls`.

Worked examples: WE16.1 threat model (CCSDS 350.1-G-3 catalogue, 8 TC paths, all mitigated); WE16.2 SDLS cost with
the EOSAT-1 profile (22 octets: SPI 2, SN 4, MAC 16): image upload 1 282.0 -> 1 331.2 s (+3.8 %), TC[17,1] CLTU 34 ->
58 octets, all frames within 1 024 octets; forgery 10^-34.8 per 570 s pass; WE16.3 boot-loader channel: 15 of 22
unauthenticated entries harmful.

Design-review finding: **S7-DR-31** (boot-loader channel), linked with S7-DR-27 (Ch. 11 S7-DR-39).

Plan deviations: pass length 570 s (propagator, as Ch. 11) instead of the 514 s `ttc.yaml` comment. Section 16.4.2
(where the check runs) added. The SDLS algorithm is left to CCSDS 352.0-B, which could not be verified (named, not cited).

Sources: no new references. CCSDS 355.0-B-2 (§2.3.2.3, §4.1.1–4.1.2, §5.2, §6, table 6-1) and CCSDS 350.1-G-3
(§3.2, §3.4, §4) re-fetched on 2026-12-01 for the field lengths, anti-replay rules and threat catalogue used.
F Prime SDLS component per FPRIME-UM (fetched by the Ch. 3 pass). Style scan zero hits A–K.

### 2026-12-01 — volume close-out (front matter, appendices, register)

Written: `chapters/00_front_matter.md`, `91_appendix_a_pus.md` (generated by `figures/scripts/gen_appendix_a.py`),
`92_appendix_b_ccsds.md`, `93_appendix_c_tools.md`, `94_appendix_d_glossary.md`, `95_appendix_e_labs.md`,
`96_appendix_f_findings.md` (new: register of design-review findings; plan deviation, the plan had appendices A–E),
`99_back_matter.md`.

Register: 31 findings, final IDs S7-DR-01 to S7-DR-31 (10 class 1, 12 class 2, 9 class 3). Merged duplicates:
Ch. 3 DR-03 + Ch. 9 DR-33 -> S7-DR-03; Ch. 4 DR-04 + Ch. 9 DR-32 -> S7-DR-04; Ch. 5 DR-51 + Ch. 12 DR-38 + Ch. 13 ->
S7-DR-05. **For the editor:** chapters 1–12 still carry provisional numbers in their text; Appendix F Table F.2 gives
the mapping (01->01, 02->02, 03->03, 33->03, 04->04, 32->04, 51->05, 38->05, 52->06, 53->07, 54->08, 55->09, 61->10,
62->11, 63->12, 64->13, 65->14, 71->15, 72->16, 73->17, 74->18, 81->19, 82->20, 83->21, 31->22, 34->23, 35->24,
36->25, 37->26, 39->27). Renumber in one pass (provisional 31–39 collide with final numbers, so map via a temporary
token). Chapters 13–16 already use final numbers.

Notes for the editor (not edited, outside this pass's file list): PLAN.md figure names for Ch. 15 (swapped);
PLAN.md appendix list (F added); `tools/TOOL_MAP.md` T18 `fsw_kit` covers the planned `linkbudget-fsw`, `rtsched`,
`fswlab`, and T17 `fpga_flow` (S6) the flow part of `hdlkit` — TOOLS.md should be aligned. Headings vary between
"Learning objectives" (Ch. 1, 2, 13–16, as O1) and "Learning outcomes" (Ch. 5, 9).

---

## 2026-12-03 — Integrating review

Independent review and integration (see `REVIEW.md`). All 83 scripts rerun from a clean shell (all pass, outputs
unchanged); three scripts moved their scratch files from `/tmp` into the volume. Pass length unified at 570 s
(Ch. 1, 4; NUMBERS H4c), H2 packet rate and H1b/H1c notes corrected. 26 figure/table first references added and
reference order fixed in Ch. 1 and 5. Final finding identifiers applied in Ch. 5–12; register evidence updated.
Per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES files merged into the volume files; PLAN.md gains an
"As written" section. Eleven R-status sources confirmed (4 fetched, 7 by search); CCSDS-660 replaced by OMG XTCE 1.2.
House-style hits rewritten (11 announced counts, 5 reversal frames, 1 summary closer, 1 US spelling). 17 answers or
answer outlines added to problems in Ch. 9–16; headings harmonised.

## 2026-12-04 — Iodine propulsion baseline (revision pass)

EOSAT-1's propulsion moved to an NPT30-I2-class iodine gridded-ion thruster (`docs/compliance/EOSAT1_IODINE_BASELINE.md`);
the simulator's catalogues, monitoring tables and OBCP 4 changed with it (commits 5cc6af0 to 19a658b).

- **Scripts.** `ch06_pus_core.py` rerun: 459 parameters (472 in XTCE), 38 S12 definitions, 156 events, 51 failure codes
  (0x0B01–0x0B14; new 0x0B14 thrust-mode refusal; 0x0B01–0x0B03, 0x0B08, 0x0B09, 0x0B0C, 0x0B0E, 0x0B12 re-texted).
  `ch08_autonomy.py`: OBCP 4 steps located by function id (the iodine procedure has nine steps); the arc duration is
  computed from `prop.yaml` (60 s ignition + 1207 s firing) instead of the former "32 s" comment; the engine run lasts
  the procedure's 2309 s plus 40 cycles. Rerun: ARM refused 0x0B04 and EXECUTE refused 0x0B11 as before, procedure
  COMPLETED, no OBCP_STEP_FAILED (S7-DR-19 unchanged). `figures/scripts/gen_appendix_a.py` rerun (Appendix A: Table
  A.15 functions 113–115, Table A.16 codes, events 0x0805–0x080E, 156 events); "serialised" kept in UK spelling.
- **Numbers that moved.** S12 definitions 41 → 38, repetition-1 39 → 36, delta checks 1 → 0; events 155 → 156;
  failure codes 50 → 51; parameters 458 → 459; OBCP 4 total 1349 → 2309 s, execute→disarm 120 → 1320 s, disarm margin
  88 → 53 s, arc Δv 0.85 → 0.078 m/s; rule 8002 now bound to 0x0B04 with two monitors (105 / 110 °C).
- **Chapters.** Ch 6 (Table 6.1 S12 row, failure codes, XTCE count); Ch 8 (S12 count and the removed delta check,
  repetition, WE8.2 inputs, results and checks, rule 8002, S7-DR-19 clean-up, interlock runs, Table 8.4, summary,
  answers 8.4 and 8.6); Ch 9 (S12 row; problem and answer 9.1(b) on the reservoir thermistor); Ch 11 (problem and
  answer 11.6 on the 840 s warm-up wait); Appendix A regenerated.
- **Findings.** S7-DR-19 stands, and the iodine procedure makes its clean-up steps matter more: a hot reservoir left on
  after a refused arc keeps losing iodine. S7-DR-20 restated: the tank-pressure case (abort on a rate excursion its
  description did not name) went with the module; rule 8002 now fires on the 105 °C reservoir warning, which its
  description covers; 3001 remains the live case.
- Figures 6.3 (database counts) and 8.2 (rule graph) redrawn on rerun. Draft PDF rebuilt 2026-12-04.

## 2026-12-15 — GenCube review pass (findings file 15c, rulings of 15 December)

Applied the S7 rows of `15c_books_S5_S6_S7_S8.md` under the change brief of 15 December 2026. No file under `sim/`
was changed, and the PDF was not rebuilt.

- **Legal notice (S7-12, ruling 2).** `chapters/00_front_matter.md`: series notice under `# Notice`, between the
  `legal-notice:v1` markers. Ch. 16 §16.6 points to it and adds the amateur-satellite rule on encoded signals
  (telecommand authentication in clear telemetry is compatible; marked to be confirmed).
- **Wet mass (S7-13, ruling 6).** Front matter 12.40 kg to 12.378 kg (`prop.yaml`: 12.0 kg dry allocation + 0.378 kg).
- **Housekeeping rate (ruling 6).** `hk_structures.yaml` now packs SID 9 (PROP) in 63 octets (59 on 1 December), so
  H1a is 1759.4 bit/s (was 1755.4), parameters alone 1409.8, channel 2026.4 / 2032.8 / 2040.1 bit/s (frame + RS /
  + ASM / + OCF), LOW duty 12.67 / 12.70 / 12.75 %, SAFE 202.6 %, SID 1 share 47.7 %, manual NOMINAL figure 16.4 %
  higher, P1.3 2677.4 / 3083.7 bit/s and 19.27 %; octet rate 219.93, net playback 1511.1 and 13 628.4 octet/s, HIGH
  drain ratio 62.0, byte-limited endurance 5.30 h, LEOP overwrite 4.733 h, mean packet 95.6 octets, P10.2 1139 s.
  Unchanged at printed precision: boot set 847.7 bit/s, store endurance 2.17 h, LOW drain ratio 6.9, header share
  19.9 %. Parameter count 459 and RAM total 4 227 984 octets (Ch. 1); event types 156 (Ch. 1 and Ch. 6, which the
  4 December pass had left at 155). Text changed in the front matter, Ch. 1, 5, 6, 10, Appendices C and F, and
  `EOSAT1_EXTENSIONS.md` E-11; `NUMBERS.md` and `analysis/NUMBERS_ch01/05/10.md` updated with a dated note.
- **Scripts rerun (all exit 0).** `00_baseline_check.py`, `ch01_budgets.py`, `ch05_link_overheads.py`,
  `ch10_store_fill.py` (its H1a assertion updated to 1759.4); figures 1.3, 5.1, 5.3 and 10.2 redrawn. The other
  analysis outputs were left at their 1 December state.
- **CANopen (S7-10).** §4.4.2 now says where S6's CANopen layer (S6 extension E6) lands in the software: OBC as
  master, PDO tables generated from the database, SDO under service 2; recorded in `EOSAT1_EXTENSIONS.md`. The
  configuration names no higher-layer protocol. Marker: whether ECSS-E-ST-50-15C requires or offers the layer.
- **CANopen withdrawn from the baseline (owner decision, 15 December, second pass).** The item above is
  superseded. §4.4.2 now says that EOSAT-1's baseline has no higher-layer protocol on its CAN buses, as S6 §6.2.3
  does, and keeps the master, PDO and SDO allocation as a paragraph headed "Optional extension: a CANopen layer
  (not part of the EOSAT-1 baseline)". §4.6 (opening paragraph and the paragraph after Table 4.4), the Chapter 4
  summary, the further-reading line, the glossary entry and the Chapter 4 entry of `EOSAT1_EXTENSIONS.md` follow.
  Table 4.4's CANopen row is a survey result and stays.
- **Framework versions (S7-06, S7-07, S7-03, S7-04).** F Prime: v4 series, v4.4.2 on the releases page on
  12 November 2026; every component name of §4.2.3 and Table 4.2 checked against a clone at the commit of
  14 December 2026. cFS: v7.0.1 kept as the last full release, v7.0.2rc1 noted. Zephyr 4.5.0 and F Prime's Zephyr
  ports; new §4.1.4 on target tiers; §4.2.4 gains libcsp, NOS3, FSFW/EIVE, SUCHAI and the status of KubOS.
- **XTCE (S7-08).** "CCSDS 660.0-B-2" removed from §6.7; the generator's schema (1.2) and the current OMG version
  (1.3, July 2025) stated; glossary and reference lists aligned.
- **CCSDS 131.0 (S7-09).** Issue 5 kept for clause numbers, with the reason and a to-be-confirmed marker against
  Issue 6 in §5.5.2 and `SOURCES.md`.
- **New sections (S7-01, S7-05).** §4.6 protocol families of bought units (Table 4.4); §4.7 generic interfaces per
  unit class (Table 4.5, mapping to services 3, 20, 8 and 2); §4.8 drivers generated from a unit description
  (Table 4.6, named transaction patterns, Listing 4.1 of a synthetic unit); §4.9 CSP and libcsp; §15.6.5 simulator
  stubs generated from unit descriptions, with a paragraph in §15.7. Outcomes, summaries, Problems 4.9 to 4.11 and
  15.9 with answers, glossary entries and references added. S7-N3 was outlined as an extension of §4.5; it is
  placed as §4.8, after the families it depends on, and §4.5 points to it.
- **Sources.** 17 entries added to `SOURCES.md` with status G (taken from the GenCube research notes of
  15 December 2026); F Prime, libparam and NOS3 details were re-inspected in local clones.
- **Not changed.** S7-02, S7-07, S7-11 (fine); S7-14 (not assessed). No design-review finding was added; Appendix F
  still holds 31. Inventory counts that have drifted since 1 December and were not re-baselined: simulator test
  files 358 (370 now) and test functions 5 355 (5 529 now) in Ch. 15; `ch09_fdir_latency.py`, `ch14_saturation.py`
  and `ch14_p10_review.py` give slightly different counts on the current tree. GHDL was not available here, so the
  `ch13_bch_golden.py` output was restored to its 1 December state.
- **For the owner.** §5.5.2 says the pseudo-randomiser is "applied to the frame before encoding"; in CCSDS 131.0
  the randomiser acts on the coded block after Reed–Solomon encoding. Not changed in this pass; check with Ch. 12.

