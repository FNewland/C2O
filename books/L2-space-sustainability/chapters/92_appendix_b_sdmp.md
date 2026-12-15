# Appendix B — Space Debris Mitigation Plan for EOSAT-1

This appendix is EOSAT-1's space debris mitigation plan (SDMP), filled with the results of this book, followed by the outline of the space debris mitigation report (SDMR) that the operator files at the end of the mission. It follows the item structure of ESA's SDMP/SDMR template (ESA-TECQI-RP-2026-002391, listed on ESA's space debris mitigation page [ESACAP]) as Chapter 5 applies it, with the content of each item taken from the chapter that analyses it. It is written as the plan would stand at the critical design review, with the status of each item and the findings that stand against it. It is a teaching document: EOSAT-1 is a teaching spacecraft, and a real operator works from the template and the conditions of its own licences.

Status codes: **C** compliant, evidence in hand; **CA** compliant on stated assumptions; **PC** partially compliant; **O** open. Verification methods: **A** analysis, **ROD** review of design, **I** inspection, **T** test. Finding identifiers are those of Appendix F.

## Part 1 — The plan

### B.0 Document control

| Field | Content |
|---|---|
| Mission | EOSAT-1, 6U Earth-observation CubeSat |
| Operator | University operator (licence holder) |
| Applicable instruments | ISED SMSE-009-26 conditions (planned against, although a 2026 launch precedes Decision D19); ESSB-ST-U-007 Issue 1 Rev. 0 as the reference requirement set; IADC-02-01 Rev. 4; ESSB-ST-U-004 for re-entry safety |
| Verification guideline | ESSB-HB-U-002 Issue 3 Rev. 0 |
| Configuration baseline | `sim/configs/eosat1/`, TLE epoch 2026-08-20, prop.yaml re-derived 2026-10-30; series baseline of 1 December 2026 |
| Issue | Teaching issue at CDR; to be reissued at QAR, FRR, every mission-extension decision and the end-of-life review |

### B.1 Mission overview

EOSAT-1 flies a Sun-synchronous orbit with a mean geodetic altitude of 513 km and an inclination of 97.39°, launched as a rideshare passenger in a 6UXL dispenser slot (series baseline). Its active phase is two years (prop.yaml Δv budget); its power system is sized for three (eps.yaml), and the difference is finding L2-DR-03. At the end of the mission it lowers its perigee to 390 km with 34.32 m/s (35.60 m/s flown as about 460 retrograde arcs over 30 days), switches off its propulsion, passivates and falls silent; drag then brings it down in 1.46 years at mean solar activity and 4.17 years in the configuration's solar-minimum case.

*Method ROD; evidence orbit.yaml, mission.yaml, prop.yaml; status C.*

### B.2 System description

| Item | Value | Source |
|---|---|---|
| Dry / wet mass | 12.0 / 12.378 kg | prop.yaml |
| Envelope | 0.100 × 0.226 × 0.366 m bus; two wings of two 0.209 × 0.342 m panels | geometry.yaml |
| Ballistic coefficient | 77.9 kg/m² (C_D 2.2, 0.07 m²); the bus ram face alone is 0.0827 m² | prop.yaml; NUMBERS.md N-1; S5-DR-04 |
| Propulsion | NPT30-I2-class iodine gridded-ion thruster, 0.378 kg of solid iodine, 0.80 mN at 60 W, Isp 1165 s, no pressurant; 354.3 m/s capability | prop.yaml |
| Power | 100 Wh lithium-ion battery, no disconnect; deployed solar wings | eps.yaml |
| Attitude | Four reaction wheels, rotor inertia 5.2 × 10⁻⁵ kg·m², 1 200 rpm bias | aocs.yaml |
| Radio | S-band transponder (2 025 / 2 200 MHz, 2 W nominal, 5 W high); UHF beacon (437.5 MHz, 1 W) | ttc.yaml |
| Orbit knowledge | GPS receiver | configuration |
| Tracking aids | None; no laser retroreflector (X-7) | configuration |

*Method ROD; status PC: the drag area behind B is open and owned by S5.*

### B.3 Item 1 — Mission-related objects

**Requirement.** No objects released in normal operations (IADC2025 §5.1; ESSBSTU007).
**Design.** No separable covers, caps, tethers or launch locks; antenna and wing deployments are captive.
**Verification.** ROD of the mechanism drawings; inspection at final assembly.
**Status.** C at CDR, closed by inspection before shipment.

### B.4 Item 2 — Small particles

**Requirement.** Limit the release of small particles, including solid-motor slag and pyrotechnic products.
**Design.** No solid motors and no pyrotechnic devices. Surface degradation of coatings is not quantified.
**Verification.** ROD of the bill of materials.
**Status.** C.

### B.5 Item 3 — Accidental break-up

**Requirement.** Probability of accidental break-up below the requirement for the mission and disposal phases; stored energy inventoried and controlled (ESSBSTU007 5.3.2).
**Design.** Two stores of energy (Chapter 7): battery (100 Wh, 360 kJ when full) and wheels (1.64 J for four wheels at 1 200 rpm). The iodine (0.378 kg at launch, at least 19 g left) stores no chemical or pressure energy; its vapour pressure is 0.041 kPa at 25 °C. The battery operates inside its qualified range; the battery's protection devices limit overcharge and short circuit.
**Verification.** A (stored-energy inventory, `analysis/ch07_passivation.py`); ROD of the cell supplier's safety data.
**Status.** PC: the battery is at the 100 Wh threshold above which ESA's small-spacecraft guidance asks for a structural analysis, and cannot be disconnected (L2-DR-08).

### B.6 Item 4 — Break-up by impact

**Requirement.** Cumulative probability of collision with objects larger than 1 cm from end of life to re-entry below 10⁻³ (ESSBSTU007 5.4.2.3 a.2; ESACubeSatSDM2025).
**Analysis.** Screening estimate for the disposal orbit with the tumbling cross-section of 0.214 m²: 5.30 × 10⁻⁴ at mean activity and 1.51 × 10⁻³ in the solar-minimum case; for natural decay 3.67 × 10⁻³ and 1.04 × 10⁻² (Chapter 2). A second route, the effective flux inverted from ESA's curve for a reference 6U, gives 1.30 × 10⁻⁴ and 3.71 × 10⁻⁴ for the disposal orbit (Chapter 9); the factor of about four between the routes comes from the constellation shells below 513 km and the size of the intact objects in them. The result depends on the area assumed for intact objects and on whether manoeuvrable objects are counted.
**Verification.** A (screening); a MASTER-based DRAMA assessment is required before the plan can claim compliance (Chapter 5).
**Status.** O (L2-DR-01).

### B.7 Item 5 — Collision risk during operations

**Requirement.** Conjunction assessment with a collision-probability threshold; manoeuvre capability within two days of injection and of a warning while natural decay exceeds five years; trackability (10 cm guideline) and shared orbit data with 100 m accuracy in LEO (ESSBSTU007 5.3.3); SSA registration (ISED D4–D5); for the ISED application, collision probability over the operational life (D6, D7), conjunction procedures and thresholds (D8), a smallest dimension of at least 10 cm (D9) and avoidance capability (D14).
**Design.** 0.6 m/s allocated to six avoidance manoeuvres (prop.yaml); 0.1 m/s gives 25.6 km of along-track displacement in 24 hours (Chapter 9); GPS-derived ephemerides; registration with a screening service; largest dimension 0.366 m.
**Verification.** A (`analysis/ch09_collision.py`); T (simulator scenario `prop_burn_eclipse_power`); I (registration record).
**Status.** O on two points: propulsion is usable only after commissioning, two to four weeks after injection (L2-DR-09); and the action threshold is not set, with 10⁻⁴ possibly removing no risk at the local debris density (L2-DR-10). C on capability, trackability and data sharing.

### B.8 Item 6 — Disposal

**Requirement.** Orbital lifetime after disposal below five years (ESSBSTU007 5.4.2.3 a.1; ISED D10; FCC 22-74); probability of successful disposal above 0.9 (ESSBSTU007 5.4.1.1; ISED D11); disposal capability reassessed before any mission extension (ESAIPOL2023).
**Design.** About 460 retrograde arcs of 20 minutes, 0.0776 m/s each, one per orbit over 30.1 days, lower the perigee from 513 km to 390 km (34.32 m/s impulsive, 35.60 m/s as arcs); a reserve of 40 m/s, 170 hours of firing and 500 starts is kept from mid-mission (Chapter 6).
**Analysis.**

| Quantity | Value | Source |
|---|---|---|
| Residual lifetime, configuration cases | 1.46 yr (mean), 4.17 yr (× 0.35 solar minimum) | NUMBERS.md H3 |
| Residual lifetime, ESA full-cycle ensemble | p50 1.63 yr, p90 3.49 yr | Chapter 5 |
| Residual lifetime, dated ensemble from a 2028 end of mission | p50 4.60 yr, p90 5.41 yr | Chapter 3 |
| Probability of successful disposal | 0.92 at 2 years; 0.90 at 2.54 years; 0.883 at 3 years | Chapter 6 (unit reliabilities assumed) |
| Natural decay without disposal | 4.95 / 14.15 yr; full-cycle p50 4.83 yr, model-dependent | NUMBERS.md H1; Chapter 5 |

**Verification.** A (`00_baseline_check.py`, `ch03_lifetime.py`, `ch05_lifetime_compliance.py`, `ch06_disposal_trade.py`); T (NOM-014 flown on the simulator).
**Status.** CA. The lifetime meets five years under ESA's full-cycle median and in the configuration's cases; the 90th percentile of the dated ensemble exceeds it (L2-DR-02). The plan claims compliance for the disposal orbit only, states both the full-cycle and the dated results, and evaluates NOM-014's trim criterion against the dated forecast at the time of disposal (Chapter 5's recommendation). The disposal probability rests on assumed unit reliabilities (L2-DR-04). The budget holds for two years at design-case drag but not for three (L2-DR-03), nor for a 20 % drag overrun (L2-DR-05). The burn plan itself is open in S5 because of the thrust-offset momentum (S5-DR-10), and the configured drag area is open (S5-DR-04).

