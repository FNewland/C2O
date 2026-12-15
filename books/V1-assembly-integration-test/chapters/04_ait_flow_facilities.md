# Chapter 4 — The AIT Flow and Facilities

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 14 §14.3.1 (environmental test sequence, Figure 14.1) and Chapter 16 (cost and reviews); ECSS-E-ST-10-03C Rev.1 §4 and §6 (general test requirements and the element test sequence); ECSS-Q-ST-20-07C (quality and safety assurance for space test centres); GSFC-STD-7000B Appendix B. Chapters 2 and 3 of this book supply the verification events and the test levels that this chapter puts in order.

Chapter 2 listed the verification events and Chapter 3 fixed the levels. This chapter turns them into a campaign: the order in which units are integrated, the order in which the environmental tests are run and why, the facilities each test needs and how to specify them, the people who run a test and what each is responsible for, and the schedule that ties it together. The two worked examples size the shaker for the EOSAT-1 vibration test from the test level and the moving mass, and compute the critical path of the EOSAT-1 campaign, which runs through an activity most teams would not expect.

## Learning objectives

By the end of this chapter, you will be able to:

1. Draw an integration tree and an AIT flow for a CubeSat, with functional tests bracketing every environmental test
2. Justify the order of the environmental tests from the failure modes each reveals
3. Compute an AIT schedule with a critical path and identify the facility bookings that drive it
4. Specify the facilities (cleanroom, shaker, thermal-vacuum chamber, RF and magnetic facilities) by their required capabilities, and size a shaker from the test level and the moving mass
5. Plan the test team, its roles (test conductor, quality, witness) and the shift pattern for a campaign

---

## 4.1 Integration strategy

### 4.1.1 Bottom-up, interface-risk first

Integration joins verified items into larger items, verifying each interface as it is closed. Three strategies are described in the systems engineering literature. **Bottom-up** integration builds from units to subsystems to the spacecraft, verifying each level before the next. **Top-down** integration builds the system skeleton first, with simulated stand-ins for lower-level items, and replaces the stand-ins one by one. **All-at-once** integration assembles everything and switches on; it saves time when it works and gives no way of locating a fault when it does not.

Spacecraft AIT is bottom-up in its hardware and partly top-down in its software and support equipment. The hardware goes together in a sequence set by access and by interface risk. The flight software, the EGSE and the procedures are first assembled on the FlatSat and the simulator, where the missing hardware is represented by engineering units or models, and then moved to the flight spacecraft (Chapter 7).

Four rules set the order of the hardware.

