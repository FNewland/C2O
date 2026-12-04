# Chapter 9 — EEE Parts: Selection, Grades and COTS

> **Recommended background.** Chapters 2–4 (failure rates, block diagrams, the limits of prediction) and Chapter 5 (FMECA). The parts chapters of D1, *Concurrent Spacecraft Design*, introduce the bill of materials and make-or-buy decisions that this chapter turns into a parts programme. Chapter 10 continues with derating and Chapter 11 with radiation.

Every electrical function on EOSAT-1 ends in a few hundred electrical, electronic and electromechanical (EEE) parts: resistors, capacitors, transistors, integrated circuits, connectors, relays, crystals and wire. A spacecraft cannot be more reliable than the parts it is built from, and no amount of system test after assembly can recover the information that was lost when a part was bought without knowing how it was made. This chapter covers how a project decides which parts it will accept, how it buys and checks them, and how it records the result in the declared components list (DCL). The worked example writes the parts policy for EOSAT-1 and checks the DCL of its power distribution module (PDM) against that policy with a script, which finds that one part in five on the board falls below the policy the volume proposes.

## Learning outcomes

By the end of this chapter you will be able to:

1. Describe the ECSS-Q-ST-60C component classes and the NASA EEE-INST-002 part levels, and choose a level from mission duration and risk class.
2. Write a parts policy for a CubeSat that uses commercial parts under ECSS-Q-ST-60-13C.
3. Specify upscreening, lot acceptance, destructive physical analysis and counterfeit avoidance for a commercial part.
4. Explain tin whiskers, base-metal-electrode capacitors and plastic encapsulated microcircuits as failure mechanisms specific to commercial parts, and state their controls.
5. Build and check a declared components list for one EOSAT-1 unit.

---

## 9.1 What can go wrong with a part

A part fails in orbit for one of a short list of reasons. It may carry a defect from manufacture: a void in a die attach, a cracked wire bond, contamination under a passivation layer, a delamination between moulding compound and die. Such defects are latent; the part passes its data-sheet test at the factory and fails after a few hundred hours of temperature cycling and bias. It may be overstressed in the application by a voltage transient, an inrush current or a junction temperature the designer did not calculate. It may wear out through a mechanism that runs for the whole mission: electromigration in metal tracks, dielectric breakdown, loss of electrolyte, fatigue of solder joints. It may be damaged by radiation through total ionising dose, displacement damage or a single heavy ion (Chapter 11). Or it may never have been the part on the label.

These causes map onto the controls in the rest of this chapter and the next two. Latent defects are removed by screening, which EEE-INST-002 defines as tests intended to remove nonconforming parts with random defects likely to produce early failures, known as infant mortality, from an otherwise acceptable lot [EEE-INST-002]. Overstress is prevented by derating and worst-case analysis (Chapter 10). Wear-out is bounded by qualification, the sample-based testing that shows the design, materials and process of a production line are capable of the required life. Radiation is handled by radiation hardness assurance (Chapter 11). Counterfeits are kept out by buying from the manufacturer or its franchised distributors and by inspecting what arrives.

The link to the reliability numbers of Chapters 2–4 is direct. The constant failure rates in the C2O planning table that Chapter 3 used for the EOSAT-1 block diagram assume parts that have been screened and qualified, so the infant-mortality branch of the bathtub curve has been removed before launch. The CubeSat record in Chapter 4, with roughly one launched CubeSat in four surviving its first year in the 2015 GSFC analysis [KAMINSKIY-GSFC-2015], is what happens when that assumption fails at the level of the spacecraft. Parts quality is one of the inputs that decides which of the two curves a mission follows. The NASA Engineering and Safety Center reached the same conclusion from the parts side: parts quality dominates system reliability in long missions, and card-, box- and system-level testing cannot replace parts-level screening and qualification [NASA-TM-2014-218261].

## 9.2 Component classes and part levels

Every parts standard divides parts into a small number of assurance levels and asks the project to choose one. The schemes differ in their names and boundaries but agree on the logic: more manufacturing control, more testing and more documentation buy lower risk at higher cost.

### 9.2.1 ECSS-Q-ST-60C classes

ECSS-Q-ST-60C Rev.4 (2025) defines three classes of component through three sets of requirements. Class 1 gives the highest assurance and lowest risk, class 3 the lowest assurance and highest risk; procurement cost is typically highest for class 1 and lowest for class 3, and the standard notes that mitigation and other engineering measures can narrow the total-cost difference between them [ECSS-Q-ST-60C-R4]. The project chooses the class or classes from its objectives and constraints; a single spacecraft may use more than one. Each class has its own clauses for component programme management, selection, evaluation and approval, procurement, handling and storage, quality assurance and documentation, and its own table of acceptable quality levels (Tables 7-1 to 7-3 of the standard).

