# S4 — EOSAT-1 extensions

Values S4 needs that the EOSAT-1 configuration does not define, or defines in a way the volume cannot use without comment. Each is marked `[EXTENSION]` where first used in a chapter. The editor reconciles extensions across volumes; the list is kept short. Where the issue is an inconsistency inside the configuration rather than a missing value, it is listed in section B for the author's ruling and the volume does not override the configuration.

## A. Proposed extensions

### E1 — Deployed-wing inertia tensor

- **Proposed value.** Body-frame diagonal 0.43, 0.14, 0.30 kg m² with the wings deployed (products of inertia as configured, ≤ 0.003 kg m²). The configured tensor (0.180, 0.150, 0.060) is kept as the **stowed** value for separation and detumble.
- **Reasoning.** `analysis/00_baseline_check.py` (H2) shows the configured diagonal is within 4 % of a uniform 12 kg box of the 6U envelope, so it contains no wing contribution. `eps.yaml` gives about 1.07 kg per wing for two 209 × 342 mm panels deployed outward along ±Y from y = ±0.113 m; the parallel-axis term alone adds 0.22 kg m² to I_xx and I_zz. Deployment changes the inertia ratios, which changes the gravity-gradient torque (I_xx − I_zz stays near 0.12 kg m², but I_xx − I_yy rises from 0.03 to 0.29 kg m², so the worst-case term grows about 2.4×), the PD gains (K_p = 2Iω_n²) and the B-dot time constant.
- **Source.** Computed in H2 from configuration values; thin-plate and parallel-axis formulas (Chapter 3 derives them).
- **Consistency check.** Mass unchanged (12.0 kg). The simulator uses one tensor for all phases; S4 uses the stowed tensor wherever it reproduces simulator output and the deployed tensor only in sizing examples and problems, each labelled. The deployed tensor needs S1's wing mass and hinge location before it is final (interface with S1). **Author decision needed** (open question 1): adopt in the simulator, or keep as a book-only extension.

### E2 — EOSAT-1 pointing and stability requirements in ECSS-E-ST-60-10C form

- **Proposed values** (nominal imaging, FINE_POINT, 3σ, mixed statistical interpretation):
  - APE (payload boresight vs target) ≤ 0.10°.
  - AKE (attitude knowledge) ≤ 0.05° (this is the configured knowledge budget, manual 02_aocs.md §7).
  - RPE over the 8.4 s scene window ≤ 6.7″ (half a 13.4″ IFOV) for band-to-band registration.
  - Rate stability at the shutter ≤ 0.005 ° s⁻¹ (the configured capture gate) and total pointing error ≤ 0.05° (configured gate).
- **Reasoning.** The configuration holds gates (activity_types.yaml: 0.05° total error, 0.005 ° s⁻¹) and a knowledge budget (0.05° 3σ) but no requirement set in the indices of ECSS-E-ST-60-10C, which Chapter 11 needs. APE 0.10° keeps the swath edge loss under 0.4 % of a 273 km swath (0.10° × 513 km = 0.9 km); RPE at half a pixel over a scene is a common registration choice for pushbroom imagers [ASSUMPTION: to be argued in Chapter 11 from the band layout, which P1 owns]. H8 shows line-time smear (0.0055 pixel) is far below any of these.
- **Source.** EOSAT-1 configuration values; ECSS-E-ST-60-10C for the indices; ESSB-HB-E-003 for the budget method.
- **Consistency check.** The configured FINE_POINT closed-loop sigma (0.007°, 3σ 0.021°) and NOMINAL (0.020°, 3σ 0.060°) both sit inside APE 0.10°. The configured gate of 0.05° total error is tighter than the proposed APE, which is consistent: the gate is an on-board admission test, the APE a requirement on the population. Interface with P1, which owns the imager's registration needs.

### E3 — Thermospheric density at 513 km

- **Proposed value.** Three cases computed with NRLMSIS 2.0 at 513 km for EOSAT-1's LTAN 10:00 orbit: solar minimum, mean and maximum (F10.7 and Ap values to be stated in the tool's input file). Until the tool runs, the volume carries the configured 2.0 × 10⁻¹² kg m⁻³ as the design value, with D1's 500 km range (6 × 10⁻¹³ to 5 × 10⁻¹² kg m⁻³) as the band.
- **Reasoning.** aocs.yaml says its density was set at the retired 450 km altitude and was deliberately not re-derived. The aerodynamic torque is the only secular term in nadir pointing (H4: 1.30 mN m s per orbit at the configured density), so the wheel-unloading interval depends on it.
- **Source.** EMMERT-2021 (NRLMSIS 2.0, open access); `tools/adcs_sizing` will call it (TOOLS.md).
- **Consistency check.** The simulator keeps its constant density; S4 shows the solar-cycle band as a sensitivity in Chapter 4 and states that the simulator runs the configured value. D3 owns the atmosphere model; S5 uses the same density for drag decay, so the three volumes must quote one set of numbers.

