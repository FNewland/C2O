# V1 — EOSAT-1 extensions

Values that *Assembly, Integration and Test* needs and that `sim/configs/eosat1/` does not define. Each is proposed
once here, marked `[EXTENSION V1-Xnn]` where first used in a chapter, and kept consistent with the configuration. The
editor reconciles these with S1 (structures), S2 (thermal), V2 (launch interfaces) and the other volumes.

Baseline: C2O commit 77a9368, configuration unmodified. Numbers quoted here are computed in
`analysis/00_baseline_check.py` and logged in `NUMBERS.md`.

---

## V1-X01 Model philosophy

**Proposed.** Three physical models and one software model:

| Model | What it is | Used for |
|---|---|---|
| Electrical engineering model ("FlatSat") | Bench-spread engineering units of OBC, EPS/PDU, S-band radio, UHF beacon, one wheel, magnetometer, GPS; harness on a flat board | Interface (safe-to-mate) tests, flight software integration, EGSE and procedure validation, fault injection |
| Structural/thermal mass dummy | Flight-standard structure with mass dummies of each unit, thermocouples | Fit check in a test pod, low-level sine signature, fixture and test-pod qualification; optional |
| Protoflight model (PFM) | The flight spacecraft | Full protoflight environmental campaign, then flight |
| Software validation facility | The open simulator (`sim/`, `smo-simulator`) running the flight database | Procedure and database validation, operations rehearsal, regression |

**Reasoning.** GEVS App. B §2.4 notes that a single-CubeSat project will almost always follow a protoflight approach
and test at payload level in its dispenser. ECSS-E-ST-10-02 Table 5-1 allows category A/B off-the-shelf units to
skip or reduce unit qualification. Most EOSAT-1 units are named commercial products (GomSpace BPX, EnduroSat wings and
S-band radio, Simera TriScape100 envelope, Rocket Lab RW-0.03 class wheels), so the protoflight approach fits.

**Unit heritage categories (ECSS-E-ST-10-02 Table 5-1), proposed:**

| Unit (config source) | Category | Basis |
|---|---|---|
| Battery, GomSpace BPX (`eps.yaml`) | B | off-the-shelf; supplier qualification differs from this launch |
| Solar wings, EnduroSat 6U double-deployable (`eps.yaml`) | B | off-the-shelf; deployment re-verified on EOSAT-1 |
| S-band transceiver, EnduroSat (`eps.yaml`, `ttc.yaml`) | B | off-the-shelf |
| Imager (TriScape100 envelope, custom optics per `payload.yaml`) | C | optics and focal plane differ from the datasheet product |
| Focal-plane cooler (`tcs.yaml`, miniature Stirling class) | C | integration with custom FPA |
| Reaction wheels, RW-0.03 class (`aocs.yaml`) | B | off-the-shelf |
| Iodine gridded-ion thruster, NPT30-I2 class (`prop.yaml`) | B | unmodified commercial unit with flight heritage; delta qualification is the firing-cycle life test (848 starts against 109 qualified, S5); revised 2026-12-04 from the former monopropellant module (C) |
| OBC and flight software | C | project software on commercial board |
| Structure (6U frame) | B | commercial 6U structure assumed `[ASSUMPTION]` |

**Consistency.** None of these values exists in the configs; no conflict. S6/S7 may move OBC/FSW to D.

## V1-X02 Launch environment baseline

**Proposed.** EOSAT-1 is tested to the SpaceX rideshare containerized-CubeSat environment [SPX-RPUG v11] as the
reference launch, with GEVS Appendix B tailoring:

- random MPE 5.57 grms (Table 4-6, P95/50);
- sine MPE 1.4 g axial, 1.5 g lateral, 5–100 Hz (Table 4-2);
- CubeSat dispenser assembly quasi-static factors 10 g axial, 17 g lateral (Table 4-1);
- processing environment 15–25 °C, 30–65 % RH, ISO class 8 (Table 4-12).

**Reasoning.** A 513 km SSO at LTAN ≈ 10:00 (`orbit.yaml`) is the kind of orbit a Transporter-class rideshare
serves; its guide is a free download with explicit numbers. V2 owns the launch-provider choice: if V2 picks another
vehicle, V1 re-runs the test-level tool with that guide's MPE.

**Consistency.** No launch vehicle is named in the configs. Open question Q2 in PLAN.md.