ECSS-Q-ST-60-13C Rev.2 applies the same three-class structure to commercial parts, those whose manufacturer alone controls the specification [ECSS-Q-ST-60-13C-R2]. It is written as a modification of ECSS-Q-ST-60 with the changes marked, so a parts engineer can trace each commercial-part requirement to its parent clause. Its evaluation, screening and lot-acceptance tables call on parts qualified to the automotive AEC-Q series and on ESCC test methods, with destructive physical analysis on a small sample of each lot.

### 9.2.2 EEE-INST-002 levels and NASA mission classes

The NASA Goddard instruction EEE-INST-002 uses three reliability levels, which it treats as synonymous with grades [EEE-INST-002]. Level 1 parts have the highest manufacturing control and testing to military or DSCC specifications; Level 2 parts have reduced control and testing; Level 3 parts have no guaranteed reliability controls in manufacture and no standardised testing, and their reliability can vary with manufacturer, part type and lot date code because designs, materials and processes change without notice. The instruction gives typical mission durations as a guide to project managers:

- Level 1: highest reliability and lowest risk; typical mission duration 5 years or more.
- Level 2: low to moderate risk balanced against cost; typical duration 1 to 5 years.
- Level 3: high or unknown risk accepted; typical duration from less than 1 year to 2 years.

At every level, active parts are to be reviewed or evaluated for radiation hardness, with testing when no information exists.

NASA also classifies payloads by risk (classes A to D in NPR 8705.4). A Goddard presentation to the NASA Electronic Parts and Packaging workshop on small missions summarises the classes with durations: class A more than 5 years, class B 2 to 5 years, class C less than 2 years, class D less than 1 year [DUGAN-NEPP]. Figure 9.1 sets both schemes against mission duration.

![Figure 9.1](figures/out/fig_d4_09_1_part_levels.png)

**Figure 9.1** — EEE-INST-002 part levels and NASA risk classes against mission duration, with the EOSAT-1 design life of 3.0 years and a 9-month in-orbit demonstration (Problem 9.1) marked. Open-ended ranges in the sources are drawn to the plot limits.

*[Source: EEE-INST-002 section 6; DUGAN-NEPP slide 2. Figure drawn for this book.]*

### 9.2.3 MSFC grades 1–4

Marshall Space Flight Center's parts standard MSFC-STD-3012A uses four grades [MSFC-STD-3012A]. Grade 1 designates the highest practical quality; grade 2 high but generally not the highest; grade 3 parts that meet some formal industry quality standard, usually the lowest class available under it; grade 4 parts with no predefined quality classification. Its comparison table puts a typical microcircuit at class S or V for grade 1, class B or Q for grade 2, class M, N, T or /883 for grade 3, and commercial (often plastic encapsulated) for grade 4, with screening falling from 100 % to none and lot conformance inspection from full to none across the four grades. The fourth grade is useful because it names honestly what many CubeSats fly.

Table 9.1 aligns the three schemes. The alignment is approximate: each scheme has its own testing details, and a project that writes "class 2 or equivalent" in its policy must say which tests make the equivalence.

**Table 9.1** — Approximate alignment of part assurance schemes. Durations are the sources' typical values, not requirements.

| Assurance | ECSS-Q-ST-60C | EEE-INST-002 | MSFC-STD-3012A | Typical microcircuit (MSFC) | Typical duration |
|---|---|---|---|---|---|
| Highest | Class 1 | Level 1 | Grade 1 | Class S or V | ≥ 5 y |
| High | Class 2 | Level 2 | Grade 2 | Class B or Q | 1–5 y |
| Industry standard | Class 3 | Level 3 | Grade 3 | Class M, N, T, /883 | < 1–2 y |
| Unclassified | (commercial under Q-ST-60-13C) | Level 3 | Grade 4 | Commercial, often PEM | short |

*[Source: ECSS-Q-ST-60C-R4 clause 1; EEE-INST-002 section 6; MSFC-STD-3012A Table III.]*

### 9.2.4 Choosing a level