### B.9 Item 7 — Passivation

**Requirement.** Deplete or make safe all stored energy at end of life, with a passivation probability of at least 0.90 (ESSBSTU007 5.3.2.2; IADC2025 §5.2.1); prevent on-board autonomy from undoing it.
**Design and operations.**

| Store | Action | Card | Residue |
|---|---|---|---|
| Propellant | Left in place as a solid; reservoir heater off so the orifice closes | NOM-014 Step 9 | At least 19 g of iodine; no stored energy |
| Pressurant | None in the design | — | None |
| Propulsion | Disarm; reservoir heater and power unit off; ground inhibit latched; line off | NOM-014 Step 9 | None |
| Autonomy | Schedule, on-board procedures, monitoring and radio event-actions disabled first | EOL-001 Steps 1–2 | Rules that only switch things off |
| Wheels | Momentum management off; spin-down; attitude control and line off | EOL-001 Step 4 | None |
| Battery | Charge regulator off | EOL-001 Step 5 | Connected; discharges through remaining loads |
| Transmitters | S-band off, then UHF beacon | EOL-002 | Power-on state after a reset not defined |

**Verification.** ROD; T (regulator switching, autonomy disabling and transmitter commands on the engineering model and the simulator).
**Status.** PC: battery cannot be disconnected (L2-DR-08); transmitters' state after a power-on reset is undefined, so the bus could resume emissions in sunlight (L2-DR-06).