## V1-X03 Protoflight random vibration level

**Proposed.** Envelope of (MPE + 3 dB) and GEVS Table 2.4-4 workmanship, 20–2000 Hz, 1 min per axis, three axes,
spacecraft in its flight dispenser or a flight-identical test pod: **8.19 grms** (H1.5). Workmanship governs between
60 and 667 Hz (H1.6).

**Reasoning.** GEVS App. B §2.4.2.3 asks that a CubeSat protoflight random level be the envelope of limit + 3 dB and
the minimum workmanship level, because the CubeSat has no lower levels of assembly at which electronics would
otherwise see workmanship screening. SpaceX Table 6-2 sets the containerized-CubeSat protoflight level at MPE for
1 min; the GEVS envelope is more severe and is the one EOSAT-1 adopts. LSP-REQ-317.01 Table 1 also specifies MPE +
3 dB for protoflight, but for 2 min per axis.

**Consistency.** D1 Ch. 14 teaches 9.6 grms (workmanship + 3 dB) as a representative level (H1.7). V1 explains the
difference in Ch. 3 and does not change D1. The TriScape100 datasheet rating of 14.1 grms (GSFC-STD-7000 basis)
exceeds the system input; the unit's response at its mounting is the S1 check.

## V1-X04 Sine vibration and signature tests

*Revised by Chapter 9 (V1-DR-12): see "Chapter 9" in the merged section at the end of this file.*

**Proposed.** No full-level sine test if S1 shows the first mode of the spacecraft in its dispenser above 150 Hz
(GEVS App. B §2.4.3, 1.5 × the 100 Hz upper sine frequency). Low-level sine signature, 0.1 g, ≤ 3 oct/min, before and
after random vibration in each axis; acceptance: < 10 % shift of first-mode frequency, < 30 % shift of its amplitude
(SPX-RPUG Table 6-3). If a sine test is needed: 1.25 × MPE at 4 oct/min, 1.08 min per axis (H2.1); the 18.6 mm 0-pk
displacement demand at 5 Hz (H2.2) exceeds a 12.7 mm stroke, so the profile is displacement-limited below 6.1 Hz
(H2.3).

**Consistency.** The first-mode frequency is an S1 value. `[ASSUMPTION]` until S1 defines it.

## V1-X05 Shock

**Proposed.** No system shock test. The basis is the random vibration test: its spectrum, converted to an equivalent
SRS (LSP-REQ-317.01 note 3), is compared with the provider's SRS for dispenser release and LV separation.
*Reworded 2026-12-15:* the earlier text read "verified by analysis and similarity"; the SpaceX rideshare guide, as
read for the GenCube research, lists shock as advised for containerised CubeSats (Table 6-2) and excludes
standalone analysis and similarity as qualification (§6.1). To be checked against the guide; no test added. Deployment-induced shock is observed during the wing and UHF dipole deployment tests (V1-X13).

**Reasoning.** CDS 3.3.1.1 notes shock testing is typically not required for CubeSats; LSP-REQ-317.01 note 3 waives
shock when the random qualification spectrum converted to an SRS envelops the shock requirement below 2000 Hz.

## V1-X06 Thermal-vacuum test

*Revised by Chapter 10 (V1-DR-04, V1-DR-13, V1-DR-14): ±15 °C capped at the S2 X1 allowable ranges, OBC −25.0/+48.0 °C, two-zone chamber, 22.0 h cycle, 144 h for four cycles. See "Chapter 10" at the end of this file; the values below are the first pass that Chapter 3 teaches.*

**Proposed.**

- Test temperatures per unit: predicted range ± 10 °C (GEVS Table 2.2-2 protoflight); acceptance-style ± 5 °C cycles
  only for a re-test after rework.
- Predicted ranges until S2 publishes: battery +5…+22 °C, OBC −12.6…+33 °C (simulator thermal network,
  `docs/plan_2026-11/THERMAL_MODEL.md` §5). Test ranges: battery −5…+32 °C, OBC −22.6…+43 °C (H3.1, H3.2).
- Battery cold plateau held non-charging (its predicted minimum is the heater ON point, +5 °C, `tcs.yaml`); the BPX
  charge limit is 0 °C [GS-BPX], so the −5 °C plateau is reached with the battery on discharge only (H3.3).