The level follows from what a part failure would cost the mission and how long the part must work. A three-year mission on the EEE-INST-002 scale falls in Level 2 and on the risk-class scale in class B, which is the computed result of `analysis/ch09_parts.py` for the design life of 3.0 years in `subsystems/eps.yaml` (`array_losses.design_life_years`). A CubeSat team usually cannot buy Level 2 parts for every function, so the useful question becomes where Level 2 parts buy the most reliability. Chapter 3's block diagram answers it: a part failure matters most where it ends the mission and no spare can take over, and least where a cold spare stands behind it or where the function is outside the mission-success chain. Section 9.7 turns this into the EOSAT-1 policy.

## 9.3 Commercial parts

### 9.3.1 What "commercial" means

The NESC report defines a commercial off-the-shelf (COTS) part as one designed for commercial applications for which the manufacturer or vendor alone sets and controls the specifications for performance, configuration and reliability, including design, materials, processes and testing, with no added requirements from users [NASA-TM-2014-218261]. It distinguishes "COTS Plus" parts, which come with data from which users can establish random failure rate assumptions and methods to exclude infant mortals, latent defects, weak parts and counterfeits; parts qualified to the automotive AEC-Q standards are one example. Goddard's own practice counts several kinds of part procured to manufacturers' data sheets as commercial, from manufacturers' high-reliability lines to catalogue parts, and states that it is the user's responsibility to assess the manufacturer's ability to produce reliable parts [DUGAN-NEPP].

The distinction matters for a CubeSat because almost every part a student team can buy is commercial in this sense, and the useful question is which kind. An automotive part from a manufacturer with an AEC-Q qualification report and a published change-notification policy is a different risk from an unbranded part bought in small quantity from a broker.

### 9.3.2 The NESC view of risk

The NESC team analysed two approaches: screening parts before assembly and then testing cards, boxes and the system, or skipping parts-level screening and relying on card, box and system testing alone. They concluded that there are fundamental concerns with replacing parts-level screening and qualification by higher-level test [NASA-TM-2014-218261]. Their reasons are mechanical. Parts-level screening applies voltage, current and temperature stresses that accelerate failure in weak parts; a populated board cannot be taken to those stresses without damaging good parts, so card-level testing cannot reproduce the acceleration. And an architecture of like-for-like redundancy does not protect against a weak lot, because both copies of the unit carry parts from the same lot. Problem 9.4 quantifies the second point for the EOSAT-1 PDM pair: with a common-cause fraction β = 0.10 of the path failure rate representing a shared lot defect, the unreliability of the redundant pair over three years rises by a factor of 5.98 compared with independent paths (`analysis/ch09_parts.py`, inputs: 750 FIT per path from EXTENSION X2, 3.0 years).

### 9.3.3 Small-mission practice

Goddard's guidance for small missions, given at the NEPP workshop, turns these concerns into practical rules [DUGAN-NEPP]. Buy from manufacturers or their franchised distributors, and inspect incoming parts for the visible signs of counterfeiting: black-topped (resurfaced) packages, sandpaper striations, poorly registered markings and reworked leads. Design with redundancy, use higher-rated parts where single-point failures exist, and prefer manufacturers' high-reliability, automotive or telecommunication grades over catalogue grades. Avoid base-metal-electrode ceramic capacitors unless infant-mortality screening is planned, and use surge-current-tested solid tantalum capacitors in power supplies. Use solder-mount connectors, not press-fit pins soldered in place, and check that plastic connector housings do not outgas (Chapter 12). Derate every part to EEE-INST-002 (Chapter 10). The NASA Small Satellite Reliability Initiative knowledge base collects the same practice for small missions and records common-mode failures of commercial parts among its lessons [SSRI-KB].

## 9.4 Screening, lot acceptance and DPA

Screening, lot acceptance and destructive physical analysis protect a flight build in different ways. Screening is applied to every flight part and removes the weak individuals from a good lot. Lot acceptance (or qualification conformance) tests a sample from each lot and decides whether the lot as a whole is good. Destructive physical analysis (DPA) opens a few parts and examines construction, materials and workmanship against the specification; MIL-STD-1580 is the standard method [MIL-STD-1580].

### 9.4.1 The PEM screening flow

For plastic encapsulated microcircuits (PEMs), EEE-INST-002 Section M4 sets out the flow in detail, with the procedures in PEM-INST-001 [EEE-INST-002]. Its policy permits PEMs on Goddard flight hardware when each use is evaluated for thermal, mechanical and radiation implications. PEMs are to be selected for functional advantage and availability; cost is excluded as a reason because the steps needed to make them reliable usually cancel the apparent saving; a PEM is not to be substituted for an equivalent high-reliability hermetic device. Because commercial wafer designs change quickly and the link between packaging lot and wafer lot is unknown, lot-specific testing is required. Parts with date codes more than three years old at installation need approval, and pure-tin terminations need special precautions.

