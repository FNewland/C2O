# Chapter 2 — Reading a Launch Vehicle User's Guide

> **Recommended background.** Chapter 1 of this volume. Requirements and verification methods at the level of D1, *Concurrent Spacecraft Design*, chapter 14, or D2, *Space Systems Engineering*. Keep three open documents to hand: the SpaceX *Rideshare Payload User's Guide*, version 11 [SXRPUG], the SpaceX *Falcon User's Guide* [SXFUG] and the Arianespace *Vega C User's Manual* [VEGACUM]. MIT OpenCourseWare 16.851, lecture 1, is further reading on launch-vehicle performance [MITOCW16851].

The user's guide is where a launch provider tells its customers what its vehicle does, what it will do to their spacecraft and what it requires of them. It is the first document a spacecraft team reads seriously after choosing a route, and the one it returns to most often until launch. It is also long (the SpaceX rideshare guide runs to well over a hundred pages), written for a range of customers from 1U CubeSats to microsatellites of several hundred kilograms, and organised for the provider's convenience.

This chapter teaches how to read a guide efficiently and turn it into something a project can manage: a set of spacecraft requirements, each tied to a clause, a design value, a verification method and an owner. The worked example extracts the clauses of the SpaceX rideshare guide that bind EOSAT-1 and writes the first twenty lines of EOSAT-1's launch compliance matrix, which Chapter 11 closes with evidence.

## Learning objectives

By the end of this chapter you will be able to:

1. Locate in any launch vehicle user's guide the sections on performance, environments, interfaces, safety, mission integration and the launch campaign.
2. Translate a guide's clause into a spacecraft requirement with a verification method.
3. Compare how two guides state the same parameter and explain what the difference means for a spacecraft designed against one of them.
4. Write a compliance-matrix line that names the clause, the requirement, the design value checked, the verification method and the status.

---

## 2.1 What a user's guide is for, and what it does not promise

A user's guide is a marketing and planning document with engineering content. It describes the vehicle's standard service: its performance to typical orbits, its standard interfaces, the environments it produces at those interfaces, the safety rules its range and its own engineers apply, and the documents and reviews its mission-integration process needs. It allows a customer to judge feasibility before any contract exists, and it is the baseline from which the mission-specific documents are written.

It does not commit the provider to anything for a particular flight. The commitment comes later, in two documents. The launch service agreement is the contract: scope, price, milestones, liability (Chapter 6). The interface control document (ICD) for the mission records the agreed interface for one spacecraft on one flight, including any deviations from the guide (Chapter 5). European practice uses its own vocabulary for the same pair: the Vega C manual describes an application to use the vehicle, the *Demande d'Utilisation Arianespace* (DUA), which the customer submits to start the process, and an interface control document, the *Document de Contrôle des Interfaces* (DCI), that becomes the mission's binding interface [VEGACUM]. The ECSS interface-management standard treats the launcher interface in the same spirit, pointing to the launcher user manual as the starting point for that interface [E102403].

For a spacecraft team, the guide's status has practical consequences.

**The guide changes.** The SpaceX rideshare guide used in this volume is version 11 of August 2026 [SXRPUG]; earlier versions differed in their test-level tables and notching rules. A team designing against a guide records the version, checks for new versions at each review, and expects the mission ICD to reference a specific version.

**Typical values are not guarantees.** A guide's environments are maximum predicted environments for the vehicle's standard configuration. A particular flight may be better or worse; the mission ICD and, for rideshare, the integrator's coupled-loads results tell the team what it will actually see.

**Some clauses are negotiable, most are not.** Performance, injection accuracy and the mission timeline can sometimes be adjusted by contract. Safety rules almost never can, because they protect the provider and the other customers, and they flow down from range-safety authorities the provider does not control.

---

## 2.2 Performance and orbits

The performance section tells a customer what mass the vehicle can carry to which orbit, how accurately it injects, and in what state it releases payloads. For a dedicated-launch guide [SXFUG] the performance curves are the heart of the section: capacity against altitude for several inclinations. For a rideshare guide the mass per port and per dispenser slot matters more than the vehicle's total capacity, and each flight fixes its own orbit.

Two items in this section translate directly into spacecraft requirements.