### B.10 Item 8 — Re-entry

**Requirement.** Casualty risk below 10⁻⁴ per re-entry (ESSBSTU004; ESSBSTU007 5.5).
**Analysis.** Uncontrolled re-entry; break-up at 78 km; demise screen of the optics (glass, X-4), flywheels (steel, X-5), magnetorquer cores, cells and structure (Chapter 8). At nominal heating no part survives with 15 J or more; with 40 % less heating the four flywheels survive with 43.7 J each and the casualty expectation is 2.66 × 10⁻⁵. The iodine thruster is not screened, because its materials and dry mass are not published; a titanium tank like the one the former module might have carried would survive (casualty expectation 7.67 × 10⁻⁶).
**Verification.** A (screening); a DRAMA/SARA or DAS run with the full parts list before CDR closure.
**Status.** CA (materials and masses assumed; L2-DR-12). The licence condition's wording on controlled re-entry is recorded under Item 11.

### B.11 Item 9 — Hazardous materials

**Requirement.** Identify materials that could harm people or the environment on the ground or in the atmosphere.
**Design.** Solid iodine, at least 19 g and up to about 0.3 kg left after disposal, which sublimes during re-entry; lithium-ion cells; no radioactive or beryllium parts in the configuration. Re-entry deposits about 7.26 kg of alumina and 4.8 kg of nitric oxide from the spacecraft by the open inventory's assumptions (Chapter 12).
**Verification.** ROD of the materials list.
**Status.** C.