Screening (Table 2 of Section M4) is applied to 100 % of flight parts. For a Level 2 project it consists of external visual inspection and serialisation; 20 temperature cycles (10 for Level 3); top-view radiography for wire sweep; acoustic microscopy (C-SAM) to reject any delamination between moulding compound and die or at bond sites; electrical measurement at 25 °C and at the rated temperature extremes; static and dynamic burn-in; final electrical tests; and a percent-defective-allowable (PDA) check, at most 10 % for Levels 2 and 3 and 5 % for Level 1. Table 1 of the section requires screening, qualification and DPA at all three levels, and its notes forbid qualification of PEMs by flight history or similarity, because the same part number can carry die from different wafer lots and revisions. The notes recommend doing the DPA before screening, since a gross defect found by DPA usually means the lot should be replaced and the screening effort would be wasted. Figure 9.2 shows the sequence.

![Figure 9.2](figures/out/fig_d4_09_2_cots_flow.png)

**Figure 9.2** — Assurance flow for a commercial plastic part on EOSAT-1, Level 2 column of EEE-INST-002 Section M4.

*[Source: EEE-INST-002 Section M4, PEM policy and Tables 1–2. Figure drawn for this book.]*

### 9.4.2 What the burn-in table says about temperature

The burn-in requirement is a table of minimum hours against temperature. For Levels 2 and 3 it reads 160 h at 125 °C, 300 h at 105 °C, 590 h at 85 °C and 1040 h at 70 °C; Level 1 asks for 240, 445, 885 and 1560 h at the same temperatures [EEE-INST-002]. The lower temperatures are there because the burn-in is not to exceed the part's maximum rated operating temperature unless the parts engineer can justify 125 °C. A table of time against temperature encodes an acceleration model, and it is worth recovering it.

If the defects that burn-in precipitates follow an Arrhenius law, the time to precipitate them scales as

$$t(T) = t_0 \exp\left(\frac{E_a}{k_B T}\right)$$

with $E_a$ the activation energy, $k_B$ = 8.617 × 10⁻⁵ eV/K and $T$ the absolute temperature. Two rows of the table give

$$E_a = \frac{k_B \ln(t_2/t_1)}{1/T_2 - 1/T_1}$$

Taking 160 h at 125 °C (398.15 K) and 1040 h at 70 °C (343.15 K) gives $E_a$ = 0.401 eV. The six pairs of rows give values from 0.395 to 0.408 eV, and a least-squares fit of $\ln t$ against $1/T$ gives 0.40 eV for the Level 2/3 column and 0.401 eV for the Level 1 column (`analysis/ch09_parts.py`). The Level 1 hours are 1.48 to 1.5 times the Level 2 hours at every temperature, so the levels differ in the amount of stress applied while sharing one acceleration model. The fit reproduces the table's own 125 °C to 70 °C time ratio of 6.5 as 6.479, which is the check that the four rows really lie on one Arrhenius line. The source does not state an activation energy; 0.40 eV is what its numbers imply, and a project that burns in at another temperature can use it to scale the hours.

With this activation energy, 160 h of burn-in at 125 °C is equivalent to about 1556 h at 60 °C, the OBC unit hot alarm limit in `tcs.yaml` that this chapter also uses for the PDM: an acceleration factor of 9.72. Static plus dynamic burn-in at 125 °C takes 320 h, 13.3 days of oven time, before final electrical test. The number matters for the schedule. A part bought late cannot be screened in a week.

### 9.4.3 Lot acceptance and DPA for commercial parts

Commercial parts are not lot-controlled by their manufacturer in the space sense, so the user defines the lot (normally one date code from one manufacturing site, bought at one time) and tests a sample of it. The PDA rule converts directly into the number of rejects a lot may show. A Level 2 lot of 20 parts may lose at most 2 parts in burn-in and final test; a lot of 45 may lose 4 (`analysis/ch09_parts.py`). A lot that exceeds the PDA is rejected as a whole, because the excess failures indicate a lot-wide problem that screening has not removed from the survivors. The DPA notes for PEMs ask the analyst to look at three areas (package integrity, assembly quality and die defects) and to judge the homogeneity of the lot, since a mixed lot is itself a sign of poor process control [EEE-INST-002].

## 9.5 Counterfeits, traceability and obsolescence

