# Chapter 12 — Deployments, Mass Properties and Alignment

> **Recommended background.** GSFC-STD-7000B (GEVS) §2.4.5 (mechanical function and torque margin), §2.4.7 (mass properties), §1.13 (tolerances) and Appendix B §2.4.5–2.4.7; ECSS-E-ST-33-01C Rev.2 (Mechanisms); ECSS-E-ST-10-09C (Reference coordinate system); CubeSat Design Specification Rev. 14.1 §2.2–2.4 and the 6U CubeSat Design Specification Rev. 1.0. This chapter uses the mechanical campaign of Chapter 9, the TVAC run of Chapter 10 and the inhibit chain of Chapter 6. Volume S1, *Spacecraft Structures*, owns the mechanism design and the mass and inertia predictions; S4, *Attitude Determination and Control*, owns the deployed inertia and the sensor alignment requirements; V2, *Launch Interfaces and Procurement*, owns the dispenser limits.

Deployment, mass-properties and alignment tests close the physical description of the spacecraft before it ships. *Deployment tests* show that the wings and antennas open when commanded, latch, and do not open when they must not. *Mass-properties measurements* give the launch provider the mass and centre of gravity it needs for the dispenser and give S4 the inertia it needs for attitude control. *Alignment measurements* tie the star trackers to the imager so that the pictures land where the attitude says they do. Each produces numbers that operations will rely on for the life of the mission, and each is easy to get wrong in ways that are discovered only in orbit. This chapter plans the three for EOSAT-1, works the mass case that the configuration has left open, derives a torque margin from test data, designs the inertia measurement and the alignment budget, and ends with the physical configuration audit that confirms the spacecraft is the one the documents describe.

## Learning objectives

By the end of this chapter, you will be able to:

1. Plan deployment tests with gravity off-loading and define pass criteria from the mechanism requirements, including a test-verified torque margin
2. Measure mass, centre of gravity and inertia, estimate the measurement uncertainty, and compare the results with dispenser limits
3. Plan alignment measurements for star trackers and the imager and track alignment through the campaign
4. Verify deployment timers and inhibits against the CubeSat Design Specification
5. Run a physical configuration audit and record the as-built configuration

---

## 12.1 Deployments

### 12.1.1 Wings, antennas and their release devices

EOSAT-1 has three deployable items. Two solar wings, one on each ±Y face, each with two folding panels of 209 × 342 mm carrying 0.120 m² of cells (`geometry.yaml`, `eps.yaml`; EnduroSat 6U deployable array class [ENDUROSAT-6UDSA]), are held stowed by a burn-wire release and deployed by springs in a configured 30 s (`eps.yaml wing_deploy_time_s`). S1 has proposed the mechanism: torsion-spring hinges, two per fold line, and one nichrome burn wire per wing cutting a tie line that preloads the stack against the body (S1 E-11). The UHF beacon uses a 0.17 m tape-spring dipole on the −X face (`geometry.yaml`). The S-band chain has its own deployable antenna, released by command (`TTC_DEPLOY_ANTENNA`, function 69, procedure COM-006), whose state is published at 0x0520. Deployment state is reported for the wings by bits 0 and 1 of `eps.wing_status` (0x0144), with bits 4 and 5 showing a deployment in progress (LEOP-004).

A deployable has to do three things, and each needs its own verification:

1. **Stay stowed** through ground handling, transport, the launch environment and the time in the dispenser. Verified by the vibration test of Chapter 9 (inspection of the tie lines and hold-down points before and after, no deployment), and by the inhibit design of §12.1.3.
2. **Release and deploy** when commanded, in every predicted condition, with margin. Verified by deployment tests before and after the environmental campaign and, where possible, cold (§12.1.4).
3. **Latch and report** its final state, with telemetry that distinguishes stowed, deploying and deployed. Verified by the same tests, read through the EGSE.

GEVS Appendix B asks designers to consider during design how deployments will be tested, and says that in most cases the designer should be able to provide enough force and strength to perform deployment tests on the ground without gravity-negation devices [GEVS App. B §2.4.5]. It also warns that forces negligible on large mechanisms (friction, electrostatic attraction, surface tension) become significant for small ones, and that enough force must be available to drive the mechanism under all conditions [GEVS App. B §2.4.5].

### 12.1.2 Off-loading and the limits of ground tests

Whether a CubeSat wing can deploy on the ground without help depends on the ratio of its spring torque to the gravity torque on the panel. Each EOSAT-1 wing panel weighs 0.535 kg with its share of hinge and hold-down hardware (S1 NUMBERS H4.2), and its centre of mass is half a panel width, 0.105 m, from its hinge. With the hinge axis horizontal, gravity applies a torque of

$$T_g = m\,g_0\,r_{cg} = 0.535 \times 9.80665 \times 0.1045 = 0.548\ \mathrm{N\,m}$$

which is about nine times the 60 mN·m spring torque used in the torque-margin example of §12.1.4. The spring cannot lift the panel; turned the other way, gravity would slam it open. GEVS's hope that a CubeSat need not use gravity negation does not hold for a wing of this size, and the test needs an off-loading rig.