**Injection accuracy.** The dispersions in altitude, inclination and node at separation. Chapter 1 showed that for EOSAT-1 these decide the long-term LTAN drift and that the spacecraft cannot correct inclination (finding V2-DR-01). The compliance line records the provider's figure, EOSAT-1's tolerance and, if they disagree, the contractual remedy.

**Separation conditions.** The relative velocity and the angular rates with which the spacecraft leaves. The SpaceX rideshare guide asks payloads to target a separation velocity between 0.3 and 1.0 m/s, notes that containerised deployments such as CubeSats may exceed 1.0 m/s, and asks microsatellites to keep their tip-off rate below 5° per second in any direction [SXRPUG 3.3.2]. For a CubeSat in a dispenser, both numbers are set by the dispenser, so the compliance line points to the dispenser specification: EXOpod Nova ejects at between about 1.2 and 2.4 m/s depending on mass, and expects tip-off rates below 10° per second [EXONOVA 2.4, 2.5]. Chapter 4 explains why.

---

## 2.3 The payload adapter and the fairing or rideshare volume

A dedicated-launch guide describes the payload attach fitting, its bolt pattern or clamp band, the usable volume inside the fairing and the electrical and RF links available through the fitting [SXFUG]. A rideshare guide describes the ports to which payloads or dispensers bolt, the allowable mass and CG per port, and the volume each port may occupy. The Vega C manual describes two European rideshare configurations, the Small Spacecraft Mission Service (SSMS) dispenser structure and the VAMPIRE adapter [VEGACUM].

A CubeSat team rarely deals with this section directly. The dispenser takes the port interface; the CubeSat sees only the dispenser's rails, switches and envelope. The section still matters for two reasons. It explains the loads and the environments the dispenser passes on, and it states who supplies what: whether the dispenser is provided by the launch provider, by an integrator, or by the customer, and whether any umbilical or telemetry line from the dispenser reaches the vehicle. EXOpod Nova, for instance, offers no standard umbilical to the spacecraft and treats custom connections case by case [EXONOVA 5.4]. A CubeSat in that dispenser must therefore be fully charged and configured before close-out, with no means of charging or monitoring from outside (Chapter 12).

---

## 2.4 Environments

The environments section states, for each kind of load, the maximum predicted environment (MPE) at the payload interface. The SpaceX rideshare guide gives quasi-static load factors for CubeSat dispenser assemblies [SXRPUG Table 4-1], a sine environment [Table 4-2], acoustic levels [Tables 4-3, 4-4], shock response spectra [Table 4-5], a random-vibration MPE [Table 4-6], the rate of pressure decay in the fairing during ascent [4.1.8], thermal boundary conditions [Table 4-11], and the temperature, humidity and cleanliness of the processing and pad environments [Table 4-12]. Chapter 3 turns these into a verification plan.

Reading this section well means checking five things for each environment.

1. **Where it applies.** At the payload interface, at the dispenser interface, or inside the dispenser. The rideshare guide's quasi-static factors apply to dispenser assemblies with at least 20 kg of combined CubeSat mass [SXRPUG Table 4-1]; a CubeSat inside such an assembly sees the same factors at the rail interface, but the guide's numbers are for the assembly.
2. **Which statistic.** The random MPE in the rideshare guide is a P95/50 level, the level not exceeded with 95 % probability, estimated with 50 % confidence [SXRPUG Table 4-6]. Test standards add margins to such a statistic (Chapter 3).
3. **Which direction.** Axial and lateral levels often differ; the guide's axes are the vehicle's, and the spacecraft's axes in the dispenser must be mapped to them.
4. **What test the guide requires.** The rideshare guide states the random-vibration testing it expects of containerised CubeSats, including a protoflight test of a flown unit at no less than the MPE for one minute per axis [SXRPUG Table 6-2].
5. **Which version.** As above, test-level and notching rules have changed between versions of the same guide.

Different guides present the same environment differently. The Falcon guide places environments in its fifth section and describes them for a primary payload on the standard attach fitting [SXFUG]; the Vega C manual spreads the mechanical environment over subsections 3.2.1 to 3.2.8, from quasi-static loads to shock [VEGACUM]; the rideshare guide gives separate values for dispenser assemblies and for larger rideshare payloads. A spacecraft qualified against one guide is not automatically compliant with another, and Problem 2.1 asks you to list the differences.

---

## 2.5 Safety requirements