### E4 — Star-tracker sun exclusion angle

- **Proposed value.** 45° half-angle for each NST-class tracker with the standard baffle.
- **Reasoning.** The configuration anchors the tracker on the Blue Canyon (MDA) NST, whose datasheet gives 45° sun exclusion for the standard baffle, 22° and 17.5° for the extended baffles. `geometry.yaml` and the simulator use 15°, and the manual describes a 15° half-angle field of view. H7: with 45°, ST1 (zenith) is blinded for 19–23 % of every orbit around orbit noon and ST2 (canted 45° to +Y) is never blinded; with 15°, neither is ever blinded, which removes a realistic teaching case (dual-head handover).
- **Source.** MDA-NST datasheet (NST-2027); geometry computed in H7.
- **Consistency check.** Contradicts the configured 15°. S4 does not override the configuration: Chapter 5 states the datasheet value, Chapter 12 shows the handover with the 45° case as `[EXTENSION]`, and the author rules (open question 2).

### E5 — Gyro bias stability as a datasheet quantity

- **Proposed value.** Bias instability 0.8 ° h⁻¹ and ARW 0.06 ° √h⁻¹ (Epson M-G370PDG0 brief sheet) as the unit's datasheet values, kept distinct from the simulator's Gauss–Markov steady-state bias σ (0.1 ° h⁻¹, τ = 1800 s).
- **Reasoning.** aocs.yaml anchors the gyro on the "Epson M-G370 / Sensonor STIM class" and its ARW (0.001 ° s⁻¹ᐟ² = 0.06 ° h⁻¹ᐟ²) and range (400 ° s⁻¹ vs ±450 ° s⁻¹) match the M-G370PDG0. Its 0.1 ° h⁻¹ bias figure does not match the M-G370's 0.8 ° h⁻¹ bias instability; it is nearer the STIM class. The two figures are also different statistics (Allan-deviation floor against a first-order Markov σ). The manual calls the unit fibre-optic, which matches neither part.
- **Source.** EPSON-G370; ECSS-E-ST-60-21C for the terms.
- **Consistency check.** Chapter 5 teaches the Allan-variance terms on the datasheet numbers; Chapter 8 tunes the MEKF on the simulator's numbers and shows the effect of the datasheet value as a sensitivity case. Author ruling on the named part (open question 3).

### E6 — Reaction-wheel imbalance for the jitter budget

- **Proposed value.** Static and dynamic imbalance of the 30 mN m s wheel class: **to be sourced** from a public datasheet before Chapter 6 is written. No number is proposed here because none was verified on this pass.
- **Reasoning.** The configuration models wheel torque, friction and motor lag but no imbalance, and the RPE budget (E2) needs a jitter line at the wheel speed (1200 rpm bias = 20 Hz).
- **Source.** To be found (MDA RW product data sheet, Rocket Lab RW-0.03 datasheet, or the CubeSpace wheel range). The result enters Chapter 11 as `[EXTENSION]`.
- **Consistency check.** Jitter at 20 Hz must be checked against S1's first structural modes of the deployed wings (interface with S1).

## B. Configuration inconsistencies found (for the author's ruling; S4 does not change them)

| # | Where | What the configuration says | What S4 finds | Effect on the book |
|---|---|---|---|---|
| B1 | aocs.yaml `reaction_wheels` comment | Pyramid axis authority X/Y ≈ 0.037 N m s | 0.0734 N m s with all four wheels (LP and closed form, H4) | Chapter 6 quotes 73 mN m s and notes the comment. |
| B2 | aocs.yaml `disturbances` comment | Gravity gradient ≈ 4.5 × 10⁻⁷ N m at 45° | 2.2 × 10⁻⁷ N m; the comment uses 3μ/r³·ΔI, which drops the factor ½ in (3μ/2r³)ΔI sin 2θ | Chapter 4 uses the script value. |
| B3 | aocs.yaml `desaturation` comment | k = 0.002 s⁻¹ ≈ 1.8 ω_B with ω_B ≈ 2Ω | k/2n = 0.91 at 513 km | Chapter 9 derives the optimum and reports the measured sweep. |
| B4 | manual 02_aocs.md §6.1 | Dump takes 5–15 min | aocs.yaml measured 25–48 min for 20 mN m s; aocs.yaml already notes the manual needs the correction | Chapter 9 uses the measured values. |
| B5 | manual §2.1 vs aocs.yaml `gyro` | Fibre-optic gyros | Tactical MEMS IMU class (Epson/STIM) | E5. |
| B6 | manual §2.1.3 vs geometry.yaml | 15° half-angle FOV cone and 0.05° (3σ) accuracy per camera | NST 10° × 12° full FOV, 6″/40″ 1σ; 15° is the configured sun-exclusion half-angle | E4; Chapter 5 uses datasheet terms. |
| B7 | aocs_mode_codes.yaml mode 2 | "Gyro + magnetorquer rate damping" | The simulator's DETUMBLE is magnetometer-only B-dot (aocs_basic `_tick_detumble`) | Chapter 9 describes the code. |
| B8 | aocs.yaml inertia | One tensor for all phases | Matches the stowed spacecraft (H2) | E1. |