- EGSE uses a test-mode limit set: the OBC cold plateau is 2.6 K below its MCS red-low of −20 °C (H3.4).
- Four vacuum cycles at system level (GEVS Table 2.6-1 preferred), transition ≤ 1 °C/min, dwell ≥ 2 h after
  stabilisation, comprehensive performance test at the first hot and cold plateaus and a reduced test at the others.
  Chamber time ≈ 105 h (4.4 days) including pump-down, bake-out and thermal balance (H4.8).
- Stabilisation criterion: rate of change < 1 °C/h on the reference thermistors `[ASSUMPTION, S2 to confirm]`.

**Reasoning.** GEVS App. B §2.6 accepts the GEVS margins and cycles for CubeSats and drops the 24 h plateau. The
radiative time constant of the stowed spacecraft is 2.15 h (H4.4); a 10 K plateau step settles to 1 K in 4.6 h by
radiation alone (H4.5), so the chamber uses a conductive baseplate as well as the shroud.

**Consistency.** Uses `tcs.yaml` network values unchanged; adds nothing to the configs.

## V1-X07 Thermal balance

*Revised by Chapter 10 (V1-DR-15): FPA set-point demonstrations move to the hot balance case.*

**Proposed.** Two steady-state cases at system level in the same chamber run: hot operational (imaging duty, FPA
cooler on) and cold safe mode (wings stowed geometry, survival heaters only). Correlation target and model updates
belong to S2; V1 owns the test set-up, the instrumentation list (thermocouples beside each published thermistor
0x0400–0x0409) and the run time.

## V1-X08 Bake-out

*Amended by Chapter 5 (V1-DR-05): battery-out bake at 60 °C for at least 6 h with a TQCM criterion; battery baked separately at 40 °C for about 28 h.*

**Proposed.** Spacecraft bake-out **without the battery**, at 70 °C for ≥ 3 h after stabilisation (LSP-REQ-317.01
Table 1), followed by a separate battery bake at ≤ 40 °C with a TQCM (thermoelectric quartz crystal microbalance) end
criterion `[ASSUMPTION: battery bake temperature 5 K below the BPX 45 °C charge limit; duration set by the TQCM rate]`.

**Reasoning.** The 70 °C system bake is 25 K above the battery's red-high limit of 45 °C (`mcs/limits.yaml`) and
10 K above the BPX discharge maximum of 60 °C (H5.1, H5.2); the LSP alternative (60 °C, 6 h) is still 15 K above
the red limit. GEVS App. B §2.6.2 says a TQCM is not needed if the time-at-temperature bake is met, which suggests the
reverse for a part baked colder: a TQCM gives the end criterion. The propulsion module's tank temperature limit
(`prop.tank_temp`, 0x0B04) has no limit band in `mcs/limits.yaml`; S5 to supply. *2026-12-04: the iodine reservoir now has
flight limits (red −30/+110 °C); the bake limit is the unit's listed +50 °C operating maximum, and iodine release during
the bake is finding V1-DR-19.*

**Consistency.** This is an existing conflict in the configuration: the battery limits are incompatible with a whole-spacecraft
bake at LSP levels. Open question Q4.

## V1-X09 Cleanliness and contamination control

**Proposed.** Integration in an ISO class 8 cleanroom (matches SPX-RPUG Table 4-12); imager aperture work under an
ISO class 5 laminar-flow bench with the aperture covered at all other times; materials screened to TML ≤ 1.0 % and
CVCM ≤ 0.1 % (CDS 2.1.7); aperture cover as a red-tag item removed at the last access. Humidity 30–65 % RH,
15–25 °C. Particle fallout witness plates per ECSS-Q-ST-70-50.

**Reasoning.** The ocean-colour imager (443–865 nm, `mission.yaml`) and its −15 °C focal plane (`tcs.yaml`) are the
contamination-sensitive items; a cold focal plane is a cold trap for molecular outgassing products.

## V1-X10 EMC and RF self-compatibility

