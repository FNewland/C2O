# Appendix F — Register of Design-Review Findings

Wherever the analysis in this book showed that EOSAT-1's configuration does not hold together, the chapter concerned presented the problem as a design-review finding: the observation, the analysis behind it, the options and a recommendation, with the configuration left unchanged. This appendix collects all of them under their final identifiers, S8-DR-01 to S8-DR-25. The first twenty-three are numbered in the order in which they first appear in the book; S8-DR-24 and S8-DR-25 were added in the review of 15 December 2026 and keep the next free numbers, although they appear in Chapters 6 and 1. Findings that two chapters raised independently are merged under one identifier. Cross-volume references use the full form (for example S8-DR-21), as the series baseline requires.

Every finding is a proposal pending the author's ruling. The column "Plan Q" links a finding to the open questions of PLAN.md; "Shared" names the other volumes that own or use the same finding, following the series baseline where it assigns an owner.

## F.1 Summary

**Table F.1** — S8 design-review findings.

| ID | Title | Chapters | Severity | Recommended option | Plan Q | Shared |
|---|---|---|---|---|---|---|
| S8-DR-01 | Which antenna the burn wire releases (deployable patches) | 1, 9, 15 | configuration | burn wire releases the UHF dipole; HIGH gated by a commissioning flag | Q1 | S1, O1, V2 |
| S8-DR-02 | Both S-band carriers on the lower edges of their allocations | 2, 15 | licensing | move inside with a coherent pair, e.g. 2205.0 / 2030.4375 MHz | — | L1 |
| S8-DR-03 | Non-coherent 2025.0 / 2200.0 MHz pair with a ranging function | 2, 6 | configuration | non-coherent with a ranging channel: two-way range, no two-way Doppler (E6) | Q4 | S5 (X2) |
| S8-DR-04 | UHF beacon in the amateur-satellite band for a non-amateur mission | 2, 13, 15 | licensing | author and L1 to rule; space-operation band as alternative | Q5 | L1 |
| S8-DR-05 | Uplink margin stated three ways (39.7 dB, "> 6 dB", 25 dB Eb/N0) | 3, 13 | documentation | "> 6 dB" as requirement floor, 39.7 dB as prediction | Q6 | O1 |
| S8-DR-06 | HIGH-rung QPSK spectral regrowth at the PA's rated output | 4, 7 | performance | back off or specify PA linearity; decide with the reference radio | Q3 | — |
| S8-DR-07 | Reed–Solomon coding gain credited as 6.0 dB; computed 3.43 dB | 5, 15 | budget | set HIGH coding gain to 3.4 dB and regenerate tables | — | O1 |
| S8-DR-08 | 5.0 W PA level implies 45.5 % efficiency and exceeds the part | 1, 7, 15 | hardware | ladder 0.25 / 1.0 / 2.0 W (E9) | Q7 | S2, S3 |
| S8-DR-09 | Transmitter DC billed by data rate, RF power by PA level | 7 | simulator | bill DC by PA level | — | S3 |
| S8-DR-10 | One thin patch cannot serve both 2025 and 2200 MHz | 8, 10, 12 | hardware | stacked dual-band patch | — | S1 |
| S8-DR-11 | UHF dipole presents about 10 Ω on the body | 9 | hardware | L-section match tuned on a winged mock-up | — | — |
| S8-DR-12 | Beacon pattern depends on the solar-array drive angle | 9, 11 | analysis / configuration | keep 0 dBi for planning, verify 14.9 dB worst margin; add wing hinge to geometry | — | S1, S3 |
| S8-DR-13 | Rectangular E1 patch cannot be dual-fed for circular polarisation | 10 | hardware | 36.0 mm square (resolved with S8-DR-10) | — | — |
| S8-DR-14 | Two-patch feed: switch or splitter | 11, 12 | configuration | latching switch, nadir patch by default | Q2 | S4, S7 |
| S8-DR-15 | "Attitude-independent 3.0 dBi" is not verifiable | 1, 11 | requirement | coverage requirement over the sphere | Q2 | S4 |
| S8-DR-16 | Dipole-to-patch coupling at the beacon's fifth harmonic | 11, 13 | analysis | diplexer receive arm carries the rejection; measure coupling | — | — |
| S8-DR-17 | Implementation-loss breakdown omits the diplexer | 12, 15 | budget | add a diplexer line to E4; update loss when units are bought | — | — |
| S8-DR-18 | Receiver front-end loss larger than E5's 0.5 dB | 12, 13 | budget | state sensitivity at the antenna port with measured loss | — | — |
| S8-DR-19 | Closed-form patch is off resonance; trim by measurement | 12 | hardware | etch long, measure and trim on an EM | — | — |
| S8-DR-20 | E11 criterion: number disagrees with its words | 13 | requirement | −144.5 dBm in 4 kHz | — | D4, V1 |
| S8-DR-21 | S-band PFD exceeds RR Table 21-4 at nominal power | 15 | licensing | power cap per rung with an attenuator step | — | L1 (E-5) |
| S8-DR-22 | RSSI thresholds written for another RSSI definition | 15 | operations | keep isotropic RSSI; thresholds relative to predicted profile | — | O1 |
| S8-DR-23 | COM-006 margin table 0.7–1.2 dB above the manual | 15 | operations | regenerate from the link-budget tool; test for divergence | — | O1 |
| S8-DR-24 | Reference transceiver's stated supply range, 11 to 28 V, ends below the top of the 24.0–33.6 V bus | 6 | hardware | none chosen; taught as a finding (ruling of 15 December 2026) | — | S3 (S3-DR-29), D2 (D2-DR-22), D4 (D4-DR-18) |
| S8-DR-25 | Beacon on the unswitchable line: after separation only a timer holds it silent | 1, 14, 15 | configuration | none chosen; V2 and S3 to rule with the author | — | V2 (V2-DR-12, V2-DR-16), S3, V1 |