The safety section is where a guide is least negotiable. It lists the hazardous systems the provider controls (batteries, pressure vessels and pressurised components, propellants, ordnance, radio transmitters, deployable mechanisms, magnetic and radioactive materials) and, for each, the design rules, the test evidence and the documentation required. Chapter 7 works through the process; at this point the task is to find the clauses that touch the spacecraft and record them. For EOSAT-1, four groups of safety clauses apply.

**Pressure vessels.** The rideshare guide classifies any pressurised system storing more than 20 000 J, or with a maximum expected operating pressure (MEOP) above 100 psid (6.9 bar differential), as a pressure vessel [SXRPUG 5.5.2, Table 5-7], and sets design and test factors for vessels that are not certified to US Department of Transportation rules: proof at 1.5 × MEOP and burst at 2.0 × MEOP [Table 5-6].

**Propellant inhibits.** Systems whose inadvertent release could be catastrophic, and all hypergolic systems, need three independent inhibits; other systems need at least two; and a single electrical command that opens two valves in series counts as one inhibit [SXRPUG 5.5.7].

**Inhibit verification.** The guide requires the power inhibits to be verified during random vibration, with flight-like battery charge and with remove-before-flight items removed, and evidence such as boot logs showing that nothing powered up; the shut-off must come from the mechanical separation signal and not from a software delay [SXRPUG 6.7.7].

**Transmitters.** A transmitter may turn on only after a delay that depends on its effective isotropic radiated power (EIRP) and the separation velocity [SXRPUG Table 4-10]. The guide's rows for a 1 W EIRP transmitter ask for 19 s at 0.3 m/s, 11 s at 0.5 m/s, 6 s at 1.0 m/s, 3 s at 2.0 m/s and 2 s at 5.0 m/s. Multiplying each delay by its velocity gives 5.7, 5.5, 6.0, 6.0 and 10.0 m, so the table encodes a stand-off distance of about 6 m for a 1 W transmitter, rounded up at high velocity. Transmitters centred in the guide's Bands 1 to 6, 2206 to 2387.5 MHz, must stay silent until the end of the launch vehicle's mission, usually at least 3 600 s after the first deployment on a single-stop mission.

The same section of a rideshare guide also restricts the spacecraft's behaviour after release, because a mechanism or manoeuvre near the upper stage and the other payloads is a collision hazard. The SpaceX guide requires appendage deployment and attitude manoeuvres to wait at least 120 s after separation, asks for a bounding hard-body radius if an appendage deploys within the first 24 hours, and requires propulsive manoeuvres and secondary deployments to wait at least seven days [SXRPUG 3.3.4].

The CubeSat Design Specification adds its own flow-down when a dispenser provider applies it, including a 30-minute wait before deployables and a 45-minute wait before RF transmission [CDS14 2.4.4, 2.4.5]. Where two documents bind the same behaviour, the stricter governs, and the compliance matrix records both.

---

## 2.6 Mission integration: documents, reviews and milestones

The mission-integration section sets out who does what, when. In the SpaceX rideshare guide a milestone chart runs from eight months before launch (L-8 months) to launch [SXRPUG Fig. 1-2]. The guide states that range-safety and launch-campaign planning begin about six months before launch, that the ICD is signed before delivery to the launch site, that a launch-campaign readiness review is held before the payload ships, and that every deployed object must be registered with the US Space Force's 18th Space Defense Squadron and with SpaceX's space-traffic coordination no later than L-2 months [SXRPUG 1.2].

These milestones become schedule constraints on the spacecraft project. A university team has to work backwards from them: if the safety data package is due at about L-6 months, the battery and pressure-vessel test evidence must exist before then, which fixes when the battery screening and the tank proof test happen (Chapters 8, 9). EOSAT-1's reference campaign timeline [EXTENSION X7] ships the spacecraft to the integrator at L-60 days and registers it at L-60 days, which meets the L-2 months registration rule with no margin; Chapter 12 develops the campaign and Chapter 6 the contract milestones.

The Vega C manual describes the same flow with European names and durations for the campaign phases [VEGACUM], and NASA's *CubeSat 101* gives the process for CubeSats launched through the CubeSat Launch Initiative, with delivery to the integrator between four weeks and six months before launch [CS101]. Problem 2.4 asks you to turn such a chart into a project schedule.

---

## 2.7 From the guide to the mission ICD