**Proposed.** Card-level power-ripple check (GEVS App. B recommends 200 mV p-p on a 12 V bus as a starting point;
EOSAT-1's bus is 28.8 V nominal per `eps.yaml`, limit to be scaled by S3); integrated receiver desensitisation test at
the 2025.0 MHz uplink (`ttc.yaml`), measuring the in-band noise at the receive antenna port while the spacecraft cycles
through its most emissive modes, against the receiver threshold from the link budget; transmit-on susceptibility test
at full 2 W RF (`eps.yaml` HIGH tier). Tailored RE102 only if the launch provider asks.

## V1-X11 Magnetic cleanliness

**Proposed.** Measure the spacecraft dipole moment at 1 m (and 1.5 m) in a magnetically quiet facility; acceptance
≤ 0.02 A·m² `[ASSUMPTION]`. The configured residual dipole is 0.0112 A·m² (`aocs.yaml`), which gives 2.24 nT on axis
at 1 m (H6.5): the facility needs better than 1 nT resolution. Passive magnets limited per CDS 2.1.8.

**Reasoning.** At 0.02 A·m² the disturbance torque at 50 µT is 1 µN·m, about 0.05 % of the 2 mN·m wheel torque and
small against the magnetorquers' 1.6 A·m² (`aocs.yaml`); a measured moment is the input S4 needs to replace the
configured estimate.

## V1-X12 Mass properties

*Measurement budgets added by Chapter 12; see the merged section.*

**Proposed.** Measure mass (to ± 5 g), CG (to ± 1 mm) and the three principal moments of inertia (to ± 5 %) of the
PFM in launch configuration, and compare with the CDS limits: 6U CG within ± 4.5 cm (CDS X), ± 2 cm (CDS Y), ± 7 cm
(CDS Z) of the geometric centre. EOSAT-1 body axes map to CDS axes as: body Y (226 mm) → CDS X, body X (100 mm) →
CDS Y, body Z (366 mm) → CDS Z (`geometry.yaml` bus dimensions).

**Findings to carry.**
- Wet mass 12.378 kg is 0.378 kg (3.2 %) above the CDS 6U typical 12.00 kg (H6.2; 12.40 kg before the iodine change). CDS 2.2.10.1 allows a mission
  case with the dispenser provider; V2 must confirm the dispenser rating.
- The thermal-network node masses sum to 10.90 kg dry against the 12.0 kg budget (H6.3, iodine baseline; 11.29 kg with
  the former module and a catbed estimate); the 1.10 kg difference is
  unallocated in `tcs.yaml` and needs a mass-properties reconciliation with S1 before CG can be predicted.
- `aocs.yaml` inertia is for wings deployed; launch configuration (stowed) inertia is needed for the mass-properties
  test comparison `[S1/S4 to supply]`.

## V1-X13 Deployment tests

*Off-loading rig and torque-margin rule added by Chapter 12; see the merged section.*

**Proposed.** Wing deployment tested on the PFM at ambient with off-loading (gravity-negation) rig, before and after
the environmental campaign, and once cold in TVAC if the rig allows; pass criterion: full deployment within the
30 s burn-wire-plus-spring time (`eps.yaml wing_deploy_time_s`), latch confirmed by `eps.wing_status` (0x0144) bits 0
and 1 (`geometry.yaml`). UHF tape-spring dipole deployment demonstrated before and after vibration. Burn-wire
consumables replaced after each ground deployment `[ASSUMPTION]`. The 30 min separation timer (`simulation.yaml
phases.separation_timer_s = 1800`) is demonstrated with the deployment switches.

## V1-X14 Facilities and support equipment

**Proposed (generic facility capabilities).** Electrodynamic shaker with ≥ 25.4 mm p-p stroke and force rating
≥ 6 kN `[ASSUMPTION: 25 kg moving mass (spacecraft, dispenser, fixture, head expander) × 24.6 g 3σ (H1.8)]`;
TVAC chamber with LN₂-cooled shroud and temperature-controlled baseplate, ≤ 1 × 10⁻⁵ hPa; ISO class 8 cleanroom with
ESD-controlled benches; small anechoic chamber or shielded room for the RF self-compatibility test; magnetically quiet
site; mass-properties table. Whether to name a real facility (for example a national test centre) is open question Q7.

## V1-X15 Test-mode limit set and test configuration

*Editor's note (review 2026-12-03): the OBC AIT red-low of −25 °C equals the Chapter 10 cold target (V1-DR-17). Chapter 10's draft proposal to move the red-low to −28 °C is not adopted, because −25 °C is the unit rating and an alarm below the rating would let the test exceed it; the cold target moves instead, as V1-DR-17 recommends.*

**Proposed.** A separate MCS limit file for AIT (`mcs/limits_ait.yaml` as a proposed name; not created by V1) that
widens the OBC red-low to −25 °C and the battery red-low to −10 °C for the TVAC cold plateau only, under
configuration control, so that the EGSE does not raise expected alarms. V1 describes it; changing `sim/` is out of
V1's remit (TOOLS.md, request to the simulator owner).

## V1-X16 CDS RF inhibit deviation (carried from O1)

EOSAT-1's UHF beacon starts about 31 min after separation, before the CDS 2.4.5 limit of 45 min (O1 Ch. 14 records
the deviation). LSP-REQ-317.01 Rev B also asks for three inhibits on RF transmission. V1's inhibit verification test
(Ch. 12, 15) must either show a configuration with a ≥ 45 min transmitter inhibit or carry a launch-provider waiver.
Open question Q6.