### B.12 Item 10 — Dark and quiet skies

**Requirement.** Quantify the visual brightness against 7.0 + 2.5 log₁₀(h/550 km) Vmag with a floor of 7 (7.0 at 513 km); protect radio astronomy; distribute information on request (ESSBSTU007 5.6; ESADQS2026).
**Analysis.** Brightest-case screen 6.78 Vmag (brighter than the target); 7.44 Vmag at the minimum night-time phase angle overhead; median 11.51 Vmag over a year of passes from six observatories (Chapter 11). Unwanted-emission attenuation needed to protect radio astronomy: 57.8 dB (S-band) and 63.8 dB (UHF beacon) at zenith.
**Verification.** A (`analysis/ch11_brightness.py`).
**Status.** PC: brightness compliant with night-time geometry; radio-astronomy protection cannot be verified without the transmitters' emission data, and no procedure distributes the brightness model or antenna pattern (L2-DR-11).

### B.13 Item 11 — Contingency and licence matters

| Event | Response | Card |
|---|---|---|
| Propulsion lost before disposal | Natural decay (4.95 / 14.15 yr); passivate what remains; report the non-compliance | CTG-028 → EOL-001 |
| Mission extension requested | Reassess the reserve, the disposal probability and the lifetime; at most about six months without drag make-up on present evidence (Chapter 15) | End-of-life review |
| Unrecoverable failure | ISED's five-year clock starts at once; report within 21 days under the remote-sensing regulations | Chapter 17 of O1; EOL-003 adapted |
| Licence wording | Condition of licence §15 asks for controlled re-entry, which EOSAT-1 cannot perform (99.0 m/s needed from the disposal orbit); ask ISED to confirm that uncontrolled re-entry within five years with casualty risk below 10⁻⁴ satisfies it | Licence application (L2-DR-13) |

### B.14 Plan through the life cycle

| Review | What the plan must contain |
|---|---|
| MDR | Disposal concept; first lifetime estimate; casualty-risk budget; applicable instruments |
| SRR | Requirements of Items 1–10 with verification methods |
| PDR | Disposal Δv and reserve; first demise screen; stored-energy inventory; collision-avoidance concept |
| CDR | Probabilistic lifetime (full-cycle and dated); disposal-probability model with unit data; DRAMA or DAS assessment; brightness assessment |
| QAR / FRR | Inspection and test evidence (Items 1, 7); registration with the screening service |
| Each extension decision | Reassessment of Items 5–7 |
| ELR | Disposal plan confirmed with current propellant, health and forecast; six-month notice to ISED |

## Part 2 — The report at the end of the mission (outline)

The SDMR is filed with ISED within 60 calendar days of decommissioning (EOL-003 Step 4) and kept with the mission archive. Its sections, with the data EOSAT-1's operations will supply:

1. **Identification.** Mission, licence numbers, international designator, decommissioning date and time of last emission.
2. **Disposal manoeuvres.** Arcs flown (number, Δv each, total), aborts and re-plans; Δv used against 35.60 m/s planned; thruster starts and firing hours used.
3. **Final orbit.** Apogee and perigee from the last GPS solution; residual lifetime at mean activity and in the solar-minimum case, and the dated-ensemble median and 90th percentile, with the method, density model and solar-activity forecast stated.
4. **Passivation state.** Iodine residue (estimated mass, reservoir temperature), propulsion inhibit status, battery state of charge and charge current after EOL-001 Step 5, wheel momentum, autonomy status, transmitter state after EOL-002; residues that could not be removed.
5. **End of emissions.** Time of S-band carrier loss and of the last beacon packet; result of the two listening passes.
6. **Re-entry.** Predicted window; casualty-risk statement with reference to the demise analysis.
7. **Residual risks and deviations.** Every item of Part 1 not closed as planned, with its finding and disposition.
8. **Notifications.** SSA service informed; remote-sensing authority and national registry confirmations; name and contact of the owner who will follow the object to re-entry and send the removal notice.

*[Sources: ESACAP (template reference); Chapters 2–13 and their scripts; O1 Chapter 19 and cards NOM-014, EOL-001 to EOL-003, CTG-028; Appendix F]*