Severity classes: *licensing*, the design could not be licensed as configured; *hardware*, the hardware as described would not meet its function; *budget*, a budget line is wrong but the link closes; *configuration*, the configuration is ambiguous or inconsistent; *requirement*, a requirement cannot be verified or is mis-stated; *performance*, a performance figure is at risk; *analysis*, a model input is uncertain; *operations*, an operational threshold or table is wrong; *documentation* and *simulator*, a document or the simulator disagrees with the configuration.

## F.2 Entries

### S8-DR-01 — Which antenna the burn wire releases

*Chapters 1 (§1.3.4), 9 (§9.6), 15. Provisional IDs: S8-DR-11 (Ch 1), S8-DR-33 (Ch 9).* The manual describes both S-band patches as stowed and released by one burn wire, with the HIGH rung gated on deployment, while `ttc.yaml` describes the UHF element as a deployable tape spring that also needs a release. Body-mounted patches are usual and need no release. Options: (1) keep deployable patches and add release requirements and verification; (2) the burn wire releases the UHF dipole and `antenna_deployed` becomes a commissioning gate for HIGH (recommended; used by the antenna chapters); (3) as (2) without the HIGH gate; (4) model both releases separately in the simulator. The link closes without deployment (Chapter 3; stowed case in Chapter 15). The first transmission at T+31.2 min against the CDS 45-minute rule is a separate series finding owned by V2.

### S8-DR-02 — Both S-band carriers on the lower edges of their allocations

