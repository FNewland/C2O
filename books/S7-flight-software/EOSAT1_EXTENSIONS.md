# S7 — EOSAT-1 extensions

Values this volume needs that the EOSAT-1 configuration (`sim/configs/eosat1/`) does not define, or defines
inconsistently. Each is marked `[EXTENSION]` where first used in the text. They are proposals for the
editor, who reconciles extensions across volumes; none edits `sim/`. Kept to the minimum the chapters need.

Status: **proposed** (2026-12-01). Items E-1 and E-2 overlap S6, *On-board Computers and FPGAs*, and must be
agreed with that volume before either is drafted.

---

## E-1 A companion FPGA on each OBC board

| Item | Proposed value |
|---|---|
| Device class | Flash-based radiation-tolerant FPGA (configuration memory immune to configuration upsets); candidate families from SOA-2026 Table 8-4 (RTG4-class). Exact part chosen by S6. |
| Functions in fabric | (1) CCSDS TM channel encoder: frame sequencing per VC, ASM, pseudo-randomiser, RS(255,223) (CCSDS 132.0-B-3, 131.0-B-5); (2) TC decoder: CLTU start-sequence search, BCH(63,56) decode, frame extraction to the processor (CCSDS 231.0-B-4); (3) independent hardware watchdog and reconfiguration module (reset, OBC-A/B switch); (4) CRC-16 checker for the boot-loader image path. |
| Interfaces | To the LEON3FT over its memory bus (register map defined in Ch. 12); to the S-band radio as a synchronous serial bit stream at the active rung (1 / 16 / 128 kbit/s, `ttc.yaml`). |
| Clock | 20 MHz board oscillator [ASSUMPTION]; all functions in one clock domain except the serial ports (one CDC boundary each way, Ch. 12). |

**Reasoning.** The configuration models the frame, coding and CLTU layers in `sim/packages/smo-rfsim/…/ccsds/`
but names no device that performs them on board. Volume scope (FPGA functions, HDL, verification) needs a
concrete home for these functions, and the CCSDS encoders are the standard first FPGA functions on small
spacecraft (SOA-2026 §8.2.5 notes FPGAs are commonly used for bus interfaces). Putting the watchdog in the
FPGA gives a second, independent watchdog path from the processor's own (E-5).

**Source.** CCSDS 131.0-B-5, 132.0-B-3, 231.0-B-4 (function definitions); SOA-2026 Ch. 8 (device classes);
ECSS-E-ST-20-40C (development flow).

**Consistency check.** No configuration value is changed. Frame length 1115 octets, RS on, convolutional coding
off by default (`rfsim.yaml`), VC0/1/7 and SCID 1 are taken as given. Power is assumed inside the existing
`obc_power_w = 6 W` (`eps.yaml`, O1 NUMBER_LOG) [to be confirmed by S6]. The simulator keeps doing the encoding
in Python; the HDL designs are verified against those Python implementations (TOOLS.md, `tools/hdlkit/`).

## E-2 Processor identity and memory map semantics

| Item | Proposed value |
|---|---|
| Processor | GR712RC-class dual-core LEON3FT SPARC V8 (Frontgrade Gaisler), one core used by the OBSW, clocked at 80 MHz as `manual/04_obdh.md` §2.1 states. |
| OS | RTEMS (as `manual/04_obdh.md` §2.1), RTEMS 6 series (RTEMS-DOC). |
| Memory regions | Keep `memory/memory_map.yaml` exactly; interpret `boot_rom` as PROM, `app_a`/`app_b` as two images in non-volatile memory, `config` as the parameter store, `scratch_ram` as the SRAM window. |

**Reasoning.** The manual names LEON3-FT and RTEMS but no part; a named, documented part lets Ch. 3–4 discuss
caches, the FPU, EDAC and timer units concretely. GRLIB, the open VHDL library containing LEON3, supports the
HDL chapters.

**Source.** GAISLER (product page lists GR712RC as a 2-core SPARC device); GRLIB; RTEMS-DOC. Data sheet to be
fetched once S6 confirms.

**Consistency check.** 80 MHz, 256 MB EDAC RAM and 2 GB EDAC flash are kept from the manual. The 2 GB OBC
flash and the payload's 20 000 MB image memory (`payload.yaml`) are different memories, as
`mcs/pus_services.yaml` already notes; Ch. 10 states this once.

## E-3 Flight software task set (rate groups)