1. **Power first.** Every unit needs power to be tested, so the power core (battery, power distribution, on-board computer) is integrated first and verified on its own before any other unit is connected to it.
2. **Riskiest interfaces early.** Interfaces with the most uncertainty, a new harness, a modified unit, a data bus shared by several units, are closed early, while there is time to rework them.
3. **Inaccessible before accessible.** Units that will be buried by later assemblies are integrated, tested and photographed before they are covered. An interface that cannot be reached after closure is verified at the moment it is closed, or not at all [ECSS-E-ST-10-24].
4. **Deployables and hazards last.** Wings, antennas and the thruster are integrated late, so that they are exposed to handling for the shortest time and the hazards they bring (stored spring energy, the thruster's high-voltage grid supply and its iodine, burn-wire circuits) are introduced once the spacecraft is otherwise stable.

Each integration step ends with a check of the interfaces just closed: continuity and isolation before a connector is mated (safe-to-mate, Chapter 8), then power-on and a functional check of the unit through the spacecraft's own data path.

### 4.1.2 The integration tree for EOSAT-1

Figure 4.1 is EOSAT-1's integration tree, with five stages.

![Figure 4.1](figures/out/fig_v1_04_1_integration_tree.png)

**Figure 4.1** — EOSAT-1 integration tree. Units enter at five stages (S0–S4); the check that closes each stage is shown on the right. The spacecraft leaves the tree ready for the environmental campaign.

*[Source: analysis/ch04_ait_schedule.py INTEGRATION_TREE; unit list from Table 1.3]*

- **S0, structure and harness.** The 6U frame, rails and decks are assembled; the harness, already checked on the bench for continuity and isolation, is routed and tied.
- **S1, power core.** The battery pack, the power distribution electronics and the on-board computer pair. The first power-on of the spacecraft happens here, from a bench supply through the umbilical, then from the battery.
- **S2, avionics and RF.** The S-band transceivers and their patches, the UHF beacon, the four reaction wheels, three magnetorquers, two star trackers, gyros, magnetometer, Sun sensors and GPS receiver. Each unit is checked through the on-board computer as it is added, so that a fault can be attributed to the last unit integrated.
- **S3, payload and propulsion.** The imager and its focal-plane cooler, and the iodine thruster. The thruster arrives from its supplier with its 0.378 kg of iodine loaded as a solid, so nothing is loaded or pressurised at any stage (Chapters 6 and 15). It brings an iodine-handling plan into the room and a rule that its reservoir heater, neutraliser filaments and grid supply are energised only in vacuum (S5 owns its test rules).
- **S4, closure.** Body panels and the two wings, stowed; the remove-before-flight pin and deployment switches set. The stage ends with the initial comprehensive performance test, the first deployment test and the mass-properties measurement.

The tree makes two dependencies visible. The S2 stage needs the flight software to be able to talk to every unit, so it depends on the software work on the FlatSat as much as on the hardware of S1. The S4 closure needs the mass of every unit (Chapter 1, V1-DR-01) to predict the centre of gravity before the mass-properties measurement.

---

## 4.2 The test sequence and why it is in that order

Figure 4.2 gives the EOSAT-1 AIT flow from the end of integration to shipment. It follows the general sequence of ECSS-E-ST-10-03 and of D1 Figure 14.1, made specific to EOSAT-1 [ECSS-E-ST-10-03; D1 §14.3.1].

![Figure 4.2](figures/out/fig_v1_04_2_ait_flow.png)

**Figure 4.2** — EOSAT-1 AIT flow. Each environmental test (outlined in orange) is bracketed by a functional or performance test (filled), so that any change can be attributed to the test that caused it.

*[Source: drawn for this book after ECSS-E-ST-10-03C Rev.1 and D1 Figure 14.1, EOSAT-1-specific]*

The first rule of the sequence is that **a functional test brackets every environmental test**. The comprehensive performance test (CPT) before vibration establishes the baseline; the reduced functional test after vibration shows whether anything changed; the CPT after thermal vacuum repeats the baseline in full. Without the bracket, a failure found after two environmental tests cannot be attributed to either, and the investigation starts from scratch. GSFC-STD-1000 states the same rule in its own terms [GSFC-STD-1000].

The order of the tests themselves follows from the failure modes each reveals and the damage each might do.

**Deployment test and mass properties before vibration.** The deployment test before the environments shows that the mechanisms work and provides the baseline against which the final deployment test is compared. The mass properties are measured before vibration because the launch provider needs them early, to confirm that the spacecraft is within the dispenser limits (Chapter 12) and because the structural test fixture and the test pod are qualified for a known mass and centre of gravity. The magnetic dipole is measured at the same time, while the spacecraft is in its quiet, unpowered stowed state.

**Vibration before thermal vacuum.** Vibration is the test most likely to create a latent defect: a cracked solder joint, a connector backed off a few tenths of a millimetre, a fastener that lost preload. Such defects are often intermittent at room temperature and show themselves under thermal cycling, when differential expansion opens and closes them. Running thermal vacuum after vibration therefore screens for vibration-induced defects as well as thermal ones. The reverse order would leave vibration damage unscreened before flight.

**RF compatibility and the system validation test after the environments.** The RF compatibility test and the system validation test with the operations team run on the spacecraft in its final configuration, with the final software, after the tests that might have changed it. A software change after these tests invalidates part of their evidence.

**Final deployment test, final CPT and inhibit verification last.** The final deployment test shows that the mechanisms survived the environments; the burn wires used are then replaced. The final CPT and the inhibit verification establish the configuration that is shipped.

The sequence is a default. Some projects run thermal vacuum first because the chamber is available first, accepting the screening argument above as a risk. If that is done, the reason and the risk are recorded in the AIT plan, and a short thermal cycle after vibration is the usual mitigation.

---

## 4.3 Facilities

A test is only as good as the facility it is run in. ECSS-Q-ST-20-07 sets the quality and safety obligations of space test centres: calibrated and certified equipment, documented procedures, a quality system, and safety measures for the article, the people and the facility [ECSS-Q-ST-20-07]. A small team using an external facility should ask for the evidence of each before it books.

### 4.3.1 Cleanroom and ESD-controlled area

EOSAT-1 is integrated in an ISO class 8 cleanroom with ESD-controlled benches, the same class as the launch provider's processing environment, at 15–25 °C and 30–65 % relative humidity; work on the imager's aperture is done under an ISO class 5 laminar-flow bench with the aperture covered at all other times (V1-X09) [SPX-RPUG]. Chapter 5 specifies the cleanliness programme and the ESD controls. For this chapter, the cleanroom is the facility in which most of the campaign's days are spent: 57 of the 85 working days in the schedule of §4.5.

### 4.3.2 Vibration: shakers, slip tables, fixtures, test pods

An electrodynamic shaker drives a moving element, the armature, with a coil in a magnetic field. It is specified by four capabilities, each of which can limit a test:

- **force**, the product of the moving mass and the acceleration, given as a sine peak force and as a random rms force;
- **displacement**, the armature stroke, given peak to peak, which limits low-frequency sine testing;
- **velocity**, which limits the middle of the sine band;
- **frequency range**, typically up to 2000 Hz or beyond for random tests.

Vertical testing uses the armature directly, through a head expander that spreads the drive over the fixture. Lateral testing uses a **slip table**, a plate on an oil film driven horizontally by the shaker turned on its side. The **fixture** joins the test article to the head expander or slip table and must be stiff enough that its own resonances are well above the band of interest, or at least known and outside the control loop.

A CubeSat is tested in its flight dispenser or in a flight-identical **test pod**, which reproduces the dispenser's rails, spring and door [GEVS App. B; SPX-RPUG]. The moving mass is then the spacecraft, the pod, the adapter plate, the head expander or slip table and the fixture. For EOSAT-1 it is taken as 25 kg: 12.38 kg of spacecraft and about 12.6 kg of test pod, adapter and expander `[ASSUMPTION V1-X14: to be replaced by the facility's and dispenser provider's figures]`.

**Worked example 4.1 — Sizing the shaker for the EOSAT-1 protoflight vibration test.**

*Purpose.* Find the minimum force, stroke and velocity a shaker needs to run the EOSAT-1 protoflight random test, and the sine test if S1's first-mode frequency makes one necessary.

*Inputs.* Protoflight random envelope 8.19 grms, 20–2000 Hz (Chapter 3, V1-X03); protoflight sine level 1.25 × 1.5 g = 1.875 g lateral, 5–100 Hz (Chapter 3); moving mass $m$ = 25 kg (assumption above); shaker stroke 25.4 mm peak to peak (12.7 mm zero to peak), a common rating for small electrodynamic shakers `[ASSUMPTION: facility to confirm]`; $g_0$ = 9.80665 m/s².

*Method.* Newton's second law gives the force for each test. For random vibration the rms force is

$$F_{\mathrm{rms}} = m\,g_{\mathrm{rms}}\,g_0$$

and the drive must deliver peaks of three times this, the 3σ value of a Gaussian signal, without clipping. For sine vibration the peak force is $F = m\,a\,g_0$. The random displacement and velocity follow from integrating the acceleration spectrum divided by the fourth and second powers of the angular frequency:

$$d_{\mathrm{rms}} = \sqrt{\int_{f_1}^{f_2} \frac{\mathrm{ASD}(f)\,g_0^2}{(2\pi f)^4}\,df}, \qquad v_{\mathrm{rms}} = \sqrt{\int_{f_1}^{f_2} \frac{\mathrm{ASD}(f)\,g_0^2}{(2\pi f)^2}\,df}$$

For sine, $d = a\,g_0/(2\pi f)^2$ and $v = a\,g_0/(2\pi f)$ at each frequency.

*Result.*

**Table 4.1** — Shaker demands for the EOSAT-1 protoflight tests, moving mass 25 kg.

| Quantity | Random (8.19 grms) | Sine (1.875 g, 5–100 Hz) |
|---|---|---|
| Force | 2.01 kN rms; 6.02 kN at 3σ | 0.46 kN peak |
| Displacement | 0.245 mm rms; 1.47 mm peak to peak at 3σ | 18.6 mm zero to peak (37.3 mm peak to peak) at 5 Hz |
| Velocity | 59.2 mm/s rms | 0.585 m/s peak at 5 Hz |

*[Source: analysis/ch04_shaker_sizing.py]*

Random vibration governs the force: the 3σ demand of 6.02 kN is thirteen times the sine peak force. A shaker rated for at least 2.0 kN rms random and 6 kN peak sine force, with some reserve for the facility's own fixture and expander masses, runs the random test. Sensitivity to the assumed moving mass is linear: 20 kg gives 4.82 kN at 3σ and 30 kg gives 7.23 kN.

Displacement governs the sine test, if one is needed. The random test needs only 1.47 mm peak to peak at 3σ, but holding 1.875 g at 5 Hz needs 37.3 mm peak to peak, more than the assumed 25.4 mm stroke. Below the crossover frequency of 6.06 Hz the test must be displacement-limited, at 12.7 mm zero to peak, and the input between 5 and 6.06 Hz falls short of 1.875 g. The options are to agree the shortfall with the launch provider (the low-frequency sine environment of a rideshare is usually set by the launch vehicle's structural modes, and the spacecraft's own modes are far above it), or to book a long-stroke shaker with at least 37.3 mm of travel. The requirement disappears if S1 shows the first mode above 150 Hz and no sine test is run (V1-X04).

*Checks.* (1) The two force demands are computed separately and the larger governs, as the task requires. (2) The random displacement integral, run for a flat spectrum of 0.04 g²/Hz over 20–2000 Hz, gives 0.3207 mm rms, equal to the closed form $\sqrt{\mathrm{ASD}\,g_0^2(f_1^{-3}-f_2^{-3})/(3(2\pi)^4)}$ to four figures. (3) The displacement is dominated by the low end of the spectrum, as the $f^{-4}$ weighting says it should be: 83 % of the mean-square displacement comes from below 40 Hz. (4) The sine crossover reproduces the stroke, $a\,g_0/(2\pi \times 6.06)^2$ = 12.7 mm.

### 4.3.3 Thermal vacuum chambers

A thermal-vacuum chamber for a CubeSat needs a vacuum of 1 × 10⁻⁵ hPa or better, a shroud cooled by liquid nitrogen or a mechanical refrigerator and heated by heaters or a gaseous loop, and a temperature-controlled baseplate on which the article sits (V1-X14). The shroud sets the radiative environment; the baseplate gives a conductive path that speeds the article's temperature changes, which matters because a stowed 6U in a radiative environment alone has a time constant of about 1.94 h (Chapter 10). The chamber also needs feedthroughs for the umbilical, the thermocouples and an RF link (cable or a window and antenna), and a contamination monitor if it is used for the bake-out.

The chamber's capabilities to specify are: the usable volume and door size for the spacecraft in its test fixture; the shroud and baseplate temperature ranges, which must reach beyond the protoflight plateaus of Chapter 10 (−25.0 to +48.0 °C for EOSAT-1's governing unit, the on-board computer) to drive the article to them in reasonable time; the achievable ramp rate (EOSAT-1 plans 1 °C/min, the GEVS suggested maximum); the number of thermocouple channels (at least one beside each of the ten published thermistors, plus the chamber references, V1-X07); the vacuum level and the pump-down time; and continuous operation for the 143 h of the campaign, including nights and weekends.