A counterfeit part is one whose identity or history has been misrepresented: a remarked lower-grade part, a recovered part from scrap equipment, a reject sold as good, or a clone. Small quantities bought from distributors are the main route in [DUGAN-NEPP]. The controls are procurement controls, applied before any test:

1. Buy from the original component manufacturer or its franchised distributor, and keep the certificate of conformance that traces the part to its manufacturer and lot.
2. Inspect incoming parts for signs of resurfacing, remarking and lead rework, and reject any part whose markings, date code or package do not match the manufacturer's documentation.
3. Where a part must come from an independent distributor (typically an obsolete part), treat the lot as suspect: perform DPA and electrical characterisation on a sample before screening, and record the decision in the parts approval documentation.
4. Report suspect counterfeits through the project's nonconformance system (Chapter 15) and to the industry alert systems.

Traceability is the record that connects a part on a flight board to its manufacturer, lot, date code, screening data and storage history. For PEMs, EEE-INST-002 requires traceability to the branded manufacturer, procurement from the manufacturer or its approved distributor, and controlled storage protected from electrostatic discharge and humidity [EEE-INST-002]. Without traceability a lot alert is useless, because nobody can say which boards carry the affected lot.

Obsolescence is the reverse problem. Commercial parts have short production lives, and a CubeSat programme that builds an engineering model in one year and a flight model in the next may find that the part on the engineering model has changed revision or been discontinued. The date-code rule (no PEM older than three years at installation without approval) and the lot-specific testing rule both follow from the same fact: a commercial part number describes what the part does and says little about how it is built. The parts list should therefore record the date code and manufacturing site of the lot used on each model, and any change between models goes to the parts control board for assessment.

## 9.6 Mechanisms specific to commercial parts

### 9.6.1 Tin whiskers

Commercial part manufacturers have moved to lead-free finishes to comply with the European restriction of hazardous substances, and pure tin finishes can grow conductive whiskers that short adjacent conductors or break off as debris [DUGAN-NEPP]. Goddard's small-mission guidance is to re-coat tin-finished devices with tin-lead solder in accordance with GEIA-STD-0006 (a closed standard, further reading only). ECSS-Q-ST-60C Rev.4 takes a more detailed line [ECSS-Q-ST-60C-R4]. It permits parts with a matte pure-tin finish (more than 97 % tin) only when three conditions all hold: the finish passes the JESD-201A class 2 requirements or meets GEIA-STD-0005-2 level 2B; the part is not used in a power function, defined as one where voltage above 15 V and current above 2 A are applied at the same time; and the part is not mechanically torqued on the board or equipment. If any condition fails, a mitigation plan (conformal coating, or an analysis of the consequence of a short circuit) goes to the customer for approval. It also notes that solder dipping for whisker mitigation must coat the whole termination up to the package body.

The power-function condition bites on the EOSAT-1 PDM. With every line on, the nine PDM lines draw 77.0 W (from `eps.yaml` and `simulation.yaml: eps.line_power_w`), which is 2.67 A at the 28.8 V nominal bus and 3.21 A at the 24.0 V empty-battery voltage (`analysis/ch09_parts.py`). The input path of the PDM (connector, inrush controller, pass transistor) therefore operates above 15 V and above 2 A at the same time, and any pure-tin part in that path needs a mitigation plan. The individual line outputs stay below 2 A: the largest line current is 0.625 A on the FPA cooler at 24.0 V. The lead finish of every part in the PDM DCL is recorded as unverified until the data sheets are read, which keeps this check open.

### 9.6.2 Base-metal-electrode capacitors

Multilayer ceramic capacitors built with base-metal electrodes (nickel instead of palladium-silver) give high capacitance in small cases at low cost, and they dominate commercial production. Goddard's advice is to avoid them unless infant-mortality screening is planned [DUGAN-NEPP]. The concern is latent dielectric defects in thin layers that can develop into low insulation resistance or short circuits under voltage and temperature, so acceptability rests on the screen applied to the part. A base-metal capacitor across the unregulated bus is a short across the battery when it fails, so the EOSAT-1 policy requires bus-connected ceramics to be procured to a specification with voltage-conditioning screening (MIL-PRF-55681-style in the PDM example) and derated as Chapter 10 shows.

### 9.6.3 Plastic encapsulated microcircuits

