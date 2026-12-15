# Chapter 5 — Cleanliness, Contamination Control and ESD

> **Recommended background.** ECSS-Q-ST-70-01C Rev.1 (Cleanliness and contamination control); ECSS-Q-ST-70-02C (Thermal vacuum outgassing test for the screening of space materials); ECSS-Q-ST-20-08C (Storage, handling and transportation of spacecraft hardware), on ESD protection; the CubeSat Design Specification Rev. 14.1, clause 2.1.7. Chapter 3 derives the thermal test levels this chapter's bake-out has to live with, and Chapter 4 places the cleanroom in the facility plan. The imager's optical allowable belongs to P1, *Optical Payloads*; the battery's thermal limits to S3, *Spacecraft Power Systems*.

A spacecraft can pass every functional and environmental test and still fly with a degraded instrument because of what settled on it during integration. The ocean-colour imager on EOSAT-1 looks at water-leaving radiance in four bands from 443 nm to 865 nm, and the blue band carries most of the chlorophyll signal; a film of condensed organics a fraction of a micrometre thick on the cold focal-plane window absorbs most strongly at the short-wavelength end, exactly where the science is. Electrostatic discharge is the other invisible hazard of the integration room. A technician walking across a vinyl floor in dry air can carry several kilovolts, and the discharge into a connector pin lasts about 150 ns, long enough to puncture a gate oxide and short enough to leave no mark anyone will see before the unit fails in orbit.

This chapter treats both as parts of one discipline: controlling what reaches the flight hardware between the box of qualified units and the dispenser. It explains how contamination arises and travels, how materials are screened, how a cleanroom is specified and monitored, how a contamination budget is written and closed, how a bake-out is planned, and how an ESD control programme protects the electronics. The EOSAT-1 worked examples build a first-order molecular deposit budget for the focal-plane window, plan a bake-out that runs into the limits of the battery and the imager, and check whether the spacecraft's bus voltage allows the ESD test to be omitted.

## Learning objectives

By the end of this chapter, you will be able to:

1. Write a contamination control plan for a small spacecraft with a cold optical payload, including budgets for particulate and molecular contamination
2. Select materials using outgassing data (TML or RML, and CVCM) and explain the ECSS-Q-ST-70-02 screening and the CDS limits
3. Specify a cleanroom class, garments, monitoring and access rules, and interpret particle fallout data
4. Design an ESD control programme for integration (grounding, ionisation, humidity, packaging) and decide whether an ESD test can be omitted under ECSS-E-ST-20
5. Plan a bake-out, derive time-temperature equivalents, and resolve conflicts with unit temperature limits

Vendor products are named in this chapter as representative examples; no endorsement is implied.

---

## 5.1 Why contamination matters to EOSAT-1

### 5.1.1 The ocean-colour imager and its cold focal plane

EOSAT-1's payload is a wide-field multispectral pushbroom imager with an 8192-pixel linear detector of 5.5 µm pitch behind an 84.5 mm focal-length telescope, imaging at 443, 560, 665 and 865 nm (`mission.yaml`, `payload.yaml`). The detector sits on a focal-plane assembly (FPA) held at −15 °C by a 15 W cooler (`tcs.yaml fpa_envelope`, `eps.yaml fpa_cooler_power_w`), commandable between −20 °C and 0 °C. The imager's power, mass and envelope follow the Simera Sense TriScape100 [SIMERA-TS100]; its optics do not, which matters later when the datasheet's survival limit enters the bake-out.

Cold surfaces are traps. A molecule leaving a warm adhesive at room temperature travels in a straight line in vacuum until it hits something; if that something is colder than the temperature at which the species condenses, it stays. The FPA window at −15 °C is about 35 K colder than the surrounding structure in normal operation, which makes it the preferred sink for every condensable species inside the instrument cavity. The simulator models the counter-measure: a decontamination heater (`TCS_DECONTAMINATION_START`, function 47 of service 8) that drives the FPA to a target the command catalogue gives as typically +50 °C, evaporating the film back off. The EOSAT-1 thermal manual warns that this bake will breach the FPA's red-high limit of +17.5 °C deliberately (`manual/03_tcs.md` §6), by 32.5 K. An on-orbit decontamination mode is a design admission that ground control will not be perfect; it does not excuse poor ground control, because every heating cycle of the FPA costs operating time and thermal cycles on the detector bond.

### 5.1.2 Molecular and particulate contamination

Contamination comes in two forms that behave differently and are controlled differently.

**Particulate contamination** is solid matter: skin flakes, clothing fibres, metal swarf from drilling, paint chips, dust carried in on packaging. Particles on an optical surface scatter light, raising the stray-light floor of the image and, for a pushbroom detector, producing streaks when a particle sits over a pixel column. Particles on a mechanism can jam it; particles inside a connector can bridge pins. Particles arrive by fallout from the air, by contact with gloves and tools, and by being shaken loose from the spacecraft itself during vibration.

**Molecular contamination** is condensed vapour: low-molecular-weight fractions of silicones, plasticisers from cable insulation, uncured epoxy, lubricants, fingerprint oils. It forms thin films that absorb and scatter, mostly in the ultraviolet and blue, and changes the optical properties of thermal surfaces and solar cell cover glass as well. Molecular contamination arrives by outgassing in vacuum, accelerated by temperature, and by redeposition from test chambers that were themselves contaminated by a previous customer.