### 4.3.4 RF, EMC and magnetic facilities

The RF self-compatibility and RF compatibility tests (Chapters 11 and 13) need a shielded room or a small anechoic chamber, so that the spacecraft can transmit without a licence for open-air radiation and so that external signals do not mask its own emissions (L1 treats the licensing). The S-band frequencies of EOSAT-1, 2025.0 MHz up and 2200.0 MHz down, and the UHF beacon at 437.5 MHz set the frequency range of the chamber's absorbers and antennas. GEVS Appendix B accepts a reduced EMC programme for CubeSats, so a full MIL-STD-461 facility is not needed unless the launch provider asks for a tailored radiated-emission test [GEVS App. B; MIL-STD-461G].

The magnetic dipole measurement needs a magnetically quiet site, or a compensated facility, with magnetometers that resolve better than 1 nT, because EOSAT-1's configured dipole of 0.0112 A·m² produces only 2.24 nT on axis at 1 m (V1-X11, Chapter 11). A mass-properties table measures mass, centre of gravity and moments of inertia (Chapter 12).

### 4.3.5 Choosing an external test centre

Few university teams own a shaker and a thermal-vacuum chamber of the right size. The choice of an external test centre balances capability, availability, cost and distance. A short checklist, drawn from the obligations of ECSS-Q-ST-20-07, covers what to ask:

- **capability**: the numbers of §4.3.2–4.3.4, with margin;
- **certification and calibration**: calibration certificates for the control and response accelerometers, the thermocouples and the vacuum gauges, current at the test date;
- **quality system**: how the centre controls procedures, records and nonconformances, and how it reports an anomaly in its own equipment;
- **cleanliness and ESD**: whether the vibration and chamber areas meet the project's cleanliness class or need a local tent, and whether ESD controls are in place;
- **safety**: the centre's rules for lithium-ion batteries, iodine and high-voltage equipment, and RF emission, which must be agreed before the spacecraft arrives;
- **availability**: dates, the centre's policy on slips (which side pays when the centre's facility fails), and whether nights and weekends are staffed;
- **logistics**: distance and transport, which add handling risk and two transport legs per facility to the schedule (Chapter 6).

Whether this book should name real facilities is an open question for the author (PLAN.md Q7); the chapter keeps the facilities generic (V1-X14).

---

## 4.4 People and roles in a test

A test is run by a small team with defined roles. The roles below follow common practice in agency and industry test centres, adapted for a university team; ECSS-Q-ST-20-07 sets the corresponding obligations for the test centre and the customer [ECSS-Q-ST-20-07].

**Table 4.2** — Roles in an EOSAT-1 test.

| Role | Responsibility | Typical holder on a small team |
|---|---|---|
| Test director | Owns the test: approves the procedure, chairs the TRR and the post-test review, decides to stop or continue after an anomaly | Systems engineer or AIT lead |
| Test conductor | Runs the procedure step by step, gives the instructions, keeps the as-run log, calls holds | AIT engineer |
| Test operators | Operate the spacecraft through the EGSE and the facility's equipment | Subsystem engineers; facility staff for the shaker or chamber |
| Quality assurance | Witnesses mandatory inspection points, checks the configuration against the procedure, records deviations and raises nonconformances; independent of the test team | Quality lead, or a faculty member outside the team |
| Customer or provider witness | Witnesses the test on behalf of the customer or launch provider where the contract asks for it | External |
| Safety officer | Holds authority to stop the test for a hazard to people or the article | Facility safety officer, plus a named team member |
| Facility engineer | Operates and is responsible for the facility, its control system and its own abort limits | Test centre staff |

