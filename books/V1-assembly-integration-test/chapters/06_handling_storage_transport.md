# Chapter 6 — Handling, Storage and Transport

> **Recommended background.** ECSS-Q-ST-20-08C (Storage, handling and transportation of spacecraft hardware); ECSS-E-ST-32-10C Rev.2 Corr.1 (Structural factors of safety for spaceflight hardware), clause 4.3.1 and Table 4-2; the CubeSat Design Specification Rev. 14.1 on deployment switches, the remove-before-flight pin and the 30 and 45 minute inhibits; LSP-REQ-317.01 Rev. B on RF inhibits. Chapter 5 covers the cleanliness and ESD rules that apply to every operation in this chapter. S1, *Spacecraft Structures*, owns the spacecraft's structural margins; S3 owns battery charge and storage rules; S5 owns the thruster's temperature limits and test rules; V2, *Launch Interfaces and Procurement*, owns the shipping contract and the launch-site interface.

Between the moment a spacecraft is first assembled and the moment it separates from its dispenser, it is moved dozens of times: lifted onto a bench, rotated to reach a panel, carried to the shaker, lowered into a thermal vacuum chamber, packed into a container, driven or flown to another site, unpacked and moved again. None of these moves is a test, and none of them is in the verification matrix, yet each can damage the spacecraft as surely as an over-test. The engineering of these operations is modest. The discipline is in the configuration checks: knowing, before every move, that every bolt is in, every inhibit is set, the battery is at the right state of charge, and the person who signs the step has looked.

This chapter covers the mechanical ground support equipment (MGSE) and the factors used to size and test it, the safe states that keep a CubeSat with a charged battery and an iodine-loaded electric thruster harmless during AIT, storage, transport and its monitoring, and the lessons of a well-documented handling mishap. On EOSAT-1, the chapter computes the hoisting loads for a lift in a handling fixture, including the case where a sling fails, and the shock the spacecraft sees in a transport container with and without isolators.

## Learning objectives

By the end of this chapter, you will be able to:

1. Derive hoisting and fail-safe test loads for a spacecraft's lifting interfaces using the ECSS test factors, and distinguish them from the rules that size the lifting equipment itself
2. Specify a transport container and its monitoring (temperature, humidity, shock) for a spacecraft with a lithium-ion battery and a propulsion system, and show whether transport is enveloped by test
3. Plan safe states and inhibits during handling: remove-before-flight pin, deployment switches, separation timer, battery state of charge, thruster and reservoir-heater state
4. Explain from a published mishap why handling procedures need physical configuration checks and witnessed sign-offs
5. Write a handling procedure for a hazardous operation with hold points and independent verification

Vendor products are named in this chapter as representative examples; no endorsement is implied.

---

## 6.1 Mechanical ground support equipment

### 6.1.1 Handling fixtures, dollies and rotation fixtures

A 6U CubeSat of 12.378 kg wet mass (`prop.yaml`) is light enough for one person to lift, and that is a hazard in itself: it invites lifting by hand, by whatever surface is closest, in whatever orientation is convenient. Deployable wings, antennas, sun sensors and the imager aperture are all on the outside of the box, and the four rails are the only surfaces designed to carry load (they are the dispenser interface). The EOSAT-1 MGSE therefore has one rule: the spacecraft is touched by the rails or by its fixture, never by a panel.

The MGSE for a CubeSat campaign is a short list:

- **Handling fixture.** A frame that clamps the four rails along their length and carries the spacecraft through every bench operation. It has handles, a lifting point for a hoist, feet that keep every external surface off the bench, and keep-out zones around the wing hinges and antenna release mechanisms. The fixture is the spacecraft's "interface" to the integration room in the same sense that the dispenser is its interface to the launcher.
- **Rotation fixture.** A fixture that lets the spacecraft be turned about its long axis to reach each face, with a positive lock at each 90° position. Turning a CubeSat by hand on a bench is how wings get bent.
- **Test pod or dispenser adapter.** For vibration, the spacecraft rides in a flight-representative test pod or the flight dispenser (Chapter 9); for TVAC, on a baseplate adapter (Chapter 10). Each has its own integration procedure.
- **Transport container** (§6.4).
- **Deployment rigs.** Gravity-off-loading rigs for the wing deployment tests (Chapter 12).

Each item of MGSE is a configuration item with an identity, a drawing, a load rating marked on it, a proof-test record and an inspection date. It is controlled with the same rigour as flight hardware, because a failed fixture damages flight hardware.

### 6.1.2 Lifting factors and proof tests