---

# Extensions and revisions from the chapter drafts (merged 2026-12-03)

Merged by the volume review from `analysis/EXTENSIONS_ch*.md` (left in place). Provisional numbers were replaced: V1-X61 → **V1-X18** (battery storage state of charge), V1-X81 → **V1-X19** (bonding and isolation criteria). Provisional finding numbers in the drafts are given here with their final identifiers (Appendix F).

## Chapter 1 (`analysis/EXTENSIONS_ch01.md`)

For the editor to merge into `EOSAT1_EXTENSIONS.md`. Only one new extension is needed; the others the chapters use (V1-X01 to V1-X16) are unchanged.

### V1-X17 Heritage categories for units not listed in V1-X01

**Proposed.** Extend the V1-X01 table (ECSS-E-ST-10-02 Table 5-1 categories) with:

| Unit (config source) | Category | Basis |
|---|---|---|
| UHF beacon and tape-spring dipole (`ttc.yaml` beacon; `geometry.yaml` uhf_dipole) | B | off-the-shelf amateur-band beacon class `[ASSUMPTION]`; deployment re-verified on EOSAT-1 |
| AOCS sensors: star trackers (Blue Canyon NST class per `geometry.yaml`), gyros, magnetometer, coarse Sun sensors, GPS receiver (`aocs.yaml`) | B | off-the-shelf; qualified by suppliers for other environments |
| Magnetorquer rods, NCTR-M016 class (`aocs.yaml`) | B | off-the-shelf |
| Body panels (`eps.yaml` solar_panels) | B | project assembly of commercial cells on commercial substrates `[ASSUMPTION]`; S3 may move to C |

**Reasoning.** Chapter 1 Table 1.3 and Chapter 3 Table 3.1 need a category for every inventory item. All are named commercial classes in the configuration, unmodified, so category B by the ECSS rule; none qualifies as A because no supplier qualification is known to envelop the EOSAT-1 protoflight levels.

**Consistency.** No configuration value is involved. With V1-X01, EOSAT-1 has seven category B and four category C inventory items and no category A or D unit.

## Chapter 5 (`analysis/EXTENSIONS_ch05.md`)

### Amendment proposed to V1-X08 Bake-out (via finding V1-DR-05)

**Proposed.** Spacecraft bake-out without the battery at **60 °C for ≥ 6 h** after stabilisation (the LSP-REQ-317.01
Table 1 alternative), with a TQCM fitted as a second end criterion, replacing the 70 °C / 3 h of V1-X08. Battery baked
separately at 40 °C (unchanged) for about **28 h** (Arrhenius equivalent of 70 °C / 3 h is 27.4 h with
Ea = 65.9 kJ/mol implied by the LSP pair; doubling rule gives 24 h), ended by a TQCM rate criterion.

**Reasoning.** With the battery removed, 70 °C still exceeds the TriScape100-class imager survival maximum (65 °C,
SIMERA-TS100) by 5 K and the S-band PA (65 °C) and gyro (60 °C) MCS red-high limits by 5 K and 10 K
(`analysis/ch05_contamination.py`, NUMBERS_ch05 C5.1). At 60 °C every known rating has a non-negative margin (gyro
0 K against an alarm limit; non-operating rating to be obtained).

**Consistency.** No configuration value changes. Owner of the decision: editor with P1 (imager rating), S6/S8 (PA,
gyro ratings), V2 (launch provider acceptance).

### Molecular contamination budget inputs (assumptions, not extensions)

The molecular deposit example uses stated assumptions (40 g of material with a view of the window, F = 0.02,
k = 0.2 µm⁻¹ at 443 nm, 2 % allowable loss, 90 % removal by bake). They are labelled as assumptions in NUMBERS_ch05
and are not proposed as EOSAT-1 values; P1 owns the optical allowable.

