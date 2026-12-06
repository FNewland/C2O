# Chapter 1 — AIT in the Life Cycle

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapters 13 (equipment and bill of materials), 14 (verification and validation) and 16 (cost and reviews); ECSS-E-ST-10C Rev.1 (system engineering general requirements); ECSS-M-ST-10C Rev.1 §4.4 (project phases and reviews); NASA Systems Engineering Handbook, §3.7 (Phase D). Chapter 12 of *Spacecraft Mission Operations* (O1) describes the same reviews from the operations side.

A spacecraft that has passed its critical design review exists as drawings, analyses, purchase orders and a few engineering units on a bench. A spacecraft that can be handed to a launch provider is a single physical object, in a known configuration, with a file of evidence showing that it meets its requirements and will survive the trip to orbit. Assembly, integration and test (AIT) is the work that turns the first into the second. This chapter places AIT in the project life cycle, defines the words the rest of the book depends on, sets out the reviews that open and close the phase, and introduces EOSAT-1 as the spacecraft whose AIT campaign the book follows. Its worked example reads the EOSAT-1 configuration as an AIT team would on the first day: as an inventory of hardware to be received, inspected, weighed and put together.

## Learning objectives

By the end of this chapter, you will be able to:

1. Place AIT in ECSS Phase D and NASA Phase D and on the right-hand side of the V-model, and name the reviews that open and close it (CDR, TRR, QR, AR, ORR, FRR, LRR)
2. State the outputs that AIT owes to the launch provider (compliance data, inhibit verification, safety data) and to operations (validated database and procedures, baselines, as-built configuration)
3. Distinguish assembly, integration, verification, testing and validation, using the ECSS definitions
4. Estimate the share of a small mission's AIT schedule taken by environmental testing, and explain why compressing AIT moves risk into the launch and early orbit phase (LEOP)
5. Build an AIT inventory from a spacecraft configuration and use its mass roll-up to find accounting gaps before the hardware arrives

---

## 1.1 From a qualified design to a flight-ready spacecraft

### 1.1.1 What CDR hands over: the product baseline

The critical design review (CDR) closes ECSS Phase C and NASA Phase C. Its decision is that the design is complete and mature enough to be built, and its main output is the product baseline: the controlled set of drawings, specifications, interface control documents (ICDs), parts and materials lists and software designs from which the flight hardware is manufactured or bought [ECSS-M-ST-10]. For a small spacecraft most units are bought, so the product baseline is mostly a list of part numbers, supplier datasheets and ICDs, plus the project's own drawings for the structure, harness, brackets and any unit it builds itself.

Three items in the CDR data package matter more to the AIT team than to anyone else.

**The verification plan and the verification control document.** By CDR every requirement should have a verification method, a level and a stage (Chapter 2). A requirement whose method is still "to be decided" at CDR is a requirement that nobody has planned to test, and the AIT team will meet it, unplanned, in the middle of the campaign.

**The model philosophy.** The decision about which physical models are built (engineering model, qualification model, protoflight model, flight model) fixes how many campaigns are run and at which levels (Chapter 3). A team that discovers after CDR that it has no engineering model to load its flight software onto will load it onto the flight unit, with the risks that implies.

**The interface control documents.** Every interface the AIT team closes, mechanical, electrical, data, thermal or RF, is verified against its ICD at the moment it is closed [ECSS-E-ST-10-24]. An ICD that is still open at CDR becomes a negotiation at the integration bench.

*[Source: ECSS-M-ST-10C Rev.1 §4.4; ECSS-E-ST-10-24]*

### 1.1.2 What AIT must produce

AIT has a physical output and a documentary one. The physical output is the flight spacecraft, integrated, tested, in its launch configuration, with its battery charged to the agreed state, its inhibits in place and its remove-before-flight items removed at the right moment. The documentary output is the evidence, and on most projects it is the harder of the two to finish.

The evidence divides by who receives it. The launch provider and the dispenser provider need proof that the spacecraft is safe to fly beside other payloads and that it will not damage the launcher or the dispenser. For a CubeSat on a rideshare that means test reports showing the spacecraft passed the provider's vibration levels; a mass-properties report (mass and centre of gravity against the dispenser limits); verification that the deployment switches and remove-before-flight pin remove power and that the inhibits on deployables and transmitters work as specified; the materials list with outgassing data; the battery data the provider's safety process asks for; and the waivers for anything that does not comply [CDS-14.1; LSP-317; SPX-RPUG]. The project's own management and its customer, if it has one, need the closed verification control document, the nonconformance records and the review minutes that let them accept the spacecraft.

### 1.1.3 What operations receives

Operations receives a spacecraft it did not build and must fly from the first pass. O1 describes what the operations team needs before launch: a mission database (telemetry, telecommands, limits, calibrations) and procedures validated against the real spacecraft, a team trained on them, and a ground segment shown to work end to end [O1 Ch. 12, Table 12.4]. AIT is the only phase in which those products can be validated against flight hardware. Four items cross from AIT to operations:

- **the validated database and procedures**, which should be the same files used as the test database and the test procedures during AIT (Chapter 7);
- **the as-built configuration**: software versions, unit serial numbers, calibration tables, any deviations or waivers that change how the spacecraft behaves;
- **test baselines**: the currents, temperatures, wheel friction torques, link levels and timings measured on the ground, which become the reference for commissioning in orbit (O1 Ch. 15);
- **the list of what was not tested**, with the reason and the first in-orbit opportunity to check each item.

The last item is often missing. It is short to write and it changes how an operations team reads its first telemetry.

---

## 1.2 Words that matter: assembly, integration, verification, validation, testing

The words below are used loosely in conversation and precisely in standards. This book uses them in their ECSS sense, paraphrased here, with NASA equivalents where they differ.

**Assembly** is the mechanical putting-together of parts into an item: fastening a unit to a deck, routing and tying a harness, mounting a panel. It produces a physical configuration and is checked mainly by inspection (torque records, workmanship, cleanliness).

**Integration** is the joining of items into a higher-level item so that they work together: mating connectors, powering a unit from the bus, establishing a data link between the on-board computer and a radio. It is checked by functional measurement at each interface as the interface is closed.

**Verification** is the process that shows, with objective evidence, that the product meets its specified requirements. ECSS-E-ST-10-02 recognises four methods, test, analysis, review of design and inspection, and treats demonstration as a form of test; NASA lists demonstration as a fifth method [ECSS-E-ST-10-02; NASA-SEH]. Verification is performed at several levels (equipment, subsystem, element, system) and in several stages (qualification, acceptance, pre-launch, in-orbit).

**Testing** is the verification method that applies a controlled stimulus or environment and measures the response. It is one of the four methods, and the most expensive. Environmental tests (vibration, thermal vacuum, electromagnetic compatibility) and functional tests (switching on a unit and checking that it responds) are both tests.

**Validation** is the process that shows the product meets the need it was built for, under the conditions in which it will be used. The classic formulation is that verification asks whether the product was built right and validation whether the right product was built. For a spacecraft, validation includes showing that the operations team can fly it with its own procedures, which is why the system validation test of Chapter 13, run by the operations team on the flight spacecraft, belongs in AIT [ECSS-E-ST-70].

**Qualification** and **acceptance** are verification stages. Qualification shows that the *design* meets its requirements with margin, usually by testing a dedicated model at levels above those expected in flight. Acceptance shows that a particular *flight unit* is free of workmanship defects and matches the qualified design, by testing it at flight levels. Protoflight testing combines the two on the flight unit, at qualification levels for acceptance durations (Chapter 3).

*[Source: ECSS-E-ST-10-02C Rev.1 §3 and §5; ECSS-E-ST-10; NASA SEH §5.3–5.4]*

Table 1.1 applies the words to activities from an integration log, so that the distinctions can be seen on real tasks.

**Table 1.1** — Activities from an EOSAT-1 integration day, classified.

| Activity | Class | Why |
|---|---|---|
| Fasten the battery bracket to the lower deck with four M3 screws at the specified torque | Assembly | Mechanical; checked by torque record and inspection |
| Mate the battery connector after a pin-by-pin safe-to-mate check | Integration | Joins two items electrically; checked at the interface |
| Measure isolation between the battery negative and the structure | Verification (inspection by measurement) | Shows a requirement on grounding is met |
| Weigh the spacecraft and compare with the 12.378 kg allocation | Verification (inspection) | Physical property of the as-built item |
| Command the S-band transmitter on and measure output power into a load | Verification (test) | Controlled stimulus, measured response |
| Fly LEOP cards LEOP-001 to LEOP-007 on the flight spacecraft with the operations team | Validation | Shows the spacecraft can be flown as intended, by its operators |
| Random vibration at protoflight level | Verification (test), qualification and acceptance stages combined | Environment applied, damage looked for |

---

## 1.3 Phase D in ECSS and NASA

ECSS divides a space project into Phases 0, A, B, C, D, E and F. Phase D, *qualification and production*, starts after the CDR and ends with the acceptance of the flight article and the readiness of the operations; Phase E, *utilisation*, contains the launch campaign, the launch and the in-orbit operations [ECSS-M-ST-10]. NASA's life cycle uses the same letters with slightly different boundaries: its Phase D, *system assembly, integration and test, launch and checkout*, includes the launch and the early checkout in orbit [NASA-SEH]. The difference matters only when a document written for one system is read by a team working in the other. This book uses the ECSS boundaries and gives the NASA name once where it differs.

On the V-model (Figure 1.1), the left side descends from mission requirements through system and subsystem design to unit design and procurement; the right side climbs back up through unit integration, system integration, environmental testing and system validation to the hand-over. Each level on the right is verified against the matching level on the left. AIT is the right-hand side above the bottom of the V. The planning of that side, the subject of Chapters 1 to 3, has to be done while the left side is still being designed, because the verification method chosen for a requirement can change the design: a requirement that can only be verified by a test the project cannot afford needs a different design or a different requirement.