Two separate questions arise whenever a spacecraft is lifted, and they are answered by different rules.

**Question 1: can the spacecraft's own structure carry the lift?** ECSS-E-ST-32-10 [ECSS-E-ST-32-10] gives the qualification test factor for hoisting loads on a satellite as $K_Q = 2$ (clause 4.3.1, Table 4-2), and for the fail-safe hoisting case, defined as the loss of one hoisting sling with the limit load taken as the peak dynamic load from that failure, $K_Q = 1$. The same table gives $K_Q = 2$ for local transportation and storage loads and $K_Q = 1.4$ for other transportation loads. National laws can require higher factors for hoisting. These factors apply to the flight structure.

**Question 2: can the lifting equipment carry the lift?** ECSS-E-ST-32-10 states in clause 4.1.2a that its factors are not applied to ground support equipment sizing and qualification. MGSE is designed to the project's own rules and to national lifting regulations, which typically require a proof test of each lifting device at a multiple of its rated working load before first use and after any repair. The EOSAT-1 project rule used here is a proof test at twice the rated working load and a design factor of 3 on yield for lifting GSE; both are stated assumptions for this book, and a real project takes them from the regulations that apply where the lift happens.

Keeping the two questions apart prevents a common error: sizing the fixture with the flight factor (too low for equipment that is used hundreds of times and can be overloaded by a crane operator), or testing the flight structure at the GSE proof factor (which over-tests it).

### Worked example 6.1 — Hoisting EOSAT-1 in its handling fixture

**Situation.** EOSAT-1, in its handling fixture, is lifted by a small hoist with a two-leg sling onto the shaker's test pod adapter. The sling legs make 60° with the horizontal.

**Inputs.**

**Table 6.1** — Inputs to the hoisting example.

| Input | Value | Basis |
|---|---|---|
| Spacecraft wet mass | 12.378 kg | `prop.yaml`: 12.0 kg dry + 0.378 kg iodine |
| Handling fixture mass | 4.0 kg | assumption |
| Sling angle from horizontal, $\beta$ | 60° | assumption (sling geometry) |
| Hoisting test factor, nominal / fail-safe | 2 / 1 | ECSS-E-ST-32-10 Table 4-2 |
| Lug screws | 2 × M6, A4-70 stainless | assumption; stress area 20.1 mm², 0.2 % proof stress 450 MPa |
| GSE design factor on yield | 3 | assumption (project rule; ECSS sets none for GSE) |
| Fixture rated working load | 25 kg | assumption |

The iodine is carried in the wet mass because the thruster arrives loaded and stays loaded through every AIT operation (§6.2.3).

**Method.** The lifted mass is $m$ = 12.378 + 4.0 = 16.38 kg and its weight $W = m g_0$ = 160.6 N (C6.1, C6.2). With two legs at angle $\beta$ to the horizontal, each leg carries

$$T = \frac{W}{2\sin\beta}$$

which is 92.7 N (C6.3). The hoisting qualification test load at each sling attachment is $K_Q T$ = 185.7 N (C6.4).

For the fail-safe case, suppose one leg fails. The assembly is then hanging from the other leg, displaced from directly below its attachment by the angle the leg made with the vertical, $\theta_0 = 90° - \beta$ = 30°, and it swings. Treating the assembly as a point mass on the remaining leg, energy conservation gives the tension at the bottom of the swing:

$$T_{max} = W\,(3 - 2\cos\theta_0)$$

which is 203.6 N (C6.5). With $K_Q$ = 1 on this load, the fail-safe test load exceeds the nominal hoisting test load by a factor of 1.10 (C6.6). The sling-loss case governs.

For the lug screws, the whole fail-safe load shared by two M6 screws gives 102 N each against a yield load of 9.04 kN per screw (C6.7). With the GSE design factor of 3, the margin of safety

$$\mathrm{MoS} = \frac{F_y}{\mathrm{FOS}\,F} - 1$$

is 28.6 (C6.8). The fixture's proof test at twice its 25 kg rating is a load of 490 N (C6.9).

**Checks.** In the limit $\beta \to 90°$ (vertical legs), $T \to W/2$ = 80.3 N, the expected static share. In the limit $\theta_0 \to 0$, the swing formula returns $T_{max} = W$, the static load on a single vertical leg. A numerical integration of the pendulum equation from $\theta_0$ = 30° gives 203.6 N, the same as the closed form (`analysis/ch06_handling_transport.py`). The point-mass model ignores the rotational inertia of the assembly about its centre of mass, which lowers the peak tension slightly, so the closed form is conservative.