The test conductor speaks for the test and the quality representative speaks for the evidence; the two roles are held by different people. A procedure step that the quality representative did not witness, where the procedure requires a witness, has to be repeated or its absence recorded as a deviation.

Long tests need shifts. The EOSAT-1 thermal-vacuum campaign runs continuously for 143 h (Chapter 10), which is 18 eight-hour shifts once the part shift at the end is counted. With at least two people on each shift, a conductor and an operator, the campaign needs 36 person-shifts; a team of six works 6.0 shifts each over six days. Shift handovers follow a written checklist (spacecraft state, chamber state, open anomalies, next steps), and the critical steps (transitions, the functional tests at the plateaus, anything involving the battery) are scheduled in shifts where the test director and quality are present. O1 describes the same discipline for operations shifts and voice loops [O1 Ch. 5]; AIT is often where a team first practises it.

---

## 4.5 Scheduling the campaign

### 4.5.1 Durations and dependencies

**Worked example 4.2 — The EOSAT-1 AIT campaign schedule.**

*Purpose.* Compute the duration of the EOSAT-1 AIT campaign from unit delivery to shipment, find the critical path, and test the schedule against a facility slip.

*Inputs.* Twenty-one activities with durations in working days and their predecessors (Table 4.3). The durations are planning assumptions for a small, experienced team, stated so that a reader can change them; the thermal-vacuum activity is the 143 h chamber time of Chapter 10 (5.9 days of continuous operation, set-up included) plus break-down, taken as 7 working days. The campaign starts when the flight units are delivered and the FlatSat units are available.

**Table 4.3** — EOSAT-1 AIT activities, durations (working days), predecessors, and results of the critical-path calculation: early start (ES), early finish (EF) and total float (TF).