Figure 5.1 shows the sources and paths for EOSAT-1. The controls differ by path: particles are fought with air cleanliness, garments, covers and cleaning; molecules are fought with material selection, bake-out and keeping cold surfaces covered or warm during the phases when outgassing is high.

![Figure 5.1](figures/out/fig_v1_05_1_contam_paths.png)

**Figure 5.1** — Contamination sources and transport paths to the EOSAT-1 imager. Particulate paths (black) end on the aperture and optics; molecular paths (orange) end on the cold focal-plane window. The controls listed are those of the EOSAT-1 contamination control plan (§5.4).

*[Source: ECSS-Q-ST-70-01 (contamination control plan, cleanliness requirements and budgets); EOSAT-1 configuration `tcs.yaml`, `commands/tc_catalog.yaml`, `manual/03_tcs.md`]*

---

## 5.2 Materials and outgassing

Every non-metallic material on a spacecraft outgasses to some degree. The question is how much, of what, and where it goes. The first line of defence is to choose materials that release little and of that little, condense less.

The standard screening test is defined in ECSS-Q-ST-70-02 [ECSS-Q-ST-70-02] and, in its US form, in ASTM E595, which the CubeSat Design Specification uses. A small sample is conditioned, weighed, heated in vacuum for a day at 125 °C while a collector plate beside it is held at room temperature, and weighed again together with the collector. Three numbers come out:

- **TML**, total mass loss: the fraction of the sample's mass lost in the test, including water;
- **RML**, recovered mass loss: TML corrected for the water the sample re-absorbs when returned to air, which ECSS prefers because water is not a contaminant that stays on optics at operating temperatures;
- **CVCM**, collected volatile condensable material: the fraction of the sample's original mass that condensed on the collector.

CVCM is the number that matters for a cold optic, because it measures what will stick to a surface colder than the source. TML or RML matters for dimensional stability and for the pressure history in the instrument cavity.

The CubeSat Design Specification requires CubeSat materials to meet TML ≤ 1.0 % and CVCM ≤ 0.1 % [CDS-14.1, 2.1.7]. These limits are a screen and say nothing about suitability for a particular optic. A material at the limit releases 1 mg of condensables per gram, and as §5.4 shows, 40 g of such materials with a view of a cold window are enough to use up an optical allowance several times over unless something else is done. For a contamination-sensitive payload the contamination control plan normally tightens the screen near the optic (lower CVCM, or a requirement that the material has been baked) and keeps the CDS limits for the rest of the spacecraft.

The practical tool is a **declared materials list**: every non-metallic material on the spacecraft with its supplier, product name, cure schedule, mass, location and outgassing data, each line traced to a test report or a database entry. NASA's outgassing database and ESA's materials databases publish screening results for thousands of products; where a material is absent or its cure differs from the tested cure, the project tests it or replaces it. Commercial CubeSat units arrive with their own internal materials, which the unit supplier may not list. The EOSAT-1 approach follows GEVS's observation that for many CubeSats proper material selection and simple handling are enough [GEVS, App. B §2.8.1], with two additions: a request to each unit supplier for the materials list of anything inside the imager bay, and a system bake-out (§5.5) as the catch-all for what the list misses.

Three classes of material cause most trouble on small spacecraft:

1. **Silicones** (RTV adhesives, conformal coatings, thermal gap fillers). Low-molecular-weight siloxanes migrate along surfaces as well as through vacuum, and the films they leave turn dark under ultraviolet light in orbit. Space-grade low-outgassing silicones exist; the hardware-store versions do not belong near optics.
2. **Cable insulation and heat-shrink**. PVC insulation outgasses plasticisers heavily and is excluded outright; PTFE and polyimide insulations are standard.
3. **Adhesives, potting and tapes**. Two-part epoxies are acceptable when fully cured to the tested schedule; a short cure at room temperature can leave the outgassing several times higher. Pressure-sensitive tapes vary widely and are a common source of failed screening.

*[Source: ECSS-Q-ST-70-02 (screening test, RML and CVCM); CDS-14.1 clause 2.1.7; GEVS Appendix B §2.8.1]*

---

## 5.3 Cleanrooms

### 5.3.1 Classes and what they measure

A cleanroom is classified by the concentration of airborne particles above a set of sizes, under the ISO 14644-1 scheme (further reading; the standard itself is not open). Each ISO class step represents a tenfold change in the permitted concentration. ISO class 8 corresponds to the older US "class 100 000" and is the usual class for spacecraft integration halls; ISO class 5, the older "class 100", is achieved locally in laminar-flow benches and tents where the air is filtered and moves in one direction across the work.

EOSAT-1 is integrated in an ISO class 8 room at 15–25 °C and 30–65 % relative humidity, the processing environment that the SpaceX rideshare guide specifies for payload processing [SPX-RPUG] (V1-X02, V1-X09). Imager aperture work, which happens only twice in the campaign (removal of the transport cover for the end-to-end optical check, and the final cover removal before integration into the dispenser), is done under an ISO class 5 laminar-flow bench with the spacecraft oriented so that the aperture faces into the airflow.

The class is a measure of the air alone. A spacecraft standing in an ISO class 8 room for 40 days accumulates particles at a rate that depends on air cleanliness, on activity in the room, on the orientation of the surface and on how often it is covered. Surface cleanliness is therefore specified and measured separately (§5.3.3).