**Interpretation.** The fail-safe case governs, by 10 %, for a 60° sling; at shallower sling angles the nominal case grows faster than the fail-safe case and the order reverses, so the governing case has to be computed for the actual sling geometry. The screw margin, for its part, is very large. Strength is almost never what limits CubeSat MGSE; stiffness, keep-out clearances, positive locking and the correct assembly of the fixture are. The mishap in §6.5 involved a fixture whose bolts had not been installed at all.

*[Source: ECSS-E-ST-32-10 clause 4.1.2a and clause 4.3.1 Table 4-2 (hoisting KQ 2, fail-safe KQ 1 with the sling-loss definition, transport KQ 2 local and 1.4 other); EOSAT-1 `prop.yaml`. GSE factors are stated project assumptions.]*

---

## 6.2 Safe states during AIT

A CubeSat on the integration bench holds three stores of energy that can hurt it or the people around it: the battery, the deployment mechanisms (springs held by burn wires or tape springs held by a restraint), and, for EOSAT-1, the propulsion module. A safe state is a defined configuration in which none of these can release energy unintentionally. Every procedure starts by establishing a safe state and ends by restoring one, and every move between states is a procedure step with a verification.

### 6.2.1 RBF pin and deployment switches

The CubeSat Design Specification requires deployment switches, actuated by the dispenser when the CubeSat is loaded, that keep the CubeSat unpowered while it is in the dispenser, and a remove-before-flight (RBF) pin that does the same on the ground [CDS-14.1]. It requires that deployables wait at least 30 minutes after deployment from the dispenser and that RF transmission wait at least 45 minutes [CDS-14.1]. LSP-REQ-317.01 asks for three independent inhibits on RF transmission [LSP-317].

EOSAT-1's separation timer is 1800 s (`simulation.yaml phases.separation_timer_s`): when the deployment switches release, the spacecraft powers on into a pre-separation phase and counts down 30 minutes before it allows the burn-wire deployments. Figure 6.1 shows the states and the timeline.

![Figure 6.1](figures/out/fig_v1_06_1_inhibits.png)

**Figure 6.1** — EOSAT-1 safe states from integration to first transmission (top), and the inhibit timeline after separation (bottom). The separation timer is read from `simulation.yaml`; the CDS rules from CDS-14.1; the UHF beacon start of about 31 minutes from O1 Chapter 14 (V1-X16).

The timeline exposes a carried finding and a new one.

**The RF inhibit.** The UHF beacon begins transmitting about 31 minutes after separation (V1-X16, carried from O1 Chapter 14), 14 minutes before the CDS 45-minute limit (C6.17). The series baseline already records this as a cross-volume finding owned by V2 and verified by V1 (V1-DR-02). For AIT, it means the inhibit verification test (Chapter 12 and Chapter 15) must test either a modified configuration with a transmitter inhibit of at least 45 minutes, or the configuration as flown together with a launch-provider waiver. AIT cannot close the requirement by testing the configuration as it stands without a waiver.

**The deployment timer margin.** The 30.0-minute timer meets the CDS 30-minute deployable rule with zero margin (C6.16). Clock drift does not threaten it: at the series-baseline OBC drift of 12 ppm, the timer error over 1800 s is 0.0216 s (C6.16b). But a timer started by switch release and a requirement written as "no earlier than 30 minutes" leave no room for switch bounce that restarts the count late, nor for a software change that shortens it, nor for a dispenser that releases the switches before physical separation.

> **Design-review finding V1-DR-07.** The EOSAT-1 separation timer (1800 s) equals the CDS 30-minute minimum for deployables, with no margin for timer start definition or tolerance.
> **Options.** (a) Lengthen the timer to 31 minutes (1860 s), a configuration change in `simulation.yaml` and the flight software, which also brings the beacon start to about 32 minutes (it does not resolve the 45-minute RF finding). (b) Keep 1800 s and demonstrate by test, with the deployment switches, that the count starts only on the last switch release and that deployment never occurs before 1800 s; record the zero-margin acceptance. (c) Combine with the RF finding: a single timer of at least 45 minutes for both deployables and transmitters, which removes both findings at the cost of delaying the wing deployment and the first contact.
> **Recommendation.** Option (c) if the power budget for 45 minutes with stowed wings closes (S3 to confirm), otherwise (a) for the deployables plus a separate transmitter inhibit of at least 45 minutes.

### 6.2.2 Battery state of charge and storage