| ID | Activity | Days | Predecessors | ES | EF | TF |
|---|---|---|---|---|---|---|
| A01 | Receive units, incoming inspection | 5 | — | 0 | 5 | 11 |
| A02 | FlatSat integration, EGSE validation | 15 | — | 0 | 15 | 0 |
| A03 | Flight software load, procedure validation on FlatSat and simulator | 10 | A02 | 15 | 25 | 0 |
| A04 | Structure and harness assembly, harness checks | 5 | A01 | 5 | 10 | 11 |
| A05 | Power core: battery, EPS/PDU, OBC; safe-to-mate | 4 | A04 | 10 | 14 | 11 |
| A06 | Avionics and RF: radios, AOCS units | 6 | A05, A03 | 25 | 31 | 0 |
| A07 | Payload and propulsion module | 5 | A06 | 31 | 36 | 0 |
| A08 | Closure, wings stowed, initial CPT | 5 | A07 | 36 | 41 | 0 |
| A09 | Initial deployment tests and re-stow | 3 | A08 | 41 | 44 | 0 |
| A10 | Mass properties and magnetic dipole | 3 | A09 | 44 | 47 | 0 |
| A11 | Transport to vibration facility | 2 | A10 | 47 | 49 | 0 |
| A12 | Random vibration, signature sweeps, three axes | 5 | A11 | 49 | 54 | 0 |
| A13 | Post-vibration inspection and reduced functional test | 3 | A12 | 54 | 57 | 0 |
| A14 | Transport to TVAC facility | 2 | A13 | 57 | 59 | 0 |
| A15 | Bake-out, thermal balance, four TVAC cycles | 7 | A14 | 59 | 66 | 0 |
| A16 | Post-TVAC CPT | 3 | A15 | 66 | 69 | 0 |
| A17 | RF self-compatibility and RF compatibility | 4 | A16 | 69 | 73 | 0 |
| A18 | Final deployment test, burn-wire refurbishment | 3 | A16 | 69 | 72 | 6 |
| A19 | System validation test with the operations team | 5 | A17, A03 | 73 | 78 | 0 |
| A20 | Final CPT, inhibit check, final mass | 3 | A18, A19 | 78 | 81 | 0 |
| A21 | Pre-shipment review, packing | 4 | A20 | 81 | 85 | 0 |

*[Source: durations are stated planning assumptions; TVAC from Chapter 3; analysis/ch04_ait_schedule.py]*

Activity A01 is more than unpacking. Chapter 8 §8.1.3 lists what incoming acceptance of a bought unit checks, from the option sheet as built to the grounding measurement that sets the unit's isolation criterion, and §8.1.4 adds the battery.

*Method.* The critical-path method (CPM). The forward pass sets each activity's early start to the latest early finish of its predecessors, $ES_j = \max_{i \to j} EF_i$, with $EF_j = ES_j + d_j$; the project duration $T$ is the largest early finish. The backward pass sets each activity's late finish to the earliest late start of its successors, $LF_i = \min_{i \to j} LS_j$ (with $LF = T$ for the last activities), and $LS_i = LF_i - d_i$. The total float is $TF_i = LS_i - ES_i$, the time an activity can slip without delaying the end. Activities with zero float form the critical path.

### 4.5.2 Critical path and float

*Result.* The campaign takes **85 working days, 17.0 weeks**. The critical path is

A02 → A03 → A06 → A07 → A08 → A09 → A10 → A11 → A12 → A13 → A14 → A15 → A16 → A17 → A19 → A20 → A21.

Figure 4.3 shows the schedule as a Gantt chart.

![Figure 4.3](figures/out/fig_v1_04_3_gantt.png)

**Figure 4.3** — EOSAT-1 AIT schedule. Critical activities (zero total float) in orange; hatched bars show the float of the others.

*[Source: analysis/ch04_ait_schedule.py; figures/scripts/fig_v1_04_3_gantt.py]*

Three features of the result deserve attention.

**The critical path starts in the laboratory.** The FlatSat integration and EGSE validation (15 days) followed by the flight-software load and procedure validation (10 days) take 25 days before the avionics can be integrated into the flight structure. The structural and power-core assembly beside them (A01, A04, A05) takes 14 days and has 11 days of float. The hardware waits for the software and the test equipment. A team that starts the FlatSat when the flight units arrive has already lost the float it will want later; the FlatSat work should start months earlier, during Phase C, and in a real schedule it would be off this chart entirely. The calculation makes the case for it with numbers.

**The environmental chain is rigid.** From transport to the vibration facility (A11) to the post-TVAC CPT (A16), six activities take 22 working days, 26 % of the campaign, all with zero float. Two of them are transport legs, which a team with in-house facilities would not need.

**Only one late activity has float.** The final deployment test (A18) has 6 days of float, because it runs in parallel with the RF tests and the system validation test.

*Checks.* (1) Every activity with zero total float lies on a connected chain from the first activity to the last, and the forward and backward passes give the same project duration. (2) An independent route, the enumeration of every path through the network and the selection of the longest, gives 85 days along the same seventeen activities. (3) The facility days add up: 57 working days in the cleanroom, 25 in the laboratory, 5 on the shaker, 7 in the chamber, 4 in the RF room and 4 in transport.

### 4.5.3 Margin in the schedule