### 5.3.2 Behaviour, garments and access

Most particles in an occupied cleanroom come from the people in it. A person at rest sheds skin and fibres continuously; walking multiplies the rate. The defences are procedural:

- **Garments.** Coveralls, hoods, overshoes, gloves and face masks of low-shedding fabric, donned in a gowning area in a fixed order (top to bottom), replaced on a stated schedule. Gloves are changed after touching anything outside the clean zone.
- **Access control.** An access list of trained people; visitors escorted and counted; no more than a stated number of people in the room at once. The EOSAT-1 room allows four.
- **Materials control.** No paper, cardboard, pencils, cosmetics or food. Documents enter as laminated sheets or on tablets. Packaging is removed in the airlock.
- **Cleaning.** Floors and benches wiped on a schedule with lint-free wipes and isopropyl alcohol; the schedule and the operator are logged.
- **Covers.** Every optical and sensitive surface stays covered except during the operation that needs it uncovered. Covers that must be removed before flight are red-tagged ("remove before flight") and tracked on a list that the final close-out procedure reads.

These rules cost little to follow; they lapse when an operation has become routine, the failure mode Chapter 6 examines in handling operations.

### 5.3.3 Monitoring and witness samples

Three measurements show whether the cleanroom and the procedures work:

1. **Airborne particle counts** with an optical particle counter at fixed locations, logged continuously or at stated intervals, to show the room stays within its class.
2. **Particle fallout** on witness plates: clean glass or silicon plates exposed beside the spacecraft at the height and orientation of its critical surfaces, collected at intervals and inspected under a microscope or with an obscuration meter. ECSS-Q-ST-70-50 [ECSS-Q-ST-70-50] defines particle fallout monitoring for spacecraft and cleanrooms. Fallout is the number that predicts what lands on the optics.
3. **Molecular witness samples**: polished plates or mirrors exposed beside the spacecraft, through bake-out and TVAC as well as in the room, then analysed for deposited film (by weighing, infrared spectroscopy, or a solvent rinse). A thermoelectric quartz crystal microbalance (TQCM) measures deposition in real time inside a vacuum chamber; §5.5 uses one as the end criterion of the battery bake.

Fallout data are interpreted as a rate per unit area per unit time for particles above a stated size. Multiplying by the exposed area and the time a surface is uncovered gives an expected count. Problem 2 works an example. For a covered aperture the hours spent uncovered dominate the particle budget, by a larger factor than a change of room class can buy.

*[Source: SPX-RPUG (processing environment ISO class 8, temperature and humidity); ECSS-Q-ST-70-50 (particle fallout monitoring); ECSS-Q-ST-70-01 (cleanroom requirements); ISO 14644-1 as further reading]*

---

## 5.4 The contamination control plan and budget

ECSS-Q-ST-70-01 [ECSS-Q-ST-70-01] asks for a contamination control plan that identifies contamination-sensitive items, sets cleanliness requirements on them, allocates the allowed contamination across the life of the hardware, and defines the controls and verification at each phase. The plan for a CubeSat can be a few pages; what matters is that it contains numbers that can be checked.

The structure that works for EOSAT-1 is:

1. **Sensitive items and their end-of-life allowables.** The FPA window (molecular film, transmission loss at 443 nm), the telescope optics (particles, scatter), solar cell cover glass (molecular film, power loss), the star tracker baffles and optics (particles), thermal radiator surfaces (molecular film, emissivity change).
2. **Budget by phase.** The allowable is split between integration, test (bake-out, TVAC), launch-site processing, launch and ascent, and on-orbit outgassing. The on-orbit share is usually the largest for molecular contamination, because the spacecraft outgasses for months once it is in vacuum and in sunlight.
3. **Controls.** Materials screening, cleanroom class, covers, bake-out, purge, handling rules.
4. **Verification.** Witness samples and their acceptance values, inspections under white and ultraviolet light, TQCM data from bake-out and TVAC.

### Worked example 5.1 — First-order molecular budget for the EOSAT-1 FPA window

**Question.** Does the EOSAT-1 materials selection, together with a system bake-out, keep the molecular film on the FPA window within a 2 % transmission loss at 443 nm?

**Inputs.** All but the configuration values are stated assumptions; P1 owns the optical allowable and will replace them.

**Table 5.1** — Inputs to the molecular deposit estimate.

| Input | Value | Basis |
|---|---|---|
| FPA window temperature | −15 °C | `tcs.yaml fpa_envelope.setpoint_default_c` |
| Non-metallic mass with a view of the window | 40 g | assumption: adhesives, harness and coatings in the imager bay |
| CVCM of that material | 0.1 % | CDS-14.1 limit, the worst material that still passes |
| Fraction of emitted condensables reaching the window, $F$ | 0.02 | assumption: geometric view plus reflections |
| Sticking coefficient at −15 °C, $s$ | 1 | assumption, conservative for a cold surface |
| Window area, $A$ | 10 cm² | assumption: 50 mm × 20 mm over the 45 mm detector array |
| Film density, $\rho$ | 1.0 g/cm³ | assumption, typical of organic films |
| Film absorption coefficient at 443 nm, $k$ | 0.2 µm⁻¹ | assumption; sensitivity shown below |
| Fraction of condensables left after bake-out | 0.10 | assumption |
| Allowable transmission loss at 443 nm | 2 % | assumption pending P1 |