The NEPP summary lists the properties that make PEMs a distinct assurance problem [DUGAN-NEPP]. Lack of traceability makes lot definition difficult; PEMs are not qualified by lot or 100 % screened by the manufacturer; they are not normally rated for radiation; the commercial temperature range is 0 °C to 85 °C; they are not hermetic, so they need controlled storage and handling; their leads are often tin-plated; and their ESD rating should be assumed to be the most sensitive class if unknown. EEE-INST-002 adds a materials point: if the die temperature approaches the glass transition temperature of the moulding compound, its electrical and mechanical properties change and new degradation mechanisms appear; most compounds have glass transitions above 140 °C to 150 °C, which leaves margin for a 125 °C burn-in, while parts with low-transition compounds (below 120 °C) are not recommended for space without extensive analysis [EEE-INST-002]. It also forbids using PEMs outside the manufacturer's rated temperature range, which rules out uprating a commercial-temperature part for a cold unit.

## 9.7 EOSAT-1: parts policy and declared components list

### 9.7.1 The policy

The parts policy is a short document that answers four questions for each unit: which level of part is required, what is done when that level is not available, who approves exceptions, and what records are kept. For EOSAT-1 this volume proposes [EXTENSION X5]:

- **Level 2** (EEE-INST-002, or ECSS-Q-ST-60C class 2 equivalent) for the on-board computers, the PDM and battery protection.
- **Level 3 with upscreening** to ECSS-Q-ST-60-13C Rev.2 and EEE-INST-002 Section M4 elsewhere.
- **Supplier units** (the EnduroSat S-band and UHF radios, the GomSpace BPX battery and the imager analogue named in the configs) treated as off-the-shelf items under ECSS-Q-ST-20-10C, with the supplier's parts data requested and assessed, because their internal part grades are outside EOSAT-1's control.

The reasoning comes from earlier chapters. The design life of 3.0 years places the mission in Level 2 and risk class B (Section 9.2.4). Level 2 everywhere is not credible on a 6U budget, so it goes where a part failure ends the mission and the architecture offers no protection, or where a lot defect would defeat the redundancy. The OBC pair is cold-redundant (`manual/04_obdh.md` §2.1), but both units would carry parts from the same lots, and §9.3.2 showed how a shared lot defect erodes the benefit of a pair. The OBC processor is already a radiation-tolerant part: this volume follows the series baseline in taking a GR712RC-class LEON3FT, which the manufacturer rates to 300 krad(Si) total dose with single-event latch-up immunity [GR712RC-PAGE]. The PDM is cold-redundant too (PDM-A and PDM-B), but its unswitchable `obc` and `ttc_rx` lines carry every function that keeps the spacecraft commandable. Battery protection has no spare at all.

### 9.7.2 The PDM declared components list

The worked example builds the DCL for one PDM board and checks it with `analysis/ch09_parts.py`. The circuit is a plausible implementation of the nine-line PDM of `manual/01_eps.md` §2.3: an inrush (hot-swap) controller with an external pass transistor on the bus input, one electronic fuse per switchable line (lines 2–8), one current-shunt monitor and shunt per line (lines 0–8) feeding the line-current telemetry, decoupling capacitors, resistors and two connectors. The parts are real and openly documented; their ratings come from the manufacturers' product pages, read on 2026-12-01 [TI-LM5069] [TI-CSD19534Q5A] [TI-TPS2663] [TI-INA901-SP]. Inputs, method and result follow.

**Inputs.**
- Policy level 2 for the PDM [EXTENSION X5].
- Unit temperature band −20 °C to +60 °C: the OBC alarm band of `tcs.yaml: event_thresholds.temperature_alarm.obc`, taken for the PDM because both sit in the avionics stack (assumption A9-1 in `NUMBERS.md`).
- The DCL in `analysis/data/ch09_pdm_dcl.yaml`: part, manufacturer, function, family, quality grade, level, package, quantity, rated temperature range, voltage ratings, lead finish, radiation data.

**Method.** For each line of the DCL the script checks that a part has been selected; that its level meets the policy; that its rated temperature range covers the unit band; whether its lead finish is known; and, for active parts, whether radiation data exist. A line is compliant only if every check passes apart from the lead-finish record, which is reported as an open action for every line until the data sheets are read.

Table 9.2 shows the list and the result of each check.

**Table 9.2** — Declared components list for PDM-A, with the result of the policy check. Q = quantity per board.