The rig orients the hinge axes vertically, so that the panels deploy in a horizontal plane and gravity acts along the hinge axis, and carries each panel's weight at its centre of mass on a low-friction trolley running on a levelled overhead rail, or on air-bearing pads on a flat table. Figure 12.1 shows the concept. The rig's own residuals must be small against the spring torque:

- **Rolling friction** of a trolley with a coefficient of 0.002 `[ASSUMPTION]` acting at the panel's centre of mass adds a resisting torque of 1.10 mN·m.
- **Out-of-level** by 0.1° leaves a gravity component along the deployment plane worth 0.96 mN·m.
- **Inertia** of the trolley adds to the panel's and slows the deployment; the deployment time measured on the rig is therefore an upper bound on the flight time, and the rig's added inertia should be small (a light carbon trolley) or accounted for.

Each residual is under 2 % of the 60 mN·m spring (3.4 % together), so the rig does not mask a marginal mechanism. A rig that adds more than a few percent of the available torque must be included in the torque-margin calculation as a resisting term, which makes the ground test conservative, or the test result is not evidence of flight margin.

![Figure 12.1](figures/out/fig_v1_12_1_offload.png)

**Figure 12.1** — Off-loading rig concept for a two-panel EOSAT-1 wing: hinge axes vertical, each panel carried at its centre of mass by a trolley on a levelled rail. Schematic.

*[Source: analysis/ch12_mass_deploy_align.py section D; S1 NUMBERS H4.2]*

The ground test cannot reproduce everything. Vacuum changes friction in the hinges and removes the air drag on the panels; cold stiffens the harness that crosses each hinge and increases lubricant viscosity; the absence of gravity removes the preload on the hinge pins. A deployment in a TVAC chamber at the cold predicted temperature, where the rig fits, is the best ground evidence for the cold case, and V1-X13 asks for one "if the rig allows". The tape-spring dipole is light enough to deploy in any orientation, so it is tested without off-loading, but its tape springs change stiffness with temperature, and a cold test of the release is worth the chamber time.

### 12.1.3 Timers and inhibits

The CubeSat Design Specification requires that deployables (booms, antennas, solar panels) wait at least 30 minutes after the deployment switches are activated at ejection, and that CubeSats generate or transmit no signal earlier than 45 minutes after deployment; the CubeSat may power on immediately after deployment [CDS-14.1, §2.4.4–2.4.5]. LSP-REQ-317.01 repeats the 45-minute RF rule and asks for at least three independent RF inhibits [LSP-317, §6.2.10–6.2.11]. GEVS Appendix B's description of vibration testing inside the dispenser mentions no RF emissions until 30 minutes after release [GEVS App. B §2.4.2.3]; the launch provider's rule governs, and for EOSAT-1 that is 45 minutes.

EOSAT-1's on-board sequence holds a 30-minute separation timer during which everything stays off (`simulation.yaml phases.separation_timer_s = 1800`). When the timer expires, the on-board computer and S-band receiver are powered and the boot loader starts; the UHF beacon begins transmitting at that point, about 31 minutes after separation (O1 Ch. 14). The wings and the S-band antenna deploy only by ground command, in LEOP-004 and COM-006, after the first contacts, so the deployables meet the 30-minute rule by a wide margin. The beacon does not meet the 45-minute rule: it transmits 14 minutes early.

This is the series-wide finding on the first transmission before the CDS 45-minute rule (EOSAT1_SERIES_BASELINE, shared with V2), recorded in V1 as design-review finding **V1-DR-02** with V1-X16. The options are:

- *Add a transmitter inhibit timer of at least 45 minutes* (for example, keep the beacon disabled until 2700 s after separation, independently of the boot), and verify it on the PFM with the deployment-switch test below. This changes the flight software and the LEOP-001 entry state; O1's first-acquisition timing moves by 14 minutes.
- *Obtain a waiver from the launch provider* for a 31-minute first transmission, with the analysis that the UHF beacon at 1.0 W cannot interfere with the launcher or co-passengers after separation. The verification is then of the configuration as it is, and the waiver is a launch-site document (Chapter 15).
- *Lengthen the separation timer to 45 minutes.* This also delays the OBC boot and the first health telemetry, which costs LEOP time and battery margin; it is the bluntest option.

V1 verifies whichever configuration the project chooses; the test is the same.

**The timer and inhibit test.** With the spacecraft on the bench, fully integrated, battery charged and RBF pin installed:

1. Remove the RBF pin with the deployment switches held depressed by a dispenser-representative fixture. Verify through the umbilical break-out that the power system stays disconnected from the powered functions [CDS-14.1, §2.3.2.1] and that no current flows.
2. Release the switches (simulated ejection) and start a clock. Verify that nothing powers until the separation timer expires at 1800 s, then that the OBC boots and, per the configuration under test, that the beacon starts at its configured time and no earlier. An RF detector near the UHF dipole and the S-band patches records the first emission; the MCS records the first frame.
3. Repeat, toggling the switches back to the actuated state at 600 s. Verify that the spacecraft resets to its pre-launch state, including the transmission and deployable timers, and that the timer restarts from zero on the next release [CDS-14.1, §2.3.2.4].
4. With the spacecraft powered and in LEOP state, command `EPS_DEPLOY_WING` with the burn-wire outputs connected to dummy loads, and verify the burn current profile (about 2 A for 30 s per wing, LEOP-004) and the status bits; the energy drawn for both wings, 0.96 Wh, is 1.0 % of the 100 Wh battery.

The three RF inhibits [LSP-317, §6.2.11] are verified individually by inspection of the circuit and by test: with two inhibits defeated by test jumpers, the third alone must prevent transmission. This test is done on the engineering model or with the flight unit's inhibit points brought out to the umbilical, never by modifying the flight harness.

### 12.1.4 Torque margin and the deployment test

GEVS defines the torque margin of a mechanism as

$$TM = \frac{T_{avail}}{FS_k\,T_{known} + FS_v\,T_{var}} - 1$$

where T_avail is the minimum available driving torque, T_known the known, quantifiable resisting torques that do not change over life (inertial torques, for example), T_var the variable resisting torques (friction, harness stiffness, hysteresis), and the factors of safety at the acceptance or qualification test phase are FS_k = 1.5 and FS_v = 2.0 [GEVS §2.4.5.3]. The margin must be positive for the worst-case end-of-life predicted conditions, verified by test on the protoflight unit before and after the environmental programme, at the highest level of assembly, throughout the range of travel and at the worst-case predicted (not qualification) temperatures [GEVS §2.4.5.3]. ECSS-E-ST-33-01 imposes an equivalent motorisation requirement with its own uncertainty factors, which S1 uses for design (S1 E-11); the test provides the numbers both rules need.

**Worked example 12.1.** *Test-verified torque margin of an EOSAT-1 wing hinge.*

*Inputs.* Illustrative values for a measurement on the PFM, labelled as assumptions until the test is run: minimum spring torque over the range of travel, measured with a torque gauge on the off-loading rig, T_avail = 60 mN·m; known resisting torque (the inertial torque needed to reach the latch in the specified time, from the panel inertia and the measured angular acceleration), T_known = 5 mN·m; variable resisting torque (hinge friction plus the harness that crosses the hinge, measured by back-driving the hinge slowly with the spring disconnected), T_var = 12 mN·m at ambient. A cold-case factor of 1.8 on T_var, representing harness stiffening and lubricant viscosity at the cold predicted temperature `[ASSUMPTION, to be replaced by a cold measurement]`. GEVS factors FS_k = 1.5, FS_v = 2.0.

*Method.* The GEVS torque-margin equation at ambient and in the cold case; the variable torque at which the margin would be zero.

*Result.* TM = 60/(1.5 × 5 + 2.0 × 12) − 1 = 0.90 at ambient. In the cold case T_var = 21.6 mN·m and TM = 0.18, still positive. The margin reaches zero when T_var = 26.2 mN·m, 2.2 times the ambient value.

*Sanity check.* The equation is dimensionless; a mechanism whose available torque exactly equals the factored resistance gives TM = 0. The cold case dominates, as it does for most spring-driven deployables; GEVS asks for the margin at the worst-case predicted temperature, and the cold measurement is worth a chamber slot: a factor of 2.2 on friction and harness stiffness between ambient and cold is plausible for a wing harness, so this illustrative mechanism has positive but not comfortable margin.

The deployment test sequence for EOSAT-1 (V1-X13) follows:

**Table 12.1** — EOSAT-1 deployment tests through the campaign.

| When | Item | Configuration | Pass criteria |
|---|---|---|---|
| Before vibration | Both wings | Off-loading rig, ambient, flight burn-wire circuit through the OBC | Release on command; full deployment within 30 s; `eps.wing_status` = 0x03 within 45 s (LEOP-004); latch confirmed by switches and video; torque margin measured (Worked example 12.1) |
| Before vibration | UHF dipole, S-band antenna | Free deployment, ambient | Deployed state at 0x0520 within 30 s (COM-006); full length; no snag |
| After vibration | All three | As before, after re-stowing with new burn-wire tie lines | Same criteria; deployment time within 10 % of the pre-vibration time; torque margin repeated |
| In TVAC (if the rig fits) | One wing or the dipole | At the cold predicted temperature | Release and deployment; torque margin with the cold T_var |
| Final, before shipment | None deployed | Stowed with flight tie lines, inspected | Tie-line tension, hold-down preload and burn-wire resistance recorded; photographs in the as-built record |

*[Source: EOSAT1_EXTENSIONS V1-X13; procedures LEOP-004 and COM-006; GEVS §2.4.5.3]*

Burn-wire tie lines and any consumable release element are replaced after every ground deployment (V1-X13), and each re-stow is a controlled operation with its own procedure, torque values and inspection, because the flight deployment depends on the last re-stow and nobody will test it again. The final stow is witnessed by quality assurance and photographed.

---