**Method.** Treat the CVCM as an upper bound on the condensable mass each gram of material can release over the mission; the screening test is far hotter than the imager bay, so this is conservative. The mass deposited on the window is

$$m_d = m_{nm}\, \mathrm{CVCM}\, F\, s\, f_{left}$$

where $f_{left}$ is the fraction remaining after bake-out. The areal density and film thickness are

$$\sigma = m_d / A$$

$$\delta = \sigma / \rho$$

and the transmission of a uniformly absorbing film is

$$T = \exp(-k\,\delta)$$

so the transmission loss is $1 - T$. Inverting for the allowable thickness at a given loss $\ell$:

$$\delta_{allow} = -\ln(1-\ell)/k$$

**Result.** The 40 g of material can release 40 mg of condensables. Without a bake-out, 2 % of that reaching the window gives 80 µg/cm², a film 0.80 µm thick, and a transmission loss of 14.8 % at 443 nm. After a bake that removes 90 % of the condensables, the deposit is 8 µg/cm² and the loss 1.59 %. The allowable deposit for a 2 % loss is 10.1 µg/cm², so the after-bake deposit uses about four-fifths of it: the ratio of allowable to expected is 1.26 (`analysis/ch05_contamination.py`, NUMBERS_ch05 C5.5–C5.12).

**Sensitivity.** The absorption coefficient is the least certain input. Table 5.2 shows the after-bake loss for coefficients spanning a factor of twenty. The budget closes for $k$ up to 0.25 µm⁻¹ (C5.14) and fails above it.

**Table 5.2** — After-bake transmission loss at 443 nm against the assumed film absorption coefficient (deposit 8 µg/cm²).

| $k$ (µm⁻¹) | 0.05 | 0.1 | 0.2 | 0.5 | 1.0 |
|---|---|---|---|---|---|
| Loss (%) | 0.40 | 0.80 | 1.59 | 3.92 | 7.69 |

**Checks.** The deposit is linear in mass, CVCM, $F$ and $s$, and vanishes in the limit $F \to 0$ (a window with no view of the source), as it must. Dimensionally, g × (–) / cm² gives g/cm², and (g/cm²)/(g/cm³) gives cm; at 1 g/cm³, 1 µg/cm² is 10 nm, which reproduces 0.80 µm from 80 µg/cm². For small $k\delta$ the loss approaches $k\delta$: 16.0 % and 1.60 % against the exponential's 14.8 % and 1.59 %, so the exponential form is the slightly less conservative of the two and the difference does not change any conclusion.

**Consequences for the plan.** The CDS screening limit alone does not protect a cold optic: materials at the limit, with an unbaked spacecraft, produce a loss seven times the allowable. Bake-out is what brings the estimate inside the budget, and with a margin of only 26 % on an uncertain absorption coefficient, two further controls earn their place in the plan: a tighter CVCM requirement (for example 0.05 %) for anything inside the imager bay, and a requirement that the FPA cooler is not switched on in a vacuum chamber until the rest of the spacecraft has been at its hot plateau long enough for the outgassing rate to fall (Problem 4). The decontamination heater remains as the in-orbit recovery path.

*[Source: method developed for this book from first principles; CDS-14.1 clause 2.1.7 for the CVCM limit; EOSAT-1 `tcs.yaml`. Inputs other than the configuration values are assumptions recorded in NUMBERS_ch05.]*

The particulate budget is built the same way, with fallout rate, uncovered time and aperture area as inputs (Problem 2). Because the imager aperture is covered except for a few hours, the particulate budget for EOSAT-1 is dominated by the launch-site access and by particles shaken loose in vibration, which is why the last cover removal is scheduled after the last vibration-type operation and as late as the dispenser integration allows.

---

## 5.5 Bake-out

### 5.5.1 Purpose and end criteria

A bake-out heats hardware in vacuum to drive out volatile species before flight, so that they are removed by the chamber's pumps and cold traps instead of condensing on the flight optics in orbit. It is the one control that deals with material the declared materials list did not catch.

Launch providers require it for CubeSats. NASA's Launch Services Program dispenser requirements specify a bake-out at 70 °C for at least 3 hours, or alternatively at 60 °C for at least 6 hours [LSP-317, Table 1]. GEVS Appendix B notes that a system-level bake is generally required so that the CubeSat carries no outgassing products, and that a TQCM is not needed if the CubeSat meets the time-at-temperature requirement [GEVS, App. B §§2.6.1–2.6.2].

There are two ways to say when a bake is finished:

1. **Time at temperature.** The hardware is held at the specified temperature for the specified time after stabilisation. Simple, auditable, and blind to what is actually coming off.
2. **Rate-based.** A TQCM held cold in the chamber measures the deposition rate; the bake ends when the rate falls below a stated value for a stated period. This measures the thing that matters and can end a bake early or extend it, at the cost of an instrument and an interpretation.

For a whole CubeSat at the launch provider's temperature, time at temperature is accepted. For a part baked colder than the requirement, a rate criterion is the honest way to show equivalence.

**Time-temperature equivalence.** The LSP pair (70 °C for 3 h, 60 °C for 6 h) implies that the provider treats a 10 K drop as halving the outgassing rate. If the outgassing rate follows an Arrhenius law, rate $\propto \exp(-E_a/RT)$, then equal outgassed mass requires