The schedule above has no margin. Every activity takes its planned time, nothing fails, and no facility slips. A real plan carries schedule margin, held by the project as a single reserve, and placed where the risk is: in front of the environmental chain, which cannot absorb a slip, and before the shipment date, which is fixed by the launch. With 20 % margin the campaign is 102 working days, 20.4 weeks; with 25 %, 107 days, 21.4 weeks. The margin policy is the project's; the value here is a planning assumption.

The schedule can also be tested against specific risks. Suppose the thermal-vacuum chamber is not available until ten working days after the planned start of A15. Adding the constraint and rerunning the calculation moves the end of the campaign by the full **10 days, to 95**, because A15 is on the critical path with no float. The team can recover part of the slip by re-planning work into the wait. Moving the RF self-compatibility and RF compatibility tests and the main run of the system validation test to before the thermal-vacuum test, and keeping a two-day abbreviated system validation run after it to show that nothing changed, brings the end back to **89 days, 4 days later than planned**. The re-plan has a cost, which the TRR for the RF tests must accept: the RF and operations evidence is gathered before one of the environmental tests, so the post-TVAC CPT and the short system validation run carry the burden of showing that the thermal-vacuum test did not change the RF performance. Problem 3 asks for the full analysis.

A schedule calculated this way is a model, and like the thermal model of Chapter 3 its value depends on its inputs. The durations in Table 4.3 should be replaced by the team's own estimates, ideally from the record of its previous campaign, and the calculation rerun whenever an activity's estimate changes. The script that does it, `analysis/ch04_ait_schedule.py`, is the prototype of the optional planning tool proposed in TOOLS.md (B3).

---

## Summary

| Topic | Key points |
|---|---|
| Integration strategy | Bottom-up in hardware, partly top-down in software and EGSE; power first, riskiest interfaces early, inaccessible before accessible, deployables and hazards last; verify each interface as it is closed |
| EOSAT-1 tree | Five stages: structure and harness, power core, avionics and RF, payload and propulsion, closure |
| Test sequence | Functional tests bracket every environmental test; deployment and mass properties before vibration; vibration before thermal vacuum so thermal cycling screens vibration-induced defects; RF and system validation tests on the final configuration; final deployment test and inhibit check last |
| Facilities | ISO 8 cleanroom with ESD control; shaker by force, stroke, velocity and frequency; TVAC by vacuum, shroud and baseplate range, ramp rate, channels and continuous running; shielded or anechoic RF room; magnetically quiet site; test centre to ECSS-Q-ST-20-07 |
| Shaker sizing | 25 kg moving mass at 8.19 grms: 2.01 kN rms, 6.02 kN at 3σ (random governs force); sine at 5 Hz needs 37.3 mm peak to peak, so a 25.4 mm stroke is displacement-limited below 6.06 Hz |
| Roles | Test director, test conductor, operators, independent quality, witnesses, safety officer, facility engineer; TVAC needs 18 eight-hour shifts |
| Schedule | 85 working days (17.0 weeks); critical path through FlatSat and software, then the rigid environmental chain (22 days, all critical); 20 % margin gives 102 days; a 10-day TVAC slip costs 10 days, 4 after re-planning |

---

## Problems

1. **Reordering a sequence.** A team proposes this sequence for its 3U: thermal vacuum, initial CPT, random vibration, deployment test, mass properties, final CPT, shipping. Reorder it, and justify each move by the failure mode it exposes or the evidence it protects.

2. **Shaker for a 12U.** Size a shaker for a 24 kg 12U CubeSat in a 9 kg dispenser, with 6 kg of fixture and head expander, at the EOSAT-1 protoflight random level. Give the rms and 3σ random force and compare them with the sine force at 1.875 g.

3. **TVAC slip.** The thermal-vacuum chamber slips two weeks (10 working days). Recompute the critical path, confirm the 95-day result, and analyse the recovery plan of §4.5.3: which evidence becomes weaker, what the post-TVAC CPT must now show, and which review accepts the change.

4. **Role cards.** Write the role card (one paragraph and a checklist of at most eight lines) for the test conductor and for the quality witness of the EOSAT-1 random vibration test.

5. **Facility request.** List the capabilities, with numbers, that you would request from an external test centre for the EOSAT-1 vibration and thermal-vacuum tests. Use Chapter 3 and §4.3.

6. **External campaign cost.** An external centre charges 6 000 CAD per day for the shaker, 8 000 CAD per day for the chamber and 3 000 CAD per day for the RF room, and the team of four travels for 14 days at 900 CAD per person per day. Compute the cost of the external campaign (5 shaker days, 7 chamber days, 4 RF days) and discuss what an in-house campaign would need to cost less, listing the costs you would have to estimate.