A lithium-ion battery is the largest energy store on a CubeSat. EOSAT-1's GomSpace BPX holds 100 Wh at a nominal 28.8 V (`eps.yaml`) [GS-BPX]. Its handling rules start from the drain time if the inhibits fail and from the storage state of charge.

If the inhibits are bypassed (an RBF pin left out on the bench with the switches released), the non-switchable loads, the OBC at 6.0 W and the S-band receiver at 1.5 W, draw 7.5 W (C6.18). From the 90 % state of charge assumed at separation (`simulation.yaml eps.initial.soc_pct`), they drain the battery in 12.0 h (C6.19). A spacecraft left overnight in the wrong state is found the next morning with a deeply discharged battery, which for lithium-ion cells can mean permanent capacity loss or a cell that must not be recharged. The overnight close-out checklist therefore reads the RBF pin and the battery voltage.

For storage, lithium-ion cells age fastest when held fully charged and warm. The ECSS lithium-ion battery testing handbook [ECSS-E-HB-20-02] treats handling and storage during AIT; the specific storage window comes from the cell and battery supplier. This book uses a storage state of charge of 50 % [EXTENSION V1-X18], pending S3: 50 Wh, at an open-circuit voltage of 28.8 V on the linear EOSAT-1 curve (C6.20, C6.21). The battery is topped up to the flight state of charge only at the launch site, as late as the dispenser integration allows, and its voltage is checked at every intermediate step.

The BPX's thermal ratings set the storage and transport temperature range: discharge (and therefore storage with any load) from −20 °C to +60 °C, charge from 0 °C to +45 °C [GS-BPX]. The EOSAT-1 storage and transport specification is the room's 15–25 °C, well inside both.

### 6.2.3 Propellant and high voltage

EOSAT-1 carries an NPT30-I2-class iodine gridded-ion thruster with 0.378 kg of iodine (`prop.yaml`), stored as a solid in a porous matrix inside the unit's reservoir. Nothing in it is pressurised: the iodine vapour pressure is about 0.04 kPa at room temperature and reaches the 2–6 kPa the thruster runs on only when its reservoir heater holds 80–100 °C [EOSAT1-IODINE §7]. Heating the reservoir releases iodine vapour, which is toxic and corrodes silver, bare aluminium and some coatings, and powering the thruster raises its grids to the order of a kilovolt (`prop.yaml` uses 1100 V within the published 800–1300 V). ECSS-E-ST-35 [ECSS-E-ST-35] sets the general requirements for propulsion AIT.

The iodine change settles open question Q5 of PLAN.md. The unit arrives from its supplier with its iodine loaded, there is no loading operation anywhere in the campaign, and vibration and TVAC are done on a flight-loaded spacecraft. The AIT safe state is "propulsion power line OFF, reservoir heater OFF" (`eps.yaml power_lines.prop: false`; `HEATER_THRUSTER` off), with the exit plane covered whenever the spacecraft is out of the chamber. Storage and transport at the room's 15–25 °C sit inside the unit's listed −40 to +50 °C operating range [SATSEARCH-NPT30]. The shipping documents declare the iodine as a hazardous material carried on board (V2, *Launch Interfaces and Procurement*).

### 6.2.4 Writing a hazardous handling procedure

The battery installation, the first application of power, the thruster integration and any lift are hazardous operations. Their procedures follow the general format of Chapter 7 and add four features:

1. **A safe-state block at the start and the end**, stating the configuration to be verified (RBF in, switches depressed, propulsion line off, battery voltage in range) and how each item is verified (by looking, by measurement, by telemetry).
2. **Hold points** before each irreversible or high-energy step, at which the test conductor stops and the quality representative inspects and signs before work continues. A hold point that is signed without the inspection having been made is worse than no hold point, because it creates a false record.
3. **Physical verification of configuration**, written as an action on the hardware ("count and torque-check the four fixture clamp screws; record the torque wrench serial number"), never as a reference to a previous procedure's record.
4. **Named roles and minimum crew**: who lifts, who guides, who watches the keep-out zones, who has authority to stop.

A short extract from the EOSAT-1 battery installation procedure shows the form.

**Table 6.2** — Extract from the EOSAT-1 battery installation procedure (illustrative).

| Step | Action | Verification | Sign |
|---|---|---|---|
| 1 | Confirm RBF pin installed and deployment switches held by the fixture | Visual, both items | TC + QA |
| 2 | Measure battery open-circuit voltage at its connector with the break-out box | 28.8 V ± 0.5 V (50 % SoC); record DMM serial | TC |
| 3 | **HOLD.** QA inspects connector pins for damage and contamination under magnification | Inspection record | QA |
| 4 | Install battery on its bracket; torque four screws to the drawing value | Torque recorded per screw | TC + QA |
| 5 | Mate battery connector (ESD rules of Chapter 5) | Connector seating checked | TC |
| 6 | Verify bus remains dead with RBF in: no voltage at the umbilical power pins | < 0.1 V | TC + QA |