$$\frac{t_2}{t_1} = \exp\!\left[\frac{E_a}{R}\left(\frac{1}{T_2} - \frac{1}{T_1}\right)\right]$$

and the LSP pair fixes the activation energy:

$$E_a = \frac{R \ln(t_2/t_1)}{1/T_2 - 1/T_1}$$

With $T_1$ = 343.15 K, $T_2$ = 333.15 K and $t_2/t_1$ = 2, $E_a$ = 65.9 kJ/mol (C5.2). Substituting back returns a rate ratio of exactly 2, a check that the arithmetic is closed. The equivalence is only as good as the assumption that one activation energy describes the materials being baked; real outgassing is a mixture of species, some diffusion-limited, so the equivalence is used to set a starting duration that the TQCM then confirms.

### 5.5.2 EOSAT-1: the battery problem

### Worked example 5.2 — Bake-out plan for EOSAT-1

**Question.** Can EOSAT-1 be baked at the LSP temperatures as a complete spacecraft, and if not, what is the plan?

**Inputs.** The LSP temperatures; the unit limits from the MCS limit file (`mcs/limits.yaml`) and from datasheets: the GomSpace BPX battery, rated for discharge from −20 °C to +60 °C and for charge from 0 °C to +45 °C [GS-BPX]; the TriScape100 survival range of −25 °C to +65 °C [SIMERA-TS100]; and the MCS red-high limits of the S-band power amplifier (0x050F, 65 °C), the gyro (0x0273, 60 °C), the OBC (0x0406, 70 °C) and the wheels (0x0218, 70 °C). The OBC figure disagrees with `tcs.yaml`, which owns the OBC hot limit at +60 °C by the author's ruling of 15 December 2026 (S2-DR-21); against +60 °C the 70 °C bake exceeds the OBC limit by 10 K and the 60 °C bake meets it with no margin.

**Method.** Compute the margin of each limit against each bake temperature. A negative margin means the bake exceeds the limit. Distinguish datasheet ratings (what the unit can survive) from MCS red limits (alarm levels set for operations, which may sit inside the rating).

**Table 5.3** — EOSAT-1 unit limits against the LSP bake-out temperatures (C5.1.1–C5.1.7).

| Unit and limit | Limit (°C) | Kind | Margin to 70 °C (K) | Margin to 60 °C (K) |
|---|---|---|---|---|
| Battery, MCS red-high (0x0407) | 45 | operational limit | −25 | −15 |
| Battery, BPX discharge maximum | 60 | datasheet rating | −10 | 0 |
| Imager, TriScape100 survival maximum | 65 | datasheet rating | −5 | +5 |
| S-band PA, MCS red-high (0x050F) | 65 | operational limit | −5 | +5 |
| Gyro, MCS red-high (0x0273) | 60 | operational limit | −10 | 0 |
| OBC, MCS red-high (0x0406) | 70 | operational limit | 0 | +10 |
| Wheels, MCS red-high (0x0218) | 70 | operational limit | 0 | +10 |

*[Source: LSP-317 Table 1; GS-BPX; SIMERA-TS100; `mcs/limits.yaml`]*

![Figure 5.2](figures/out/fig_v1_05_2_bakeout.png)

**Figure 5.2** — EOSAT-1 unit limits against the LSP bake-out temperatures. Blue bars are datasheet ratings; grey bars are MCS red-high alarm limits, which are operational settings and may lie inside the unit's real rating.

**Result.** A whole-spacecraft bake at 70 °C is not possible. The battery fails both routes: the bake is 25 K above its MCS red-high limit and 10 K above the BPX discharge maximum, so the conclusion does not depend on which limit one trusts (finding V1-DR-03, Chapter 2). The battery comes out (V1-X08) and is baked separately at 40 °C, 5 K below its 45 °C charge maximum (C5.4). The Arrhenius equivalence gives 27.4 h at 40 °C for the same outgassed mass as 3 h at 70 °C (C5.3); the cruder rule of halving per 10 K gives 24 h, 12 % less. The battery bake is planned as 28 h with a TQCM end criterion, which settles the disagreement between the two estimates by measurement.

The analysis also shows something V1-X08 did not address. With the battery out, the 70 °C bake still exceeds the TriScape100-class imager's 65 °C survival rating by 5 K, and the PA and gyro alarm limits by 5 K and 10 K. The imager figure is a datasheet rating for the reference product, whose optics differ from EOSAT-1's, so it may not hold for the flight instrument in either direction; it is still the only rating available, and a bake plan that exceeds the only rating available cannot be approved.

> **Design-review finding V1-DR-05.** The system bake-out of V1-X08 (battery out, 70 °C, ≥ 3 h) exceeds the imager's survival rating (65 °C) by 5 K and the S-band PA and gyro MCS red-high limits by 5 K and 10 K.
> **Options.** (a) Bake battery-out at the LSP alternative of 60 °C for ≥ 6 h: imager +5 K, PA +5 K, gyro and BPX at 0 K (battery not present), OBC and wheels +10 K. Obtain the gyro's non-operating rating, since its 60 °C figure is an alarm level. (b) Bake at 70 °C with the imager removed and baked separately by its supplier at its own limit, then integrate it last in the cleanroom; this adds an integration step after bake-out and reopens the imager bay. (c) Ask the launch provider to accept a lower temperature with a TQCM rate criterion.
> **Recommendation.** Option (a), with a TQCM fitted as a second criterion, because it meets a published LSP alternative without a waiver and keeps every known rating non-negative. Action on P1 and S6/S8 to supply non-operating ratings for the imager, PA and gyro.

