# P2 — RF Payloads: EOSAT-1 extensions

EOSAT-1 is an optical mission and carries no RF payload. P2 defines one design-study variant,
**EOSAT-1/AIS**: the flown EOSAT-1 bus, orbit, TT&C, power system, ground network and operations,
plus a hosted AIS receiver. The values below are the only additions. They do **not** change
`sim/configs/eosat1/`; the simulator baseline (12.0 kg dry, the existing power lines and HK
structures) stays as it is, and everything in the book that is not about the variant uses the
baseline unchanged. Each extension is marked `[EXTENSION]` where first used in the text.

What-if studies in Chapters 7, 9, 10, 11 and 13 (ADS-B patch, radiometer, RO, GNSS-R, SAR) are
worked on the same bus but are **not** extensions: their inputs are labelled `[ASSUMPTION]` in
NUMBERS.md and nothing in them is carried into EOSAT-1/AIS.

Baseline consulted: C2O commit `77a9368`, sim configuration identical to the O1 number-log
baseline `2373ae0`.

---

## E1 — AIS payload unit and its power line

| Item | Proposed value |
|---|---|
| Function | Receive-only AIS on AIS 1 (161.975 MHz) and AIS 2 (162.025 MHz); long-range channels 75/76 (156.775 / 156.825 MHz) as an option |
| Architecture | Two front ends (one per antenna, E2/E3) into a 2RX software-defined radio built on an AD9361-class RFIC with an FPGA/SoC for channelisation and GMSK demodulation |
| DC power | **3.5 W** while receiving [estimated] |
| EPS line | New switchable line `rf_payload`, default OFF, placed **first** in the load-shed order (ahead of `payload`) |

**Reasoning.** AIS from orbit needs simultaneous reception on both channels, wide dynamic range and
on-board demodulation, which an SDR provides. Power is estimated bottom-up: two PSA4-5043+ LNAs at
5 V × 56 mA = 0.56 W (MC-PSA4); an AD9361-class transceiver in 2RX receive-only use and a small
FPGA/SoC with memory about 2.5–3 W together [estimated from the class; to be replaced by a flight-board
datasheet]. 3.5 W rounds up. A separate line keeps the payload independently switchable from the
imager (`payload`) and the cooler; shedding it first is consistent with its being the lowest-value
load during a power emergency.

**Source.** AD9361 (frequency coverage 70 MHz–6 GHz, 12-bit ADCs); MC-PSA4 (LNA current);
ITU-M1371 (channels).

**Consistency check.**
- Power: O1 number log, nominal worst-beta profile, generation 45.1 W, load 22.9 W, margin 22.2 W.
  With E1 continuous: margin 18.7 W, ratio 1.71 (NUMBERS H6), against 1.70 for the existing
  `nominal_imaging` profile, which already adds 3.6 W. The power system has flown that increment.
- Load shed: `simulation.yaml` eps.load_shed.order is `[payload, fpa_cooler, ttc_tx, aocs_wheels,
  prop]`; E1 proposes `[rf_payload, payload, ...]` with a level above 28.4 V (e.g. 28.6 V), for the
  editor to set. This is a proposal for a variant configuration only.
- Frequency: 161.975 MHz is far from both EOSAT-1 transmitters (437.5 MHz UHF beacon,
  2200 MHz S-band, `subsystems/ttc.yaml`); the harmonic and IM search of WE4.1 checks this.

## E2 — AIS antennas

| Item | Proposed value |
|---|---|
| Type | Two deployable quarter-wave tape-spring monopoles, linear polarisation |
| Length | λ/4 at 161.975 MHz = **0.463 m** each |
| Gain | **0 dBi** used in budgets (pattern applied in Ch. 3) |
| Monopole X | Root (0.05, 0.0, −0.15) m on the +X face near the nadir end, deployed along +X |
| Monopole Z | Root (−0.04, 0.09, 0.183) m on the +Z (zenith) face, deployed along +Z |
| Deployment | Burn-wire release after the UHF dipole, in LEOP |

**Reasoning.** Two orthogonal monopoles give polarisation and pattern diversity; NorSat-1 flew two
orthogonal monopoles and roughly doubled its ship count over one antenna in a busy area
(ERIKSEN2019). The +Z monopole's pattern has its null at nadir and its maximum toward the limb, where
ships are farthest (14.1 dB weaker, NUMBERS H1) and most numerous per unit solid angle; the +X
monopole covers nadir. 0 dBi is the figure EOSAT-1 already uses for its UHF dipole
(`subsystems/ttc.yaml` beacon.sc_gain_dbi 0.0) and is conservative for a monopole on a small body.