---

## 6.3 Storage

A CubeSat campaign has idle periods: waiting for a test facility, for a launch slip, for a nonconformance to be dispositioned. During these the spacecraft is stored, and storage is a configuration with its own requirements. ECSS-Q-ST-20-08 [ECSS-Q-ST-20-08] covers storage conditions, containers, protective covers and monitoring of temperature and humidity.

For EOSAT-1 the storage specification is:

- **Configuration.** Safe state per §6.2 (RBF in, battery at storage state of charge, propulsion line off), all covers installed, connectors capped, the spacecraft in its handling fixture inside the transport container or a sealed, purged bag.
- **Environment.** 15–25 °C, relative humidity below 50 % inside the enclosure, achieved by a dry-nitrogen purge or desiccant, with a logging sensor inside.
- **Periodic checks.** Battery open-circuit voltage monthly (and recharge to the storage state of charge if it falls by more than a stated amount); a visual inspection of covers and seals; download and review of the logger.
- **Records.** Entry and exit of storage are configuration events, recorded in the as-built log with the date, configuration and the identity of the inspector.

**Condensation.** Humidity in storage is a contamination question as well as a corrosion question, because water condensing on a cold surface carries dissolved and suspended contaminants with it. The risk is set by the dew point of the air sealed in with the spacecraft. Using the Magnus approximation to the saturation vapour pressure,

$$\gamma = \ln(\mathrm{RH}/100) + \frac{a\,T}{b + T}$$

$$T_{dew} = \frac{b\,\gamma}{a - \gamma}$$

with $a$ = 17.62 and $b$ = 243.12 °C. Air at the upper limit of the processing environment, 25 °C and 65 % RH [SPX-RPUG], has a dew point of 18.0 °C (C6.14): a container sealed with that air will condense on any surface that cools below 18 °C, which happens on the first cold night of a road trip. Air at 20 °C and 30 % RH has a dew point of 1.9 °C (C6.15). The check that the formula is closed: at 100 % RH it returns a dew point equal to the air temperature. Purging the container with dry nitrogen before sealing removes the problem and is the EOSAT-1 rule.

---

## 6.4 Transport

### 6.4.1 Containers, purge and monitoring

A spacecraft travels several times in a campaign: to an external test centre for vibration and TVAC if the project has no facilities of its own, back, and finally to the launch site or to the dispenser provider's integration facility. ECSS-Q-ST-20-08 requires the container to protect against the mechanical, thermal, humidity and contamination environment of the journey and requires monitoring of temperature, humidity and shock [ECSS-Q-ST-20-08].

A CubeSat transport container has:

- **A hard outer case** sized for the handling fixture, with lifting and tie-down points.
- **Isolation** between the case and the inner fixture mount: elastomer mounts or foam sized to give a low natural frequency, so that shocks from handling, road bumps and drops are filtered before they reach the spacecraft.
- **A sealed inner enclosure** (bag or inner lid) purged with dry nitrogen, with a pressure-relief valve for air transport and a humidity indicator visible from outside.
- **A data logger** recording temperature, humidity and three-axis shock, with thresholds that trigger an inspection on arrival.
- **Labels** for orientation, fragility, ESD sensitivity and, where applicable, dangerous goods.

Figure 6.2 shows what a logger records on a road-air-road shipment. The trace is synthetic, generated for this book to show how limits are applied; it is not a measurement.

![Figure 6.2](figures/out/fig_v1_06_2_transport_log.png)

**Figure 6.2** — Container monitoring for a 48 h road-air-road shipment. SYNTHETIC data generated by `figures/scripts/fig_v1_06_2_transport_log.py` for illustration. The temperature leaves its 15–25 °C band during the air leg; one shock at the airport transfer exceeds the 5 g alarm level (an assumed threshold), which triggers an arrival inspection and a review of whether the event was enveloped by test.

### Worked example 6.2 — Is transport enveloped by test?

**Question.** A road shipment can deliver a shock of 15 g, 6 ms half-sine to the container floor when the container is set down hard or the vehicle hits a pothole. What does EOSAT-1 see with and without the container's isolators, and is that load covered by the launch design loads?

**Inputs.**

**Table 6.3** — Inputs to the transport shock example.

