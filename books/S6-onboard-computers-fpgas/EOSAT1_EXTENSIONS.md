# S6 — EOSAT-1 extensions

Values volume S6 needs that the EOSAT-1 configuration (`sim/configs/eosat1/`) does not define. Each is proposed once here, with its reasoning, source and a consistency check against the configuration, and will be marked `[EXTENSION]` where first used in a chapter. The editor reconciles extensions across volumes; the ones that touch D3, S2, S3 and S7 are flagged.

Status of every entry: **proposed, 2026-12-01**, awaiting the author's ruling.

The section at the end lists three places where the configuration and the manuals disagree. These are not extensions; they need a ruling before chapters quote the numbers.

---

## E1 — OBC processor part: Frontgrade Gaisler GR712RC, one core used, 80 MHz

- **Proposed value.** Each of OBC-A and OBC-B is built around a GR712RC dual-core LEON3FT SPARC V8 device clocked at 80 MHz. The flight software runs on core 0 (asymmetric use; core 1 is available for a later edition's partitioning example in S7).
- **Reasoning.** Manual 04 §2.1 already gives "LEON3-FT (rad-hardened SPARC), 80 MHz". The GR712RC is the openly documented LEON3FT device whose data sheet quotes power at exactly 80 MHz, carries the interfaces EOSAT-1 uses (two CAN 2.0B controllers for the dual CAN bus, SpaceWire, UARTs, SPI, I²C) and has published radiation test data. Naming it lets the book use real numbers instead of invented ones.
- **Source.** [GR712RC]: 100 MHz maximum, 1.5 W at 80 MHz, 300 krad(Si), SEL immune, EDAC on SDRAM/SRAM/boot memory. [Sturesson-2011]: heavy-ion test results. [ESA-uP]: 250 DMIPS at 100 MHz for the dual-core device.
- **Consistency check.** `eps.yaml obc_power_w: 6.0` is "OBC 3 W + PDU/EPS housekeeping 3 W"; `tcs.yaml default_dissipation_w.obc: 3.0`. A 1.5 W processor plus SDRAM, boot PROM, flash, two CAN transceivers and the oscillator in about 1.5 W fits the 3 W board figure. Clock 80 MHz matches manual 04. Baseline script H8: `cpu_baseline_pct 35` on one core = 35 DMIPS of 100.

## E2 — Main memory: 256 MiB SDRAM with EDAC (settled 2026-12-04: Reed–Solomon 32 + 16 on SDRAM; (39,32) SEC-DED is the teaching case)

- **Reviewer's settlement (2026-12-04).** The GR712RC data sheet gives a 16-bit Reed–Solomon code on SDRAM (32 data + 16 check bits) and a BCH SEC-DED code on SRAM and PROM. Chapters 3, 4, 5, 8 and 13 now agree: the flight SDRAM uses the RS code (as D3 X-2/X-3 assumes), on three ×16 devices per 256 MiB (Ch 13 parts list); Chapter 5 derives (39,32) SEC-DED as the teaching case; Chapter 8 computes SEC-DED as the conservative bound and the RS(12,8) case beside it (8.1 × 10⁻¹⁵ uncorrectable words a year at a 20-minute scrub). The scrub period stays 20 min here; D3 proposes 24 h, which the RS code also supports (1.0 × 10⁻⁸ per worst week): editor to pick one series value. The original proposal follows.


- **Proposed value.** 256 MiB of SDRAM per OBC, protected word by word with a single-error-correcting, double-error-detecting code of 7 check bits per 32 data bits; hardware scrubbing in the background, full pass every 20 min.
- **Reasoning.** Manual 04 §2.1 gives "256 MB (EDAC protected)". The simulator's scrub model completes a pass in 20 min (`obdh_basic.py`, 5 %/min). A (39,32) SEC-DED word is the textbook case (Hamming extended by one parity bit) and is what the first worked example of Chapter 5 derives.
- **Source.** [Hamming-1950]; [GR712RC] (EDAC on SDRAM). `[ASSUMPTION: the GR712RC memory controller's exact code (BCH SEC-DED, or the Reed–Solomon option for SDRAM) to be confirmed from the GR712RC user manual; if it is Reed–Solomon, Chapter 5 keeps (39,32) as the derivation and adds the RS case as the flight option.]`
- **Consistency check.** The address map in `subsystems/memory_map.yaml` shows only 384 KiB of RAM (Scratchpad 256 KiB + Stack/Heap 128 KiB) at 0x2000_0000. S6 reads these regions as the *patchable window* that PUS S6 memory management exposes inside the 256 MiB SDRAM, and Chapter 5 says so explicitly. Author ruling requested (open question Q3).

## E3 — Non-volatile memory split

- **Proposed value.** (a) Boot PROM, 2 × 64 KiB (primary and backup bootloader, write-protected), as in `memory_map.yaml`; (b) 16 MiB NOR-type flash holding the two 512 KiB application images, the 128 KiB configuration table and the four S15 packet stores (14.0 MiB mapped, H5a); (c) the 2 GB mass-memory flash of manual 04 §2.1 behind the OBC for software uploads and the telemetry archive. The payload's own 20 GB mass memory (`payload.yaml total_storage_mb`) stays a separate unit.
- **Reasoning.** Matches every address in `memory_map.yaml` (top of non-volatile map at 0x00FC_0000, below 16 MiB) and keeps the three memories the configuration already names apart, as the `pus_services.yaml` comment insists.
- **Source.** Configuration only; no new part is named until a public data sheet is verified (SOURCES §9).
- **Consistency check.** Baseline H5a: no overlaps; S15 partition sizes equal `pus_services.yaml capacity_bytes`; HK slot 233 B ≥ 152-octet largest packet.

## E4 — Total ionising dose requirement for OBC parts

- **Reviewer's note (2026-12-04).** Chapter 7 replaces the interim dose with D3's 3-year dose–depth curve (6.82 krad(Si) behind 2.5 mm) and proposes ≥ 14 krad(Si) (finding S6-DR-12); Chapters 1, 3 and 14 keep the interim 12 krad(Si) and point to the finding until the author rules.
- **Proposed value.** Mission TID 2–6 krad(Si) over the 2-year active phase behind 2–3 mm Al (interim), design requirement for any part on the OBC board ≥ 12 krad(Si) (radiation design margin 2 on the upper value).
- **Reasoning.** EOSAT-1 has no dose–depth curve. D1 Ch 12 §12.3.2 gives 1–3 krad/year behind 2–3 mm Al for 400–550 km LEO; `orbit.yaml` names a 2-year active phase. ECSS-E-ST-10-12C sets a margin policy on TID. The interim figure is replaced by a SHIELDOSE-2-type dose–depth run for 513 km, 97.39° once the shared seu-scrub tool or D3 provides it.
- **Source.** D1 Ch 12; [ECSS-E-ST-10-12C]; [SPENVIS] for the replacement run. **Shared with D3** (*Space Environment*) and **D4** (*Product Assurance and Reliability*): D3 should own the dose–depth curve; S6 consumes it.
- **Consistency check.** Baseline H7: GR712RC 300 krad gives RDM 50–150, so the processor is not the dose driver; COTS parts (oscillator, CAN transceivers, regulators) are.

## E5 — SEE parameters of the OBC memory and the physics-based upset rate

- **Proposed value.** Heavy-ion saturation cross section of the on-chip SRAM 1.6×10⁻⁸ cm²/bit [Sturesson-2011]; Weibull onset LET and shape for the SDRAM to be taken from a public test report (TBC). The physics-based upset rate for 513 km SSO is computed with the seu-scrub tool and set beside the simulator's training rate.
- **Reasoning.** The simulator draws upsets uniformly at 1.5×10⁻⁴ s⁻¹ (12.96 per day, H3a), with no South Atlantic Anomaly modulation despite the code comment. Expressed per bit of 256 MiB SEC-DED memory, that is 4.95×10⁻⁹ upsets/bit/day (H3b), about 4 times the top of D1's 1–10 per day per GB rule. That rate is fine for training operators; a hardware textbook must show where a real rate comes from and how far apart the two are.
- **Source.** [Sturesson-2011], [ECSS-E-ST-10-12C], [ECSS-E-HB-10-12A].
- **Consistency check.** Does not change the simulator. Chapter 8 states the training rate as the simulator's and the physics rate as the analysis value, with both numbers in NUMBERS.md.

## E6 — On-board bus parameters

- **Proposed value.** Dual CAN at 1 Mbit/s nominal bit rate, with the physical layer and bus redundancy management of ECSS-E-ST-50-15C; no higher layer is proposed (a CANopen higher layer was proposed here until 15 December 2026 and withdrawn, because the configuration defines none and neither the simulator nor S7 implements an object dictionary; the bus ICD of Chapter 6, §6.7, fixes it); RS-422 point-to-point link at 2 Mbit/s between OBC and payload for commanding; no SpaceWire on EOSAT-1 (SpaceWire appears in the worked example of an alternative architecture, Chapter 2).
- **Reasoning.** The configuration names a dual CAN bus (manual 04 §3.6, `fdir.yaml obdh.can_bus_status`) but no bit rate; Chapter 6 needs one to compute bus load from the HK structures (`telemetry/hk_structures.yaml`). 1 Mbit/s is the top of the classical CAN range in [ESA-CAN]/[ECSS-E-ST-50-15C] context. `[ASSUMPTION: 1 Mbit/s; check that the stack length meets the CAN bit-timing limit in Chapter 6]`. Image data move by the payload's own path (S13 transfer from the 20 GB payload memory), so the CAN load stays housekeeping-sized.
- **Source.** [ECSS-E-ST-50-15C], [ESA-CAN], [TI-SLLA070D].
- **Consistency check.** No configuration value conflicts; the payload data path is unchanged.

## E7 — Oscillator specification

- **Proposed value.** TCXO, frequency offset 12 ppm nominal with ±4 ppm (1σ) unit spread, as configured; ageing and temperature terms folded into that figure for this edition.
- **Reasoning.** Already in `obdh.yaml`; restated as a hardware specification so Chapter 9 can size the clock-error budget. No new number.
- **Consistency check.** H1a–H1d. Conflicts with manual 04 §8.1 ("< 1 ms/day"); see inconsistency I1.

## E8 — Payload-interface FPGA

- **Proposed value.** One flash-based radiation-tolerant FPGA (Microchip RTG4 class) on the payload interface board, handling the imager's detector readout, the CCSDS 122.0 compression front end and writes to the 20 GB payload mass memory. Flash configuration means no configuration scrubbing is needed; user flip-flops are protected by TMR as the device provides.
- **Reasoning.** EOSAT-1 defines no FPGA, but the FPGA chapters need a flight design to work on. The payload interface is where small spacecraft commonly put one ([NASA-SOA-AVIONICS]). A flash part lets Chapter 11 contrast it with an SRAM-based alternative (AMD Kintex/Zynq class with SEM scrubbing, [AMD-PG036]) as a trade.
- **Source.** [RTG4], [AMD-PG036], [ECSS-E-HB-20-40A]. Interface with **P1** (*Optical Payloads*) for the detector readout rate.
- **Export status (2026-12-04).** A class, not a procurement decision. RTG4 is US-origin; its published TID (> 100 krad(Si)) is below the first ECL 5504.2.g threshold (5 × 10⁵ rad(Si)), so it is not a controlled good on that ground. The maker's published ECCN (or USML category) is recorded in the BOM classification record before procurement (L1 Ch 8; `docs/compliance/CGP_EXPORT_REVIEW.md` E9).
- **Consistency check.** Image size 4 MB and payload memory 20 GB (`payload.yaml`) unchanged. Power: inside `payload_power_w 5.5` (imaging) and `payload_standby_power_w 2.4` `[ASSUMPTION: FPGA core and I/O ≤ 1.5 W while imaging; to check against P1's power split]`.

## E9 — Open-toolchain lab target (not flight)

- **Proposed value.** Lattice iCE40 (UP5K class) development board as the laboratory target for Chapter 12; designs ported from the EOSAT-1 OBC (watchdog, TMR voter, CRC-16 checker, CAN bit-timing counter, scrub engine).
- **Reasoning.** iCE40 is the family fully supported by the open flow (Yosys, nextpnr, IceStorm), so every reader can reproduce the results with free tools and a low-cost board. It is explicitly not a flight part.
- **Source.** [IceStorm], [nextpnr], [Shah-2019].
- **Consistency check.** No EOSAT-1 value affected.

## E10 — OBC board thermal and derating inputs

- **Proposed value.** Board: 8-layer PC/104-format board in the avionics stack, mounted on standoffs at its four corner holes as in S1 Chapter 6 and S2 Chapter 5, node mass 0.35 kg (`tcs.yaml`); GR712RC junction-to-board thermal resistance and package from the data sheet (TBC); derating to ECSS-Q-ST-30-11C Rev.2 junction-temperature limits.
- **Reasoning.** S6 Chapter 13 needs a junction-temperature worked example built on S2's board temperature. The configuration gives the board node (5 K above structure, τ = 525 s, H6a/H6b) and the limits (`mcs/limits.yaml tcs.temp_obc` red −20/+70 °C; FDIR 65 °C) but no package data.
- **Source.** [GR712RC] data sheet (to fetch), [ECSS-Q-ST-30-11C-R2]. **Interface with S2** (*Spacecraft Thermal Control*), which owns the board temperature.
- **Consistency check.** Uses `tcs.yaml` values unchanged.

---

## Configuration inconsistencies found (for the author; not extensions)

| ID | Where | What | Size | Proposed resolution |
|---|---|---|---|---|
| I1 | `manual/04_obdh.md` §8.1 vs `subsystems/obdh.yaml`, `manual/12_time_and_clocks.md` §5 | Manual 04 says drift "< 1 ms/day"; config and manual 12 give 12 ppm ≈ 1.04 s/day | factor ≈ 1 000 (H1e) | Correct manual 04 to "about 1 s/day (12 ppm TCXO)"; S6 uses 12 ppm. |
| I2 | `manual/04_obdh.md` §2.2, §3.4 vs `subsystems/obdh.yaml` `watchdog_period_ticks: 30` at `sim_tick_hz: 1.0` | Watchdog timeout 10 s in the manual, 30 s in the configuration | 3× (H4a) | Author to choose; S6 quotes the configuration value until ruled. |
| I3 | `manual/04_obdh.md` §2.2 vs `subsystems/fdir.yaml` | Manual: 3 consecutive watchdog resets keep the OBC in the bootloader; FDIR declares emergency when `reboot_count > 4` (total, not consecutive) | logic, not number | Both can be true (two mechanisms); Chapter 8 explains both and their order. Confirm intent. |

One further observation for the record: `obdh_basic.py` models SEUs as uniform in time while its comment says "South Atlantic Anomaly model". S6 Chapter 7 will show the SAA concentration from the physics model (E5).


## Chapter refinements and new proposals

Merged on 2026-12-04 by the reviewer from `analysis/EXTENSIONS_ch04.md` … `EXTENSIONS_ch13.md`, which stay in place. Status of every item: proposed, awaiting the author's ruling. The reviewer's renumbering of clashing identifiers and the settled E2 wording are given first.

### Reviewer's renumbering of the chapter proposals (2026-12-04)

Three chapter files used identifiers that clash with the volume list (Chapter 8's "E11" and "E12" against Chapter 11's "E11-1/E11-2", and Chapter 9's "E9-1…E9-3" against E9, the lab target). The volume identifiers are now:

| Volume ID | Item | Chapter file label | Chapters |
|---|---|---|---|
| E11 | OBC power tree and per-branch latch-up protection (1.8 V 1.0 W, 3.3 V 1.6 W, η 0.87; SDRAM branch trip 200 mA, 15 µs, 20 ms off) | Ch 8 "E11" | 8, 13 |
| E12 | Reliability placeholders: module 2 000 FIT, voter 100 FIT (superseded for the OBC board by the Ch 13 parts count, 2 528 FIT) | Ch 8 "E12" | 2, 8, 13 |
| E13-a | GPS PPS to an OBC timer capture input, 1 µs | Ch 9 "E9-1" | 9 |
| E13-b | Ground time-correlation accuracy 10 ms per point after light-time correction | Ch 9 "E9-2" | 9 |
| E13-c | Image line time stamp latched in the payload FPGA against the PPS-aligned counter | Ch 9 "E9-3" | 9, 10 |
| E14-a | Payload FPGA health parameters (corrected and uncorrectable counts, reset cause, S5 event) | Ch 11 "E11-1" | 11 (S6-DR-19) |
| E14-b | Analysis-only values for an SRAM payload-FPGA alternative (N_c = 10⁸ bits, f_e = 0.10, 32-bit port at 100 MHz); not flight values | Ch 11 "E11-2" | 11 |
| E10-a…d | Core supply switched; unit rating −40 °C to +85 °C; processor pad and vias θcb ≈ 8 K/W; 8-layer stack-up | Ch 13 | 13, 14 |
| E3-a | HK-store flash endurance ≥ 2.5 × 10⁴ P/E cycles | Ch 5 | 5 (S6-DR-11) |
| E6-a…c | CAN bit timing, 30 % bus-load ceiling, CAN traffic model | Ch 6 | 6 |


### From EXTENSIONS_ch04.md

#### S6 — EOSAT-1 extension updates from the Chapters 1–4 drafting pass

No new extension is proposed. One existing extension is refined from device data, and two drafting assumptions are recorded so the editor can see them.

##### E2 (refinement) — SDRAM EDAC code

- **Finding.** The GR712RC product page [GR712RC] (read 2026-12-01) gives the external-memory EDAC as an 8-bit BCH code for SRAM and PROM and a 16-bit Reed–Solomon code for SDRAM, with a 32 + 16-bit data bus option. E2's working assumption of a (39,32) SEC-DED Hamming code is therefore not the flight code of the device E1 names. This settles the open item in E2 ("BCH SEC-DED, or the Reed–Solomon option for SDRAM").
- **Proposed wording for E2.** "256 MiB of SDRAM per OBC on a 48-bit bus (32 data + 16 check bits), protected by the GR712RC memory controller's 16-bit Reed–Solomon EDAC; boot PROM and any SRAM protected by its 8-bit BCH code. Chapter 5 derives the (39,32) SEC-DED code as the teaching case and adds the Reed–Solomon code as the flight case."
- **Consequences.** (a) Memory devices: a 48-bit-wide SDRAM array means 1.5 × the data capacity in devices (384 MiB of raw SDRAM for 256 MiB of data); Chapter 13's parts list and power budget should use that. (b) NUMBERS.md H3b, H3d–H3f were computed with 39 stored bits per 32 data bits; with 48 stored bits the per-bit rate implied by the simulator's 12.96 upsets/day falls by 39/48 and the uncorrectable-word model changes (Reed–Solomon corrects symbol errors). Chapter 8's author should recompute. Chapters 1–4 quote no number that depends on the code.
- **Used in.** Chapter 3 Table 3.1; Chapter 4 §4.1 and Figure 4.1.

##### Drafting assumptions recorded (not extensions)

| Item | Value | Where | Basis |
|---|---|---|---|
| CPU-load design target at PDR | 50 % | Ch 1 R-OBC-01, Ch 3 WE3.1 | NUMBERS.md H8 assumption, pending author's margin policy |
| OBC active failure rate, dormant factor, coverage | 2 000 FIT, 0.1, 0.99 | Ch 2 WE2.1 | PLAN.md WE2.1 assumption; D4 / Ch 13 to replace |
| Selection-circuit failure rate | 100 FIT | Ch 2 WE2.1 | Illustrative, one-twentieth of the board |
| Number of CAN nodes | 7 (EPS/PDU, AOCS, TCS, TT&C, payload, propulsion, GPS) | Ch 2 trade, Figure 1.1 | Manual 04 §3.6 says "all subsystems"; HK SIDs list these units |
| Kick task 1 s / 2 ms, blocking 2 s, safety factor 2, \|B\| ≤ 50 µT | — | Ch 4 WE4.2 | Illustrative; flash timing (Ch 5) and S4 field model to confirm |
| POR hold 200 ms, NOR 4 wait states, CRC 10 instr/byte | — | Ch 4 §4.3.2 | Illustrative boot-step estimates |
| Converter efficiency 85 %, drop-out 18 V, hold-up 10 ms | — | Ch 4 §4.2 | Illustrative; S3 owns the bus transient specification |
| Brown-out example: device ±5 %, regulator ±2 %, supervisor ±1 % | — | Ch 4 §4.2, P4.4 | Illustrative values for the method |
| OBC survival range | −30 °C to +80 °C | Ch 1 R-OBC-06 | 10 K outside operating range; S2 to confirm |

### From EXTENSIONS_ch05.md

#### S6 Chapter 5 — EOSAT-1 extension proposals

Proposed 2026-12-01 for the editor to merge into EOSAT1_EXTENSIONS.md.

##### E2 (clarification) — EDAC code for the SDRAM
Chapter 5 derives (39,32) extended-Hamming SEC-DED as E2 states. D3 extension X-2/X-3 reads the GR712RC SDRAM EDAC as the Reed–Solomon option (32 data + 16 check bits) and proposes a 24 h scrub. The chapter treats SEC-DED uncorrectable rates as an upper bound for the RS option. **Editor to settle the flight code with D3** once the GR712RC user manual (SOURCES §9) is verified.

##### E3-a — HK store flash endurance requirement
- **Value.** NOR flash holding the S15 HK store rated for ≥ 2.5 × 10⁴ program/erase cycles at the upper board temperature (or a store layout that wear-levels over the device).
- **Reasoning.** Slot model: all 11 HK structures enabled for the 3-yr design life → 12 097 cycles; × 2 wear-out margin `[ASSUMPTION]` → 24 194. Default SIDs give 5 435 cycles.
- **Source.** `analysis/ch05_memory_map.py`; finding S6-DR-24.
- **Consistency.** No configuration value changes.

##### A-5.1 — Wear-out margin factor 2 on P/E cycles (assumption, author to rule).

### From EXTENSIONS_ch06.md

#### S6 Chapter 6 — EOSAT-1 extension proposals

##### E6-a — CAN bit timing
- **Value.** GR712RC CAN prescaler 8 at 80 MHz → 10 tq of 100 ns per 1 Mbit/s bit; Sync 1, Prop_Seg 5, Phase 2 + 2 tq; sample point 80 %.
- **Reasoning.** Gives 20 m maximum bus length with 5 ns/m cable and 150 ns node delay `[ASSUMPTION, replace with transceiver data]`, against < 2 m harness.
- **Consistency.** E6 bit rate unchanged.

##### E6-b — Bus-load ceiling 30 % for periodic traffic `[ASSUMPTION]`
EOSAT-1 worst-case HK load is 0.31 % at 1 Mbit/s (all SIDs) and 2.4 % at 125 kbit/s. Chapter 6 recommends that the review asks for the 1 Mbit/s rate to be justified; a lower rate (250–500 kbit/s) would add timing margin. No change proposed to E6 until the author rules.

##### E6-c — CAN traffic model `[ASSUMPTION]`
Every HK parameter byte crosses the bus once per structure cycle in 8-byte PDOs plus a 1 Hz SYNC (conservative: counts OBC-internal parameters).

### From EXTENSIONS_ch07.md

#### S6 Chapter 7 — EOSAT-1 extension proposals

##### E4 (revision) — TID requirement for OBC parts
- **Proposed value.** ≥ 14 krad(Si) demonstrated for every OBC part (RDM 2 on the 3-yr, 95 % dose of 6.82 krad(Si) behind the 2.5 mm Al solid-sphere series minimum), replacing the interim ≥ 12 krad(Si). At CDR, parts between 5.8 and 14 krad(Si) may be accepted on a part-level sector analysis (D3 sector dose at the OBC 2.91 krad(Si)).
- **Reasoning.** Series baseline: design life 3 yr is the sizing case; 2.5 mm minimum shielding (D3 X-1). D3 X-4 (≥ 20 krad for all EEE parts) satisfies this.
- **Source.** D3 Ch 6 dose–depth and sector analysis; [ECSS-E-ST-10-12C]; finding S6-DR-26.

##### E5 (completion) — SEE parameters
- σ_sat = 1.6 × 10⁻⁸ cm²/bit over 432 128 bits (GR712RC on-chip memories) [Sturesson-2011]; Weibull `[ASSUMPTION: L0 = 1 MeV cm²/mg (sensitivity 0.5 and 3), W = 15, s = 1.5]` — the paper publishes none; corrected upsets were seen at every LET tested from 1.1.
- Resulting GCR rate at the OBC: 0.018–0.23 upsets/day for the device (0.18/day for L0 = 1, unmodulated spectrum); protons not included.
- SDRAM physics rate: D3's generic-device rates scaled by 39/32 for check bits: 13.0/day (quiet, LIS), 6.33/day (400 MV), 303/day (worst week). Simulator training rate 12.96/day unchanged.

### From EXTENSIONS_ch08.md

#### S6 Chapter 8 — EOSAT-1 extension proposals

##### E2 (confirmation) — scrub period 20 min
Kept: at quiet rates MTBUE 1.58 × 10⁵ yr; expected 6.6 × 10⁻⁵ uncorrectable words per worst-week SEP event; 0.070 % of SDRAM bandwidth. D3 X-3's 24 h gives 4.8 × 10⁻³ per worst-week event (also acceptable). Editor to reconcile with D3.

##### E11 — OBC power tree and latch-up protection (new)
- **Value.** `[ASSUMPTION]` 1.8 V core rail 1.0 W and 3.3 V rail 1.6 W from point-of-load converters (η = 0.87, 3.0 W in); every commercial non-SEL-immune part (SDRAM, flash, transceivers) on its own current-limited switched branch; SDRAM branch trip 200 mA (normal 70–130 mA, latch-up ≥ 270 mA), detection blanked 2 ms at switch-on or soft-start ≥ 3.1 ms, response ≤ 15 µs, off time 20 ms; trip reported as a new `last_reboot_cause` code.
- **Reasoning.** The `obc` line is unswitchable (`eps.yaml`) and a latch-up is invisible at the line (26 mA step vs 36 mA spread over 24–33.6 V); finding S6-DR-27.
- **Interfaces.** S3 (*Spacecraft Power Systems*) for option (c), an EPS heartbeat-driven cycle of the obc line; S7 and O1 for the new reboot cause.

##### E12 — Reliability placeholders `[ASSUMPTION]`
Module 2 000 FIT (as Ch 2 WE2.1), voter 100 FIT; replace with D4 parts-count values.

### From EXTENSIONS_ch09.md

#### S6 Chapter 9 — proposed EOSAT-1 extensions (for the editor)

Status: proposed 2026-12-01, awaiting the author's ruling. None changes a configuration value.

| ID (provisional) | Value | Reasoning | Consistency check |
|---|---|---|---|
| E9-1 GPS PPS to OBC | The GPS receiver delivers a PPS signal to a hardware capture input of the OBC timer, with the time message on the AOCS/OBC bus; PPS error 1 µs (assumption A9.2) | The configuration abstracts GPS discipline (`clock_gps_discipline: true`, manual 12 §6) without naming the hardware path; Ch 9 §9.3.2 needs one for the time-error budget | No config value affected; `aocs.gps_fix ≥ 2` precondition unchanged |
| E9-2 Ground time-correlation accuracy | 10 ms per correlation point after light-time correction (assumption A9.1) | Needed for the ground-sync rows of Table 9.3 and Problem 9.7; MCS performs the correlation (manual 12 §9–10) | Light time at 5° elevation is 7.04 ms, so the 10 ms figure presumes light time is corrected |
| E9-3 Payload line time stamp | Image line start latched in the payload FPGA (E8) against a counter aligned to the PPS; software stamping (1 ms, A9.3) is the fallback used in Table 9.3 | Removes the largest term of the GPS-disciplined budget | Interfaces with E8 and with P1 |

### From EXTENSIONS_ch10.md

#### S6 Chapter 10 — proposed EOSAT-1 extensions (for the editor)

Status: proposed 2026-12-01, awaiting the author's ruling.

| ID (provisional) | Value | Reasoning | Consistency check |
|---|---|---|---|
| E8 refinement: payload FPGA interface rate | The E8 payload-interface FPGA receives the focal-plane stream at the configured 244 Hz line rate: 7.995 Mpixel/s, 95.94 Mbit/s (12-bit pixels), 11.99 MB/s sustained into the 20 GB payload memory | Worked example 10.1; sized at the configured 244 Hz, which `payload.yaml` notes was set at 450 km (velocity-matched 211 Hz at 513 km), so the sizing is conservative | Matches `payload.yaml data_rate_mbps: 96`; FPGA power 1.5 W (E8) is 27 % of `payload_power_w 5.5` |
| E8 refinement: selection rationale | Flash FPGA of the RTG4 class preferred over an SRAM FPGA with scrubbing, weighted score 3.90 vs 3.35 (Table 10.2) | Records the trade so that E8 rests on an analysis, not only on a choice | Finding S6-DR-92 asks for E8 to enter the baseline |

### From EXTENSIONS_ch11.md

#### S6 Chapter 11 — proposed EOSAT-1 extensions (for the editor)

Status: proposed 2026-12-01, awaiting the author's ruling. Supports finding S6-DR-93.

| ID (provisional) | Value | Reasoning | Consistency check |
|---|---|---|---|
| E11-1 Payload FPGA health parameters | Three payload HK parameters: `payload.fpga_corr_err` (uint16, corrected EDAC/TMR-disagreement count, saturating), `payload.fpga_uncorr_err` (uint16, uncorrectable count, saturating), `payload.fpga_reset_cause` (uint8: 0 power-on, 1 watchdog, 2 commanded, 3 configuration CRC/integrity); plus an S5 event when `fpga_uncorr_err` increments. Parameter IDs to be allocated by the editor from the payload block after 0x0609 | Operators need to see the upset rate and tell radiation events from design faults (Ch 11 §11.5.2); readback counts are the in-orbit measurement that closes the radiation analysis | No existing ID used; payload `param_ids` end at 0x0609 `checksum_errors` |
| E11-2 Analysis values for an SRAM alternative (not flight) | N_c = 1e8 configuration bits; f_e = 0.10 (0.05–0.30); configuration port 32 bit at 100 MHz | Used only in Worked example 11.1 to evaluate the rejected trade option; kept as assumptions A10.1, A11.1, A11.2 rather than EOSAT-1 values | Not flight values; listed so the editor does not treat them as baseline |

### From EXTENSIONS_ch13.md

#### S6 Chapters 13–14 — EOSAT-1 extensions proposed (status: proposed 2026-12-01, awaiting the author's ruling)

| ID (provisional) | Value | Reasoning | Consistency check |
|---|---|---|---|
| E10-a Core supply | The GR712RC 1.8 V core is fed by a switching regulator from 3.3 V, not an LDO | With an LDO the board draws 3.46 W, 0.46 W over the 3 W allocation; with a buck 2.49 W (WE13.2, `ch13_derating.py`) | `tcs.yaml` OBC 3 W and `eps.yaml obc_power_w` 6.0 W unchanged |
| E10-b OBC unit temperature rating | −40 °C to +85 °C board, set by industrial-grade commercial parts; GR712RC −55…+125 °C case | Answers V1's request (V1 H3.2) to confirm the +85 °C hot rating; R-OBC-06 (−20…+70 °C) inside it | PF range −22.6…+43.0 °C leaves 17.4 K / 42.0 K |
| E10-c Processor mounting | CQFP-240 with thermally conductive pad and via field to internal planes, θcb ≈ 8 K/W `[ASSUMPTION]` | Tj 88.0 °C at +70 °C board, 22.0 K margin; leads only would leave 4.0 K | `ch13_junction_temp.py` |
| E10-d Stack-up | 8 copper layers as Figure 13.3 `[ASSUMPTION: representative]` | controlled impedance for the 80 MHz SDRAM bus, solid reference planes, heavy ground plane to the corner mounting pads | E10 (8-layer) unchanged |
| E2 (confirmation) | SDRAM EDAC is the GR712RC's 16-bit Reed–Solomon code (32 + 16 bits; three ×16 devices for 256 MiB in the parts list) | [GR712RC-DS] | as EXTENSIONS_ch04 refinement |
| A-12 Lab watchdog window | kick valid ≥ 0.5 s after the previous one (assumption for Ch 12, not a flight value) | catches a runaway loop kicking every pass; S7 owns the kick schedule | 30 s timeout from `obdh.yaml` |

Parts list for the parts count (Ch 13 WE13.3) is an assumption recorded in `ch13_parts_count.py`, not an extension.