| Rate group | Period | Contents | WCET budget [ASSUMPTION] | Utilisation |
|---|---|---|---|---|
| RG-A (AOCS) | 0.5 s | sensor read, estimator, control law, actuator commands | 70 ms | 14.0 % |
| RG-1 (1 Hz) | 1 s | TC ingest and S1 reports, HK sampling and packet build, S12 checks, S19 dispatch, EPS/OBDH model I/O, watchdog kick | 120 ms | 12.0 % |
| RG-S (slow) | 10 s | TCS control, S15 store maintenance, S11 schedule housekeeping | 300 ms | 3.0 % |
| Background | — | EDAC scrub, image CRC, S6 dump/check service | rest | ≈6 % measured as load |
| **Total periodic** | | | | **29.0 %** + background ≈ 35 % |

**Reasoning.** The volume's scheduling chapter needs a task set to analyse (rate-monotonic bound, response-time
analysis, priority inversion). The configuration gives a 1 Hz processing cycle (`mission.yaml`
`sim_tick_hz = 1.0`; S12 and S19 "evaluated on every on-board processing cycle", `manual/08_fdir.md` §1, §6),
a CPU baseline of 35 % (`obdh.yaml`) and an AOCS integration step of 0.5 s (`aocs.yaml`). The proposal
honours all three: total load ≈ 35 %, 1 Hz cycle, 2 Hz AOCS.

**Source.** RTEMS rate-monotonic manager (RTEMS-DOC); F Prime rate-group pattern (FPRIME-UM).

**Consistency check.** Total equals `cpu_baseline_pct = 35.0`. Utilisation 0.29 is below the Liu–Layland bound
for three tasks, 3(2^{1/3} − 1) = 0.780 (derived in Ch. 3); the response-time analysis will be computed by
`analysis/03_rta.py` and checked against an exhaustive simulation over the 10 s hyperperiod.

## E-4 Software criticality classification

| Item | Proposed value |
|---|---|
| Boot loader, FDIR/safe-mode chain, TC decoding, watchdog servicing | ECSS-Q-ST-80C Rev.2 category B |
| Remaining OBSW (HK, storage, scheduling, OBCP engine, payload control) | category C |
| FPGA functions of E-1 | same category as the function they serve (TC decoder and watchdog B; TM encoder C) |
| NASA equivalent for comparison | NPR 7150.2D Class C for a NASA small mission of this kind; stated as a comparison only |

**Reasoning.** Criticality drives every software process requirement in Ch. 2 and 15 (coverage, independence,
reviews). The configuration is silent. The split follows the consequence of failure: a fault in the safe-mode
chain or TC path can lose the spacecraft; a fault in HK loses data.

**Source.** ECSS-Q-80 (category definitions); NPR-7150 Appendix D; ECSS-Q-HB-80-03.

**Consistency check.** No configuration change. The author must confirm (Q6): the category choice changes the
coverage targets in Ch. 15.

## E-5 Watchdog timeout: adopt the configuration value

| Item | Proposed value |
|---|---|
| Software-serviced watchdog timeout | 30 s (`obdh.yaml` `watchdog_period_ticks = 30` at 1 Hz) |
| Independent FPGA watchdog (E-1) | 60 s, reset to the boot loader [ASSUMPTION] |

**Reasoning.** `manual/04_obdh.md` §2.2 and §3.4 give 10 s; the configuration gives 30 ticks at 1 Hz = 30 s;
`manual/08_fdir.md` §10 cites the configuration value. Configs are authoritative (brief §2). The FPGA
watchdog is set longer than the software one so the two never race: the software watchdog acts first.

**Consistency check.** Three consecutive watchdog resets keep the OBC in the boot loader (`04_obdh.md` §3.4;
`08_fdir.md` OBDH-02) — unchanged. The manual discrepancy is reported to the editor (Q2).

## E-6 SEU rate for analysis