*Chapter 2 (§2.5), Chapter 15 (§15.6.1). Provisional ID: S8-DR-21 (Ch 2).* The 2200.0 MHz downlink and 2025.0 MHz uplink are the lower band edges, so half of every emission falls outside the allocation (HIGH: 49.8 kHz below 2200 MHz, 54.2 kHz with oscillator tolerance; TC: 50.6 kHz with Doppler pre-compensation). Options: (1) coherent pair inside the bands, e.g. 2205.0 / 2030.4375 MHz, costing 0.02 dB (recommended for flight); (2) a non-coherent pair moved inward; (3) keep the round numbers for teaching with a caveat (used for the book's numbers). Analysis: `analysis/ch02_frequency_plan.py`.

### S8-DR-03 — Non-coherent pair with a ranging function

*Chapter 2, Chapter 6. Provisional ID: S8-DR-22 (Ch 2). Revised 15 December 2026.* 2025.0 / 2200.0 MHz is not a 221/240 pair (NUMBERS N5), yet the configuration commands ranging (`TTC_RANGING_START`, `TTC_RANGING_STOP`), reports `ranging_status` and lists a slant range. Options: (1) non-coherent transceiver with no ranging, range from GPS-based orbit determination (the choice of the first draft); (2) non-coherent transceiver with a ranging channel, giving two-way range and no two-way Doppler (E6 as revised; followed in this edition, in line with the configuration and S5 extension X2); (3) coherent pair and coherent transponder with a different radio class. Open: a transponder delay budget that supports the range accuracy S5 assumes; the reference radio class does not advertise a ranging channel. S5 owns the orbit-determination consequence.

### S8-DR-04 — UHF beacon in the amateur-satellite band

*Chapters 2, 13, 15. Provisional ID: S8-DR-23 (Ch 2).* The beacon fits 435–438 MHz technically, but an Earth-observation mission with an operator does not meet the amateur-service definition (RR 1.56), and the IARU coordinates such missions only on an administration's written direction [IARU_INFO]. Options: keep 437.5 MHz for teaching with the caveat, or move to a space-operation band (400.15–403 MHz), costing about 0.75 dB of path loss. Decision shared with L1 (E12).

### S8-DR-05 — Uplink margin stated three ways

*Chapter 3 (§3.7). Provisional ID: S8-DR-31 (Ch 3).* The manual's inputs give 39.7 dB at 5°; the manual states "> 6 dB"; `rfsim.yaml` fixes the uplink $E_b/N_0$ at 25 dB (about 15.4 dB of margin). Options: (1) adopt 39.7 dB and drive the simulator's uplink from the budget; (2) keep "> 6 dB" as a requirement floor with 39.7 dB as prediction (used by the book); (3) reduce the configured ground EIRP. Chapter 13 notes that the large uplink margin is what protects the receiver against terrestrial interference.

### S8-DR-06 — HIGH-rung QPSK spectral regrowth at rated PA output

*Chapter 4 (§4.6), Chapter 7. Provisional ID: S8-DR-41 (Ch 4).* If the 2.0 W rating is 1 dB below saturation, filtered QPSK has an ACPR of −22.8 dB; −30 dB needs 2.73 dB of back-off from saturation (1.34 W, 1.74 dB below the rating), costing 1.74 dB of HIGH margin; Chapter 7's model with AM/PM gives 2.94 dB. Options: back off; OQPSK (little benefit with a soft PA); GMSK (saturated operation, 152 kHz at 99 %); or specify PA linearity in the procurement specification. Linked to the choice of reference radio (Q3, E7).

### S8-DR-07 — Reed–Solomon coding gain

*Chapter 5 (§5.4), Chapter 15. Provisional ID: S8-DR-50 (Ch 5).* `ttc.yaml` credits RS(255,223) alone with 6.0 dB; the computed hard-decision gain at 10⁻⁵ is 3.43 dB, so every HIGH margin is 2.56 dB optimistic (worst case 26.0 → 23.4 dB; after the Article 21 cap of S8-DR-21, 11.3 dB). The concatenated gain agrees (7.34 against 7.5 dB). Options: (a) set 3.4 dB and regenerate the manual and tools (recommended); (b) fly the concatenated code on HIGH (199.6 kHz); (c) LDPC. Chapter 5 also notes simulator coding differences from CCSDS (no interleaving, no randomiser, RS field and convolutional output conventions) that would fail a compatibility test.

### S8-DR-08 — The 5.0 W PA level

*Chapters 1, 7, 15. Provisional ID: S8-DR-70 (Ch 7).* 5.0 W RF from the 11 W line implies 45.5 % efficiency and exceeds the reference part's 33 dBm; a real stage would need about 23 W DC and dissipate 18 W into the TT&C node. Options: (a) the researched ladder 0.25 / 1.0 / 2.0 W (E9; recommended); (b) a higher-power PA with EPS and thermal updates; (c) cap at 2 W in hardware. Flag S2, S3.

### S8-DR-09 — Transmitter DC billed by data rate

*Chapter 7. Provisional ID: S8-DR-71.* The power model bills 11 W only above 32 kbit/s and 5 W otherwise, while RF power follows the PA level, so LOW at 2 W implies 40 % efficiency and the running simulator under-bills up to 6 W while transmitting. The sizing tool already bills about 10.8 W, so sizing is safe. Options: (a) bill DC by PA level (recommended); (b) LOW = 11 W. Flag S3 and the simulator owner.

### S8-DR-10 — One thin patch cannot serve both bands

*Chapters 8, 10, 12. Provisional IDs: S8-DR-80 (Ch 8), S8-DR-41 (Ch 10, Ch 12).* A single-layer patch on 1.524 mm RO4003C has about 1–1.6 % bandwidth; the two bands are 8.3 % apart, so a patch tuned to the downlink presents a 12.8–16.2 dB mismatch at 2025 MHz (the two chapters' models bracket it). The uplink still closes, which hides the error in a budget. Options: (a) stacked dual-band patch (recommended); (b) separate receive and transmit patches per face; (c) accept and verify by test.

### S8-DR-11 — UHF dipole impedance on the body

*Chapter 9. Provisional ID: S8-DR-31 (Ch 9).* On the body the dipole presents about 10 Ω (VSWR 4.9, 2.5 dB mismatch). Options: (a) L-section match tuned on a winged mock-up (recommended); (b) larger standoff; (c) accept the loss (the beacon closes with 14.9 dB) at the cost of a 4.9:1 load on the PA.

### S8-DR-12 — Beacon pattern depends on the array drive angle

*Chapters 9, 11. Provisional ID: S8-DR-32.* The beacon's gain towards a station varies by more than 20 dB with wing angle (nadir gain +4.6 to −14.7 dBi); the worst pass margin is 14.9 dB. Options: (a) keep 0 dBi for planning and verify the pattern-based worst case (recommended); (b) move the dipole to the +Z face; (c) add the wing hinge position to `geometry.yaml` (S1, S3).

### S8-DR-13 — E1 rectangle cannot be dual-fed for circular polarisation

*Chapter 10. Provisional ID: S8-DR-42.* The 45.2 × 35.8 mm patch has its orthogonal mode at 1767 MHz. Options: (a) 36.0 mm square with a 90° hybrid (recommended); (b) a single-feed nearly-square design with a 1.4 % mode split. Resolved together with S8-DR-10.

### S8-DR-14 — Two-patch feed: switch or splitter

*Chapters 11, 12. Provisional ID: S8-DR-51.* A splitter costs 3 dB at boresight, opens nulls below −23 dBi over 1 % of the sphere and reduces the nadir-pointing HIGH margin from 24.4 to 18.7 dB; with a splitter HIGH closes in 99.0 % of attitudes. Options: (a) latching SPDT switch, nadir patch by default and in safe mode (recommended; E3); (b) splitter with `eirp_dbw` reduced by 3 dB; (c) two transmitter outputs. Switching logic is an S4/S7 interface.

### S8-DR-15 — Replace "attitude-independent 3.0 dBi" by a coverage requirement

*Chapters 1, 11. Provisional ID: S8-DR-52.* 3.0 dBi is the uniform-hemisphere bound, met by a patch only within 58.6° of boresight. Options: (a) keep 3.0 dBi in the budget and add "at least 3.0 dBi RHCP over at least 45 % of the sphere and at least −10 dBi over 100 %, in flight configuration" (recommended); (b) budget with the computed gain against elevation.

### S8-DR-16 — Dipole-to-patch coupling at the beacon's fifth harmonic

*Chapters 11, 13. Provisional ID: S8-DR-53.* Chapter 11's Friis estimate is 23.5 dB of isolation against the 30 dB Chapter 13 assumed; the beacon's harmonic-suppression requirement moves from 60.0 to 66.5 dBc without receive-arm rejection, or from 20.0 to 26.5 dBc with 40 dB. Options: (a) let the diplexer receive arm carry the rejection, which Chapter 12's full-band design does with large margin (recommended); (b) measure on the mock-up; (c) move the dipole away from the zenith face.

### S8-DR-17 — Implementation-loss breakdown omits the diplexer

*Chapters 12, 15. Provisional ID: S8-DR-61.* E4's 2.0 dB contains no diplexer (transmit arm 0.48 dB cavity to 1.93 dB ceramic), and its 0.3 dB mismatch is a mean exceeded in 44 % of phase cases. HIGH at Troll at 5° falls by about 0.9 dB. Options: (a) add a diplexer line to E4 and update `implementation_loss_db` from measurement (recommended); (b) record the shortfall against the margin; (c) an isolator at the transmitter output.

### S8-DR-18 — Receiver front-end loss

*Chapters 12, 13. Provisional ID: S8-DR-62.* The path ahead of the LNA loses 1.68 dB (cavity diplexer) or 3.73 dB (ceramic), not 0.5 dB, so the sensitivity at the antenna port is −123.7 or −121.7 dBm against E5's −124.9 dBm. Options: (a) state sensitivity at the antenna port with the measured loss (recommended); (b) relocate the LNA (needs a second diplexer); (c) keep the manual's 800 K in budgets. The EMC criterion of S8-DR-20 is defined at the receiver input and is unaffected there.

### S8-DR-19 — Patch trim by measurement

*Chapter 12. Provisional ID: S8-DR-63.* The closed-form patch is 22.6 MHz off resonance in the line model and would lose 1.72 dB at 2200 MHz. Options: (a) etch long, measure, trim on an EM (recommended); (b) full-wave design first; (c) wider-band patch (S8-DR-10).

### S8-DR-20 — E11 criterion: number disagrees with its words

*Chapter 13 (§13.3.3). Provisional ID: S8-DR-13 (Ch 13).* E11 says "−10 dB relative to the noise floor, i.e. ≤ −135 dBm in 4 kHz"; the floor is −134.5 dBm, so −135 dBm gives 2.7 dB of desense. Options: (a) correct to −144.5 dBm (0.41 dB desense; recommended, and used by Chapters 12–14); (b) keep −135 dBm and accept a receiver that fails its sensitivity in the presence of compliant interference. Raised independently in Chapter 6's log. Analysis: `analysis/ch13_desense.py`.

### S8-DR-21 — S-band PFD exceeds RR Table 21-4

*Chapter 15 (§15.2.3). Provisional ID: S8-DR-14 (Ch 15). Shared with L1 (E-5); listed in the series baseline.* At NOMINAL 2.0 W the downlink exceeds the 2200–2300 MHz PFD limit by 24.8 (SAFE), 15.2 (LOW) and 12.2 dB (HIGH), worst at nadir; by 28.8 dB at 5.0 W. Options: (a) caps of 6.6 / 60.8 / 121.6 mW, which the reference radio (24 dBm minimum) can reach only with an attenuator step of about 16 dB (recommended); (b) spread the low rungs (SAFE spread to HIGH's symbol rate gains 12.7 dB); (c) both. Margins left at Troll, 5°: 23.7 / 21.3 / 13.8 dB, or 11.3 dB on HIGH with S8-DR-07. With the 6.5 dBic boresight gain the caps need a further 3.5 dB. Analysis: `analysis/ch15_pfd.py`; agrees with L1 H3 to 0.03 dB.

### S8-DR-22 — RSSI thresholds written for another RSSI definition

*Chapter 15 (§15.3.2). Provisional ID: S8-DR-15 (Ch 15).* Telemetry RSSI is EIRP − FSPL + 30 dBm (isotropic level at the station): −117.5 dBm at zenith, −129.8 dBm at 5°. The −105 dBm degradation threshold (`ttc.yaml`) and the manual's −100 dBm "marginal" level are above every nominal value, and the AGC yellow-low limit (−66 dB) is crossed below 16.5° on every pass, with red-low 0.2 dB below the 5° value. Options: (a) keep the isotropic definition and set thresholds relative to the predicted profile (recommended); (b) redefine RSSI at the station LNA input, which makes it station-dependent. Analysis: `analysis/ch15_ops_dataset.py`.

### S8-DR-23 — COM-006 margin table disagrees with the manual

*Chapter 15 (§15.3.3). Provisional ID: S8-DR-16 (Ch 15).* COM-006's printed margins are 0.7–1.2 dB above manual 05 §3.2, `link_budget_ladder.py` and this book at every point compared (HIGH at Troll: 26.7 / 38.0 / 43.3 against 26.0 / 37.0 / 42.1 dB). Insignificant against the card's 3 and 6 dB thresholds but a source of false discrepancy reports. Options: (a) regenerate the table from the tool and add a divergence test (recommended); (b) replace the table by a reference to the generated operations data set.

### S8-DR-24 — Reference transceiver's supply range against the bus

*Chapter 6 (§6.7.2); Appendix B. Added 15 December 2026.* The reference part named in `eps.yaml` is stated for 11 to 28 V (the configuration's own comment; vendor product page). The bus runs from 24.0 to 33.6 V, 28.8 V nominal, so it is above the stated range whenever the battery is above 41.7 % state of charge on the linear voltage model, and by 5.6 V at full charge. Options: (1) obtain the datasheet and the supplier's statement on the full bus range or a higher-voltage variant; (2) a regulator or converter ahead of the radio; (3) a radio whose range contains the bus; (4) a bus the radio accepts. No option is chosen: by the author's ruling the mismatch is taught as a finding, as for the thruster's 12 to 28 V range, and the configuration is unchanged. To be confirmed against the supplier's datasheet, which was not public. Owner: S8 for the unit, S3 for the bus (S3-DR-29); D2-DR-22 and D4-DR-18 are the same finding seen from the interface requirement and the derating record.

### S8-DR-25 — The beacon's silence after separation rests on software alone

*Chapters 1 (§1.3.5), 14 (§14.4.4), 15 (§15.4.1). Added 15 December 2026.* Both transmitters sit behind the three separation switches of the series inhibit chain (SW-A and SW-B in the positive line downstream of the battery and array junction, SW-C in the return), so each has three independent RF inhibits while in the dispenser. After the switches close, the S-band transmitter is still behind the `ttc_tx` line switch, off by default, while the beacon is on the unswitchable `ttc_rx` line and is held silent only by the boot loader's timer and enable logic, which are controls. A single software fault could key it before the 45-minute wait ends; the configured sequence itself transmits at 31.67 min (V2-DR-16). Options: (1) accept, and state in the launch ICD which phase the inhibits protect; (2) a latching switch in the beacon PA feed, closed once by the timer; (3) a hardware delay started by the separation switches. No option is chosen; the decision belongs to V2 and S3 with the author.

## F.3 Provisional-to-final mapping for the editor

The chapters were drafted in parallel and used provisional numbers by chapter range, some of which collided (S8-DR-31 in Chapters 3 and 9; S8-DR-41 in Chapters 4, 10 and 12). Chapters 13–15, the front and back matter and the appendices already use the final numbers. For Chapters 1–12 the mapping, which depends on the file, is applied by `analysis/ch15_dr_renumber.py` (dry run by default; `--apply` rewrites the chapter files and the CHANGES logs):

**Table F.2** — Provisional to final identifiers.

| File(s) | Provisional | Final |
|---|---|---|
| Ch 1 | S8-DR-11 | S8-DR-01 |
| Ch 2 | S8-DR-21 / 22 / 23 | S8-DR-02 / 03 / 04 |
| Ch 3 | S8-DR-31 | S8-DR-05 |
| Ch 4 | S8-DR-41 | S8-DR-06 |
| Ch 5 | S8-DR-50 | S8-DR-07 |
| Ch 7 | S8-DR-70 / 71 | S8-DR-08 / 09 |
| Ch 8 | S8-DR-80 | S8-DR-10 |
| Ch 9–12 | S8-DR-31 / 32 / 33 | S8-DR-11 / 12 / 01 |
| Ch 9–12 | S8-DR-41 / 42 | S8-DR-10 / 13 |
| Ch 9–12 | S8-DR-51 / 52 / 53 | S8-DR-14 / 15 / 16 |
| Ch 9–12 | S8-DR-61 / 62 / 63 | S8-DR-17 / 18 / 19 |
| Ch 13 (as drafted) | S8-DR-13 | S8-DR-20 |
| Ch 15 (as drafted) | S8-DR-14 / 15 / 16 | S8-DR-21 / 22 / 23 |