The guide describes a family of interfaces; the mission ICD fixes one. The path from one to the other is a sequence of narrowing steps.

1. The team reads the guide and records each clause that could bind its spacecraft.
2. It writes the clause as a spacecraft requirement in its own words, with a number where the guide gives one, and assigns the requirement to a subsystem owner.
3. It checks each requirement against the design, using the configuration values that define the spacecraft, and records compliant, non-compliant or open.
4. For each non-compliance it chooses between changing the design, asking for a deviation (a planned departure agreed before the fact) or a waiver (acceptance of a departure discovered after the fact), and records the choice.
5. The agreed values, including deviations, go into the mission ICD, which the provider and the customer sign.

The compliance matrix is the working tool for steps 1 to 4. ECSS calls the corresponding verification record the verification control document [E1002]; NASA practice uses a verification matrix [NASASEH]. Whatever the name, the content is the same: one line per requirement, with its source, its verification method and its status. Chapter 5 takes the agreed values into the ICD; Chapter 11 closes each line with evidence.

Figure 2.1 maps the parts that a dedicated-launch guide, a rideshare guide and a European user's manual share.

![Figure 2.1](figures/out/fig_v2_02_1_guide_anatomy.png)

**Figure 2.1** — Anatomy of a user's guide. The six functional parts are common to a dedicated-launch guide, a rideshare guide and a European user's manual, although the order and names differ; the right-hand column gives the chapter of this volume that treats each part.

---

## 2.8 Building a compliance matrix

### 2.8.1 What one line contains

A compliance line answers five questions.

- **Where does the requirement come from?** The document, version and clause.
- **What does it require?** A paraphrase in the team's words, with numbers.
- **What design value is checked against it?** A named configuration value, drawing number or analysis, never a description from memory.
- **How will compliance be shown?** A verification method.
- **What is the status?** Compliant, not compliant, or open, with the action and owner if not compliant or open.

ECSS recognises four verification methods: test (T), analysis (A), review of design (R) and inspection (I) [E1002]. NASA uses test, analysis, inspection and demonstration (D) [NASASEH]. A line may need more than one method; the inhibit-verification clause, for example, needs inspection of the circuit and a test during vibration.

### 2.8.2 Naming the design value

The single habit that most improves a compliance matrix is to name the configuration value checked, in a form someone else can look up. For EOSAT-1 that means a file and key in `sim/configs/eosat1/`, an extension number from this volume, or a value in another volume of the series. A line that says "antenna deploys after 30 min" can be wrong without anyone noticing; a line that says "antenna at `simulation.yaml` `phases.separation_timer_s` = 1800 s" can be checked by a script, and the worked example below was generated that way (`ch02_users_guide.py`), so the matrix and the configuration cannot drift apart.

### 2.8.3 Status, deviations and owners

Most lines in a first matrix are open: the design value exists but the evidence does not. That is normal at the start of the launch interface work. What matters is that every non-compliant line has an owner and a planned resolution, and that every open line has an event, a test or an analysis, at which it will close. A matrix with no non-compliant lines at the first pass usually means the team has not read the guide closely enough.

Figure 2.2 follows one clause, the seven-day propulsion rule, from the guide to its compliance line.

![Figure 2.2](figures/out/fig_v2_02_2_clause_to_line.png)

**Figure 2.2** — From a guide clause to a compliance line, using the seven-day propulsion rule and EOSAT-1's phase-gated propulsion interlock as the example.

---

## 2.9 Worked example: the first twenty lines of EOSAT-1's launch compliance matrix

**Inputs.** The SpaceX *Rideshare Payload User's Guide*, version 11 [SXRPUG], read on 2026-12-01; the EXOpod Nova user manual [EXONOVA]; the CubeSat Design Specification Rev. 14.1 for the clauses the dispenser provider flows down [CDS14]; the EOSAT-1 configuration in `sim/configs/eosat1/` (`simulation.yaml`, `subsystems/prop.yaml`, `subsystems/ttc.yaml`, `subsystems/eps.yaml`, `geometry.yaml`) and the LEOP manual (`manual/09_leop.md`); extensions X2, X4 and X7 of this volume; the series baseline protoflight level.

