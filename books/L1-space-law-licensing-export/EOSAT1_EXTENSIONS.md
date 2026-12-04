# L1 — EOSAT-1 extensions

Values volume L1 needs that `sim/configs/eosat1/` does not define. Each is defined once here, marked `[EXTENSION]` where first used, and kept consistent with the configuration. They are few on purpose: most of what a licensing or export analysis needs is a fact about the operator, the launch and the data policy, not about the spacecraft, and those facts are put to the author as decisions (PLAN.md, open questions) before they become extensions.

Status: **P** proposed (awaiting the author's ruling), **R** ruled.

---

## E-1 Imager clear aperture — 30 mm (P)

**Value.** Clear aperture diameter D = 30 mm (f-number N = f/D = 84.5/30 = 2.8).

**Why L1 needs it.** The US export classification of an Earth-observation spacecraft turns on the clear aperture of its electro-optical instrument: USML Category XV(a)(7) uses aperture thresholds (one visible/NIR criterion is "clear aperture greater than 0.50 m"), and ECCN 9A515.a.1 and 9A515.g use the bands ≤0.35 m and 0.35–0.50 m (US-ITAR §121.1; US-EAR Supp. 1 to Part 774). RSSSA Schedule 1 item 13(f) also asks for the sensor's characteristics. `payload.yaml` defines focal length, pitch and pixel count but no aperture.

**Reasoning.** For a pixel-matched optical system the diffraction blur diameter 2.44λN should be about one pixel at the longest band. At λ = 865 nm (`mission.yaml` band 4) and N = 2.8: 2.44 × 0.865 µm × 2.8 = 5.9 µm against the 5.5 µm pitch. N = 2.8 is a common fast-lens value for wide-field ocean-colour imagers with short focal lengths. The resulting entrance pupil (30 mm) fits a 6U payload bay many times over.

**Source.** Diffraction-limited optics (first principles; to be cross-referenced to P1, *Optical Payloads*, when it exists). The value is not drawn from any closed source.

**Consistency check.** Focal length 84.5 mm and FOV 29.9° (`payload.yaml`) are unchanged. The reference part named for mass and power (Simera Sense TriScape100, 95 mm aperture per the `payload.yaml` comment) is larger, so the mass and power budgets in `eps.yaml` and `tcs.yaml` remain conservative. The classification consequence, D ≪ 0.35 m and bands 443–865 nm (no SWIR/MWIR/LWIR), is that the spacecraft would fall outside USML XV(a)(7) and outside 9A515.a.1–a.4, into 9A515.a.5, if it were a US-origin item. P1 must adopt the same value or the editor reconciles.

## E-2 Operator, control centre, registration and launch arrangement (P)

**Value.**
- Operator and licensee: a Canadian university (the "EOSAT-1 Mission"), a Canadian corporation for the purposes of the Radiocommunication Regulations and the RSSSA.
- Mission control centre and primary control facility: on campus in Ottawa, Canada.
- Ground stations: the five in `orbit.yaml` (Iqaluit and Inuvik in Canada; Svalbard and Troll operated by a Norwegian provider; O'Higgins operated by a German agency in Antarctica) used under service agreements.
- State of registry: Canada.
- Launch: rideshare on a commercial launch from a US launch site, procured by the university through a launch broker [the launch site and broker are assumptions to be ruled].

**Why L1 needs it.** Who the launching States are (Liability Convention Art. I: launches, procures, territory, facility), who registers, whether ISED's "primary control in Canada" condition (CPC-2-6-02; N2) is met, and which RSSSA ground-segment and System Participant provisions apply all depend on these facts. They do not exist in the configuration.

**Reasoning.** The arrangement mirrors the usual path of a Canadian university CubeSat: no domestic launch (Bill C-28 not in force on 2026-12-01), a foreign rideshare, ground stations abroad for high-latitude coverage. A US launch site makes the US a launching State and brings in FAA payload review (14 CFR 450.43) and, for any US-origin parts, the ITAR/EAR re-export questions of Ch 8.

**Consistency check.** No config value changes. The stations and their real-world locations are those of `orbit.yaml`. T-0 stays 2026-08-20.

## E-3 Data policy — open, no revenue (P)

**Value.** Level-1 and higher ocean-colour products are released free under CC BY 4.0 within 24 h; raw data are retained by the operator; the mission earns no revenue from data or services.

**Why L1 needs it.** The RSSSA data protection plan and distribution conditions (Ch 7), the choice between an ISED developmental licence (no revenue allowed, CPC-2-6-02) and a regular licence (Ch 5), the amateur-service question for the UHF beacon (Ch 6; RR No. 1.56 "without pecuniary interest"), and NOAA's tier logic in the US comparison (Ch 9) all depend on the data policy.

**Consistency check.** `mission.yaml` gives the purpose (ocean current monitoring) but no data policy, so nothing conflicts. The 24 h latency is consistent with the five-station network (median contact gap 33 min, O1 NUMBER_LOG).

## E-4 Country of origin of the named reference parts (P, to verify)

**Value.** A table, for each reference part already named in the configuration comments, of manufacturer, country of manufacture and published export classification (where the datasheet states one): Simera Sense TriScape100 (imager, mass/power reference), EnduroSat S-band transceiver, EnduroSat UHF Type II transceiver and antenna, EnduroSat 6U deployable solar array, GomSpace NanoPower BPX battery, GomSpace NanoCom AX100, NewSpace Systems NCTR-M016-class magnetorquer, Sinclair Interplanetary (as named in the configs).

**Why L1 needs it.** The export-control chapter (Ch 8) and the university compliance chapter (Ch 11) classify EOSAT-1's bill of materials; the method needs a country of origin per item and, for US-origin content, the ECCN.

**Status.** Every entry must be verified from the manufacturer's public datasheet or export statement before use. None has been verified in this pass (web limits). If a datasheet states no classification, the book says so and classifies by the method, as an exercise, with the result labelled as the book's own reasoning and not a determination.

**Consistency check.** Uses only parts the configs already name; adds no new hardware.

## E-5 Article 21 power cap per downlink rung (P, design decision)

**Value (proposed).** Maximum radiated power per rung so that PFD ≤ RR Table 21-4 at every elevation (NUMBERS.md H3): SAFE 6.6 mW, LOW 60.4 mW, HIGH 120.5 mW at the PA output with a 3 dBi antenna. Equivalently, a back-off from NOMINAL of 24.8, 15.2 and 12.2 dB.

**Why L1 needs it.** As configured, the S-band downlink exceeds the Article 21 limit by 12–25 dB at NOMINAL power (28.8 dB worst case). An ISED application must demonstrate compliance with Article 21 (CPC-2-6-02), so the book must show either a compliant design or the analysis that leads to one.

**Reasoning.** O1's link margins at NOMINAL (26.0 dB worst case, 36.9–51.0 dB at 30°) are large enough that the back-off leaves 13.8 dB worst case. The three `pa_*_power_w` levels (1, 2, 5 W) cannot reach these values, so a real design would add a fixed attenuator step or a lower-power mode, or widen the spectrum at low rates (spreading) so that less power falls in each 4 kHz. Which of these EOSAT-1 adopts is the author's decision (PLAN.md Q2); L1 can teach the problem either way.

**Consistency check.** No config change is proposed by L1; O1's link-margin numbers stay valid as computed at NOMINAL. If the author rules a design change, S8 (*Spacecraft Communications*) and O2 own the link-budget update and O1's cards that select PA levels need review.

## E-6 Re-entry casualty expectation (P, deferred to L2)

**Value.** Not proposed here. L1 needs one number, the casualty expectation for EOSAT-1's uncontrolled re-entry, because RSSSA Schedule 1 item 12, FCC §25.122(c)(8) and NASA-STD-8719.14 (1:10 000) ask for it.

**Plan.** L2 (*Space Sustainability*) owns re-entry survivability analysis and the component list (materials, masses, demise). L1 quotes L2's number and shows how a licence application presents it. If L2 is not ready, L1 runs SpaceCDF's `reentry_casualty()` (`design/packages/spacecdf-common/src/spacecdf_common/physics/debris.py`) on a component list agreed with L2, labelled as an estimate.

## Consistency note for the editor (not an extension)

The ballistic coefficient B = 77.9 kg/m² recorded in the `prop.yaml` decay method implies C_D·A = 12.0/77.9 = 0.154 m², i.e. A = 0.070 m² with C_D = 2.2 and the dry mass. `aocs.yaml` uses `drag_area_m2` 0.06 with `cd` 2.2 for the disturbance torque. The two serve different purposes (orbit-averaged tumbling-averaged area vs. a torque estimate), but a reader who multiplies them out will see a 17 % difference. L1 uses prop.yaml's B because it is the disposal-plan value; the editor may want a one-line note in prop.yaml.

---

## Chapter extension notes (merged from analysis/EXTENSIONS_chNN.md)

Merged by the integrating review of 2026-12-03. The per-chapter files stay in `analysis/`; finding identifiers here are the final ones of Appendix F, and values have been updated where the review corrected a script (see REVIEW.md).

### From `analysis/EXTENSIONS_ch04.md` (Chapter 4)

### L1 — Extension notes from Chapter 4 (drafting pass L1a, 2026-12-01)

No new EOSAT-1 value is defined. Proposed refinement of **E-5 (Article 21 power cap per downlink rung, P)** for the editor:

- Keep the exact caps (6.6 / 60.4 / 120.5 mW at the PA output, 3 dBi) and add the implementable whole-dB steps from NOMINAL: 25 / 16 / 13 dB (6.3 / 50.2 / 100.2 mW), leaving 23.5 / 20.5 / 13.0 dB of downlink margin at 5° at the worst station (Troll), from `sim/tools/link_budget_ladder.py`.
- Record that the configured attitude-independent 3 dBi is exact only for an ideal hemispherical pattern; an ideal nadir-pointed cos¹ or cos² patch raises the nadir excess by 3.0 or 4.8 dB (SAFE 27.8 / 29.6 dB). The caps must be recomputed from the measured flight-antenna pattern (S8).
- The SAFE-rung power must also be set by the bootloader, which selects that rung autonomously.
- Alternative kept for S8: direct-sequence spreading at ≥ 1.212 Mchip/s (1.64 MHz occupied) with the full 2 W.
Source: `analysis/ch04_radio.py`; finding L1-DR-03 .

Chapter 1 uses the D2 review schedule (D2 EOSAT1_EXTENSIONS X-07) and the following project assumptions, not EOSAT-1 values: Phase 0/A start 2023-01-09; export permits and FAA payload data due at AR; registration data to the CSA at T-0 + 60 d; decommissioning at ELR. Chapter 3 uses the T-0 epoch as the registration launch time pending the launch provider's lift-off time.

### From `analysis/EXTENSIONS_ch11.md` (Chapter 11)

### L1 — EOSAT-1 extension proposed in the Chapter 11 pass

#### X11-1 Team composition scenario (P, assumption for teaching)

**Value.** EOSAT-1's project team: 24 members (14 Canadian citizens, 3 permanent residents, 7 international students), about 10 visiting researchers a year; no member assumed to hold a citizenship of a country listed in ITAR §126.1.

**Why L1 needs it.** Chapter 11's screening workload, onboarding plan and RACI need a team to act on. PLAN.md Chapter 11 already carries "[ASSUMPTION: mixed domestic and international students]"; this fixes the numbers.

**Reasoning.** A plausible size for a 6U university mission team over a year, with an international share typical of Canadian engineering graduate programmes. No source is claimed for the proportions; they are a scenario, and every result scales with them.

**Consistency check.** Touches no configuration value. Consistent with E-2 (Canadian university operator).

#### Note (not an extension)

Chapter 10 uses Chapter 12's casualty-screening component list (`ch12_debris.py` block D8) instead of defining its own, so the volume quotes one screening casualty expectation (3.239 × 10⁻⁵). No Chapter 10 extension file is needed. E-6 (L2's casualty value) remains open.