**Source.** ERIKSEN2019; `geometry.yaml`; ITU-M2084 (horizon gain of 1.6 dBi in its budget).

**Consistency check.**
- Faces: `geometry.yaml` puts the UHF dipole at (−0.05, 0, 0.15) along −X, the S-band patches at
  ±Z, the wings on ±Y and the imager on −Z. Monopole X avoids all of them; monopole Z shares the +Z
  face with the zenith S-band patch and star trackers.
- Fields of view (NUMBERS S1): minimum angle from each sensor boresight to any point of the
  monopoles is 19.5° for st1 and 39.9° for st2 (half-FOV 6.0°), 93.7° and 164.9° for the imager
  (half-FOV 14.9°). No intrusion.
- Open item: the zenith monopole sits about 0.09 m from the zenith S-band patch; its effect on the
  patch pattern at 2200 MHz must be assessed (Ch. 3 problem; author question 3).

## E3 — AIS receive front end

| Item | Proposed value |
|---|---|
| LNA | PSA4-5043+ class: NF **0.75 dB**, gain 18–25 dB at VHF |
| Preselector | SAW band-pass at 162 MHz, 2 dB insertion loss [ASSUMPTION], after the LNA in the baseline design (trade in Ch. 2/4) |
| Cable antenna–LNA | 0.3 dB [ASSUMPTION] |
| Channel noise bandwidth | **25 kHz** per AIS channel |
| Antenna temperature | **290 K** (antenna sees Earth) |

**Reasoning.** The PSA4-5043+ is publicly documented from 50 MHz (NF 0.73 dB) to 4 GHz
(0.75 dB at 1 GHz); 0.75 dB is used at 162 MHz as the conservative value. A nadir-facing VHF antenna
sees a warm Earth, so 290 K dominates T_sys (344.7 K with the LNA, NUMBERS H1).

**Source.** MC-PSA4; ITU-M1371 (25 kHz channels).

**Consistency check.** No conflict with configs (the payload is new). The LNA supply (5 V) is
assumed available from the payload line's regulator.

## E4 — Payload data storage

| Item | Proposed value |
|---|---|
| Storage | Memory segment **7** of the payload mass memory (one of 8, 2500 MB) |

**Reasoning.** `subsystems/payload.yaml` defines total_storage_mb 20000 in num_memory_segments 8.
Reserving one segment keeps the imager's seven and gives AIS 52 days of decoded data at the assumed
rate (2500 MB / 48 MB per day).

**Consistency check.** Valid segment range 0–7 per the payload.yaml comment; whether segment 7 is
currently used by any procedure must be checked before a simulator variant is built.

## E5 — AIS data products

| Item | Proposed value |
|---|---|
| Decoded record | **48 bytes**: 168-bit message payload (21 B) plus channel, receive time, Doppler, RSSI and quality tags |
| Raw IQ snapshot mode | 2 channels × 48 kS/s complex × 16-bit I and Q = **384 kB/s** |
| Downlink | Decoded records on VC1 playback at LOW or HIGH; IQ snapshots only on HIGH passes |

**Reasoning.** Decoded records are the product users want; IQ snapshots support on-ground
de-collision and in-orbit calibration (Ch. 6, 14). The message rate of 10⁶ per day is an assumption
of the order reported for NorSat-class receivers and is kept in NUMBERS as `[ASSUMPTION]`.

**Consistency check.** `subsystems/ttc.yaml` tm_rate_tiers: LOW 16 kbit/s, HIGH 128 kbit/s (HIGH
requires DOWNLINK mode and is scheduled above 10° elevation). Daily capacity 46.4 MB at LOW and
370.8 MB at HIGH (NUMBERS H5). Decoded AIS at 48 MB/day needs HIGH passes or a reduced duty;
`rfsim.yaml` vc_playback 1 already carries stored data.

## E6 — Mass

| Item | Proposed value |
|---|---|
| Added mass | **0.30 kg** [estimated]: SDR board 0.10, two LNA/filter modules 0.05, two monopoles with deployers 0.10, harness 0.05 |

**Reasoning.** Class estimate for a CubeSat SDR payload and tape-spring antennas; replace with
datasheet masses once parts are chosen.