**Method.** Read the guide's sections in the order of Figure 2.1 and extract every clause that binds a containerised CubeSat. For each, compute or read the EOSAT-1 value with `analysis/ch02_users_guide.py`, which loads the YAML files directly, and assign a method and a status. Five of the checks need small calculations, worked here.

**Check 1: appendage and attitude timing.** The antenna burn wire fires when the separation timer expires at 1 800 s (`simulation.yaml`); the guide's limit is 120 s, so the margin is 1 680 s. The earliest solar-wing deployment in the LEOP plan is at T+2 h (`manual/09_leop.md`), 7 080 s after the 120 s limit. The attitude control system stays off until the operators command detumble during the sequential power-on card (LEOP-007), which needs a ground contact.

**Check 2: hard-body radius.** The wings deploy within the first 24 hours (T+2 h to T+14 h), so the guide asks for a bounding hard-body radius. With both wings deployed, each two panels of 209 mm extending outward from the ±Y faces (`geometry.yaml`), the span along Y is

$$s_Y=226+4\times209=1\,062\ \mathrm{mm}$$

In the X–Z plane the larger of the bus half-diagonal, $\sqrt{50^2+183^2}=190$ mm, and the half-length of a wing panel along Z, 171 mm, bounds the body at any drive angle. The radius of the sphere about the geometric centre that encloses the deployed spacecraft is

$$r_{HB}=\sqrt{531^2+190^2}=564\ \mathrm{mm}$$

against 221 mm for the stowed bus. The UHF dipole's deployed length is not in the configuration and must be added when the antenna supplier gives it. A half-wave dipole at 437.5 MHz is 343 mm from tip to tip, so each tip lies about 171 mm from its feed; the 564 mm radius holds if the feed sits on the bus, but the supplier's drawing decides.

**Check 3: seven-day propulsion rule.** The propulsion arm interlock requires the spacecraft phase to be at least 6, NOMINAL (`prop.yaml` `interlocks.min_phase`). The LEOP plan declares NOMINAL between T+48 h and T+72 h (`manual/09_leop.md`). From that moment until T+168 h, a window of 96 to 120 hours, every on-board interlock that blocks a burn can be satisfied, and only the operators' knowledge of the rule prevents a manoeuvre.

**Check 4: transmitter delay and restricted bands.** The UHF beacon radiates 1.0 W into a 0 dBi dipole, an EIRP of 30 dBm (`ttc.yaml` `beacon`). At the assumed separation velocity of 1.5 m/s the guide's 1 W rows give 4.5 s by linear interpolation between the 1.0 and 2.0 m/s rows; the conservative reading takes the slower row, 6 s. EOSAT-1's first emission is at 1 900 s, 317 times the conservative delay. The S-band downlink at its highest power reaches 40 dBm EIRP (5 W into a 3 dBi patch, `ttc.yaml`), so the 40 dBm row of Table 4-10 governs it; the S-band transmitter is off until a ground contact, long after any delay in that table. The S-band carrier is at 2 200.0 MHz with an occupied bandwidth of 100 kHz at the highest data-rate tier (`ttc.yaml`), so its upper edge is at 2 200.05 MHz, 5.95 MHz below the lower edge of Band 1. EOSAT-1 does not transmit in the restricted bands.

**Check 5: pressure vessel.** The tank's MEOP is 24.86 bar absolute in the hot pad case (NUMBERS H2c; Chapter 9), 23.85 bar differential, well above the 6.9 bar differential threshold, while the stored energy of 863 J with nitrogen pressurant is far below 20 000 J. The MEOP criterion alone makes the tank a pressure vessel, and Table 5-6 asks for a proof test at 37.3 bar and a demonstrated burst capability of 49.7 bar.

**Result.** Table 2.1 is the matrix as generated.

**Table 2.1** — First twenty lines of EOSAT-1's launch compliance matrix against the SpaceX rideshare guide v11, with two flow-downs from the dispenser and the CDS. Methods: A analysis, T test, I inspection. Generated by `analysis/ch02_users_guide.py` from `sim/configs/eosat1/`.