![Figure 1.1](figures/out/fig_v1_01_1_vmodel.png)

**Figure 1.1** — The V-model with the AIT half shaded and the chapters of this book placed on it. Dashed arrows join each design level to the verification that answers it; review names sit at the transitions.

*[Source: drawn for this book from ECSS-E-ST-10C Rev.1 and NASA SEH §2.1]*

### 1.3.1 The review chain QR, AR, ORR, FRR, LRR

Five formal reviews and several working reviews punctuate Phase D for a small mission (Figure 1.2, Table 1.2).

**Test readiness reviews (TRR)** precede each major test. They are working reviews, often led by the project's quality function with the test facility, and they confirm that the article is in the stated configuration, the procedure is approved, the facility is certified, the test team knows its roles and the abort criteria are written. NASA uses the TRR name; ECSS describes the same check as part of the test process and of the test centre's obligations [ECSS-Q-ST-20-07]. Some projects also hold a manufacturing or integration inspection point before the first environmental test.

**The qualification review (QR)** confirms that the qualification programme is complete and that the design meets its requirements with margin. The **acceptance review (AR)** confirms that the flight article is free of workmanship errors, matches the qualified design and is ready for delivery; it releases the end-item data package. On a protoflight programme, where one article carries both the qualification and the acceptance evidence, the two reviews are often held together [ECSS-M-ST-10].

**The operational readiness review (ORR)** at the end of Phase D confirms that the ground segment and the operations team are ready, with procedures validated against the flight system [ECSS-M-ST-10; O1 §12.3.2]. **The flight readiness review (FRR)** and **launch readiness review (LRR)** follow in the launch campaign; for a rideshare CubeSat they are partly the launch provider's and partly the project's own, and the project's contribution is the status of its spacecraft and its operations team.

**Table 1.2** — Reviews of Phase D and the launch campaign, with the evidence AIT brings to each. NASA equivalents in brackets where the name differs.

| Review | When | Question | Evidence AIT brings |
|---|---|---|---|
| CDR | End of Phase C | Is the design ready to build and verify? | Verification plan, VCD with methods, AIT plan, model philosophy |
| TRR (each major test) | Before vibration, TVAC, EMC, end-to-end tests | Is everything ready to run this test safely and validly? | Test specification and procedure, as-built configuration, facility certificates, NCR status |
| QR | After the qualification tests | Does the design meet its requirements with margin? | Qualification test reports, analyses, VCD status |
| AR [system acceptance review] | Before delivery | Is this flight article fit to deliver? | Acceptance test reports, end-item data package, open NCRs and waivers |
| ORR | End of Phase D | Is the operations team ready to fly this spacecraft? | Validated database and procedures, system validation test report, list of what was not tested |
| FRR / LRR | Launch campaign | May the spacecraft fly? May the launch proceed? | Launch-site checks, final configuration, inhibit status |

*[Source: ECSS-M-ST-10C Rev.1 §4.4; NASA SEH §3.7; O1 Table 12.3]*

![Figure 1.2](figures/out/fig_v1_01_2_reviews.png)

**Figure 1.2** — The review chain from CDR to launch placed on the EOSAT-1 AIT schedule of Chapter 4, with the main documents each review needs. The 85-working-day campaign is shaded; the ORR and FRR/LRR positions after it are indicative.

*[Source: review content from ECSS-M-ST-10C Rev.1 and O1 Table 12.3; dates from analysis/ch04_ait_schedule.py]*

### 1.3.2 Who decides: customer, launch provider, project

Three parties hold decisions during AIT, and confusing them causes delays.

The **project** decides how it verifies its own requirements: which methods, which models, which levels where no one else imposes them. It owns the verification control document and runs the nonconformance board.

The **launch provider and the dispenser provider** decide what is needed to fly on their vehicle. Their requirements are not negotiable by the project alone. They set the minimum test levels, the inhibit scheme, the mass and centre-of-gravity limits, the cleanliness of the processing facility and the documents due at each milestone, and they grant or refuse waivers. A CubeSat team that discovers a non-compliance (EOSAT-1 has two, §1.4) should raise it with the provider early, because the provider's answer may change the AIT flow.

The **customer**, where there is one (a funding agency, a commercial client, a university programme), decides whether to accept the spacecraft. For a university mission the customer and the project are often the same people, which makes it all the more important to keep the acceptance decision separate from the people who did the work. O1 makes the same point about reviews for small teams: bring in one person who did not produce the evidence [O1 §12.3.5].

National regulators hold a fourth set of decisions (radio licence, export control) that arrive during AIT: a transmitter may not radiate outside a shielded room until it is licensed. L1, *Space Law, Licensing and Export*, treats them.

---

## 1.4 EOSAT-1 meets AIT

### 1.4.1 The flight example in one page