**Consistency check.** Baseline dry mass 12.0 kg (`subsystems/prop.yaml` sc_dry_mass_kg,
`subsystems/aocs.yaml` mass_properties.mass_kg). The variant would be 12.3 kg dry, 12.7 kg wet,
which conflicts with the baseline if applied to it. The variant is therefore a paper design and its
mass is booked against an unstated system margin. Author question 2.

## E7 — Payload modes, commands and housekeeping

| Item | Proposed value |
|---|---|
| Modes | OFF, STANDBY (SDR booted, not demodulating), RECEIVE (decode, store records), CAPTURE (RECEIVE plus IQ snapshot), CALIBRATE (internal noise source on, Ch. 14) |
| HK parameter IDs | **0x0D00–0x0D0F** (mode, board temperature, LNA currents, messages per minute per channel, noise floor per channel, store fill, IQ capture flag, antenna deployed bits), subject to editor allocation |
| HK structure | One new structure at 8 s, like the existing Payload structure |

**Reasoning.** Mirrors the imager's OFF/STANDBY/IMAGING/CALIBRATION pattern (O1 Ch. 2.8) so the
payload position's procedures read the same way.

**Consistency check.** A search of `sim/configs/eosat1/` found no parameter in 0x0D00–0x0DFF
(0x0C01–0x0C04 are mission-phase error codes, 0x0F00– is in use). Allocation belongs to the editor.

## Chapter extension notes and proposed amendments (merged at review, 2026-12-03)

Proposals raised while drafting, appended by chapter. None is adopted into E1–E7 above until the author rules on the design-review finding named; provisional finding numbers are replaced by the final `P2-DR-nn` identifiers of Appendix F.

<!-- merged from analysis/EXTENSIONS_ch01.md -->
### P2 Chapter 1 — EOSAT-1 extension notes

No new extensions. Chapter 1 uses E1–E7 as defined in EOSAT1_EXTENSIONS.md and marks the variant
[EXTENSION] at first use (§1.5.2).

Proposed refinement for the editor (not a new value): E1's load-shed level for `rf_payload`, quoted in the
text as "above 28.4 V (28.6 V, for example)", remains for the editor to set.

<!-- merged from analysis/EXTENSIONS_ch02.md -->
### P2 Chapter 2 — EOSAT-1 extension notes

No new extensions. Values used: E1 (161.975 MHz), E2 (0 dBi), E3 (NF 0.75 dB, 25 kHz, 290 K; SAW 2 dB after
the LNA, cable 0.3 dB as [ASSUMPTION]). Chapter 2 also records that the PSA4-5043+ data sheet interpolated to
161.975 MHz gives NF 0.69 dB and gain 23.7 dB; E3's 0.75 dB is kept as the conservative budget value.

<!-- merged from analysis/EXTENSIONS_ch03.md -->
### P2 Chapter 3 — EOSAT-1 extension notes

#### Proposed change to E2 (from finding P2-DR-03)

| Item | E2 now | Proposed |
|---|---|---|
| Monopole Z direction | +Z (vertical) from root (−0.04, 0.09, 0.183) m | Tilted 12° toward +Y: unit vector (0, sin 12°, cos 12°) = (0, 0.208, 0.978), same root |

**Reasoning.** The vertical element enters star tracker st1's 25° baffle exclusion cone (geometry.yaml
star_tracker_earth_exclusion_deg) over its top 0.112 m (minimum angle 19.5°). No root position on the +Z
face clears the cone for a vertical element (needs 0.216 m lateral offset; 0.189 m available). Tilting
toward −X clears it from 10.6° but moves the monopole's null into the along-track region where the +X
monopole is weak (20° tilt: diversity worst point 1.39 dB below the 0 dBi horizon level, 71 % of area at
≥ 0 dBi). Tilting toward +Y clears it from 6.8°; 12° gives 29.4° (st1) and 29.8° (st2), diversity worst
point +0.16 dB, 93.6 % of area at ≥ 0 dBi, and 0.123 m clearance from the +Y wing's swept volume.
Fields of view remain clear. Scripts: `analysis/ch03_fov_clearance.py`, `analysis/ch03_antennas.py`
(tilt_cases).
The chapter text uses the E2 layout as it stands and presents the
tilt as the recommended option; the editor decides.

#### Modelling assumption recorded (not an extension)

Monopole patterns are modelled as half-wave-dipole patterns along each axis (2.15 dBi peak); the budget
value stays 0 dBi. To be replaced by a NEC-class model of the body.