| Ref | Part | Function | Grade | Level | Q | Rated range (°C) | Status |
|---|---|---|---|---|---|---|---|
| U1 | TI LM5069 | inrush controller, 80 V max | catalog, plastic | 3 | 1 | −40 to 125 | below policy |
| Q1 | TI CSD19534Q5A | pass MOSFET, 100 V N-channel | catalog, plastic | 3 | 1 | −55 to 150 | below policy |
| U2–U8 | TI TPS2663 | eFuse per switchable line, 60 V max | catalog, plastic | 3 | 7 | −40 to 125 | below policy |
| U9–U17 | TI INA901-SP | current-shunt monitor, −15 to 65 V | QML-V, ceramic | 2 | 9 | −55 to 125 | compliant |
| C1–C20 | MLCC 1 µF 63 V X7R | decoupling | MIL-PRF-55681 | 2 | 20 | −55 to 125 | compliant |
| R1–R40 | thick-film chip resistor | dividers, limits | MIL-PRF-55342 | 2 | 40 | −55 to 125 | compliant |
| RS1–RS9 | metal-strip shunt 20 mΩ | current sense | catalog | 3 | 9 | −55 to 155 | below policy |
| J1–J2 | Micro-D, solder termination | input and output | MIL-DTL-83513 | 2 | 2 | −55 to 125 | compliant |
| U18 | TBD | line-command interface to OBC | TBD | n/a | 1 | n/a | open |