EOSAT-1 is the 6U Earth-observation CubeSat used throughout this series. It flies a four-band ocean-colour imager (443, 560, 665 and 865 nm) in a sun-synchronous orbit at 513 km mean altitude and 97.39° inclination, with a local time of the ascending node near 10:00 [O1 Table 2.1]. Its dry mass is 12.0 kg and it carries 0.378 kg of solid iodine for an NPT30-I2-class gridded-ion thruster, for 12.378 kg at the beginning of life. Power comes from 0.438 m² of triple-junction cells on five body faces and two deployable wings on a single-axis drive, with a 100 Wh lithium-ion battery on an unregulated 28.8 V nominal bus. Attitude is controlled by four reaction wheels and three magnetorquers, with two star trackers, gyros, a magnetometer, six coarse Sun sensors and a GPS receiver. The on-board computer and the S-band transponder are cold-redundant pairs; a separate UHF beacon transmits a short health report at 437.5 MHz. The S-band link runs at 2025.0 MHz up (4 kbit/s) and 2200.0 MHz down (1, 16 or 128 kbit/s). A 30-minute separation timer holds everything off after deployment from the dispenser.

*[Source: sim/configs/eosat1/mission.yaml, subsystems/eps.yaml, ttc.yaml, aocs.yaml, prop.yaml, simulation.yaml phases.separation_timer_s; analysis/ch01_equipment_inventory.py]*

The series baseline fixes the decisions that the configuration leaves open and that several volumes share [EOSAT1-BASELINE]. Those that shape AIT are a three-year design life, a SpaceX Transporter-class rideshare in an EXOpod Nova 6UXL dispenser slot as the reference launch, a protoflight model with an engineering model for the avionics (no separate qualification model), a protoflight random vibration level of 8.19 grms derived in Chapter 3, and quasi-static design loads of 10 g axial and 17 g lateral. V2, *Launch Interfaces and Procurement*, owns the launch choice; if it changes, the test levels of Chapter 3 are recomputed with the new provider's environment.

Figure 1.3 shows the spacecraft stowed, as the AIT team sees it for most of the campaign, with the external items whose positions the configuration defines.

![Figure 1.3](figures/out/fig_v1_01_3_eosat1_units.png)

**Figure 1.3** — EOSAT-1 in its stowed launch configuration, viewed along body X and body Y, with the star trackers, antennas, imager aperture and thruster at the positions given in the geometry file. The internal stack order is not defined by the configuration; Chapter 4 sets the integration sequence.

*[Source: sim/configs/eosat1/geometry.yaml; figures/scripts/fig_v1_01_3_eosat1_units.py]*

### 1.4.2 The units on the bench: worked example

**Worked example 1.1 — The EOSAT-1 equipment list as an AIT inventory.**

*Purpose.* Before the first unit arrives, the AIT team needs a list of everything it will receive, with the supplier document that defines each item, the item's mass, its heritage category, its interfaces and the integration stage at which it first enters the spacecraft. The list drives incoming inspection, the integration sequence and the mass-properties prediction. Building it from the configuration also tests the configuration: a list that does not add up is a finding.

*Inputs.* The EOSAT-1 subsystem files: `eps.yaml` (battery, panels, wings, unit powers, power lines), `payload.yaml` (imager, cooler), `aocs.yaml` (wheels, magnetorquers, sensors, mass properties), `ttc.yaml` (radios), `prop.yaml` (dry mass, propellant, module), and the thermal network in `tcs.yaml`, which gives a mass or a heat capacity for each node. Heritage categories are those proposed in V1-X01 using the ECSS-E-ST-10-02 classes, extended in this chapter to the units V1-X01 does not list `[EXTENSION V1-X17]`.

*Method.* One row per procured or built item; mass from the thermal-network node that represents it, or from the comment that the node's heat capacity is built from; heritage category by the ECSS rule (§3.1.4 gives the definitions); first integration stage from the integration tree of Chapter 4. Then roll up the dry mass by two independent routes and compare.

*Result.* Table 1.3 is the inventory.

**Table 1.3** — EOSAT-1 AIT inventory. Mass is the value the configuration carries for the item; "—" means the configuration gives no separate mass. Heritage category per ECSS-E-ST-10-02 (V1-X01, V1-X17).