<!-- merged from analysis/EXTENSIONS_ch04.md -->
### P2 Chapter 4 — EOSAT-1 extension notes

#### Proposed change to E3 (from finding P2-DR-04)

| Item | E3 now | Proposed |
|---|---|---|
| Pre-LNA filtering | None (SAW after LNA) | Seventh-order LC low-pass, cutoff 230 MHz, passband loss 0.3 dB [ASSUMPTION], ahead of the LNA; SAW stays after the LNA |

**Reasoning.** With an assumed 20 dB isolation, the 1.0 W UHF beacon reaches the unprotected LNA at
+10.0 dBm, 12.0 dB above its input P1dB (−2.0 dBm at 437.5 MHz, MC-PSA4), 2880 times a day. The filter
rejects 437.5 MHz by 39.1 dB (ideal) and costs 0.30 dB of system noise: T_sys 371.3 → 397.9 K, still below
the 400 K of IR-RF-01 (Ch. 1 Table 1.5) with 2.1 K to spare; horizon margin 8.6 dB. Script:
`analysis/ch04_front_end.py`.

#### Values used, not extensions

OBC clock 80 MHz (series baseline); antenna isolations 20 dB (beacon) and 30 dB (S-band), SAW stopband
40 dB, LO phase noise and TCXO stability are [ASSUMPTION] in NUMBERS_ch04.md, to be replaced by
measurement or data sheets.

<!-- merged from analysis/EXTENSIONS_ch05.md -->
### P2 Chapters 5–8 — proposed extension amendments (no new extension numbers)

| Ext | Proposal | Basis |
|---|---|---|
| E1 | Keep 3.5 W. Bottom-up estimate 3.24 W (Ch. 5 WE5.3); FPGA may draw up to 1.72 W before E1 is exceeded. Add STANDBY power 0.94 W [estimated]. | `ch05_adc_sdr.py` G |
| E1 | Make channels 75/76 (message 27) baseline, not option: four more DDC chains, no hardware (P2-DR-08). | `ch06_ais.py` G2 |
| E2 | Correct the reasoning: NorSat-1's second antenna raised messages ×1.83 and ships ×1.51 in the Mediterranean, ships ×1.01 in the N. Atlantic; not "roughly doubled ship count" (P2-DR-07). Design unchanged. | ERIKSEN2019 Table 4 |
| E5 | Note: downlink share of decoded AIS is 24.4 % of the refined HIGH capacity (196.4 MB/day), not 13 % (P2-DR-06). Optional 32-byte routine record (16 %). | `ch05_adc_sdr.py` A |

<!-- merged from analysis/EXTENSIONS_ch15.md -->
### P2 Chapters 13–15 — proposed EOSAT-1/AIS additions (no new extension numbers)

All are proposals for the editor and the simulator maintainers; none changes `sim/configs/eosat1/`.

| Ext | Proposal | Basis |
|---|---|---|
| E7 | HK structure **SID 13** at 8 s for 0x0D00–0x0D0F (SIDs 1–9, 11, 12 in use; 10 removed per `telemetry/hk_structures.yaml`). Parameter list and limits: Ch. 15 Table 15.2 (0x0D0B line current, 0x0D0C SEU corrections, 0x0D0D mean frequency offset, 0x0D0E CRC-fail ratio, 0x0D0F last command status added to E7's list). | `ch15_day_plan.py` |
| E7 | Commands under prefix `RFP_` (SET_MODE, SET_CHANNELS, CAPTURE, CALIBRATE, ANT_RELEASE arm/fire, RESET_COUNTERS); function IDs for the editor. Mode codes 1 STANDBY, 2 RECEIVE, 3 CAPTURE, 4 CALIBRATE. | Ch. 15 §15.1.3 |
| E1 | `rf_payload` as a new EPS line index (configuration uses 0–8); overcurrent threshold 0.18 A (150 % of 3.5 W at 28.8 V). | `simulation.yaml` convention |
| E7 | CALIBRATE: internal noise source ENR ≈ 5 dB at the LNA input (floor rise 5.19 dB). | `ch14_yfactor.py` |
| — | Commissioning card COM-0xx (draft in Ch. 15 WE15.3), after COM-006/COM-007. | O1 card format |
| IR | IR-RF-01 relaxed to 420 K plus a sensitivity requirement (−118.8 dBm at 20 % PER) — P2-DR-09; IR-THM-01 values to S2 — P2-DR-10. | Ch. 14 |