7. **Float.** Using Table 4.3, explain why activities A01, A04 and A05 have 11 days of float, and compute the float of A05 if the FlatSat work (A02) took 10 days instead of 15.

8. **Shifts.** The TVAC campaign is extended to six cycles. Using the cycle duration of Chapter 10 (21.7 h) and its 56 h of fixed allowances, compute the new chamber time and the number of eight-hour shifts, and the person-shifts at two people per shift.

### Answers to numerical problems

2. Moving mass 39 kg: 3.13 kN rms and 9.40 kN at 3σ; sine 0.72 kN peak. Random governs.
3. 95 working days (+10); with the re-plan, 89 days (+4).
6. Facilities 98 000 CAD; travel 50 400 CAD; total 148 400 CAD.
7. With A02 at 10 days, A03 ends at day 20 and A06 starts at day 20; A05 ends at day 14 and its float is 20 − 14 = 6 days.
8. Six cycles: 6 × 21.7 + 56 = 186.1 h; 24 eight-hour shifts; 48 person-shifts.

**Answer outlines for the discussion problems.**

1. Initial CPT first (baseline, and proof the spacecraft works before stress); mass properties early, because the launch provider needs them and vibration will not change them; deployment test (ambient) before environmental tests, to prove the mechanism; random vibration before thermal vacuum, so that thermal vacuum, with its functional tests at the plateaus, finds the workmanship defects vibration has started; a deployment test and final CPT after both environments; then shipping. Moving thermal vacuum after vibration exposes cracked joints, loosened connectors and harness damage that only show when cold; repeating the deployment test after the environments protects the evidence that the mechanism still works.
4. Test conductor: owns the procedure and the go/no-go at each step, controls who speaks to the facility operator, stops the test on any abort criterion; checklist: TRR actions closed, procedure version and configuration recorded, instrumentation and abort lines checked at low level, inhibits verified, run-up approved, each axis signed, post-test signature compared, anomalies logged. Quality witness: independent of the test team; checklist: calibration certificates, as-run deviations signed, configuration of the article against the as-built list, witness of the critical steps, NCRs raised for any anomaly, sign-off of the as-run record.
5. Vibration: electrodynamic shaker rated for at least 2.0 kN rms random (6.0 kN 3σ) with a 25 kg moving mass (the sine needs only 0.46 kN), stroke at least 25.4 mm p-p (37.3 mm for the full 5 Hz sine), slip table, control to 2000 Hz with notching and at least 8 response channels, abort at ±6 dB. Thermal vacuum: shroud and baseplate reaching beyond −45 °C and +50 °C, two controllable zones (Chapter 10), 1 °C/min ramp, ≤ 1 × 10⁻⁵ hPa, at least 30 thermocouple channels, TQCM, continuous operation for 143 h, ISO class 8 or better for access, EGSE space beside the chamber.


---

## References

- [D1] Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), Chapter 14.
- [ECSS-E-ST-10-03] ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022.
- [ECSS-E-ST-10-24] ECSS, *Space engineering — Interface management*, ECSS-E-ST-10-24C Rev.1, 15 November 2024.
- [ECSS-Q-ST-20-07] ECSS, *Space product assurance — Quality and safety assurance for space test centres*, ECSS-Q-ST-20-07C, 1 October 2014. https://ecss.nl/standard/ecss-q-st-20-07c-quality-and-safety-assurance-for-space-test-centres-1-october-2014/
- [GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021, Appendix B.
- [GSFC-STD-1000] NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev. I, 19 August 2025.
- [MIL-STD-461G] US DoD, *Requirements for the Control of Electromagnetic Interference Characteristics of Subsystems and Equipment*, MIL-STD-461G, 11 December 2015.
- [NASA-CUBESAT101] NASA CubeSat Launch Initiative, *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, October 2017.
- [NASA-SST-GUIDE] NASA Small Spacecraft Technology Program, *Guidebook for Technology Development Projects*, 5 August 2021.
- [O1] Newland, F., *Spacecraft Mission Operations*, open textbook (CC BY 4.0), Chapter 5.
- [SPX-RPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026.
- EOSAT-1 configuration: `sim/configs/eosat1/`. Analysis: `analysis/ch04_shaker_sizing.py`, `analysis/ch04_ait_schedule.py`; numbers in `analysis/NUMBERS_ch04.md`.