*[Source: ratings from the manufacturers' product pages, read 2026-12-01 (TI-LM5069, TI-CSD19534Q5A, TI-TPS2663, TI-INA901-SP); levels assigned in this chapter; check by `analysis/ch09_parts.py`.]*

**Result.** The board carries 90 parts on 9 DCL lines. Four lines (71 parts) are compliant, four lines (18 parts, a fraction of 0.2) fall below the Level 2 policy, and one line is open because the part has not been selected. Every active part except the INA901-SP has no radiation data, which opens a radiation hardness assurance action for each of them (Chapter 11). The INA901-SP is the only part on the board with a published radiation characterisation: 50 krad(Si) at low dose rate and immunity to single-event latch-up up to 75 MeV·cm²/mg at 125 °C [TI-INA901-SP]. All the rated temperature ranges cover the unit band. Nine flight parts per board are plastic Level 3 parts that would need the full PEM screen if the policy were applied as written.

**Sanity check.** The result is plausible for a CubeSat power board built from catalogue parts: the passive parts and connectors are easy to procure to military specifications, while the power-path integrated circuits that give the board its function exist mainly as catalogue or automotive parts. A count of the inputs confirms the totals: 1 + 1 + 7 + 9 + 20 + 40 + 9 + 2 + 1 = 90 parts.

### 9.7.3 What the review does with the result

Each kind of finding from the check has a different owner.

The open line (U18) is a design action: the PDM cannot be reviewed for parts until the interface to the OBC is designed. It goes on the action list for the PDM design review.

The four nonconforming lines go to the parts control board, which has three options for each. It can replace the part with a Level 2 equivalent if one exists; for the current monitors the designer already did this, choosing the QML-V INA901-SP over automotive alternatives. It can upscreen the commercial part to the Level 2 column of EEE-INST-002 Section M4 and accept it by waiver with the screening data as evidence: 13.3 days of burn-in per lot plus temperature cycling, radiography, acoustic microscopy, electrical test and a DPA sample. Or it can propose a policy change for the function, arguing from the architecture (PDM-B is a cold spare) and accepting that a lot defect would affect both paths. For the eFuses there is no QML part with the same function and voltage rating in this design, so upscreening with a waiver is the likely route, and the waiver should state the shared-lot risk explicitly and claim no protection against it from PDM-B.

The lead-finish and radiation actions apply to every active line and close only with data: the data-sheet finish for each part, the ECSS power-function check for the input path (§9.6.1), and a radiation route for each part without data (Chapter 11).

Chapter 10 continues with the same board. Its derating check shows that a common automotive current monitor rated to 36 V cannot meet derating on a bus that reaches 34.0 V, which is why the DCL carries a 65 V part.

### 9.7.4 The declared components list as a living record

The DCL is a configuration-controlled document. It is first issued at preliminary design review with the part types and their intended grades, updated at critical design review with every part selected and every approval or waiver recorded, and closed at the acceptance review with the actual lots and date codes used on the flight model. A spreadsheet will do for a CubeSat if it is under change control, but a YAML file checked by a script, as in this chapter, has the advantage that the policy check runs every time the list changes.

## Summary

Parts assurance decides which curve of Chapter 4 a mission follows. ECSS-Q-ST-60C classes 1–3, EEE-INST-002 Levels 1–3 and MSFC grades 1–4 describe the same trade between manufacturing control and testing on one side and cost on the other; EEE-INST-002 ties Level 2 to missions of 1 to 5 years, which places the 3.0-year EOSAT-1 mission in Level 2 and risk class B. Commercial parts can be flown under ECSS-Q-ST-60-13C and EEE-INST-002 Section M4, but only with lot-specific screening, qualification and DPA, because their manufacturers do not control them in the space sense and the NESC has found that board and system test cannot replace parts-level screening. The EEE-INST-002 PEM burn-in table implies an Arrhenius activation energy of 0.40 eV, and its 160 h at 125 °C equals about 1556 h at the 60 °C unit limit. Tin whiskers, base-metal-electrode capacitors and plastic packages each have their own controls, and the ECSS power-function rule for pure tin applies to the input path of the EOSAT-1 PDM, which carries 2.67 A at 28.8 V. The PDM declared components list of 90 parts has 18 parts (0.2 of the board) below the proposed Level 2 policy and one unselected part, and the review routes each finding to its owner.

## Problems

**9.1** An in-orbit demonstration mission has a 9-month design life. Which EEE-INST-002 level and which NASA risk class does the duration suggest? What else would you ask before accepting that level for the attitude control computer?

**9.2** A plastic microcontroller has a maximum rated operating temperature of 85 °C. Write its Level 2 screening flow from EEE-INST-002 Section M4 and compute the oven time for static plus dynamic burn-in at the highest permitted temperature.

**9.3** An obsolete voltage reference must be bought from an independent distributor. List the counterfeit-avoidance steps you would apply before the parts enter screening. The lot is 30 parts; how many may fail burn-in and final test before the Level 2 lot is rejected?

**9.4** The two EOSAT-1 PDM paths each fail at 750 FIT. Treating the pair as hot-parallel over 3.0 years, compute the pair reliability with independent paths and with a common-cause fraction β = 0.05 and β = 0.10 representing a shared lot defect. By what factor does the unreliability grow in each case?

**9.5** Compare the burn-in effort for the PDM's plastic parts under Level 2 and Level 3 if the burn-in temperature is limited to 85 °C by the parts' ratings. Which screening steps actually differ between the two levels?

**9.6** Using the EEE-INST-002 PEM burn-in table, compute the activation energy implied by the 105 °C and 70 °C rows.

**9.7** Using the activation energy of Problem 9.6 rounded to 0.40 eV, compute the acceleration factor between 125 °C and 60 °C, and the hours at 60 °C equivalent to 160 h at 125 °C.

**9.8** Draft the DCL for the EOSAT-1 UHF beacon receiver from a public data sheet of a CubeSat UHF transceiver. Which columns can you not fill from the data sheet, and what does that tell you about treating the radio as an off-the-shelf item under ECSS-Q-ST-20-10C?

### Answers

**9.1** Level 3 (EEE-INST-002: less than 1 to 2 years); risk class C or D (less than 2 years; less than 1 year). Ask whether the computer is a single point of failure, whether it is cold-redundant with parts from one lot, and what radiation data exist.

**9.2** External visual and serialisation; 20 temperature cycles; radiography; C-SAM; electrical measurement at 25 °C and at the rated extremes; engineering review; static burn-in 590 h at 85 °C; post-burn-in electrical; dynamic burn-in 590 h; final electrical at 25 °C and the extremes; PDA at most 10 %; external visual and packing. Oven time 1180 h, 49.2 days.

**9.3** Buy-source check and certificate of conformance; visual inspection for resurfacing, remarking, lead rework; marking and date-code check against the manufacturer; DPA and electrical characterisation on a sample before screening; nonconformance report and alert if suspect. At most 3 rejects (10 % of 30).

**9.4** Path reliability 0.98047; pair 0.999619 independent; 0.99867 with β = 0.05 (unreliability × 3.49); 0.997721 with β = 0.10 (unreliability × 5.98).

**9.5** Burn-in is the same at both levels: 590 h static plus 590 h dynamic, 49.2 days. Level 2 adds 10 temperature cycles (20 against 10) and electrical measurements at the minimum and maximum rated temperatures before burn-in; the PDA limit is 10 % at both.

**9.6** $E_a$ = 0.397 eV.

**9.7** Acceleration factor 9.72; 1556 h at 60 °C.

**9.8** Typically missing: part-level grades, lot and date codes, lead finishes, radiation data and screening history. The radio is an off-the-shelf item whose internal parts are outside the project's control, so assurance rests on the supplier's data package, heritage and unit-level acceptance testing under ECSS-Q-ST-20-10C, and the residual risk is recorded rather than removed.