| No. | Source clause | Requirement (paraphrased) | EOSAT-1 value checked | Method | Status |
|---|---|---|---|---|---|
| L-01 | RPUG 3.3.2 | Separation velocity 0.3–1.0 m/s; containerised CubeSats may exceed | 1.5 m/s from the dispenser (assumption A5) | A | Compliant by the containerised exception; value fixed in the dispenser ICD |
| L-02 | EXONOVA 2.5 | Tip-off below 10 °/s per axis (dispenser expectation) | `aocs.yaml` B-dot swept from 14 °/s | A | Compliant: detumble analysed beyond the expected rate (Chapter 4) |
| L-03 | RPUG 3.3.4 | No appendage deployment before 120 s after separation | Antenna at 1 800 s (`simulation.yaml`) | T, I | Compliant, margin 1 680 s; day-in-the-life test |
| L-04 | RPUG 3.3.4 | No attitude manoeuvre before 120 s | AOCS off until commanded (card LEOP-007) | I, T | Compliant: no actuator powered before first contact |
| L-05 | RPUG 3.3.4 | Hard-body radius if an appendage deploys within 24 h | Wings T+2 h to T+14 h (`manual/09_leop.md`) | A | Supply 564 mm bounding radius; add UHF dipole when known |
| L-06 | RPUG 3.3.4 | No propulsive manoeuvre before 7 days | `prop.yaml` `interlocks.min_phase` = 6; NOMINAL at T+48–72 h | I, A | Not compliant by design alone: flight rule or later gate (V2-DR-02) |
| L-07 | RPUG 1.2 | Register all deployed objects with 18 SDS by L-2 months | Registration at L-60 d [EXTENSION X7] | I | Compliant if X7 holds; no margin |
| L-08 | RPUG Table 4-10 | Transmitter turn-on delay by EIRP and separation velocity | UHF 30 dBm EIRP; first RF at 1 900 s | A | Compliant: table asks for about 6 s at 1 W |
| L-09 | RPUG Table 4-10 | No transmission in Bands 1–6 (2206–2387.5 MHz) before end of mission | S-band downlink 2 200.0 MHz, upper edge 2 200.05 MHz | A, T | Compliant, 5.95 MHz below Band 1 |
| L-10 | RPUG 6.7.7 | Inhibits verified during random vibration, flight-like battery charge, RBF removed | Three separation switches [EXTENSION X2] | T | Open: test planned (Chapters 10, 11) |
| L-11 | RPUG 6.7.7 | Power shut-off driven by the mechanical separation signal, not software | X2 switches in the power path | I, T | Compliant by architecture; verify in the day-in-the-life test |
| L-12 | RPUG Table 6-2 | Random vibration of a flown CubeSat not below the MPE, 1 min per axis | Protoflight 8.19 grms (series baseline) | T | Compliant: test level above the 5.57 grms MPE |
| L-13 | RPUG Table 4-1 | Quasi-static 10 g axial, 17 g lateral (dispenser assembly) | 12.378 kg at the CG | A | Compliant per S1 margins (Chapter 3) |
| L-14 | RPUG Table 4-2 | Sine MPE 1.4 g axial, 1.5 g lateral, 5–100 Hz | First-mode goal 100 Hz (S1 E-07) | A, T | Compliant if the survey confirms the first mode above 100 Hz |
| L-15 | RPUG Table 4-5 | Shock: launch-vehicle environment and separation-system limit | No system shock test; random-test spectrum as an equivalent SRS compared with the interface spectrum (S1 E-05); basis to be checked against RPUG 6.1 | T, A | Open: dispenser shock data to be obtained; decision not to run the advised test to be put to the provider |
| L-16 | RPUG 4.1.8 | Fairing pressure decay 2.8 kPa/s nominal (4.5 kPa/s for up to 5 s) | Vent paths for internal volumes | A | Open: venting analysis (Chapter 3) |
| L-17 | RPUG Table 4-12 | Processing 15–25 °C, 30–65 % RH; transport and pad 15–30 °C, 0–65 % RH | Battery and imager storage limits | A, I | Compliant if inside the S2/S3 storage ranges (to confirm) |
| L-18 | RPUG Table 5-7 | Pressure vessel if > 20 000 J or MEOP > 6.9 bar differential | MEOP 24.86 bar abs; energy 863 J (N₂) | A | Pressure vessel by MEOP: full vessel process applies (Chapter 9) |
| L-19 | RPUG Table 5-6 | Proof 1.5 × MEOP, burst 2.0 × MEOP (vessel not DOT-certified) | Proof 37.3 bar, burst 49.7 bar | T | Open: tank qualification data needed |
| L-20 | RPUG 5.5.7; CDS 2.4.5 | Propellant inhibits (two, three if catastrophic); CDS: no RF before 45 min | Three inhibits [EXTENSION X4]; first RF at 31.67 min | A, T | Inhibits compliant; RF timing not compliant with CDS 2.4.5 (H4, V2-DR-16, Chapter 10) |