| Item | Reference document | Config source | Mass (kg) | Cat. | First stage |
|---|---|---|---|---|---|
| Primary structure, rails, decks, brackets, harness | Commercial 6U frame (assumed) | `tcs.yaml` structure | 3.20 | B | S0 structure and harness |
| Body panels (six faces, cells on five) | Project build on commercial cells | `eps.yaml` solar_panels | 1.49 | B | S4 closure |
| Solar wings, two double-deployable, with hold-down and release | EnduroSat 6U Deployable Solar Array | `eps.yaml` wing_* | 2.14 | B | S4 closure |
| Battery pack, 100 Wh 8S1P, with bracket | GomSpace NanoPower BPX datasheet | `eps.yaml` battery | 0.60 | B | S1 power core |
| On-board computer pair and power distribution electronics | Project software on commercial boards | `obdh.yaml`, `eps.yaml` | 0.35 | C | S1 power core |
| S-band transceiver and two patch antennas | EnduroSat S-band transceiver | `ttc.yaml` | 0.30 | B | S2 avionics and RF |
| UHF beacon and tape-spring dipole | Commercial UHF beacon (assumed) | `ttc.yaml` beacon | — | B | S2 avionics and RF |
| Imager (TriScape100 envelope, custom optics) | Simera Sense TriScape100 datasheet | `payload.yaml` | 1.10 | C | S3 payload and propulsion |
| Focal-plane cooler | Miniature cooler class | `payload.yaml` | — | C | S3 payload and propulsion |
| AOCS suite: four wheels, three rods, two star trackers, gyros, magnetometer, six Sun sensors, GPS | RW-0.03 class wheels; NCTR-M016 class rods | `aocs.yaml` | 0.90 | B | S2 avionics and RF |
| Iodine gridded-ion thruster (dry) | ThrustMe NPT30-I2-1U class | `prop.yaml` | 0.82 | B | S3 payload and propulsion |
| **Sum of listed masses** | | | **10.90** | | |