**Checks.** Each margin is a subtraction of two sourced numbers; the battery conclusion follows from both the datasheet route and the MCS route, as the plan required. The equivalence duration is bracketed by the closed-form Arrhenius result and the doubling rule (24.0 h and 27.4 h).

**The iodine thruster.** The reservoir temperature (`prop.tank_temp`, 0x0B04) now has flight limits in `mcs/limits.yaml` (red −30 °C and +110 °C). The bake limit that matters is lower: the unit's listed operating maximum is +50 °C, 20 K below the 70 °C bake and 10 K below the 60 °C alternative, and the listing gives no storage limit [SATSEARCH-NPT30] (C5.22). The propellant adds a second concern. Iodine sublimes, and the vapour-pressure fit in `prop.yaml` gives 0.56 kPa at 60 °C and 1.06 kPa at 70 °C. If the unit's feed path is open to the chamber, the open-orifice law that the simulator applies to a hot reservoir releases up to 41 mg/h at 60 °C, 0.24 g over the 6 h bake; a 45 °C bake held for the Arrhenius-equivalent 18.4 h releases 0.26 g by the same law, because the longer hold outweighs the lower rate (C5.24). The law is an upper bound, since the published unit lets iodine re-solidify in its feed path when unheated. Iodine is corrosive and condenses on the coldest surface in view: in a bake that is the TQCM and the chamber cold plate, and on the spacecraft the silver interconnects of the solar cells and the imager window. Finding V1-DR-19 records the case. Until the supplier states the unit's non-operating range and how it holds its iodine when unheated, the bake plan treats the thruster as a separate item: baked by its supplier within its own limit and fitted after the system bake through the −X face, with a witness plate at the exit plane during TVAC.

**Sequence in the flow.** The bake-out follows the last operation that opens the spacecraft and precedes TVAC, so that TVAC is the first vacuum exposure of the baked spacecraft and its witness samples measure what the bake did not remove. In practice the two are run in the same chamber booking: the 143 h TVAC chamber time of Chapter 10 includes 24 h of pump-down and bake (NUMBERS H4.8 allowance). The chamber itself must be clean: a bake is preceded by an empty-chamber bake with a TQCM or witness plate to show the chamber is not the source.

---

## 5.6 Electrostatic discharge

### 5.6.1 How ESD damages electronics

Two dissimilar materials that touch and separate exchange charge. A person walking on an insulating floor, a roll of adhesive tape being unwound, or a polyethylene bag being pulled off a board can reach several kilovolts. When the charged object approaches a conductor at a different potential, the air gap breaks down and the stored charge flows in a short, high-current pulse.

The human-body model used in this chapter represents a person as a 100 pF capacitor discharging through 1.5 kΩ. The energy and peak current of a discharge from voltage $V$ are

$$E = \tfrac{1}{2} C V^2$$

$$I_{pk} = V / R$$

and the pulse decays with time constant $\tau = RC$ = 150 ns (C5.18). Table 5.4 gives the values at three charging voltages.

**Table 5.4** — Human-body-model discharge (100 pF, 1.5 kΩ), C5.17.

| Charging voltage | Energy | Peak current |
|---|---|---|
| 2 kV | 0.20 mJ | 1.33 A |
| 4 kV | 0.80 mJ | 2.67 A |
| 8 kV | 3.20 mJ | 5.33 A |

A fraction of a millijoule is nothing to a person, who feels a discharge only above a few kilovolts. Delivered in 150 ns into a MOS gate whose oxide breaks down at tens of volts, or into a junction a few micrometres across, it melts silicon. The damage takes two forms. **Catastrophic** failures leave a dead pin and are found at the next functional test. **Latent** damage leaves a weakened junction or a partly punctured oxide that passes every test and fails later under thermal cycling or radiation, which is why ESD control is a reliability concern and not only a yield concern: a latent failure found in orbit cannot be reworked.

The parts most at risk on EOSAT-1 are the CMOS detector and its readout electronics, RF front ends (the S-band low-noise amplifier and the UHF receiver), the GPS receiver input, and any interface circuit brought out to an external connector, such as the umbilical and the test port. Commercial CubeSat units vary in how much on-board ESD protection they carry at their connectors, and a project rarely knows; the safe assumption is that every exposed pin is sensitive.

### 5.6.2 ESD-protected areas and handling

An ESD control programme keeps all conductors, including people, at the same potential, removes charge from insulators that cannot be grounded, and shields sensitive items when they leave the protected area. ECSS-Q-ST-20-08 [ECSS-Q-ST-20-08] includes ESD protection among its requirements for handling, storage and transport of spacecraft hardware. The elements, laid out for EOSAT-1 in Figure 5.3, are:

- **The ESD-protected area (EPA)**, a marked zone with a dissipative floor and work surfaces, all bonded to a common ground point, and access limited to trained people.
- **Personnel grounding**: wrist straps at the bench, heel or toe straps on the dissipative floor, tested at entry with a logged tester. A person who moves around the spacecraft, as integrators do, uses footwear grounding plus a wrist strap when working on the hardware.
- **Ionisation** to neutralise charge on insulators that cannot be grounded, such as plastic covers, cable ties and MLI.
- **Humidity**: charge generation falls as relative humidity rises. The 30–65 % RH band of the EOSAT-1 room [SPX-RPUG] gives some protection at its upper end and little at the lower; the plan sets an alarm at 30 % RH and suspends work on unprotected connectors below it.
- **Packaging**: units leave the EPA in shielding bags, never in ordinary polyethylene; connectors are closed with conductive caps when unmated.
- **Procedures**: touch the grounded spacecraft structure before touching a connector; mate connectors only with the spacecraft grounded; no ordinary plastics, paper or synthetic outer clothing in the EPA.

