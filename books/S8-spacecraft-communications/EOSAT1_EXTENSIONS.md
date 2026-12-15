# S8 — EOSAT-1 extensions

Values S8 needs that `sim/configs/eosat1/` does not define. Each is proposed once here, marked `[EXTENSION]` where first used in the text, and kept consistent with the configuration. None changes a configured value. Numbers marked (N…) are computed in `analysis/00_baseline_check.py` and recorded in NUMBERS.md. The editor reconciles these with other volumes; the ones that touch S1 (structure), S2 (thermal), S3 (power) and L1 (licensing) are flagged.

| ID | Item | Proposed value | Reasoning | Source | Consistency check with the configs |
|---|---|---|---|---|---|
| E1 | S-band patch construction | Single-layer square-ish microstrip patch, 45.2 × 35.8 mm, on Rogers RO4003C (εr 3.55, h 1.524 mm), ground plane = the 100 × 226 mm ±Z face panel; RHCP by a 90° hybrid dual feed. | Gives a concrete radiator to analyse in Ch 10 and simulate in Ch 11. Dimensions from the Hammerstad/Balanis closed form (N6). RHCP matches the circular polarisation CCSDS 401 assumes for the space-to-Earth link and the 0.3 dB polarisation loss in ttc.yaml. | CCSDS401 §2.3.5; closed-form patch design derived in Ch 10; full-wave check with OPENEMS. Substrate values: manufacturer datasheet to be cited in Ch 10 when fetched. | Fits inside the ±Z face (geometry.yaml positions the patches at ±0.183 m on Z). Does not change `sc_gain_dbi`. |
| E2 | Single-patch pattern | Boresight 6.5 dBic, cos^q power pattern with q = 1.23 over the forward hemisphere; −10 dBi floor behind the ground plane. | A pattern is needed for attitude-dependent margins and for the two-patch interference analysis in Ch 11. 6.5 dBic is a typical single CubeSat S-band patch; the cos^q form gives 3.0 dBi at 58.6° off boresight (N6), so the configured 3.0 dBi becomes the guaranteed gain inside a 58° cone of each patch. | Patterns in DESCANSO8 and YUEN82 Ch 8; NASA_SOA9 Table 9-2 for product class. Product boresight figures to be taken from a public datasheet when one is fetched. | Keeps `sc_gain_dbi: 3.0` as the budget value inside each patch's coverage cone. Outside the cones, Ch 3 and Ch 11 compute margins from the pattern; with 26 dB of worst-case margin (N2) the HIGH rung at Troll still closes wherever the pattern exceeds 3.0 − 26.0 = −23 dBi. |
| E3 | Two-patch feed | SPDT RF switch selecting zenith or nadir patch (0.5 dB insertion loss, inside the 2.0 dB implementation loss), selected by the OBC from attitude; splitter option analysed as the alternative. | ttc.yaml credits each patch with full EIRP, which is true only if one patch at a time is fed. An equal splitter costs 3.01 dB per patch (N6) and creates an interference ripple where both patterns overlap. | Feed-network analysis in Ch 11–12 (SKRF for the cascade). | No config change if the switch is adopted; if the author prefers a splitter, `eirp_dbw` or `implementation_loss_db` must drop by 3.0 dB (open question Q2). |
| E4 | Implementation-loss breakdown | 2.0 dB = 0.5 dB coax and two SMA connectors + 0.5 dB RF switch (E3) + 0.3 dB mismatch (VSWR 1.5:1 at each patch) + 0.7 dB modem implementation (filtering, phase noise, quantisation). | ttc.yaml states feed and cable loss are "inside implementation_loss_db" without a breakdown; Ch 12 needs one. | Mismatch loss −10 log(1 − |Γ|²) derived in Ch 12; cable data from a public coax datasheet to be cited there. | Sums to the configured 2.0 dB; changes nothing in the budget. |
| E5 | Spacecraft receiver | Noise figure 3.5 dB; antenna temperature 290 K; front-end loss 0.5 dB → T_sys 649 K; sensitivity −124.9 dBm at 4 kbit/s and 9.6 dB (N3); maximum input −50 dBm; acquisition range ±60 kHz; reference oscillator TCXO ±2 ppm (±4.4 kHz at 2200 MHz). | The manual gives T_sys 800 K with no derivation; Ch 6 needs a noise-figure chain and a receiver specification. ±60 kHz covers the ±47.4 kHz uplink Doppler (N5) plus oscillator error. | Noise cascade derived in Ch 6 (O2 Ch 5 for the ground-side treatment); Doppler from N5. | 649 K is 0.9 dB better than the manual's 800 K, so the manual figure is retained in budgets as conservative. Received power at 5° is −84 dBm, inside the dynamic range. |
| E6 | Transponder mode | Non-coherent transceiver with a ranging channel (revised 2026-12-15): the ranging signal is turned around on the transceiver's own downlink carrier, giving two-way range at the five stations; no coherent loop and no two-way Doppler. `range_km` (0x0509) is the ground's product. Transponder delay calibrated before launch; its value and stability are open. Coherent alternative (221/240 with uplink 2025.833 MHz) described as the design option for a mission that needs two-way Doppler. | 2025.0/2200.0 MHz is not a 221/240 pair (N5). The configuration provides ranging: `TTC_RANGING_START` and `TTC_RANGING_STOP` in `tc_catalog.yaml`, `ranging_status` (0x0508), manual 05 and 07. S5 extension X2 uses two-way range through the transponder and no range-rate. The first draft of E6 (no ranging, range from GPS-based orbit determination) contradicted both. | CCSDS401 §2.6.1; CCSDS414_1; DSN214; ECSS_E50_02. | Leaves `ul_freq_mhz` and `dl_freq_mhz` unchanged and agrees with the ranging commands and with `range_km` being marked ground-derived in `parameters.yaml`. Open with S5: a delay budget for the 10 m noise and 5 m bias that X2 assumes; the reference radio class does not advertise a ranging channel (to be confirmed against its datasheet). |
| E7 | Modem and coding implementation | CCSDS-compliant BPSK/QPSK modem with r = ½ K = 7 convolutional encoder and RS(255,223) in the transceiver FPGA; pseudo-randomiser per CCSDS131 Issue 6; telecommand decoding BCH(63,56) per CCSDS231 (LDPC option discussed). | Ch 5–6 need to say where each function lives. The configured tiers specify BPSK/QPSK and CONV_RS. | CCSDS131, CCSDS231, CCSDS132, CCSDS232. | Matches ttc.yaml tiers and rfsim.yaml (BCH CLTU, RS, conv). The reference EnduroSat part is GFSK, 10–125 kbit/s (ES_SBAND), so the text names it for mass and power only and treats the modem as generic (open question Q3). |
| E8 | UHF beacon antenna | Half-wave tape-spring dipole, each arm 0.170 m (geometry.yaml `length_m` read as arm length), 0.343 m tip to tip, fed through a balun; linear polarisation; released by a redundant burn wire. | geometry.yaml's 0.17 m equals λ/4 at 437.5 MHz (N6); a 0.17 m total length would be a quarter-wave dipole with very low radiation resistance, which no flight beacon uses. | ES_UHFANT, ISIS_ANT (tape-spring, burn-wire release); dipole theory in Ch 9. | No config change; a note to the simulator owner to rename `length_m` to `arm_length_m` would remove the ambiguity. |
| E9 | PA operating points for the book | All S-band budgets at NOMINAL 2.0 W RF (as ttc.yaml's reference); DC-to-RF efficiency 18.2 % at 2.0 W / 11 W; 9.0 W dissipated into the TT&C thermal node during transmission (S2). Researched ladder 0.25 / 1.0 / 2.0 W RF used in Ch 7 problems. | ttc.yaml's 5.0 W HIGH level implies 45.5 % efficiency and exceeds the reference part's 33 dBm ceiling; the file itself flags this. | ES_SBAND (33 dBm, 11 W at 12 V); ECSS_Q30_11 for derating. | Matches eps.yaml 11 W and tcs.yaml's 0.85 heat fraction within 0.35 W. **Flag S2, S3.** |
| E10 | Cable and connector set | 0.086-in semi-rigid or flexible low-loss coax (e.g. RG-405 class), SMA connectors, < 0.3 m runs on the S-band chain; MMCX on the UHF dipole board. | Ch 12 needs a physical feed chain to compute E4's loss and to discuss multipactor and passive intermodulation. | Datasheet to be fetched for Ch 12 (open item, not yet cited). | Inside E4's 0.5 dB. **Flag S1** (harness routing). |
| E11 | EMC baseline | RE102-type radiated-emission limit tailored to protect the S-band receiver (desensitisation criterion: in-band interference ≤ −10 dB relative to receiver noise floor, i.e. ≤ −135 dBm in the 4 kHz TC bandwidth); conducted-emission limits per ECSS_E20_07 on the ttc_tx line. | Ch 13 needs a quantified self-compatibility criterion; a 1 dB desense corresponds to interference 6 dB below noise, so −10 dB gives 0.4 dB desense. | ECSS_E20_07, MIL461G, GEVS. | Uses E5's noise floor; no config change. **Flag D4, V1.** |
| E12 | UHF beacon band (pending L1) | Keep 437.5 MHz for the teaching baseline; Ch 2 and Ch 15 present the 400.15–401 MHz / 401–403 MHz space-operation alternative and the IARU rule that a non-amateur mission is coordinated only on an administration's written direction. | IARU_INFO: an Earth-observation mission with an operator and data users does not fit the amateur-service definition (RR 1.56). | ITU_RR, IARU_INFO, IARU_SAT, ISED_CPC. | No config change now; a band change would move `beacon.dl_freq_mhz` and shift the N4 margin by 20 log(f_old/f_new), under 1 dB for any 400–403 MHz choice; the exact value is to be scripted once L1 rules. **Flag L1** (open question Q5). |

Keep-list for the editor: E1–E5 and E8 are needed for any S8 chapter to work; E6, E7, E9 and E12 depend on author rulings (Q2–Q5, Q7); E10–E11 are low-risk detail.


# Extensions and amendments proposed during drafting (merged from `analysis/EXTENSIONS_chNN.md`, review pass 2026-12-03)

## S8 Chapter 1 — Proposed EOSAT-1 extensions

Format as `EOSAT1_EXTENSIONS.md`. Provisional ID; the editor assigns the final E-number.

| ID | Item | Proposed value | Reasoning | Source | Consistency check with the configs |
|---|---|---|---|---|---|
| E-ch01-1 | RF margin policy | (1) ≥ 3 dB margin after stacking all adverse tolerances, at the 5° mask, at the lowest-G/T station; (2) telemetry links mean − 2σ > 0 dB and telecommand link mean − 3σ > 0 dB by the design-control-table method; (3) rungs used only above a ground-policy elevation (HIGH, 10°) assessed at that elevation for operational margin and at 5° for information. | Chapter 1 needs a stated policy to write RF-07 and RF-16, and Chapter 3 applies it. The statistical criterion is the JPL design-control-table practice; the 3 dB worst-case floor is common small-spacecraft practice and sits above O1's operational thresholds (3 dB to start, 2 dB to continue). | YUEN82 §1.3.2.3 (n = 3 command, n = 2 telemetry); O1 Chapter 10. | No config change. All EOSAT-1 links meet it with > 20 dB to spare (NUMBERS_ch03.md). Flag D2 (margin policy owner). |

## S8 Chapter 4 — Assumptions to be replaced by measured data (no new extension)

Chapter 4 adds no EOSAT-1 extension. It uses two assumptions that the PA characterisation of Chapter 7 (or the selected part's datasheet) must replace, recorded here so the editor can decide whether they become extensions:

| Provisional ID | Item | Value used | Used in |
|---|---|---|---|
| A-ch04-1 | PA saturation relative to the 33 dBm (2.0 W) rating of E9 | rating = 1 dB below saturation (Psat 34 dBm) | Worked Example 4.2, S8-DR-41 |
| A-ch04-2 | PA AM/AM model | Rapp, p = 2, no AM/PM | Worked Example 4.2, Figure 4.3 |

## S8 Chapter 6 — proposed EOSAT-1 extensions

Proposed for the editor to merge into EOSAT1_EXTENSIONS.md (provisional IDs; no configured value changes).

| ID (prov.) | Item | Proposed value | Reasoning | Consistency |
|---|---|---|---|---|
| E5a | E5 reference plane | T_sys 649 K is referred to the receiver input (after the 0.5 dB front-end loss); at the antenna port it is 728.5 K. G/T −25.6 dB/K at either plane. | Avoids quoting 649 K against the antenna-port gain (0.5 dB error). | Same G/T both planes; manual 800 K kept in budgets as conservative (−26.0 dB/K). |
| E5b | Acquisition window basis | ±60 kHz at end of life: Doppler ±47.4 kHz + TCXO ±2 ppm at 2025 MHz (±4.05 kHz, not the ±4.4 kHz at 2200 MHz) + ageing ≤ 1 ppm/yr over 3 years; ground Doppler pre-compensation used in routine passes. | Ch 6 WE 6.2: guard 8.56 kHz BOL, 2.49 kHz EOL. | No config change. |
| E5c | Carrier loop | Costas loop, B_L ≈ 300 Hz at 4 kbit/s; FFT acquisition (10 ms, 100 Hz bins). | Tracks 705.6 Hz/s with 0.8° error; 0.15 dB phase-noise loss with rfsim 10 Hz linewidth. | Uses `rfsim.yaml` `phase_noise_linewidth_hz`. |
| E5d | Transmit rejection at receiver port | ≥ 63 dB at 2200 MHz (blocking; LNA input P1dB −20 dBm assumed); receive-band TX noise per Ch 12/13. | Ch 6 §6.2.4. | Flag Ch 12, 13. |

## S8 Chapter 7 — proposed EOSAT-1 extensions

Provisional; no configured value changes.

| ID (prov.) | Item | Proposed value | Reasoning | Consistency |
|---|---|---|---|---|
| E9a | PA thermal path | Final-stage dissipation 6.0 W at 2 W RF (E9 breakdown 2.0/1.0/8.0 W); θjc 6 K/W, θcase-node 2 K/W; derated Tj limit 150 °C pending ECSS-Q-ST-30-11 line for the chosen part. | Ch 7 WE 7.4: Tj 103 °C at the 55 °C yellow limit. | Uses tcs.yaml node and mcs/limits.yaml 0x050F. **Flag S2.** |
| E9b | Harmonic requirement | ≤ −60 dBc (2nd, 3rd); 6th-order 0.1 dB Chebyshev transmit filter (or diplexer TX filter) with fc 2500 MHz. | Ch 7 §7.5; to be reconciled with the ITU-R SM.329 space-service limit in Ch 13. | **Flag Ch 12, 13.** |
| E9c | Linearity design target | HIGH-rung QPSK at ≥ 3 dB output back-off for ACPR ≤ −30 dBc (illustrative Rapp p = 2 model). | Ch 7 §7.3.3. | Supplier AM/AM-AM/PM data to replace the model. |
| E9d | DC by PA level (if S8-DR-71 option a adopted) | 0.25 / 1.0 / 2.0 W RF → 4.0 / 7.0 / 11.0 W DC (first approximation). | Ch 7 §7.6.4. | Changes eps_basic keying (simulator owner, S3). **Flag S3.** |

## EOSAT-1 extensions proposed in Chapters 9–12 (for the editor to merge)

| ID | Item | Proposed value | Reasoning | Consistency with configs |
|---|---|---|---|---|
| X9-1 | UHF dipole orientation and standoff | Arms deploy along ±Y across the −X face, centred at geometry.yaml (−0.05, 0, 0.15) m, 15 mm standoff; tape width 5 mm (equivalent radius 1.25 mm, assumption) | geometry.yaml gives position, "boresight" −X and arm length only; a body model needs the arm direction | No config change; geometry.yaml could add `axis: [0, 1, 0]` |
| X9-2 | UHF dipole matching network | Low-pass L-section on the antenna board, 9.2 nH series / 14.3 pF shunt (design start), final values tuned on a winged mock-up | MoM gives 10.3 − j5.1 Ω on the body (VSWR 4.9) | Inside the beacon's 2.0 dB implementation loss |
| X10-1 (amends E1) | S-band patch shape | 36.0 mm square (closed form; 36.35 mm after line-model retune), dual probe 13.3–13.4 mm from adjacent edges, 90° hybrid | E1's 45.2 × 35.8 mm rectangle has its orthogonal mode at 1767 MHz and cannot be dual-fed for CP (S8-DR-42) | Fits the ±Z faces; final trim by measurement (S8-DR-63) |
| X12-1 (amends E4) | Diplexer in the implementation loss | Full-band diplexer, RX arm N = 8, TX arm N = 6 (0.1 dB Chebyshev); TX-arm loss 0.48 dB (cavity) to 1.93 dB (ceramic) to be added to E4 | E4 omits the diplexer (S8-DR-61) | Would raise `implementation_loss_db` once measured |
| X12-2 (amends E5) | Receiver front-end loss | 1.68 dB ahead of the LNA (switch, cable, connectors, cavity diplexer RX arm); sensitivity −123.7 dBm at the antenna port | E5's 0.5 dB covers less than the chain (S8-DR-62) | Uplink margin absorbs it |

Assumptions (not extensions) used: wing root at the ±Y face centres (x = 0, z = 0) — S1/S3 to confirm; RO4003C tanδ 0.0027, TCεr +40 ppm/K, CTE 11 ppm/K; coax 1.0 dB/m, SMA 0.1 dB, switch/SMA/transceiver VSWR 1.2/1.05/1.3; resonator Qu 500/2000; X-band successor station G/T 30 dB/K.

## S8 — Extension changes from Chapters 13–15 (for the editor)

### E11 — EMC baseline: numerical value corrected (proposed)

- **Current text (EOSAT1_EXTENSIONS.md):** "in-band interference ≤ −10 dB relative to receiver noise floor, i.e. ≤ −135 dBm in the 4 kHz TC bandwidth".
- **Problem:** E5's noise floor in 4 kHz is −134.5 dBm (`analysis/ch13_desense.py`, also `ch06_receiver_spec.py`), so −135 dBm is the floor itself. Interference at −135 dBm gives I/N = −0.5 dB and 2.7 dB of desense, not the 0.4 dB the words intend.
- **Proposed value:** in-band interference ≤ −144.5 dBm in any 4 kHz within the TC channel (noise floor − 10 dB; 0.41 dB desense).
- **Consistency:** uses E5 unchanged; no configuration change. Design-review finding S8-DR-20.

### No new extensions

Chapters 13–15 add no new EOSAT-1 values. The values they assume (DC/DC 500 kHz, transmit-chain gain and noise figure, coupling losses, CE limit placeholder, test-equipment uncertainties, 9 m dish efficiency) are assumptions labelled in NUMBERS_ch13/14/15.md, not extensions, because they belong to suppliers (S8, S3) or to test equipment rather than to the spacecraft baseline.

### Note for L1 and the editor (E12, L1 E-5)

Chapter 15 agrees with L1's Article 21 analysis (excess 24.8 / 15.2 / 12.2 dB) and records two additions to L1's proposed power caps: (1) the reference EnduroSat radio's 24 dBm minimum output cannot reach any of the caps without an external attenuator step of about 16 dB; (2) the caps are computed on the 3.0 dBi budget gain, and with E2's 6.5 dBic boresight towards nadir they would need a further 3.5 dB.

# Editor's reconciliation (review pass 2026-12-03)

The drafting agents proposed extensions under provisional identifiers. None changes a configured value. The table gives each its status after review; final E-numbers beyond E12 are assigned here so that later passes can cite them. Chapters still cite the base extension (E1, E4, E5, E9, E11) where an amendment applies, which remains correct because each amendment refines rather than replaces its base.

| Provisional | Final | Status | Note |
|---|---|---|---|
| E-ch01-1 (RF margin policy) | E13 | adopted | Used by Ch 1 (RF-07, RF-16) and Ch 3. Flag D2. |
| A-ch04-1, A-ch04-2 (PA saturation 1 dB above rating; Rapp p = 2) | — | assumptions, not extensions | Replaced by supplier AM/AM and AM/PM data at unit test (S8-DR-06). |
| E5a (reference plane: 649 K at receiver input, 728.5 K at antenna port) | E5 amendment | adopted | Same G/T at either plane; manual 800 K kept in budgets. |
| E5b (acquisition window at end of life) | E5 amendment | adopted, with the review correction | Ch 2's propagated Doppler governs: guard 8.1 kHz BOL, 2.0 kHz EOL (Ch 6's closed form gives 8.56 / 2.49 kHz). |
| E5c (carrier loop B_L ≈ 300 Hz, FFT acquisition) | E5 amendment | adopted | |
| E5d (≥ 63 dB transmit rejection at the receiver port) | E5 amendment | adopted | Ch 12 and 13 carry 62.5 dB (transmit arm, noise) and 93 dB (receive arm). |
| E9a–E9d (PA thermal path, harmonic requirement, linearity target, DC by level) | E9 amendments | adopted (E9d only if S8-DR-09 option a is ruled) | E9b's −60 dBc is 14 dB tighter than the RR Appendix 3 space-station limit of 46 dBc at 2 W (review addition, Ch 7, Ch 13). |
| X9-1 (UHF dipole orientation and 15 mm standoff) | E14 | adopted | Flag S1. |
| X9-2 (UHF dipole L-section match) | E15 | adopted | S8-DR-11. |
| X10-1 (36.0 mm square patch) | E1 amendment | adopted pending S8-DR-10 / S8-DR-13 | A stacked dual-band patch would replace both E1 and X10-1. |
| X12-1 (diplexer in the implementation loss) | E4 amendment | adopted pending S8-DR-17 | |
| X12-2 (front-end loss 1.68 dB) | E5 amendment | adopted pending S8-DR-18 | |
| E11 correction (−144.5 dBm in 4 kHz) | E11 amendment | recommended, pending S8-DR-20 | E11's row above is left as drafted because Ch 13 teaches the discrepancy as a finding. |