*[Source: sim/configs/eosat1/subsystems/*.yaml; analysis/ch01_equipment_inventory.py; heritage categories V1-X01 and EXTENSIONS_ch01 V1-X17]*

The roll-up by the two routes gives:

- route A, the inventory: the nine `mass_kg` nodes of the thermal network sum to 9.48 kg; adding the battery (0.5 kg pack plus 0.1 kg bracket) and the dry iodine thruster (0.82 kg), which the network stores as heat capacities, gives **10.90 kg**;
- route B, the declared budget: `prop.yaml` and `aocs.yaml` both give a dry mass of **12.0 kg**.

The difference is **1.10 kg, 9.2 % of the dry mass**, which no line of the inventory accounts for. Both thermal nodes of the thruster (the body at 600 J/K and the iodine reservoir at 200 J/K) sit inside its 0.82 kg, so route A needs no further estimate. The gap was 0.77 kg while EOSAT-1 carried a 1.15 kg monopropellant module; the iodine unit is 0.33 kg lighter, and `prop.yaml` keeps the 12.0 kg dry allocation and books the saving as unallocated margin, so the gap grew by the same amount.

*Sanity checks.* Three checks support the result. First, the two routes are independent: route A comes from the thermal model, route B from the propulsion and attitude files, and they were written for different purposes. Second, the largest contributors are physically reasonable for a 6U: the structure and harness at 3.20 kg (26.7 % of dry mass), the two wings at 2.14 kg (17.8 %) and the body panels at 1.49 kg (12.4 %). Third, a closer look at one node shows where some of the gap may sit. The AOCS node is 0.90 kg, and `aocs.yaml` gives the RW-0.03 class wheel as about 185 g, so the four wheels alone are 0.74 kg, leaving 0.16 kg for three magnetorquer rods, two star trackers, the gyros, the magnetometer, six Sun sensors and the GPS receiver. That is low for so many units, and the as-weighed AOCS mass should be expected to exceed its node. Similarly, the transponder node (0.30 kg) and the computer node (0.35 kg) read as single units, while O1 describes both as cold-redundant pairs [O1 §2.1.2].

*What the result means for AIT.* The 1.10 kg is the AIT team's first finding, before any hardware has arrived. It is recorded as a design-review finding:

> **V1-DR-01 — Unallocated dry mass.** The EOSAT-1 configuration allocates 10.90 kg of its 12.0 kg dry mass to identified items; 1.10 kg (9.2 %) is unallocated. The likely holders are harness and fasteners beyond the structure node, the second units of the redundant pairs, the AOCS sensors and the UHF beacon, which has no mass entry. *Options:* (a) keep 12.0 kg and allocate the 1.10 kg item by item from datasheets before the mass-properties prediction is made (preferred); (b) carry 1.10 kg as an explicit "harness, fasteners and margin" line, accepting that the centre of gravity cannot then be predicted well; (c) re-baseline the dry mass after the incoming-inspection weighings. *Owner:* mass properties with S1. *Needed by:* the mass-properties test plan (Chapter 12).

The same roll-up sets the second mass case of the campaign. The wet mass of 12.378 kg is 0.378 kg (3.2 %) above the 12.00 kg the CubeSat Design Specification gives as the typical maximum for a 6U [CDS-14.1]. The series baseline treats this as an allocation case: the mass is within the reference 6UXL dispenser slot, and the dispenser provider must confirm it in writing [EOSAT1-BASELINE]. AIT carries the confirmation as an open item until it arrives.

The heritage tally of Table 1.3 also says something about the campaign. Eight of the eleven items, carrying 9.45 kg (87 %) of the listed mass, are category B: off-the-shelf units qualified by their suppliers to environments that differ from EOSAT-1's. The iodine thruster is among them; it flies unmodified, and its delta qualification is a firing-cycle life test, because EOSAT-1 needs about 848 starts against the 109 of the published ground qualification (S5, *Orbit Determination, Control and Propulsion*). Three items (1.45 kg, 13 %) are category C, each modified or integrated in a new way: the computer with project software, the imager with custom optics and the focal-plane cooler. No item is category A, so no unit escapes some delta qualification, and the protoflight campaign carries that load at system level (Chapter 3).

### 1.4.3 What was never tested on the simulator

EOSAT-1 has flown many times, on the open simulator in `sim/`. The operations team of O1 has rehearsed its LEOP and commissioning, the planner has scheduled thousands of passes and the fault-injection catalogue has exercised its fault protection. It is tempting to think that much of the spacecraft has therefore been verified. The simulator verifies the procedures, the database and the team; it verifies the spacecraft only as far as its models are correct, and several things that AIT must establish are outside any model the simulator runs.

- **Workmanship.** Solder joints, crimps, connector seating, fastener torque, harness chafing. These fail in vibration and thermal cycling and in no simulator.
- **Mechanical survival.** The simulator has no structural model. Random vibration, quasi-static loads and the first-mode frequency are S1's analysis and V1's test.
- **Deployments.** The wing deployment is a 30 s timer in the simulator (`wing_deploy_time_s`); the real hinge, burn wire and latch are tested in Chapter 12.
- **Thermal behaviour.** The thermal network is a 16-node model that has not been correlated with any test. Its temperatures are predictions; the thermal balance test of Chapter 10 is what makes them trustworthy.
- **RF hardware.** `smo-rfsim` models the channel, coding and modulation; it does not model the flight radio's spurious emissions, its receiver's susceptibility to the spacecraft's own noise, or the antenna pattern on the real structure.
- **Magnetic dipole and mass properties.** Both are configured numbers. The dipole of 0.0112 A·m² is an estimate; the measured value replaces it (Chapter 11).
- **Contamination and outgassing.** Not modelled.

The simulator's real contribution to AIT is different and large. Because it speaks the same packets and runs the same database and procedures as the flight spacecraft, it can serve as the software validation facility, run the test procedures before they touch flight hardware, and give the operations team practice on the products it will receive (Chapters 7 and 13).

---

## 1.5 Why AIT is where schedules slip

AIT is the last phase before a fixed launch date and the first in which all the hardware meets. Everything late upstream arrives in AIT, and every problem found in AIT has to be fixed inside it. The properties described in the next paragraphs make the work hard to schedule.

**The environmental tests are serial and share facilities.** The EOSAT-1 campaign of Chapter 4 runs vibration, then thermal vacuum, then the RF and end-to-end tests, each bracketed by functional tests, on one spacecraft. In the 85-working-day schedule of Chapter 4, the six activities from transport to the vibration facility through the post-TVAC functional test take 22 working days, 26 % of the campaign, and every one of them is on the critical path with zero float. A two-week slip in the availability of the thermal-vacuum chamber moves the end of the campaign by exactly two weeks unless the team re-plans other work into the wait (§4.5).

**Problems are found late and fixed slowly.** A defect found in a functional test after vibration leads to an anomaly investigation, a nonconformance board, a rework and a retest (Chapter 14). Each step involves people outside the test team. On a single protoflight spacecraft there is no spare to swap in while the first is repaired.

**The critical path often runs through software and support equipment.** In the EOSAT-1 schedule the activity that sets the start of avionics integration is the flight-software load and procedure validation on the FlatSat, which follows the FlatSat and EGSE build: 25 working days before the first radio can be integrated into the flight structure, against 14 days for the structural and power-core assembly running beside it. The hardware waits for the software, a pattern Chapter 4 examines.

When a project is late, AIT is the phase most often compressed, because it comes last and because its activities look like checks on work already done. Compressing AIT leaves the risk the tests were meant to retire in place and moves it to the launch and early orbit phase, where it is harder to diagnose and cannot be repaired. Three examples from EOSAT-1 show the mechanism.

- If the thermal balance test is dropped to save two days of chamber time, the thermal model stays uncorrelated, the predicted ranges keep their pre-test uncertainty (at least 10 K under ECSS-E-ST-31), and the operations team commissions a spacecraft whose temperature limits it cannot interpret with confidence.
- If the system validation test with the operations team is dropped, the procedures that fly LEOP are validated only against the simulator. Any difference between the simulator's model of the spacecraft and the real spacecraft, a telemetry calibration, a command that the flight software rejects, a timing, is found on the first pass in orbit.
- If the inhibit verification is reduced to a review of the schematics, the timing of the first transmission is shown only by analysis. EOSAT-1 already has a deviation here: its UHF beacon starts about 31 minutes after separation, before the 45 minutes the CubeSat Design Specification allows [O1 Ch. 14; V1-X16]. An inhibit test with a stopwatch and a receiver shows such a deviation directly, where a review of the schematics can pass over it.

The general rule for a small team follows from the schedule arithmetic. Protect the serial environmental chain with booked facilities and float in front of it, start the software and EGSE work before the hardware, and treat any proposal to drop a test as a decision to move a specific risk to orbit, recorded with its owner, so that the operations team knows it is coming.

---

## Summary

| Topic | Key points |
|---|---|
| Place in the life cycle | AIT is ECSS Phase D (NASA Phase D, which also includes launch and checkout), the right-hand side of the V above procurement; planned from CDR, closed by the AR and the ORR |
| Inputs from CDR | Product baseline, verification plan and VCD with methods, model philosophy, baselined ICDs |
| Outputs | The flight spacecraft and its evidence: compliance data, mass properties, inhibit verification and safety data for the launch provider; validated database and procedures, as-built configuration, test baselines and the list of what was not tested for operations |
| Words | Assembly (mechanical), integration (functional joining), verification (meets requirements; test, analysis, review of design, inspection), testing (one method), validation (meets the need, flown by its users) |
| Reviews | TRR before each major test; QR and AR (often combined on a protoflight programme); ORR; FRR and LRR in the launch campaign |
| EOSAT-1 inventory | Eleven items, 10.90 kg listed against a 12.0 kg dry mass: 1.10 kg (9.2 %) unallocated (V1-DR-01); wet 12.378 kg, 0.378 kg above the CDS 6U figure; 87 % of the listed mass is category B, no item is category A |
| Simulator limits | It validates database, procedures and team; it does not verify workmanship, structure, deployments, uncorrelated thermal behaviour, RF hardware, dipole, mass or cleanliness |
| Schedule | Environmental chain 22 of 85 working days, all critical; compressing AIT moves named risks into LEOP |

---

## Problems

1. **Classifying activities.** Classify each of the following as assembly, integration, verification (state the method), test or validation, and justify each in one sentence: (a) torquing the wing hinge fasteners; (b) measuring the bus voltage after the battery is connected; (c) photographing the harness routing before closure; (d) running COM-004 (wheel commissioning) on the flight spacecraft with the operations team; (e) weighing the propulsion module on receipt; (f) comparing the imager's measured spectral bands with the datasheet; (g) a 12 h soak at the hot plateau with the spacecraft operating; (h) mating the umbilical connector; (i) the operations team sending a software patch to the flight spacecraft through the ground station; (j) checking that every procedure names only telecommands that exist in the database.

2. **Simulator stand-ins.** For each item of Table 1.3, state whether the open simulator can stand in for it during AIT (for procedure validation, EGSE checkout or team training), and if it can, what it cannot represent. How many of the eleven items can the simulator stand in for in at least one role?

3. **Bought schedule, carried risk.** Klesh et al. describe the MarCO CubeSats, built and tested on a short schedule for a fixed launch [KLESH-2019]. From the paper, identify three AIT decisions the team took to protect its schedule and, for each, the risk it carried into flight and how that risk showed itself, if it did.

4. **From records to the ORR.** Take the ten lines of the O1 ORR checklist (O1 Table 12.4). For each line, name the AIT activity of this book that produces the record, or state that AIT produces none.

5. **The AIT section of a Phase D plan.** Write the AIT section of the EOSAT-1 Phase D plan in about 300 words. Name every review and the evidence each needs, and state the two open items from §1.4 that must be closed with the launch provider.

6. **Mass and the mass-properties test.** Using Table 1.3: (a) compute the centre of gravity uncertainty along body Z if the 1.10 kg unallocated mass could sit anywhere between the two ends of the 366 mm bus, assuming the rest of the spacecraft's centre of gravity is at the geometric centre; (b) compare it with the ± 70 mm CDS allowance along that axis; (c) explain why the mass-properties test cannot be planned (fixture, expected values, pass criteria) until V1-DR-01 is resolved.

7. **Redundant pairs.** O1 describes the computer and transponder as cold-redundant pairs. The EnduroSat S-band transceiver is about 0.25 kg. If the transponder node is taken to hold one unit plus its mount, how much of the 1.10 kg gap does adding the second transponder explain? What fraction of the gap remains?

8. **Compressing AIT.** A manager proposes saving eight working days by dropping the thermal balance test and the system validation test from the EOSAT-1 campaign. Write the two risk statements (cause, event, consequence) that the decision moves into LEOP, and propose for each the first in-orbit observation that would reveal the risk.

### Answers to numerical problems

2. Eight items in at least one role (the simulator models the battery, OBC, radios, beacon, imager behaviour, AOCS suite, propulsion and, through its power model, the panels and wings; it has no model of the structure, and the cooler only as a temperature response). Accept 7–9 with justification.
6. (a) The 1.10 kg at ± 183 mm moves the centre of gravity of the 12.378 kg wet spacecraft by up to ± 1.10 × 183 / 12.378 = ± 16.3 mm along Z. (b) 16.3 mm is about 23 % of the ± 70 mm allowance: tolerable on its own but large against a ± 1 mm measurement goal (V1-X12).
7. About 0.25 kg, under a quarter of the gap (0.25/1.10 = 23 %); about 0.85 kg (77 %) remains.

**Answer outlines for the discussion problems.**

1. (a) assembly; (b) integration, followed by a test of the connection; (c) verification by inspection, recorded for the as-built file; (d) validation, because the operations team flies its own card on the flight hardware; (e) verification by inspection (mass is measured, the incoming-inspection record is the evidence); (f) verification by test at unit level against the datasheet; (g) test, part of the thermal-vacuum verification event. For the remaining items apply the same rule: an activity that builds or joins hardware is assembly or integration, one that produces evidence against a requirement is verification, and one that checks the spacecraft against the user's need with the user's products is validation (§1.2).
3. Look in the paper for decisions that compressed or replaced tests (for example accepting flight units with reduced environmental testing, testing the pair together rather than separately, or leaving checkouts to cruise). For each, state the risk as cause, event and consequence, and say whether the flight record shows it. Credit goes to answers that quote the paper's own account; do not invent anomalies the paper does not report.
4. Lines 1–3 (cards validated, LEOP and commissioning cards flown end to end, contingency cards exercised): the system validation tests of Chapter 13 on the PFM, with the card validation records. Line 4 (staffing and training): none from AIT, although the SVT doubles as training. Line 5 (end-to-end data flow): the RF compatibility and end-to-end test report of Chapter 13. Line 6 (station bookings): none. Line 7 (fault protection and MCS limits as flown): the flight-software load record and configuration baseline of Chapters 8 and 15, and the restoration of the flight limit set after AIT (Chapter 7). Line 8 (open items): the NCR and open-item list of Chapter 14. Line 9 (authority and voice loops): none from AIT. Line 10 (first-pass plan): AIT supplies the separation timer and inhibit test results of Chapters 12 and 15 that the plan relies on.
5. A good answer names CDR (entry), TRR before each environmental test, the post-test reviews, QR (merged with AR for a protoflight), AR with the certificate of acceptance, the pre-shipment review, FRR/LRR and ORR, and gives for each its evidence (test specifications and procedures; test reports and NCR status; the VCD with every line closed; the as-built configuration; the data package for the launch provider). The two open items from §1.4 are the wet mass of 12.378 kg against the CDS 6U figure of 12.00 kg (V1-DR-01, dispenser slot limit or waiver) and the first RF transmission before the 45-minute rule (V1-DR-02, inhibit timer or waiver).
8. Thermal balance dropped: because the thermal model is never correlated (cause), the predicted temperatures in the cold and hot orbital cases may be wrong by more than the margins (event), so a unit may leave its range in LEOP or the heater budget may not close (consequence). First observation: the thermistor readings on the first sunlit and eclipse arcs against the pre-launch prediction. SVT dropped: because the LEOP cards have never been flown against the flight spacecraft and database (cause), a database or procedure error (a wrong parameter, a scaling, a command that the flight software rejects) appears in the first passes (event), costing contact time when the battery has the least margin (consequence). First observation: the first-pass telemetry check and the acknowledgement of the first telecommand.


---

## References

- [CDS-14.1] The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, 9 February 2022. https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf
- [ECSS-E-ST-10] ECSS, *Space engineering — System engineering general requirements*, ECSS-E-ST-10C Rev.1, 15 February 2017.
- [ECSS-E-ST-10-02] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018.
- [ECSS-E-ST-10-24] ECSS, *Space engineering — Interface management*, ECSS-E-ST-10-24C Rev.1, 15 November 2024.
- [ECSS-E-ST-70] ECSS, *Space engineering — Ground systems and operations*, ECSS-E-ST-70C, 31 July 2008.
- [ECSS-M-ST-10] ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, 6 March 2009.
- [ECSS-Q-ST-20-07] ECSS, *Space product assurance — Quality and safety assurance for space test centres*, ECSS-Q-ST-20-07C, 1 October 2014.
- [EOSAT1-BASELINE] Open space book series, *EOSAT-1 series baseline: decisions shared by all new volumes*, books/kit/EOSAT1_SERIES_BASELINE.md, 1 December 2026.
- [KLESH-2019] Klesh, A. T., Baker, J. and Krajewski, J., "MarCO: Flight Review and Lessons Learned", SSC19-III-04, 33rd Annual AIAA/USU Conference on Small Satellites, 2019. https://digitalcommons.usu.edu/smallsat/2019/all2019/276/
- [LSP-317] NASA Launch Services Program, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 30 January 2014.
- [NASA-SEH] NASA, *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, 2016. https://www.nasa.gov/reference/systems-engineering-handbook/
- [NASA-SST-GUIDE] NASA Small Spacecraft Technology Program, *Guidebook for Technology Development Projects*, 5 August 2021.
- [O1] Newland, F., *Spacecraft Mission Operations*, open textbook (CC BY 4.0), Chapters 2, 12, 14 and 15.
- [SPX-RPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026.
- EOSAT-1 configuration: `sim/configs/eosat1/` (C2O commit 77a9368). Analysis: `analysis/ch01_equipment_inventory.py`; numbers in `analysis/NUMBERS_ch01.md`.