Of the twenty lines, nine are compliant now, four are compliant subject to a check that is planned (L-07, L-11, L-14, L-17), five are open pending evidence (L-10, L-15, L-16, L-19 and the radius addition in L-05), and two record non-compliances: the seven-day rule (L-06) and the CDS 45-minute RF rule (L-20). L-20 would be cleaner as two lines, one per clause; it is kept together here to show how a combined line hides a non-compliance inside a compliant one, which is a reason to split it in the project's own matrix.

**Design-review finding V2-DR-02: the propulsion phase gate does not enforce the seven-day rule.** The guide forbids propulsive manoeuvres for seven days after separation [SXRPUG 3.3.4]. EOSAT-1's only on-board gate on arming is the NOMINAL phase (`prop.yaml` `interlocks.min_phase` = 6), which the LEOP plan reaches at T+48 h to T+72 h, leaving 96 to 120 hours in which nothing on board prevents a burn. The other interlocks (iodine reservoir at 80–110 °C, iodine above the 19 g residual, a healthy neutraliser, attitude mode and error, state of charge, no eclipse) are engineering checks that a commissioned spacecraft meets; with the former module they were the catalyst-bed temperature and the tank pressure. The iodine thruster's 13-minute reservoir warm-up is itself commanded, so it adds no time-based protection. Options: (a) a flight rule in the operations plan, with a NO-GO entry on the manoeuvre card until T+168 h, cheap but resting on procedure alone; (b) a time-since-separation interlock in flight software, an extra arm condition evaluated against the on-board time of separation, which turns the rule into a design feature at the cost of a software change and a test (S7, *Flight Software*); (c) delaying the NOMINAL declaration to T+168 h, which ties an operations milestone to a launch rule and delays the first images. Option (b) with (a) as the interim control is the recommendation; the evidence for the gap is Check 3 above. A collision-avoidance manoeuvre in the first week would need coordination with the launch provider and 18 SDS in any case [SXRPUG 3.3.4].

**Sanity check.** Three cross-checks support the matrix. The transmitter-delay rows reduce to a near-constant stand-off of about 6 m, so the interpolation between rows is physically reasonable. The pressure-vessel values reproduce the volume's baseline (NUMBERS H2c and H2f). And the timing values reproduce the separation sequence O1 teaches in its LEOP chapter, where the first beacon arrives about 31 minutes after separation.

---

## Summary

A launch vehicle user's guide describes a family of interfaces and the provider's standard service; the mission ICD and the contract make it binding for one flight. Every guide has the same six parts (performance, interfaces, environments, safety, mission integration and the launch campaign), though the names and order differ, and a rideshare guide adds rules for dispensers and for behaviour after release. Reading a guide well means recording, for each clause, where it applies, which statistic and axes it uses, what test it requires and which version of the guide it comes from.

The compliance matrix turns the guide into managed work: one line per requirement, naming the clause, the design value checked by file and key, the verification method and the status. EOSAT-1's first twenty lines against the SpaceX rideshare guide show nine lines compliant, nine open or conditional, and two non-compliances: the seven-day propulsion rule, which the NOMINAL phase gate does not enforce (V2-DR-02), and the CDS 45-minute RF rule, which Chapter 10 treats.

---

## Problems

**2.1** Using the Falcon user's guide [SXFUG] and the Vega C user's manual [VEGACUM], list five differences in how the two documents state the launch environment (where the levels apply, the statistic, the axes, the test required, the format of the spectra). For each, say what a spacecraft team must do if it qualified against one and is moved to the other.
*Answer guide: compare section placement (Falcon section 5; Vega C 3.2.1–3.2.8), the interface at which levels apply (attach fitting vs adapter or SSMS structure), whether random vibration is stated at the interface or replaced by acoustics, the probability statistic, and the shock definition (separation-system vs launcher events). Each difference becomes a delta qualification or an analysis line in the matrix.*