| Input | Value | Basis |
|---|---|---|
| Floor shock | 15 g peak, 6 ms half-sine | assumption, typical of a hard set-down; to be replaced by logger data |
| Isolator natural frequency and damping | 15 Hz, $\zeta$ = 0.10 | assumption (elastomer mounts sized for the fixture mass) |
| Spacecraft on the hard-mounted fixture | 300 Hz, $\zeta$ = 0.05 | assumption, above the 150 Hz first-mode target of V1-X04 |
| Transport test factors | $K_Q$ = 2 local, 1.4 other | ECSS-E-ST-32-10 Table 4-2 |
| Launch quasi-static design load | 10 g axial, 17 g lateral | series baseline |

**Method.** Model the spacecraft on its mount as a single-degree-of-freedom oscillator driven at its base by the shock pulse $a_b(t)$. With $x$ the displacement of the mass relative to the base,

$$\ddot{x} + 2\zeta\omega_n\dot{x} + \omega_n^2 x = -a_b(t)$$

and the absolute acceleration of the mass is

$$a = -\left(2\zeta\omega_n\dot{x} + \omega_n^2 x\right)$$

Integrate numerically and take the peak of $|a|$. This peak, plotted against natural frequency, is the shock response spectrum used in Chapter 9; here only two frequencies are needed.

**Result.** On the 15 Hz isolators, the peak acceleration of the spacecraft is 4.72 g (C6.10). Hard-mounted at 300 Hz, it is 19.4 g (C6.11); Figure 6.3 shows the two responses. Applying the transport factors to the isolated case gives 9.43 g for local transport and storage and 6.60 g for other transport (C6.12a, C6.12b), both below the 10 g axial quasi-static design load and well below 17 g lateral. Hard-mounted, the factored load is 2.71 times the 10 g axial design load (C6.13).

![Figure 6.3](figures/out/fig_v1_06_3_shock_response.png)

**Figure 6.3** — Response of EOSAT-1 to a 15 g, 6 ms half-sine floor shock: on 15 Hz isolators (blue) and hard-mounted (orange). Inputs are the assumptions of Table 6.3; computed by `figures/scripts/fig_v1_06_3_shock_response.py` with the same model as the analysis script.

**Checks.** For an isolator whose period is long compared with the pulse ($f_n T$ = 0.09), the pulse acts as an impulse. The velocity change of a half-sine of peak $A$ and duration $T$ is $2AT/\pi$, and an undamped oscillator given that velocity change responds with a peak acceleration $\Delta V \omega_n = 4ATf_n$ = 5.4 g. The numerical 4.72 g is lower, as it should be, because the pulse is not quite an impulse and the damping takes some energy. For the stiff hard-mount ($f_n T$ = 1.8) the response follows the pulse with some overshoot, 19.4 g against the 15 g input, consistent with the amplification of 1 to 2 expected for a half-sine when the natural period is shorter than the pulse.

**Interpretation.** With isolators, the transport load sits under the launch design load even after the $K_Q$ factor, so transport is enveloped by the structural qualification and needs no separate test; the container specification then becomes a verification item ("isolator natural frequency ≤ 15 Hz, verified by drop test of the loaded container with a mass dummy"). Without isolators, a single hard set-down can exceed the design load by a factor of almost three. The logger then serves two purposes: it triggers inspection after an event above the alarm level, and its record goes into the end-item data package as evidence that the transport environment stayed within what the analysis assumed. A logged event above the alarm level becomes a nonconformance report (Chapter 14) dispositioned by comparison with the test levels; the observation that the spacecraft "looks fine" is no disposition.

*[Source: method from first principles (base-excited SDOF); ECSS-E-ST-32-10 Table 4-2 for transport factors; ECSS-Q-ST-20-08 for container and monitoring requirements. Shock and isolator values are assumptions recorded in NUMBERS_ch06.]*

### 6.4.2 Lithium-ion batteries in transport

A spacecraft with an installed lithium-ion battery is, for transport purposes, equipment containing lithium-ion cells, and air transport of such equipment is regulated as dangerous goods. The battery must have passed the tests the transport regulations require for its cell and battery design, be at the state of charge the regulations allow, and be protected against short circuit and accidental activation; the shipping documents and labels follow. These requirements belong to the shipping contract and the export and licensing process, which V2 and L1, *Space Law, Licensing and Export*, own. AIT's contribution is to deliver the evidence: the battery's test certificates from the supplier, the measured open-circuit voltage at packing, the inhibit configuration verified and signed at packing, and the logger record.