## Chapter 6 (`analysis/EXTENSIONS_ch06.md`)

### V1-X18 Battery storage state of charge

**Proposed.** The BPX battery is stored and transported at **50 % state of charge** (open-circuit voltage 28.8 V on
the linear EOSAT-1 curve, 50 Wh), checked monthly, and charged to the flight state of charge only at the launch site.

**Reasoning.** Lithium-ion cells age fastest when held fully charged; 50 % leaves margin against self-discharge; it must be
checked against the air-transport state-of-charge limit in force (V2, L1). ECSS-E-HB-20-02 covers battery handling in
AIT; the specific window must come from the battery supplier. **S3 owns the value**; V1 uses it until S3 publishes.

**Consistency.** `simulation.yaml eps.initial.soc_pct = 90` is the separation state of charge and is unchanged.

### Handling and transport assumptions (not extensions)

Handling fixture 4.0 kg, sling angle 60°, fixture rating 25 kg, GSE design factor 3 on yield and proof at 2 × rated
load, container isolators 15 Hz / ζ 0.10, design floor shock 15 g / 6 ms: all labelled assumptions in NUMBERS_ch06.

## Chapter 7 (`analysis/EXTENSIONS_ch07.md`)

### V1-X15 Test-mode (AIT) limit set — values confirmed, one assumption added

Chapter 7 (Worked example 7.2) confirms the V1-X15 values against the Chapter 3 TVAC plateaus: battery AIT red-low
−10 °C gives +5.0 K margin to the −5.0 °C plateau; OBC AIT red-low −25 °C gives +2.4 K to the −22.6 °C plateau
and equals the iOBC-class rating quoted in `mcs/limits.yaml`. High limits unchanged (hot plateaus +8.0 K and +17.0 K
inside the flight yellow-high). Added assumption: chamber plateau control tolerance ±2 K; if the facility
demonstrates worse, the OBC cold plateau target must move (decision for the TVAC test review, not an EGSE change).
No new extension.

## Chapter 8 (`analysis/EXTENSIONS_ch08.md`)

### V1-X19 Bonding and isolation criteria

**Proposed.**

| Measurement | Criterion |
|---|---|
| Unit case to structure, each unit | ≤ 10 mΩ (four-wire) |
| Each structural joint in the bonding path | ≤ 10 mΩ |
| Primary power return to structure, single-point link open | ≥ 1 MΩ at ≤ 50 V test voltage |
| Each unit's power return to its case (isolated-return units) | ≥ 1 MΩ at ≤ 50 V |
| Single-point ground, link closed | ≤ 10 mΩ |

*Extended 2026-12-15.* The 1 MΩ lines hold for units of the isolated class with RF cables removed. For bought boards
the grounding class is measured on receipt (hole and case to 0 V: isolated ≥ 1 MΩ; RC-tied at the fitted resistance;
hard-tied below 1 Ω; RF-bonded through the connector shell) and the stack reading with the link open is compared
with the parallel value of the RC-tied boards fitted, within ± 20 % and above 10 kΩ (assumptions; the 10 kΩ floor
borrows ECSS-E-ST-20C §5.7.5, to be confirmed). One hard tie only, at the single-point ground. Added lines: the
reading with RF cables fitted, recorded and explained; battery negative to structure with every inhibit open,
≥ 1 MΩ. Chapter 8 §8.2.1, Table 8.3a.

**Reasoning.** EOSAT-1's configuration defines no bonding or isolation values; ECSS-E-ST-20 sets the general
requirements. The values are engineering starting points for a single-point-ground CubeSat and the low test voltage
protects commercial units' input protection. **Owners: the EMC control plan (V1 Ch. 11) and S3**, who replace these
values.

**Consistency.** No configuration value affected.

### Power-on pass band and campaign hours (assumptions, not extensions)

±10 % pass band on each power-on step; CPT unit times (60 min set-up, 1 min per TC, 0.5 min per verification); the
campaign schedule of Table 8.9. Labelled assumptions in NUMBERS_ch08.

## Chapter 9 (`analysis/EXTENSIONS_ch09.md`)

Proposed changes to `EOSAT1_EXTENSIONS.md` for the editor to merge; values computed in `analysis/ch09_mechanical.py`.