## 12.2 Mass properties

### 12.2.1 What is measured, and how well

GEVS treats mass-properties requirements as mission-dependent, verified by analysis supplemented by measurement as needed; where measurement is needed, weight, centre of gravity and moments of inertia are determined for all configurations that matter to the mission [GEVS §2.4.7]. Appendix B adds only that verification depends on the mission's requirements [GEVS App. B §2.4.7]. For a CubeSat the requirements come from two directions: the dispenser provider needs mass and centre of gravity (CG) against its limits, and the attitude control needs the inertia tensor. GEVS's default measurement tolerances are ±0.2 % on weight, ±0.15 cm on CG and ±1.5 % on moments of inertia [GEVS §1.13]. V1-X12 asks for ±5 g on mass (tighter than GEVS's 24.8 g at 12.40 kg), ±1 mm on CG and ±5 % on inertia.

**Mass** is measured on a calibrated scale with a resolution of 1 g or better, with the spacecraft in launch configuration (stowed, RBF pin removed or its mass recorded separately, iodine on board, as delivered). The measurement is repeated three times with the spacecraft lifted off and replaced, and the scale is checked with a reference mass of similar value immediately before.

**Centre of gravity** is measured with a three-point load-cell platform or a moment table. On a load-cell platform the CG position is the force-weighted mean of the cell positions,

$$x_{cg} = \frac{\sum_i F_i\,x_i}{\sum_i F_i}$$

and similarly for y; the third coordinate is found by repeating the measurement with the spacecraft rotated onto another face. The load-cell accuracy contributes little: three cells at 0.25 m radius, each accurate to 0.01 N `[ASSUMPTION: 0.02 % of a 50 N range]`, give a CG error of 0.025 mm for the 121.6 N weight of EOSAT-1. The real errors are geometric: the transfer from the spacecraft's reference datum (its rails, per the CubeSat axes) to the platform axes, the platform's own axis calibration, and the tare of the holding fixture. With 0.5 mm for the datum transfer, 0.3 mm for the table axis and 0.5 mm for the fixture tare `[ASSUMPTIONS]`, the RSS is 0.77 mm, inside V1-X12's ±1 mm and GEVS's ±1.5 mm. The fixture that holds a 6U by its rails in three orientations is therefore the item to design carefully.

**Inertia** is measured with a torsion pendulum or a commercial inertia table, about each of three axes and, for products of inertia, about three further skewed axes. The pendulum's period T with the spacecraft on its fixture, and T_f with the fixture alone, give

$$I_s = \frac{k}{4\pi^2}\left(T^2 - T_f^2\right)$$

where k is the torsional stiffness, calibrated with a reference body of known inertia.

**Worked example 12.2.** *Designing the inertia measurement for EOSAT-1.*

*Inputs.* The stowed inertia about body Z, I_zz = 0.060 kg·m² (`aocs.yaml`; S1 E-15 and S4 E1 identify the configured tensor as the stowed value). Fixture inertia I_f = 0.020 kg·m² `[ASSUMPTION]`; target period 3 s with the spacecraft; 20 periods timed with 1 ms resolution; stiffness calibrated to ±0.5 % with a reference body `[ASSUMPTION]`; wet mass 12.40 kg.

*Method.* Choose k for the target period; propagate the timing and stiffness errors through the formula; add the error from a rotation axis that misses the CG by d, which adds md² by the parallel-axis theorem.

*Result.* k = 4π²(I_s + I_f)/T² = 0.3509 N·m/rad, which makes the fixture alone swing with a period of 1.500 s. The timing error contributes 0.005 % to I_s; the stiffness calibration dominates, and the RSS total is 0.50 %, inside the GEVS ±1.5 % and well inside V1-X12's ±5 %. An axis offset of 1 mm adds 0.021 % and an offset of 5 mm adds 0.517 %, comparable with the whole budget.

*Sanity check.* With I_f/(I_s + I_f) = 0.25 the period ratio T_f/T must be √0.25 = 0.5, which the computed 1.500 s confirms; the units of k (N·m/rad = kg·m²/s²) check. The result says where the effort should go: the stiffness calibration and the alignment of the rotation axis through the CG matter, and the stopwatch does not.

**Configurations.** The dispenser and the launch need the stowed configuration, and EOSAT-1 is measured stowed. Attitude control after deployment needs the deployed tensor, which cannot be measured on the ground for a spacecraft whose wings cannot carry their own weight. It is derived from the measured stowed tensor by removing the stowed wings' contribution and adding the deployed wings', each computed from the wing masses and geometry (Problem 5). For EOSAT-1 that derivation, with the wings as thin plates of 1.07 kg each deploying from y = ±0.113 m, gives a deployed diagonal of 0.40, 0.15 and 0.28 kg·m², within 7 % of S4's proposed values of 0.43, 0.14 and 0.30 kg·m² (S4 E1), which S4 owns. The measured stowed tensor plus measured wing masses then replaces both the configured tensor and the derivation's assumptions.

### 12.2.2 Dispenser limits and the EOSAT-1 mass case

The CubeSat Design Specification gives 12.00 kg as the typical maximum mass of a 6U, notes that larger masses may be evaluated mission by mission and that acceptable masses depend on the dispenser's capabilities, and requires the CG to lie within ±4.5 cm, ±2 cm and ±7 cm of the geometric centre along the CubeSat X, Y and Z axes [CDS-14.1, §2.2.10–2.2.11, Tables 1 and 2]. EOSAT-1's body axes map to the CubeSat axes as body Y (226 mm) to CDS X, body X (100 mm) to CDS Y, and body Z (366 mm) to CDS Z (V1-X12). The 6U Design Specification sets the dispenser interface and its acceptance checklists [CDS-6U]. The same document carries a ceiling of 100 Wh on stored chemical energy (its clause 3.1.5, as read for this edition), which EOSAT-1's battery meets or misses by 0.8 Wh according to how its energy is stated; Chapter 8 raises this as V1-DR-20.

**Worked example 12.3.** *The EOSAT-1 mass case.*

*Inputs.* Dry mass 12.0 kg and iodine 0.378 kg (`prop.yaml`); CDS 6U typical maximum 12.00 kg; the thermal network's node masses (`tcs.yaml`) and the masses its comments give for the nodes defined by capacitance (battery 0.5 kg with a 0.1 kg bracket; iodine thruster 0.82 kg dry, split between its body and reservoir nodes); the unit layout proposed by S1 (S1 E-10), which places the unallocated mass at the geometric centre; the TriScape100's current published mass (S1 E-14).

*Method.* Two independent bookkeeping routes for the dry mass: the configured budget, and a roll-up of the thermal network's nodes. CG of the S1 layout, wet and dry, in body axes, mapped to CDS axes and compared with the box. Sensitivity of the CG to the propellant position.

*Result.*

**Table 12.2** — EOSAT-1 mass case.

| Quantity | Value | Source |
|---|---|---|
| Wet mass at BOL | 12.378 kg | `prop.yaml` |
| Above the CDS 6U typical maximum | 0.378 kg (3.2 %) | CDS-14.1 Table 1 |
| Thermal-network node masses | 9.48 kg | `tcs.yaml` |
| Roll-up with battery 0.6 kg and iodine thruster 0.82 kg | 10.90 kg | `tcs.yaml` comments |
| Unallocated against the 12.0 kg dry budget | 1.10 kg | 12.0 − 10.90 |
| TriScape100 published mass minus configured mass | 0.16 kg (15 % of the unallocated) | S1 E-14 |
| Predicted CG, wet (body X, Y, Z) | (0.0, −5.2, −1.1) mm | S1 E-10 layout, iodine unit |
| Predicted CG, dry | (0.0, −5.3, −2.7) mm | S1 E-10 layout, iodine unit |
| Margin to the CDS box, CDS X (body Y) | 39.8 mm of 45 mm (11 % used) | CDS-14.1 Table 2 |
| Margin, CDS Y (body X) | 20.0 mm of 20 mm | |
| Margin, CDS Z (body Z) | 68.9 mm of 70 mm (2 % used) | |
| CG shift if the iodine sits 40 mm towards −X | −1.22 mm in body X (CDS Y) | |

*[Source: analysis/ch12_mass_deploy_align.py sections W and G]*

*Checks.* The S1 layout sums to 12.00 kg dry and reproduces the CG of S1's revised mass-properties script, (0, −5.15, −1.07) mm wet, to 0.1 mm. With the former 1.15 kg monopropellant module the same roll-up gives 11.23 kg, the series baseline's figure; the 0.33 kg difference is the mass the iodine unit saves, which `prop.yaml` holds as unallocated margin. The predicted CG is well inside the CDS box, and so is the effect of the iodine position.

The series baseline asks every volume to teach the mass case openly as findings (EOSAT1_SERIES_BASELINE, "Mass status" and "Unallocated mass"). At 12.378 kg wet the spacecraft is 0.378 kg above the CDS typical figure; this is within the slot limit of the 6UXL dispenser of the reference launch, and the dispenser provider's acceptance is a launch-interface document that V2 owns [CDS-14.1, §2.2.10.1]. The CG prediction carries 1.10 kg of unallocated mass placed, by assumption, at the geometric centre. That is 8.9 % of the wet mass at an unknown position. If the whole 1.10 kg sat at the end of the 45 mm CDS X half-width it would move the CG by 4.0 mm; the prediction cannot be made better than the uncertainty in where the harness, fasteners and brackets actually are.

This is the second half of design-review finding **V1-DR-01**, opened in Chapter 1: the mass-properties measurement on EOSAT-1 is the first point at which the unallocated mass is located, and its result must be reconciled with S1's model before the CG and inertia predictions are used for the separation analysis or for S4's control gains. The options are:

- *Measure and reconcile (recommended).* Weigh every unit and harness segment as it is integrated (the integration procedure of Chapter 8 records them), build the as-built mass list, compare it with the measured total and CG, and update S1's model and the configuration.
- *Measure only at the end.* Cheaper during integration, but a disagreement between measurement and model cannot then be traced to a component, and the inertia derivation for the deployed case inherits the error.
- *Adjust the configuration now.* Allocate the 1.10 kg in `tcs.yaml` and in S1's layout to named items (harness, fasteners, brackets) with estimated positions. This improves the prediction but is still an estimate; it does not remove the need to measure.

Figure 12.2 shows the predicted CG in the CDS box.

![Figure 12.2](figures/out/fig_v1_12_2_cg_box.png)

**Figure 12.2** — The CDS 6U CG box in CubeSat axes with EOSAT-1's body-axis mapping, the predicted wet and dry CG from S1's layout, and the wet CG with the iodine 40 mm towards −X.

GEVS recommends that, where a balance requirement exists, an initial balance be done before the environmental programme and a final one after it, so that the method of attaching balance masses is itself exposed to the environments, and that changes after final balance be minimised and assessed [GEVS §2.4.7.1]. EOSAT-1 has no balance requirement beyond the CDS box, but the same logic applies to the measurements: measure mass and CG before the environmental campaign (to catch a gross error while it can be fixed), and again after the last configuration change before shipment, which is the value reported to the launch provider.

---

## 12.3 Alignment

The pointing of EOSAT-1's imager is known through its star trackers: the attitude estimator gives the trackers' orientation, and the imager's boresight is inferred from a fixed rotation between them. Any error in that rotation is a pointing knowledge error that no attitude filter can see, because the trackers measure their own pointing correctly. Alignment testing measures the rotation on the ground and tracks it through the campaign.

The quantities that set the requirement are in the configuration. The imager has 5.5 µm pixels behind an 84.5 mm focal length (`payload.yaml`), so one pixel subtends 65.1 µrad, or 13.4 arcseconds, and covers 33.4 m on the ground at nadir from 513 km; each arcsecond of pointing error is 2.49 m on the ground. The NOMINAL attitude mode holds a pointing error of 0.020° (1σ), 72 arcseconds or 179 m at nadir (`aocs.yaml`). The star-tracker model carries a 15 arcsecond mounting misalignment (`aocs.yaml`), which represents what remains after calibration.

**Alignment references.** Each instrument carries an optical alignment cube (a small mirror cube bonded to its housing, whose faces define the instrument's axes), and the structure carries a reference cube that defines the spacecraft frame (ECSS-E-ST-10-09 describes the coordinate systems [ECSS-E-ST-10-09]). Theodolites autocollimate on the cube faces and measure the angles between cubes; the relation between each cube and its instrument's true axis (the tracker's optical boresight, the imager's line of sight) is measured by the supplier or in a separate optical test. Figure 12.3 shows EOSAT-1's chain, with the positions from `geometry.yaml`.

![Figure 12.3](figures/out/fig_v1_12_3_alignment.png)

**Figure 12.3** — The EOSAT-1 alignment chain: reference cube C0 on the structure, cube C1 on the star-tracker bracket (ST1 on +Z, ST2 canted 45° towards +Y) and cube C2 on the imager, whose boresight is −Z. Positions from `geometry.yaml`; the budget terms are those of Table 12.3.

**Worked example 12.4.** *Alignment knowledge budget for EOSAT-1.*

*Inputs.* Imager IFOV and GSD from `payload.yaml`; NOMINAL pointing 0.020° (`aocs.yaml`). Budget terms `[ASSUMPTIONS for a university facility, to be confirmed with S4 and P1]`: theodolite autocollimation 5″ per cube on two cubes; star-tracker cube to tracker frame 10″ (supplier data); imager cube to imager boresight 10″ (optical test); post-launch and thermoelastic shift 15″ (allocation, to be confirmed by S1's thermoelastic analysis and by in-orbit calibration).

*Method.* Root-sum-square of independent terms; conversion to ground distance and to pixels.

*Result.*

**Table 12.3** — Alignment knowledge budget, star tracker to imager boresight.

| Term | Value (arcsec, 1σ) |
|---|---|
| Theodolite measurement, two cubes (5″ each, RSS) | 7.1 |
| Star-tracker cube to tracker frame | 10.0 |
| Imager cube to imager boresight | 10.0 |
| Launch and thermoelastic shift | 15.0 |
| **RSS** | **21.8** |
| On the ground at nadir | 54 m (1.6 GSD) |
| Fraction of the 72″ NOMINAL pointing σ | 30 % |

*[Source: analysis/ch12_mass_deploy_align.py section A; payload.yaml; aocs.yaml]*

*Sanity check.* The largest term dominates the RSS, as it should: removing the launch shift alone brings the budget to 15.8″. 21.8″ at 2.49 m per arcsecond is 54 m, and 54 m over a 33.4 m pixel is 1.6 pixels.

The budget fits inside the pointing requirement, using 30 % of it, so the alignment is not the limiting term for pointing; for geolocation it is, because 1.6 pixels is a visible error in an ocean-colour product co-registered with coastlines. For the test plan, the ground measurement need not be better than a few arcseconds, which a pair of standard theodolites achieves, and the in-orbit calibration of the tracker-to-imager rotation, using ground control points in the first images, is the step that removes the largest term; commissioning (O1, Chapter 15) owns it, and the ground alignment record is its starting value.

**Tracking alignment through the campaign.** The alignment is measured after integration of the trackers and imager, after the vibration test (where a bracket that has slipped shows up as a change), and after the TVAC run (where a bond that has crept shows up). A change larger than a stated threshold, for example a third of the budget (about 7″), is an anomaly. The measurements use the same reference cube and the same theodolite set-up each time, and the record gives the angles, the instrument used, the operator and the temperature.

---

## 12.4 Physical configuration audit

At the end of AIT the project must show that the spacecraft it is about to ship is the one its documents describe. ECSS calls the comparison of the as-built product with its configuration documentation a physical configuration audit, held alongside the functional configuration audit that checks the verification results against the requirements (Chapter 14 places both in the review chain) [ECSS-M-ST-40; ECSS-Q-ST-20]. For a CubeSat the audit is a day's work with the hardware, the drawings and the as-built records on the table, and it closes the items this chapter has produced.

**Table 12.4** — Physical configuration audit checklist for EOSAT-1 (items from this chapter).

| Item | Evidence | Chapter |
|---|---|---|
| Every unit's part number, serial number and software version match the as-built list | As-built configuration list; MCS readout of software versions | 7, 14 |
| Measured mass, CG and stowed inertia, with uncertainty | Mass-properties report | 12.2 |
| Mass list reconciled with the measurement (V1-DR-01) | As-built mass list | 12.2 |
| Deployables stowed with flight tie lines; burn-wire resistance recorded; final stow photographs | Stow procedure as-run, QA witness | 12.1 |
| Torque margins before and after the environmental campaign, positive | Deployment test reports | 12.1 |
| Separation timer and RF inhibit configuration as approved (V1-DR-02) | Timer and inhibit test report; waiver if applicable | 12.1.3 |
| Alignment angles after the last environmental test, within threshold of the integration values | Alignment record | 12.3 |
| Magnetic dipole measured after vibration and polarity checks passed | Magnetic test report | 11 |
| External dimensions and rail condition per the dispenser checklist | Inspection report, CDS-6U checklist | 15 |
| RBF pin and red-tag items listed with their removal step | Red-tag list | 15 |

The audit produces a list of discrepancies, each of which is either closed before shipment or recorded as an open item with an owner and a closure plan accepted at the acceptance review (Chapter 14).

---

## Summary

| Topic | Key points |
|---|---|
| Deployables | Two two-panel wings (burn wire, springs, 30 s), a UHF tape-spring dipole and an S-band antenna; each must stay stowed, release and deploy with margin, and latch and report |
| Off-loading | Gravity on a 0.535 kg panel gives 0.548 N·m about a horizontal hinge, nine times a 60 mN·m spring: an off-loading rig is needed; its residuals (1.10 and 0.96 mN·m) are under 2 % of the spring |
| Torque margin | GEVS TM = T_avail/(1.5 T_known + 2.0 T_var) − 1, positive at worst-case predicted temperature, before and after the environments; illustrative 0.90 ambient, 0.18 cold, zero at 2.2 × the ambient friction |
| Timers | Deployables commanded in LEOP, well after the 30 min rule; the beacon at about 31 min is 14 min before the 45 min rule (V1-DR-02): inhibit timer, waiver or longer separation timer |
| Mass | 12.378 kg wet, 0.378 kg above the CDS typical maximum; network roll-up 10.90 kg dry, 1.10 kg unallocated; measurement locates it (V1-DR-01) |
| CG and inertia | Predicted CG (0.0, −5.2, −1.1) mm, 11 % of the CDS X half-width; CG budget 0.77 mm; torsion-pendulum inertia to 0.50 %, dominated by stiffness calibration and axis offset; deployed tensor derived from the stowed measurement |
| Alignment | IFOV 13.4″, GSD 33.4 m; RSS knowledge budget 21.8″ (30 % of the 72″ pointing σ, 1.6 GSD); measured after integration, vibration and TVAC |
| Audit | Physical configuration audit compares the as-built spacecraft with its documents and closes the chapter's records |

---

## Problems

1. **Propellant position.** Compute the CG shift of EOSAT-1 if the 0.378 kg of iodine sits 40 mm from the unit centroid towards the exit plane (−X), and compare it with the CDS limit in that axis. *(Answer: −1.22 mm in body X, which maps to CDS Y with a ±20 mm limit; 6.1 % of the half-width.)*

2. **Off-loading rig.** Design an off-loading rig for one EOSAT-1 wing and estimate its residual torques for a trolley friction coefficient of 0.002 and a rig level of 0.1°. What fraction of a 60 mN·m spring do they consume, and what would a friction coefficient of 0.02 do? *(Answer: 1.10 and 0.96 mN·m, together 3.4 % of 60 mN·m; at μ = 0.02 friction alone is 11.0 mN·m, 18 % of the spring, and must enter the torque-margin calculation.)*

3. **Alignment accuracy.** EOSAT-1's NOMINAL pointing σ is 0.020°. Plan the alignment measurement points and their required accuracy so that the alignment knowledge uses no more than a third of it. Is the budget of Table 12.3 compliant? *(Answer: a third of 72″ is 24″; the 21.8″ RSS complies, with the launch shift the largest term.)*

4. **Timer verification.** Write the inhibit verification procedure for the 30-minute deployment timer and the 45-minute RF rule, including the switch-toggle reset of CDS §2.3.2.4 and the pass criteria. *(Answer outline: the four steps of §12.1.3 with an RF detector and MCS frame log; pass if no power before switch release, no deployable action before 1800 s, no RF before the approved time, and a full reset on toggle.)*

5. **Deployed inertia.** Explain why inertia is measured in launch configuration, and derive EOSAT-1's deployed diagonal from the stowed tensor (0.180, 0.150, 0.060 kg·m²) with two 1.07 kg wings modelled as thin plates 0.418 m by 0.342 m deploying from y = ±0.113 m, and stowed as 10 mm stacks at y = ±0.123 m. *(Answer: 0.40, 0.15, 0.28 kg·m²; within 7 % of S4 E1's 0.43, 0.14, 0.30.)*

6. **Pendulum errors.** For the torsion pendulum of Worked example 12.2, how many periods must be timed with a 10 ms stopwatch to keep the timing contribution below 0.1 %? What dominates the error budget? *(Answer: with a 10 ms stopwatch over 20 periods the timing contribution is 0.05 %; it scales as 1/n, so about 10 periods reach 0.1 % and 20 give a factor of two in hand; the stiffness calibration (0.5 %) and the axis offset dominate.)*

7. **Mass case.** If the TriScape100's published mass of 1.26 kg replaces the configured 1.10 kg, how much unallocated mass remains, and by how much does the wet mass exceed the CDS typical figure if the dry budget must grow to absorb the difference? *(Answer: 0.94 kg of unallocated mass remains if the imager's extra 0.16 kg is absorbed; if instead the 1.10 kg is all real hardware, the dry mass grows to 12.16 kg and the wet mass to 12.538 kg, 0.538 kg (4.5 %) above 12.00 kg.)*

---

## References

1. NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS)*, GSFC-STD-7000B, 28 April 2021, §1.13, §2.4.5.3, §2.4.7, and Appendix B §2.4.2.3, §2.4.5, §2.4.7. [GEVS] https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf
2. ECSS, *Space engineering — Mechanisms*, ECSS-E-ST-33-01C Rev.2, 1 March 2019. [ECSS-E-ST-33-01] https://ecss.nl/standard/ecss-e-st-33-01c-rev-2-1-march-2019-space-engineering-mechanisms/
3. ECSS, *Space engineering — Reference coordinate system*, ECSS-E-ST-10-09C, 31 July 2008. [ECSS-E-ST-10-09] https://ecss.nl/standard/ecss-e-st-10-09c-reference-coordinate-system/
4. ECSS, *Space product assurance — Quality assurance*, ECSS-Q-ST-20C Rev.2, 1 February 2018. [ECSS-Q-ST-20] https://ecss.nl/standard/ecss-q-st-20c-rev-2-quality-assurance-1-february-2018/
5. ECSS, *Space project management — Configuration and information management*, ECSS-M-ST-40C Rev.1, 6 March 2009. [ECSS-M-ST-40] https://ecss.nl/standard/ecss-m-st-40c-rev-1-configuration-and-information-management/
6. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, 9 February 2022, §2.2.10–2.2.11, §2.3.2, §2.4.4–2.4.5, Tables 1 and 2. [CDS-14.1] https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf
7. The CubeSat Program, Cal Poly SLO, *6U CubeSat Design Specification*, Rev. 1.0, 7 June 2018. [CDS-6U] https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/6U_CDS_2018-06-07_rev_1.0.pdf
8. NASA Launch Services Program, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 30 January 2014, §6.2.10–6.2.11. [LSP-317] https://explorers.larc.nasa.gov/APMIDEX2016/MO/pdf_files/11_LSP-REQ-317_Rev_B_final.pdf
9. EnduroSat, *6U Deployable Solar Array* (product page). [ENDUROSAT-6UDSA] https://www.endurosat.com/products/6u-deployable-solar-array/
10. Volume S1, *Spacecraft Structures*, EOSAT-1 extensions E-10, E-11, E-14, E-15 and NUMBERS H4.2; Volume S4, *Attitude Determination and Control*, extension E1; Volume O1, *Spacecraft Mission Operations*, Chapters 14 and 15 (series cross-references).
11. EOSAT-1 configuration: `sim/configs/eosat1/geometry.yaml`, `simulation.yaml`, `subsystems/eps.yaml`, `aocs.yaml`, `prop.yaml`, `payload.yaml`, `tcs.yaml`; procedures LEOP-004 and COM-006; analysis script `analysis/ch12_mass_deploy_align.py` and `analysis/NUMBERS_ch12.md`.