---

## C. Extension material from the chapters (merged by the review, 2026-12-03)

Copied from `analysis/EXTENSIONS_chNN.md`, which remain in place. Status after the review: E1 unchanged (author decision, PLAN open question 1); E2 has a proposed revision of the RPE window (S4-DR-01, S4-DR-18); E3 now carries computed NRLMSIS 2.0 values (below; the simulator keeps 2.0 × 10⁻¹² kg m⁻³); E4 and E5 unchanged (open questions 2 and 3); E6 is still unsourced and Chapter 11 states the jitter line as an allocation; X11-1 to X11-5 are assumptions of the Chapter 11 budget. Provisional finding numbers in these files map to final ones through Appendix F §F.2 (for example S4-DR-51 is S4-DR-06 and S4-DR-62 is merged into S4-DR-05).


### From `analysis/EXTENSIONS_ch01.md`

### S4 Chapter 1 — proposed change to extension E2 (for the editor)

#### E2 — RPE window (revision proposed by design-review finding S4-DR-01)

- **Present text of E2.** RPE over the 8.4 s scene window ≤ 6.7″ (half a 13.4″ IFOV).
- **Proposed revision.** RPE ≤ 6.71″ (half an IFOV), 99.73 %, mixed interpretation, **over the band-to-band interval** of the imager (the time between two spectral bands imaging the same ground point), with a derived constraint that the band separation be ≤ 91 lines at 244 Hz (0.373 s) for the configured capture gate of 0.005 ° s⁻¹ to hold it. Scene-level geometric stability is then a separate requirement, met by ground resampling with attitude telemetry.
- **Reasoning.** `analysis/ch01_requirement_flowdown.py`: at the configured rate gate the attitude drifts 151.1″ (11.3 pixels) over an 8.39 s scene, 22× the RPE; holding 6.71″ over the scene needs 2.22 × 10⁻⁴ ° s⁻¹, 23× tighter than the gate. Band registration depends on the band interval, not on the scene length.
- **Interfaces.** P1 owns the band layout; Chapter 11 builds the stability budget on the revised window. The configured gates (activity_types.yaml) are unchanged.
- **Status.** Proposal; author ruling needed together with open question 6 of PLAN.md.


### From `analysis/EXTENSIONS_ch04.md`

### S4 Chapter 4 — values for extension E3 (for the editor)

#### E3 — Thermospheric density at 513 km (values now computed)

| Case (series baseline) | F10.7 = F10.7a | Ap | Orbit-mean density on the EOSAT-1 track (kg m⁻³) | Range along the track |
|---|---|---|---|---|
| Solar minimum | 70 | 15 | 7.624 × 10⁻¹⁴ | 3.38 × 10⁻¹⁴ to 1.23 × 10⁻¹³ |
| Mean | 140 | 15 | 4.689 × 10⁻¹³ | 2.55 × 10⁻¹³ to 7.04 × 10⁻¹³ |
| High | 200 | 15 | 1.114 × 10⁻¹² | 6.55 × 10⁻¹³ to 1.65 × 10⁻¹² |

- **Method.** NRLMSIS 2.0 (EMMERT-2021) through pymsis 0.13.0 (`version=2.0`), evaluated along one day of the SGP4 track from the `orbit.yaml` TLE from the epoch (geodetic altitude 495.9–523.0 km, mean 505.8 km); `analysis/ch04_disturbances.py`.
- **Assumption.** Ap = 15 for all three cases (moderate activity); the series baseline fixes only F10.7. D3 owns the atmosphere model and may substitute its own Ap per case.
- **Note.** At a constant 513 km the F10.7 = 140 mean is 4.137 × 10⁻¹³ kg m⁻³; the TLE track's lower mean altitude raises it 13.3 %. S5 and D3 should quote the same numbers (E3 consistency note).
- **Use.** The simulator keeps its constant 2.0 × 10⁻¹² kg m⁻³ (4.27× the mean case); Chapter 4 shows the sensitivity (Table 4.4).