### Revision of V1-X04 (Chapter 9, finding V1-DR-12)

Sine test at protoflight level (1.25 × MPE, 4 oct/min, 1.08 min/axis) is in the baseline; it is deleted only if the
pre-test low-level signature shows f₁ ≥ 150 Hz in all three axes. Reason: S1 E-07 sets a 100 Hz goal; rail-style
dispenser (GEVS App. B §2.4.3).

## Chapter 10 (`analysis/EXTENSIONS_ch10.md`)

Proposed changes to `EOSAT1_EXTENSIONS.md` for the editor to merge; values computed in `analysis/ch10_tvac.py`.

### Revision of V1-X06 (Chapter 10, findings V1-DR-04, V1-DR-13 and V1-DR-14)

- Test temperatures: calculated range ± 15 °C (GEVS Table 2.6-1 note 5) capped at the S2 X1 AFT. OBC −25/+48 °C;
  battery heater-controlled when operating, −10 °C non-operating, +37 °C hot target (+42.1 °C reached in the two-zone
  set-up, 2.9 K inside its charge limit).
- Chamber: two controlled zones (main shroud and baseplate; −Z face zone or plate). Settings from `ch10_tvac.py`: hot
  +32.4 °C / +5.1 °C; cold operational −45.3 °C / −14.6 °C, battery charging inhibited; cold non-operating soak
  −10 °C.
- Structure-to-baseplate conductance 2 W/K `[ASSUMPTION, facility to confirm]`.
- Dwell starts when units are within 2 °C of plateau (GEVS system criterion) — replaces the "< 1 °C/h" assumption.
- Cycle duration 22.0 h (full-network transient); campaign 144 h for 4 cycles, 320 h for 12. Cycle count per V1-DR-14.

### Revision of V1-X07 (Chapter 10, finding V1-DR-15)

FPA cooler set-point demonstrations (−15 °C and −20 °C) move to the hot thermal-balance case; at the cycling hot
plateau the FPA criterion is agreement of the achievable floor (0x0424) with the model.

### Revision of V1-X15 (Chapter 10)

The OBC reaches −25.0 °C at the cold plateau, exactly at the proposed widened red-low of −25 °C. Propose the AIT
red-low for `tcs.temp_obc` at −28 °C (3 K below the plateau) and keep the battery AIT red-low at −10 °C (plateau
−5.3 °C).

### V1-X08 (Chapter 10)

No separate change: the imager limit during the battery-out bake is V1-DR-05 (Chapter 5), which Chapter 10 cites.

## Chapter 11 (`analysis/EXTENSIONS_ch11.md`)

Proposed changes to `EOSAT1_EXTENSIONS.md` for the editor to merge; values computed in `analysis/ch11_emc_magnetic.py`.

No new EOSAT-1 values. The desensitisation test assumptions (4 kHz noise bandwidth, analyser DANL −150 dBm/Hz, preamplifier NF 1 dB) are test-equipment assumptions recorded in `NUMBERS_ch11.md`, not spacecraft values. The receiver noise temperature used is the manual's 800 K (`manual/05_ttc.md` §3.1); S8 E5 proposes 649 K.

## Chapter 12 (`analysis/EXTENSIONS_ch12.md`)

Proposed changes to `EOSAT1_EXTENSIONS.md` for the editor to merge; values computed in `analysis/ch12_mass_deploy_align.py`.

### Addition to V1-X12 (Chapter 12)

Measurement budgets: CG 0.77 mm RSS (datum transfer 0.5 mm, table axis 0.3 mm, fixture tare 0.5 mm, assumed);
inertia 0.50 % with a torsion pendulum (fixture 0.020 kg·m², 3 s period, stiffness calibrated to 0.5 %, assumed).
Alignment knowledge budget star tracker to imager 21.8″ RSS (theodolite 5″ per cube, cube-to-instrument 10″ each,
launch and thermoelastic shift 15″, assumed), against 72″ NOMINAL pointing σ.

### Addition to V1-X13 (Chapter 12)

Off-loading rig required (gravity torque 0.548 N·m per panel); rig residuals ≤ 2 % of spring torque each. Torque margin
per GEVS §2.4.5.3 (FS_k 1.5, FS_v 2.0) measured before and after the environmental campaign and, if the rig fits, cold.

*Editor's note on the Chapter 10 proposal for V1-X15:* not adopted; see the note under V1-X15 above.