**2.2** Write compliance lines for the transmitter-delay clause for both EOSAT-1 transmitters, assuming a separation velocity of 1.5 m/s. Include the EIRP, the table row used, the delay required and EOSAT-1's actual delay.
*Answer: UHF beacon, 30 dBm EIRP, 1 W rows, 4.5 s interpolated (6 s conservative), actual 1 900 s, compliant, method A plus day-in-the-life T. S-band, up to 40 dBm EIRP, 40 dBm row of Table 4-10, actual first S-band emission only after ground command at first contact, compliant, method A and I (bootloader holds the PA off). Also record that the S-band carrier is 5.95 MHz below Band 1.*

**2.3** Identify the EOSAT-1 configuration values that make the seven-day propulsion rule a non-compliance, state the size of the gap, and propose a design control and an operational control.
*Answer: `prop.yaml` `interlocks.min_phase` = 6 and the LEOP plan's NOMINAL at T+48–72 h; gap 96–120 h. Design control: a time-since-separation arm interlock of 168 h in flight software. Operational control: a flight rule and a NO-GO line on the manoeuvre card until T+168 h.*

**2.4** Convert the reference campaign of extension X7 and the rideshare guide's milestones (planning from about L-6 months, registration by L-2 months, ICD signed before delivery, readiness review before shipping) into a Gantt chart for a university team with a final integration review three months before launch. Which activity has no float?
*Answer guide: registration at L-60 d coincides with the L-2 months limit and with shipping (X7 ships at L-60 d), so registration data (orbit, objects, identifiers) must be ready before the ship date with zero float; the safety data package must precede range-safety planning at about L-6 months, which drives battery and tank test dates.*

**2.5** Explain why a launch provider publishes a separate rideshare guide in addition to its main user's guide, and why a CubeSat team must also read the dispenser's manual.
*Answer guide: the rideshare guide covers shared-mission rules (post-release timing, transmitter delays, co-payload hazards, dispenser-assembly environments and documentation for many payloads) that do not arise for a single primary; the dispenser manual sets the CubeSat's actual mechanical and electrical interface, ejection velocity and tip-off, which the launcher guide delegates.*

**2.6** A 1 W transmitter is ejected at 0.4 m/s. Find the turn-on delay from the guide's 1 W rows by linear interpolation, and the corresponding stand-off distance.
*Answer: 15.0 s (between 19 s at 0.3 m/s and 11 s at 0.5 m/s); 6.0 m.*

**2.7** If only one panel of each EOSAT-1 wing deployed (a partial deployment), what bounding hard-body radius should be reported? Why does a provider care about the radius of a spacecraft whose appendage deploys hours after separation?
*Answer: 374 mm (span 644 mm). Released objects separate slowly: a 1.5 m/s along-track difference opens about 25.5 km per orbit (Chapter 13), so for the first hours the cluster of payloads and the upper stage are close enough that conjunction screening uses each object's hard-body radius.*

**2.8** What is the highest S-band carrier frequency EOSAT-1 could use at its highest data-rate tier (100 kHz occupied bandwidth) without any part of its signal entering Band 1 of the rideshare guide?
*Answer: 2 205.95 MHz.*

---

## References

Keys refer to `SOURCES.md`.

- [CDS14] Johnstone, A. (The CubeSat Program, Cal Poly SLO), *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, February 2022.
- [CS101] NASA CubeSat Launch Initiative (prepared by Cal Poly CubeSat Systems Engineer Lab), *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, October 2017.
- [E1002] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018.
- [E102403] ECSS, *Space engineering — Interface management*, ECSS-E-ST-10-24C Rev.1, 15 November 2024.
- [EXONOVA] Exolaunch GmbH, *EXOpod Nova User Manual — Advanced Cubesat Deployment System*, Rev. 1.2, June 2024.
- [MITOCW16851] Miller, D., Keesee, J., *16.851 Satellite Engineering*, MIT OpenCourseWare, Fall 2003, lecture 1 "Launch Systems". Licence CC BY-NC-SA 4.0.
- [NASASEH] Hirshorn, S. R., Voss, L. D., Bromley, L. K., *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, NASA, 2017.
- [SXFUG] Space Exploration Technologies Corp., *Falcon User's Guide*, Version 8, March 2025 (file dated 2025-05-09).
- [SXRPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026.
- [VEGACUM] Arianespace, *Vega C User's Manual*, Issue 0 Revision 0, May 2018.