![Figure 5.3](figures/out/fig_v1_05_3_epa.png)

**Figure 5.3** — ESD-protected area for EOSAT-1 integration inside the ISO class 8 room. Benches, EGSE rack and storage are bonded to a common ground point; personnel are tested at entry.

The cleanroom and the EPA pull in opposite directions on two points. Cleanroom garments of synthetic fabric are low-shedding and charge readily, so the garments must be of a dissipative grade. Low humidity helps some contamination controls and harms ESD control, so the humidity band is a compromise that both plans must accept.

### 5.6.3 ESD in the test chamber, on the launch pad, and in orbit

Inside a vacuum chamber the spacecraft is isolated on its fixture and the chamber's cryogenic shroud and ground support cables form the only paths to ground. The test configuration bonds the spacecraft structure to the chamber ground through the test adapter, and the umbilical shield is grounded at one end only. At the launch site, the spacecraft in its dispenser is handled through the dispenser's own grounding, and the launch provider's ground rules apply.

In orbit, spacecraft charging is a different mechanism: plasma and energetic electrons charge surfaces and insulators, and discharges on the solar array or inside dielectrics can damage electronics. ECSS-E-ST-20-06 [ECSS-E-ST-20-06] gives the test methods. ECSS-E-ST-20 [ECSS-E-ST-20] allows the ESD test to be omitted when the power bus is below 30 V, on the basis that arcs sustained by the bus cannot occur at lower voltages.

### Worked example 5.3 — Does EOSAT-1 need an ESD test?

**Inputs.** The battery's linear open-circuit voltage from 24.0 V empty to 33.6 V full; the bus follows the battery up to a cap of 33.4 V (`eps.yaml`, `eps_basic.BUS_CAP_V`); the separation state of charge is 90 % (`simulation.yaml`).

**Method.** Find the state of charge at which the unregulated bus crosses 30 V:

$$\mathrm{SoC}_{30} = \frac{30 - V_0}{(V_{100} - V_0)/100}$$

**Result.** $\mathrm{SoC}_{30}$ = 62.5 % (C5.19). The bus voltage at the 90 % separation state of charge is 32.64 V (C5.20), and the bus spans 24.0–33.4 V (C5.21). EOSAT-1's bus therefore exceeds 30 V whenever the battery is above 62.5 % charged, which is most of its sunlit life.

**Check.** At 62.5 %, $V$ = 24.0 + 0.096 × 62.5 = 30.0 V.

> **Design-review finding V1-DR-06.** The EOSAT-1 bus is battery-direct and exceeds 30 V above 62.5 % state of charge (32.64 V at separation), so the ECSS-E-ST-20 condition for omitting the ESD test is not met by the bus voltage alone.
> **Options.** (a) Perform the ESD test (or a solar-array secondary-arc test under ECSS-E-ST-20-06) on representative hardware. (b) Justify omission from the array string design and spacing, with S3 showing that no array-to-structure or cell-to-cell gap can sustain an arc at 33.4 V; this links to the series finding on array string voltage (S3). (c) Regulate or limit the bus below 30 V, which changes the EPS design and every bus-voltage threshold in `simulation.yaml`.
> **Recommendation.** Option (b), with S3 as owner, falling back to (a) if the justification does not close. Option (c) is out of proportion to the risk at this stage.

*[Source: ECSS-E-ST-20 (ESD test omission below 30 V); ECSS-E-ST-20-06 (spacecraft charging test methods); `eps.yaml`, `simulation.yaml`]*

---

## Summary

| Topic | Main points |
|---|---|
| Why it matters | The −15 °C FPA window is a cold trap; a film absorbs most at 443 nm, the science band; particles scatter and streak |
| Materials | ECSS-Q-ST-70-02 screening gives RML and CVCM; CDS limits TML ≤ 1.0 %, CVCM ≤ 0.1 % are a screen, tightened near the optic |
| Cleanroom | ISO class 8 for integration, ISO class 5 bench for aperture work; people are the main particle source; covers and uncovered time dominate the particle budget |
| Budget | 40 g at the CVCM limit gives 14.8 % loss unbaked and 1.59 % after bake against a 2 % allowable; margin depends on the film absorption coefficient |
| Bake-out | LSP 70 °C/3 h or 60 °C/6 h; Arrhenius equivalence 65.9 kJ/mol; battery out and baked at 40 °C for about 28 h with a TQCM; 70 °C also exceeds the imager rating (V1-DR-05) |
| ESD | HBM: 0.80 mJ, 2.67 A, 150 ns at 4 kV; EPA, grounding, ionisation, humidity, shielding packaging; EOSAT-1's bus exceeds the 30 V ESD-test omission threshold above 62.5 % SoC (V1-DR-06) |

---

## Problems