For EOSAT-1 this has practical consequences. The storage state of charge of §6.2.2 should be compatible with the air-transport limit, so that the battery does not have to be discharged further for shipment and recharged on arrival. And the RBF pin and deployment-switch state at packing is a hold point, inspected by quality, because a spacecraft that powers on inside a sealed container cannot be reached until the container is opened.

---

## 6.5 When handling goes wrong

On 6 September 2003, the NOAA-N Prime weather satellite fell to the floor of its integration facility at Lockheed Martin in Sunnyvale while it was being rotated from vertical to horizontal on a turn-over cart. The NASA Mishap Investigation Board report [NOAA-NP-MIB-2004] is open and is the best single case study of a handling failure.

The satellite slipped off the cart at about 13° of tilt and fell roughly three feet. The 24 bolts that should have secured the cart's adapter plate were not installed: another team, working on a different programme that shared the cart, had removed them during an unrelated reconfiguration and had not told the NOAA-N Prime team. The board found the proximate cause to be the failure to follow procedures to configure the cart [NOAA-NP-MIB-2004].

The findings that matter for a CubeSat team are about the system around the bolts:

- **Verification by paperwork.** The responsible test engineer verified the cart's configuration from the record of a previous operation instead of by the physical inspection the procedure required.
- **A dismissed observation.** A technician supervisor noticed empty bolt holes; the remark was not followed up.
- **Redlines.** Several hand-entered procedure changes broke the project's own redline rules and were approved anyway, and actual practices on the floor were not in the procedure.
- **Sign-offs without witnessing.** The product assurance inspector stamped the configuration step without witnessing it, and the board found that such stamping was routine; a government mandatory inspection point for spacecraft movement was waived verbally.
- **Shared equipment without configuration control.** The cart was a shared item whose configuration changed between users without a record that the next user had to read.

*[Source: NOAA-NP-MIB-2004, executive summary and findings]*

A university CubeSat team shares equipment, works long hours near a deadline, has few people to cover quality, and treats moving a 12 kg box as routine. Every condition the board found is present. The defences cost little:

1. Every item of shared MGSE carries a configuration tag stating its current configuration, who set it and when, and the procedure that uses it starts by checking the tag against the hardware.
2. Configuration steps in handling procedures are written as physical actions with a measurable result (count, torque, look), and the verifier is a second person.
3. Any observation by anyone of something unexpected stops the operation until the test conductor has resolved it, and the resolution is recorded.
4. Redlines follow the rules of Chapter 7 §7.5 and Chapter 14; a redline that changes a safety step needs the quality representative's signature before execution.
5. The quality signature on a hold point means "I saw it", and the team agrees in advance that a quality representative who did not see it says so.

---

## Summary

| Topic | Main points |
|---|---|
| MGSE | Handling fixture on the rails, rotation fixture with locks, test adapters, container; each is a configuration item with rating, proof test and inspection date |
| Factors | ECSS-E-ST-32-10 Table 4-2: hoisting $K_Q$ 2, fail-safe (sling loss) $K_Q$ 1, transport 2 local and 1.4 other, for the flight structure only; GSE follows project and national rules |
| Hoisting example | 16.38 kg lifted; 92.7 N per leg; test load 185.5 N; sling-loss peak 203.6 N governs by 10 %; screw margin 28.6, so the risk lies in configuration |
| Safe states | RBF pin, deployment switches, 1800 s separation timer; battery drains in 12.0 h through 7.5 W if inhibits are bypassed; storage at 50 % SoC (assumed) |
| Findings | Beacon 14 min before the CDS 45 min limit (V1-DR-02, V1-X16); timer equals the 30 min deployable limit with zero margin (V1-DR-07) |
| Storage | Safe state, covers, purge; dew point of 25 °C/65 % air is 18.0 °C, so seal with dry nitrogen |
| Transport | 15 g floor shock gives 4.72 g on 15 Hz isolators (enveloped after $K_Q$) and 19.4 g hard-mounted (2.71 × the 10 g axial design load); logger records go into the data package |
| Mishap | NOAA-N Prime: configuration verified by paperwork, dismissed observation, broken redline rules, unwitnessed sign-offs, shared equipment |

---

## Problems

1. **Two-point lift.** EOSAT-1 (wet) is lifted in a fixture of 6 kg with a two-leg sling at 60° from the horizontal. Compute the hoisting test load at each attachment and the peak tension in the remaining leg if one leg fails. Which case governs?

2. **Storage state of charge.** Justify a storage state of charge for three months' storage of the EOSAT-1 battery, using the BPX ratings and the ageing behaviour of lithium-ion cells, and state the open-circuit voltage you would expect to measure at 50 %. What would you do if the monthly check showed the voltage 0.3 V lower than at the start?