| Item | Proposed value |
|---|---|
| SEU rate in the 256 MB EDAC-protected RAM, for analysis and problems | 1 upset/day [ESTIMATE] |
| Scrub period | 20 min for a full pass (the model's rate, `obdh_basic.py` "≈20 min for full scrub") |

**Reasoning.** The OBDH model hard-codes 0.00015 upsets/s = 12.96/day (NUMBERS H5c), 5–52 times above the
range D1 quotes for LEO (1–10 upsets/day/GB, D1 Ch. 12 §12.3.2), scaled to 256 MB. The model rate is plausibly
a training acceleration (so students see the counter move in a session); the analysis in Ch. 10 needs a
defensible flight value. 1/day sits inside the D1 range scaled to 256 MB (0.25–2.5/day).

**Source.** D1 Ch. 12 §12.3.2; method per ECSS-E-ST-10-12C; the definitive figure comes from D3, *Space
Environment*, and S6 (part cross-section). Mark as estimate until they publish.

**Consistency check.** The simulator value is not changed and is described in the text as the training rate.
With a 20 min scrub and 1 upset/day, the probability of two upsets in one 64-bit EDAC word between scrubs is
negligible (computed in `analysis/10_edac_scrub.py`); with the training rate it is still negligible, so the
choice does not change any procedure.

## E-7 Software image management: select and verify before boot

| Item | Proposed value |
|---|---|
| Image integrity | CRC-32 over each of `app_a` and `app_b`, stored in the last 4 octets of the region; the boot loader checks it (`boot_state = 1 "verifying the image CRC"`, `04_obdh.md` §3) |
| Image selection | New service 8 function `OBC_SELECT_IMAGE (image = A/B)`, critical, accepted in boot loader and application; default A |
| Fallback | If the selected image fails its CRC, the boot loader boots the other image and raises an event |

**Reasoning.** Ch. 11 (software update in flight) needs a complete load → check → select → boot chain. The
configuration has `app_a` (active) and `app_b` (upload target), `MEM_LOAD`/`MEM_CHECK`, and a `boot_state` that
already verifies a CRC, but no command to select image B.

**Consistency check.** Function number to be assigned by the simulator owner; this volume uses the mnemonic only
and labels it `[EXTENSION]`. If the author prefers not to add it to the simulator, Ch. 11 presents it as a design
exercise. (Q4)

## E-8 Telecommand authentication with SDLS

| Item | Proposed value |
|---|---|
| Service | SDLS authentication on TC frames of the operational virtual channel (CCSDS 355.0-B-2); no encryption on TC; none on TM |
| Security header | SPI and anti-replay sequence number; trailer carries the MAC. Field lengths are mission-managed parameters and will be fixed in Ch. 16 after reading 355.0-B-2 §4 [TO VERIFY] |
| Boot-loader channel | Unauthenticated, restricted command set only (the existing boot-loader set, `04_obdh.md` §3.2) |

**Reasoning.** `04_obdh.md` §4.2 says critical commands "require a command authentication code" but defines no
mechanism. SDLS is the CCSDS mechanism and is in the volume's scope. Leaving the boot-loader path
unauthenticated keeps recovery possible if keys are lost; the restricted set limits the exposure.

**Consistency check.** Adds octets to every TC frame, which lengthens H4c; Ch. 16 recomputes it. The 1024-octet
TC frame maximum (CCSDS 232.0-B-4 §4.1.2.7) still holds with a 512-octet MEM_LOAD. (Q7)

## E-9 Processor and memory margin policy

| Item | Proposed value |
|---|---|
| CPU margin | ≥ 50 % at PDR, ≥ 25 % at CDR, ≥ 10 % at launch, measured as worst-case utilisation against 100 % |
| Memory margin (RAM, non-volatile) | same steps |

**Reasoning.** Ch. 3 and 15 need a margin policy to judge H5b. Neither the configuration nor D1 gives one.
[ASSUMPTION] — values to be confirmed by the author or replaced with a cited policy (SOURCES has none yet).

**Consistency check.** With E-3, worst-case periodic utilisation 29 % plus background: margin 65 %, meets all steps.

<!-- merged-review-2026-12-03 -->

---

# Extension details added during drafting

Chapters 5, 11, 12, 13 and 16 fixed values that the plan-level extensions left open. Chapter 5 proposed two new extensions, numbered here E-10 (TC link-layer parameters) and E-11 (CLCW in every TM frame); the others refine E-1, E-5, E-6, E-7 and E-8. No configuration value is changed.

## Chapter 5

*Merged from `analysis/EXTENSIONS_ch05.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Status: proposed 2026-12-01. Neither changes a value in `sim/configs/eosat1/`.

### E-10 TC link-layer parameters

| Item | Proposed value |
|---|---|
| TC virtual channel | VC 0 for application and boot-loader commands (Type-AD sequence-controlled; Type-BD expedited for recovery) |
| Segment header | None: exactly one space packet per TC frame |
| TC frame FECF | Present (CRC-16, CCSDS 232.0-B-4) |
| FOP-1 sliding window K (ground) | 20 frames |
| FARM-1 sliding window W (on board) | 40 (PW = NW = 20) |

**Reasoning.** Chapter 5 needs a TC frame layer to encode WE5.1 and to size COP-1. The configuration defines the SCID
(1) and the CLTU coding but no TC frame parameters, and the simulator wraps bare packets in CLTUs (S7-DR-06). K = 20
covers the 18 frames needed to keep a 4 kbit/s uplink busy while the downlink is at the SAFE rung
(`analysis/ch05_link_overheads.py`, `fop.per_rung.SAFE.K_min`); W must be at least K and is limited to 254 by the
8-bit sequence number.

**Consistency.** H4b (626-octet MEM_LOAD CLTU) already assumes no segment header and a FECF; unchanged.

### E-11 CLCW in every TM frame

| Item | Proposed value |
|---|---|
| TM operational control field | Present in every frame (OCF flag 1), carrying the CLCW written by the FARM-1 software |
| TM data field | 1103 octets (1115 − 6 − 4 − 2) |

**Reasoning.** COP-1 needs a CLCW on the downlink. Cost: all-SID housekeeping channel rate 2032.8 → 2040.1 bit/s
(+0.36 %); boot set at SAFE 97.9 % → 98.3 %. Replaces the NUMBERS.md assumption "no OCF, data field 1107" for chapters
that adopt COP-1. Owner of the radio-side consequences: S8.

## Chapter 11

*Merged from `analysis/EXTENSIONS_ch11.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Refinements of extension E-7 used in Chapter 11. No configuration value is changed; the editor merges.

### E-7a Image selection storage and protection

| Item | Proposed value |
|---|---|
| Selection register | In the configuration store (`config`, 0x00200000), written as a word and its bitwise complement; a pair that is not complementary is treated as "default (A)" and raises an event |
| `OBC_SELECT_IMAGE` | Critical two-step command (arm, then execute within a short window; any other command disarms) [EXTENSION] |
| Fallback rule | Boot the selected image while it passes its CRC-32 and has caused fewer than two consecutive watchdog resets; else the other image under the same conditions; else stay in the boot loader with `boot_state = 3` |
| Probation | A new image is not made the default until it has run through all modes under ground watch; the previous image is not overwritten before then |

**Reasoning.** Chapter 11 §11.4 needs a selection that survives a reset, is not stored in the image it selects, and cannot be corrupted into a valid-looking wrong value; the complement pair is the usual protection. The two-reset fallback combines E-7's CRC fallback with the consecutive-reset counter of Chapter 9 (finding S7-DR-04).

**Consistency check.** Uses only the existing `config` region and the boot states 0–3 of manual/04_obdh.md §3. Function number to be assigned by the simulator owner, as E-7 already states.

### E-7b Illustrative software version

`sw_version` 0x030C is used in worked example 11.1 as the version of a hypothetical new image; the flying image reports 0x030B (`obdh.yaml` param 0x030B). Illustrative only.

## Chapter 12

*Merged from `analysis/EXTENSIONS_ch12.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

Design details of the companion FPGA (E-1) and its watchdog (E-5) that Chapter 12 fixes. No configuration value is changed.

### E-1a FPGA register map (TC decoder)

As Table 12.1 of Chapter 12: identification register at offset 0x00 (design identifier and version), control, status, frame length, codeblock counters, RW1C interrupt status and mask, and a 1024-octet frame buffer at 0x400–0x7FF. The TM encoder and watchdog maps follow the same pattern.

**Reasoning.** Chapter 12 §12.5 needs a concrete interface for the driver and test bench; Chapter 13 refers to it. The 1024-octet buffer is the CCSDS 232.0-B-4 maximum TC frame.

### E-5a FPGA watchdog behaviour

| Item | Proposed value |
|---|---|
| Kick | Write of an expected 16-bit key, alternating 0xA55A / 0x5AA5; any other value expires the timer at once |
| Timeout | 60 s (E-5), counted as 60 000 ms by a 15-bit prescaler (20 000 clocks at 20 MHz) and a 16-bit ms counter |
| Unit switch | After 3 watchdog resets the FPGA requests the OBC-A/B switch and holds until power-on reset |
| Reset source | The watchdog is reset only by power-on, never by the processor |
| Size | 51 flip-flops with binary state encoding (Listing 12.4); Chapter 13 states 40 for its TMR estimate: editor to reconcile |

**Reasoning.** Independence from the supervised processor (Chapter 9 §9.3.2) and protection against a runaway write loop. The unit-switch count of 3 mirrors the three-reset rule of manual/04_obdh.md §2.2 at FPGA level.

**Consistency check.** Longer than the 30 s software watchdog, so the two never race (E-5). Listing 12.4 was simulated in GHDL with scaled generics (`analysis/ch12_reference_check.py`).

### E-1b Short randomiser selected

Chapter 12 implements the CCSDS short (255-bit) pseudo-randomiser, which the simulator models; CCSDS 131.0-B-5 §10 prefers the long (131 071-bit) sequence and makes the choice a managed parameter. The series should decide which EOSAT-1 flies (S8 and O2 interface).

## Chapter 13

*Merged from `analysis/EXTENSIONS_ch13.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

These refine extension E-1 (companion FPGA) for the radiation analysis of WE13.3; they change no configuration value.

| ID | Item | Value | Reasoning | Status |
|---|---|---|---|---|
| X-ch13-1 | User flip-flops in the FPGA design | 2 000 in total; 51 in the watchdog and reconfiguration module (Ch. 12 Listing 12.4 count) | Order-of-magnitude count for a bit-serial BCH decoder, CLTU search, VC multiplexer, randomiser, RS encoder (Ch. 12 counts the RS registers), register interface and FIFOs; the watchdog figure is the count of Chapter 12's listing | 2 000 [ASSUMPTION], to be replaced by synthesis results (S6/S7); 51 from Ch. 12 |
| X-ch13-2 | Per-bit upset rate of user flip-flops | equal to the RAM cell rate of E-6: 4.66×10^-10 /bit/day | No part cross-section available; E-6 is the volume's flight estimate | [ASSUMPTION] pending D3 and S6 |
| X-ch13-3 | Mitigation policy | selective TMR with per-clock feedback voting on the watchdog/reconfiguration module and the TC decoder control FSM; CRC on frame buffers; no TMR on the TM encoder datapath; safe FSM encoding with recovery to a function-safe state | WE13.3: 1.02×10^-3 expected design upsets in 3 years at the estimated rate | proposed |

## Chapter 16

*Merged from `analysis/EXTENSIONS_ch16.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

These complete extension E-8 (SDLS telecommand authentication), whose field lengths were left open.

| ID | Item | Value | Reasoning | Status |
|---|---|---|---|---|
| X-ch16-1 | SDLS profile, application TC VC | authentication only; SPI 2, IV 0, SN 4, pad length 0, MAC 16 octets (22 per frame) | Inside CCSDS 355.0-B-2 table 6-1 ranges; 4-octet SN never rolls over (1 176 years at 10 000 frames/day); 16-octet MAC suits a 128-bit block-cipher MAC | proposed; algorithm to be fixed against CCSDS 352.0-B (not verified for this edition) |
| X-ch16-2 | Anti-replay window | 8 frames | Tolerates 7 consecutive lost frames; P(run of 8 losses) = 10^-16 at 1 % frame loss | [ASSUMPTION] |
| X-ch16-3 | Keys | active and standby operational keys, a master key for key change, in protected non-volatile memory with no S6 access; a separate boot-loader key in the boot PROM | Recovery path independent of operational keys (WE16.3) | proposed |
| X-ch16-4 | Boot-loader channel | unauthenticated set narrowed to TC[17,1], TC[3,27] (SID 11), TC[20,1], OBC_BOOT_APP, OBC_DIAGNOSTIC; the rest of the present boot-loader set authenticated with the PROM key, with an unauthenticated fallback only after a recovery timer of several days without a valid command | WE16.3: 15 of 22 present entries usable for denial, integrity, resource or irreversible attacks | proposed as design-review finding; affects O1 recovery cards |

## Chapter 4 (added 2026-12-15)

### CANopen higher layer on the CAN buses: taken from S6 E6, not a new extension

S6 extension E6 gives EOSAT-1's dual CAN bus the CANopen-based higher layer of ECSS-E-ST-50-15C at 1 Mbit/s, with
SYNC-triggered PDOs for housekeeping and SDOs for single dictionary entries. The configuration names only a dual
CAN bus (`manual/04_obdh.md` §3.6) and the error counters `can_a_errors` and `can_b_errors`; it names no
higher-layer protocol. S7 adopts S6 E6 unchanged and marks it `[EXTENSION, S6 E6]` in §4.4.2. What S7 adds is the
software allocation only: the OBC's CAN driver is the CANopen master (SYNC producer, heartbeat consumer, bus
selection); PDO mappings are tables generated from the database of Chapter 6; SDO transfers carry PUS service 2
device access. No configuration value is changed and no number is introduced.

**Open point.** Whether ECSS-E-ST-50-15C requires its CANopen layer or offers it as an option was not read in the
body of the standard; §4.4.2 carries a to-be-confirmed marker. If the owner decides that EOSAT-1's units do not
implement an object dictionary, S6 E6 and S7 §4.4.2 change together.