1. **Material screening.** Five candidate materials have the following screening results (TML %, CVCM %): A (0.45, 0.02), B (1.20, 0.05), C (0.80, 0.11), D (0.95, 0.09), E (0.30, 0.01). Accept or reject each against CDS clause 2.1.7. Which would you still question for use inside the imager bay, and why?

2. **Particle fallout.** Witness plates in the EOSAT-1 room show a fallout rate of 2000 particles of 5 µm and larger per square metre per day. Estimate how many such particles settle on a 30 mm diameter aperture left uncovered for 40 days. Repeat for the case where the aperture cover is removed for only 8 hours in total. What does the comparison say about where to spend effort?

3. **Bake-out with a thruster limit.** EOSAT-1's iodine thruster is rated to +50 °C. Using the activation energy implied by the LSP time-temperature pair, find the duration at 45 °C (5 K margin) that is equivalent to 70 °C for 3 h. Compare with the doubling-per-10-K rule.

4. **Cold focal plane in TVAC.** Explain why the FPA should be the last item to cool and the first to warm in each TVAC cycle. For EOSAT-1, what is the temperature span between the default FPA set point and the decontamination target?

5. **Access rules.** Write the access rules for the EOSAT-1 integration room in eight lines, each one checkable by an auditor.

6. **ESD test decision.** Using the EOSAT-1 battery curve, find the state of charge above which the bus exceeds 30 V, and the bus voltage at the 90 % separation state of charge. State whether ECSS-E-ST-20's omission condition is met and what evidence you would offer instead.

7. **Budget sensitivity.** Repeat Worked example 5.1 with a view fraction $F$ = 0.05, keeping the bake-out. Does the budget still close against 2 %? What control would you change first?

8. **Charging voltage.** By what factor does the human-body-model discharge energy rise between 2 kV and 8 kV? Why does the peak current matter more than the energy for a gate oxide?

### Answers

1. A accept, B reject (TML), C reject (CVCM), D accept, E accept (P5.1). D passes at 0.09 % CVCM, close to the limit; inside the imager bay it would fail a tightened 0.05 % requirement and should be replaced or baked.
2. 57 particles for 40 days; 0.5 particles for 8 hours (P5.2, P5.2b). The uncovered time dominates; cover discipline buys two orders of magnitude, a cleaner room buys one per class.
3. 18.4 h at 45 °C (P5.3); the doubling rule gives 3 × 2^2.5 = 17.0 h.
4. The cold FPA collects whatever the warmer spacecraft outgasses, so it should be warmer than its surroundings whenever their outgassing rate is high (warm-up, hot plateau). Span from −15 °C to +50 °C: 65 K (P5.4).
5. Open answer; a good set covers access list, maximum occupancy, gowning order, materials banned, cover rules, cleaning log, ESD test at entry, and logging of entries.
6. 62.5 % SoC; 32.64 V at 90 % (C5.19, C5.20). Not met; offer an array arc-free justification from S3 or an ESD/secondary-arc test (V1-DR-06).
7. 20 µg/cm² and 3.92 % loss (P5.7): the budget fails. Tighten CVCM inside the bay or add baffling to reduce $F$, before relying on more bake time.
8. A factor of 16 (P5.8). Oxide breakdown is driven by the voltage across the oxide and the current density in the first nanoseconds, which scale with the peak current; the energy sets the heating once breakdown has started.

---

## References

1. ECSS, *Space product assurance — Cleanliness and contamination control*, ECSS-Q-ST-70-01C Rev.1, 15 October 2025. https://ecss.nl/standard/ecss-q-st-70-01c-cleanliness-and-contamination-control-15-october-2025/ [ECSS-Q-ST-70-01]
2. ECSS, *Space product assurance — Thermal vacuum outgassing test for the screening of space materials*, ECSS-Q-ST-70-02C, 15 November 2008. https://ecss.nl/standard/ecss-q-st-70-02c-thermal-vacuum-outgassing-test-for-the-screening-of-space-materials/ [ECSS-Q-ST-70-02]
3. ECSS, *Space product assurance — Particles contamination monitoring for spacecraft systems and cleanrooms*, ECSS-Q-ST-70-50C, 4 October 2011. [ECSS-Q-ST-70-50]
4. ECSS, *Space product assurance — Storage, handling and transportation of spacecraft hardware*, ECSS-Q-ST-20-08C, 1 October 2014. [ECSS-Q-ST-20-08]
5. ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022. [ECSS-E-ST-20]
6. ECSS, *Space engineering — Spacecraft charging*, ECSS-E-ST-20-06C Rev.1, 15 May 2019. [ECSS-E-ST-20-06]
7. NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021, Appendix B. [GEVS]
8. NASA Launch Services Program, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 30 January 2014. [LSP-317]
9. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 9 February 2022. [CDS-14.1]
10. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026. [SPX-RPUG]
11. GomSpace, *NanoPower BPX 100 Wh datasheet*, document 1076870 v1.1.0, 2025. [GS-BPX]
12. Simera Sense, *TriScape100 Datasheet*, document 036760 rev. 3. [SIMERA-TS100]
13. satsearch, *ThrustMe NPT30-I2 1U Electric Propulsion System*, product listing, read 4 December 2026. https://satsearch.co/products/thrustme-npt30-i2-1u-electric-propulsion-system [SATSEARCH-NPT30]
14. Further reading (closed): ISO 14644-1:2015, *Cleanrooms and associated controlled environments — Part 1: Classification of air cleanliness by particle concentration*.