### From `analysis/EXTENSIONS_ch05.md`

### S4 Chapters 5–8 — EOSAT-1 extensions used or proposed (one file for the four chapters)

No new EOSAT-1 parameter values are proposed by Chapters 5–8. The chapters use the existing volume extensions and label them `[EXTENSION]` where they are the subject:

- **E4** (star-tracker Sun exclusion 45°, MDA-NST standard baffle): Chapter 5 WE5.3, Chapter 7 §7.4.4, Chapter 8 WE8.4 (21.5 min blind arc).
- **E5** (gyro bias as a datasheet quantity, 0.8 °/h): Chapter 5 WE5.4, Chapter 8 WE8.4 (modelled as a Gauss–Markov σ of 0.8 °/h with τ = 1800 s, an assumption stated in the text).
- **E6** (wheel imbalance) remains unsourced; Chapter 6 §6.1.3 and Problem 6.6 use an assumed 1 × 10⁻⁷ kg m as a problem input only, not as an EOSAT-1 value.

Assumptions used only inside worked examples or problems (not EOSAT-1 values): injected magnetometer bias (300, −200, 150) nT (WE5.1); Earth albedo 0.30 and lit fraction 0.25 (§5.3.2, P5.5); 2° per vector in the TRIAD illustrations (Table 7.1).

Recommendations that would become configuration or procedure values if the author accepts the findings (see CHANGES_ch05.md to CHANGES_ch08.md): magnetometer calibration arc of at least one day or with attitude variety (S4-DR-51); centre-of-mass to thrust-axis offset ≤ 0.4 mm for disposal burns (S4-DR-62).


### From `analysis/EXTENSIONS_ch11.md`

### S4 Chapter 11 — Proposed EOSAT-1 values (for the editor to merge into EOSAT1_EXTENSIONS.md)

Each value is used only in the Chapter 11 pointing budget and is marked in the chapter as an assumption (X11-n). None overrides a configuration value.

##### X11-1 — Imager line-of-sight to star-tracker alignment knowledge

- **Proposed value.** 15″ (1σ per axis) before in-flight calibration; 3″ residual after calibration against ground control points.
- **Reasoning.** The configuration gives the star tracker's own mounting misalignment (15″, `aocs.yaml sensors.star_tracker.misalign_arcsec`) but nothing for the imager-to-tracker alignment, which the knowledge budget needs. Taking the same figure is the simplest consistent choice; the 3″ residual is the value the chapter uses to show the effect of calibration.
- **Source.** Configuration analogy; to be replaced by the alignment measurement plan of volume V1 and the payload interface of P1.
- **Consistency check.** With these values the AKE is 0.0266° radial (3σ) against the configured 0.05° knowledge budget (manual §7).

##### X11-2 — Thermoelastic distortion between star tracker and imager

- **Proposed value.** Orbit-periodic, 5″ amplitude per cross-boresight axis.
- **Reasoning.** Needed for the APE/AKE budget; the configuration models the tracker's internal low-frequency error (3″ 1σ) but no structural distortion between the tracker and the imager. Volume S2 owns the thermal input and S1 the structural path.
- **Source.** Placeholder pending S2/S1 analysis.
- **Consistency check.** 3.54″ temporal σ, a small line in the budget; doubling it changes the AKE by under 1 %.

##### X11-3 — GPS position-error dilution

- **Proposed value.** PDOP = 2 with the simulator's 5 m × PDOP per-axis model (`aocs_basic._publish_gps_pvt`).
- **Reasoning.** The simulator multiplies a 5 m base by PDOP; a value is needed to express orbit knowledge as an equivalent angle (4.02″ at 513 km).
- **Source.** Simulator model; PDOP 2 is a typical open-sky value for a zenith antenna [ASSUMPTION].

##### X11-4 — Time-tag agreement between image lines and attitude samples

- **Proposed value.** 1 ms.
- **Reasoning.** Converts to 0.23″ at the orbit rate; included to show that it is negligible. S6/S7 own the on-board time distribution (12 ppm clock drift, series baseline).

##### X11-5 — Wheel-to-centre-of-mass lever arm for static imbalance

- **Proposed value.** 0.05 m.
- **Reasoning.** Needed to turn the jitter allocation into a static-imbalance limit; half the 0.100 m short dimension of the 6U bus (`geometry.yaml bus.size_m`).
- **Consistency check.** The dynamic-imbalance limit (1454 g mm² for a 2″ allocation) does not depend on it.

Note: extension E6 (wheel imbalance) remains unsourced; Chapter 11 states the jitter line as an allocation on the wheel instead of a property of it.