3. **Transport specification.** Write a transport specification for a 600 km road trip at an average of 60 km/h. Give the duration, the container requirements, the logger thresholds and the arrival inspection. Using the model of Worked example 6.2, what is the isolated peak acceleration if the isolator damping is 0.25 instead of 0.10?

4. **Inhibit chain.** Draw the inhibit chain for EOSAT-1 with three RF inhibits as LSP-REQ-317.01 requires, showing which are mechanical, which electrical and which software. Identify which inhibit the 31-minute beacon start defeats and propose a change that removes the deviation.

5. **Mishap analysis.** Using the NOAA-N Prime board's findings, list the checks a CubeSat team's rotation-fixture procedure should contain. For each, say which finding it answers.

6. **Bypassed inhibits.** A team leaves EOSAT-1 on the bench overnight with the RBF pin out and the deployment switches released, battery at 90 %. How long until the battery is empty? Name two consequences besides the discharged battery.

7. **Dew point.** A container is packed in a room at 25 °C and 65 % RH and sealed without purge. During a road trip its contents cool to 12 °C. Will water condense inside? What purge dew point would you specify?

### Answers

1. Test load 208 N per attachment; sling-loss peak 229 N (P6.1). The fail-safe case governs (ratio 1.10, independent of mass for the same geometry).
2. A storage state of charge around 30–60 % keeps the cells out of the high-voltage, high-ageing region while leaving margin against self-discharge; 50 % gives 28.8 V (C6.21). A 0.3 V fall is about 3 % SoC on the linear curve: recharge to the storage value, record, and investigate if the rate continues (possible leakage path or cell fault).
3. Duration 10 h (P6.3). Isolated peak with $\zeta$ = 0.25: 4.34 g (P6.3b). Specification: container with isolators at 15 Hz or below, dry-nitrogen purge, logger with alarms at 5 g and outside 15–25 °C, arrival inspection of logger, covers, seals and battery voltage before the container enters the cleanroom airlock.
4. Typical chain: deployment switches (mechanical, power path), RBF pin (mechanical, power path), separation timer and software TX enable (software). The 31-minute beacon start defeats the timer as an RF inhibit for the CDS 45-minute rule; lengthen the transmitter inhibit to at least 45 minutes (C6.17: −14 min).
5. Open answer; checks should include a physical count and torque of fixture fasteners against the drawing, a configuration tag check, a stop rule for any observation, witnessed hold points and redline rules.
6. 12.0 h (C6.19). The battery may be damaged by deep discharge; the separation timer runs and could fire the burn-wire deployments on the bench; the receiver and OBC run unattended outside a test configuration.
7. Yes: the dew point of the packed air is 18.0 °C (C6.14), above 12 °C. Specify a purge to a dew point well below the lowest expected temperature, for example −40 °C.

---

## References

1. ECSS, *Space product assurance — Storage, handling and transportation of spacecraft hardware*, ECSS-Q-ST-20-08C, 1 October 2014. https://ecss.nl/standard/ecss-q-st-20-08c-storage-handling-and-transportation-of-spacecraft-hardware-1-october-2014/ [ECSS-Q-ST-20-08]
2. ECSS, *Space engineering — Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 1 August 2019, clause 4.1.2a and Table 4-2. [ECSS-E-ST-32-10]
3. ECSS, *Li-ion battery testing handbook*, ECSS-E-HB-20-02A, 1 October 2015. [ECSS-E-HB-20-02]
4. ECSS, *Space engineering — Propulsion general requirements*, ECSS-E-ST-35C Rev.1, 6 March 2009. [ECSS-E-ST-35]
5. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 9 February 2022. [CDS-14.1]
6. NASA Launch Services Program, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 30 January 2014. [LSP-317]
7. GomSpace, *NanoPower BPX 100 Wh datasheet*, document 1076870 v1.1.0, 2025. [GS-BPX]
8. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026. [SPX-RPUG]
9. NASA Mishap Investigation Board, *NOAA N-PRIME Mishap Investigation Final Report*, 13 September 2004. https://www.nasa.gov/pdf/65776main_noaa_np_mishap.pdf [NOAA-NP-MIB-2004]
10. satsearch, *ThrustMe NPT30-I2 1U Electric Propulsion System*, product listing, read 4 December 2026. https://satsearch.co/products/thrustme-npt30-i2-1u-electric-propulsion-system [SATSEARCH-NPT30]
