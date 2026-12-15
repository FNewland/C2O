# Chapter 5 — Interface Control Documents and the Launch Documentation Set

> **Recommended background.** Chapter 2 (reading a user's guide and writing a compliance line) and Chapter 4 (dispenser fit). ECSS-E-ST-10-24C Rev.1 *Interface management*; NASA Systems Engineering Handbook (NASA/SP-2016-6105 Rev 2), interface management process; *Concurrent Spacecraft Design* (D1), the chapter on CDS compliance and the chapter on reviews.

A small spacecraft meets its launch through paper long before it meets it through rails and switches. The dispenser provider, the launch provider and the range each need to know what the spacecraft weighs, where its centre of gravity sits, what it carries that can burn, burst or transmit, and when it will do each of those things after it leaves the dispenser. They also need to know who promised each of those facts and how the promise will be checked. This chapter is about the documents that carry those promises: the interface requirements that the launch side imposes, the interface control document (ICD) that both sides sign, the spacecraft-side definition that feeds it, and the wider set of deliverables a launch provider expects at fixed dates before launch.

The chapter treats the ICD as a configuration item in its own right. For EOSAT-1 it builds the launch ICD directly from the simulator configuration, so that every number in the ICD carries the path of the file it came from, and the TBD register falls out of the same script. The result is a 29-line draft with four values still to be defined and six still to be confirmed, one line that records a non-compliance, and one design-review finding about values that the configuration states twice and differently.

## Learning objectives

By the end of this chapter, you will be able to:

1. Distinguish the interface requirements document (IRD), interface control document (ICD), interface definition document (IDD) and interface identification document (IID), and state who writes, who approves and who signs each at the launch interface
2. Write the mechanical, electrical, RF, propulsion, thermal and contamination, and operations sections of a CubeSat-to-dispenser ICD, each line with a value, a unit, a source and an owner
3. Run a TBD/TBC register and a change process that bring an ICD from first issue to a signed, frozen baseline before the range-safety submission
4. List the documents a rideshare launch provider expects from a CubeSat customer and place each on an L-minus timeline
5. Explain how the signed ICD becomes the first input to the operations team at separation

---

## 5.1 Interfaces as contracts

### 5.1.1 What crosses the launch interface

An interface is a boundary across which two items exchange something: load, heat, current, data, radio energy, or a constraint on time. At the launch interface the two items are the spacecraft and whatever holds it, which for a CubeSat is a dispenser that is itself bolted to a launcher adapter. The exchanges group as follows.

- **Mechanical.** Mass, centre of gravity, envelope and protrusions; the rail contact surfaces; the loads the dispenser applies in ascent (quasi-static, sine, random and shock, Chapter 3); the ejection impulse and tip-off at separation (Chapter 4).
- **Electrical.** The state of the spacecraft's power system while integrated; the separation switches the dispenser depresses; the remove-before-flight (RBF) pin; any umbilical or charging access (usually none for a CubeSat in a dispenser).
- **Radio frequency.** What the spacecraft could transmit, at what frequency and effective isotropic radiated power (EIRP), and the inhibits and timers that keep it silent until it is allowed to transmit.
- **Fluids and stored energy.** Batteries, pressure vessels and propellants, and their inhibits (Chapters 7 to 10).
- **Operations and environment.** Thermal and humidity conditions in the dispenser, contamination and outgassing, the time line from close-out to separation, and the separation state vector the launch provider delivers afterwards.

Each exchange has two owners: the side that produces it and the side that must accept it. A mass value is produced by the spacecraft team and accepted by the integrator; a quasi-static load is produced by the launcher and accepted by the spacecraft structure. The ICD records both sides of each exchange and the agreement between them.

### 5.1.2 Why the paper matters more than the hardware

A CubeSat team rarely meets the launch provider's engineers. The integrator receives the spacecraft a few weeks before launch, checks it against the ICD, slides it into a dispenser and closes the door. If the ICD says the RBF pin protrudes 6.0 mm and the integrator's fixture assumes that, a pin that protrudes 7.0 mm is found at the fit check or not at all. If the ICD says the spacecraft will not transmit for 45 minutes and it transmits at 31.67 minutes, the launch provider learns of it from a co-passenger's complaint. In both cases the hardware is the same piece of metal it was at the factory; what changed is whether the documents described it.

The systems-engineering literature has a long list of programmes in which interface descriptions were treated as reference material rather than binding commitments, with costly results. The general lesson is that an ICD must be enforced through the contract on both sides of the interface. At the launch interface this happens without any special effort: the rideshare launch service agreement names the user's guide as an applicable document, and the guide in turn requires the customer to review and sign a mission ICD [SXRPUG]. A CubeSat team signs that ICD as a contracting party, so its content binds the team in the same way the price does.

*[Source: [SXRPUG] §1.1, §9.4.1]*

### 5.1.3 Requirements, definitions and agreements

Launch documents contain requirements, definitions and agreements, and mixing them up causes most of the confusion a new team meets.

A **requirement** says what one side must achieve, and is written by the side that needs it. "Payload transmitters shall not radiate until the minimum turn-on delay after separation" is a requirement imposed by the launch provider on the spacecraft [SXRPUG]. So is the CubeSat Design Specification's "no signal for 45 minutes after deployment" [CDS14].

A **definition** says what one side's design is. "EOSAT-1's UHF beacon transmits at 437.5 MHz with 1.0 W RF into a 0 dBi dipole" is a definition, written by the spacecraft team, with no "shall" in it.

An **agreement** says that a definition meets a requirement, and is signed by both sides. "EOSAT-1 first RF emission at T+45.0 min after separation; compliant with the turn-on delay" is an agreement. The ICD is a collection of agreements; the IRD is a collection of requirements; the IDD is a collection of definitions.

---

## 5.2 Interface management in ECSS and NASA

### 5.2.1 The four ECSS interface documents

ECSS-E-ST-10-24C Rev.1 sets out a single process for identifying, specifying, defining, approving, controlling, implementing and verifying interfaces through all project phases, and defines four documents through data requirements descriptions (DRDs) in its annexes [E102403]:

- **Annex A, interface requirements document (IRD).** The requirements that one side places on an interface, issued by the customer of that interface. For the launch interface the launcher user's manual plays this role.
- **Annex B, interface control document (ICD).** The agreed definition of both sides of an interface and the evidence that they are compatible, approved by both sides.
- **Annex C, interface definition document (IDD).** The definition of one side of an interface, issued by that side's supplier. The standard also calls it a single-end ICD.
- **Annex D, interface identification document (IID).** The list of the interfaces that exist in a system, with their owners, used early in a project to make sure no interface is forgotten.

The standard applies wherever there is a contractual relationship across an interface, and it states that between the space segment and the launch segment it covers only the ICD aspects handled under the launcher user manual [E102403]. In practice this means the launch provider does not adopt the ECSS DRD format. It issues its own user's guide (the IRD role) and its own ICD template, and the spacecraft team's ECSS-style IDD feeds that template.

*[Source: [E102403], scope and Annexes A–D, ECSS page checked 2026-12-01]*

Table 5.1 applies the four documents to EOSAT-1's launch interface.

**Table 5.1** — The four interface documents at the EOSAT-1 launch interface.

| Document (ECSS) | NASA equivalent | Launch-interface instance for EOSAT-1 | Issued by | Approved or signed by |
|---|---|---|---|---|
| IID | Interface list in the SEMP / N² diagram | EOSAT-1 interface list (Table 5.2) | EOSAT-1 systems engineer | EOSAT-1 project |
| IRD | Interface requirements document | SpaceX Rideshare Payload User's Guide; EXOpod Nova User Manual; CDS Rev 14.1 where the integrator invokes it | Launch provider; dispenser provider | Issuer (customer accepts it through the launch service agreement) |
| IDD | Single-end ICD / interface definition | EOSAT-1 launch IDD generated from `sim/configs/eosat1/` (§5.7) | EOSAT-1 team | EOSAT-1 project |
| ICD | Interface control document | Rideshare mission ICD and integrator ICD | Launch provider and integrator (templates) | Both sides |

*[Source: [E102403]; [NASASEH] interface management; [SXRPUG] §9.4.1; [EXONOVA]; [CDS14] §1.3–1.4]*

### 5.2.2 The NASA view

The NASA Systems Engineering Handbook treats interface management as one of the technical management processes, run from early concept through to operations, with the ICD maturing at each review and controlled under configuration management once baselined [NASASEH]. The vocabulary is close to ECSS: NASA uses interface requirements documents and ICDs, and an interface definition document for one side's description. The main difference that a CubeSat team notices is the review cadence. A NASA-sponsored CubeSat flying through the CubeSat Launch Initiative meets its mission integrator at a mission readiness review rather than at a formal PDR and CDR, and the ICD maturity is judged there [CS101].

### 5.2.3 The European launch vocabulary

Arianespace's user manuals use French-derived names for the same two documents. The *Document de Contrôle d'Interface* (DCI) is the ICD, and the *Demande d'Utilisation Arianespace* (DUA) is the customer's application, the questionnaire that carries the spacecraft's first description into the mission integration process [VEGACUM]. A team that has learned the ECSS names reads a Vega C manual without difficulty once it knows that the DUA is the first issue of the spacecraft's IDD and the DCI is the ICD.

### 5.2.4 ICD maturity through the life cycle

The usual progression, which both standards share, runs as follows. At the system requirements review the interfaces are identified (the IID exists) and the IRDs are known. At the preliminary design review there is a preliminary ICD, agreed in principle by both owners, with TBD (to be defined) and TBC (to be confirmed) items listed. At the critical design review the ICD is baselined with no TBDs. At acceptance it is updated to the as-built configuration.

A CubeSat team that buys a rideshare slot does not follow this schedule exactly, because the launch side runs its own clock measured in months before launch (§5.4). What carries over is the discipline: every open item is listed, owned and dated, and the ICD is not signed with an open item that the range or the integrator needs.

---

## 5.3 The launch ICD, section by section

This section walks through a CubeSat-to-dispenser ICD in the order most templates use. The aim is to know what each section asks and where the spacecraft team finds the answer. Table 5.2 is the EOSAT-1 interface identification list that sets the scope.

**Table 5.2** — EOSAT-1 launch interface identification list (IID extract).

| ID | Interface | Producer | Acceptor | Kind |
|---|---|---|---|---|
| LI-01 | Spacecraft rails to dispenser rails | EOSAT-1 structure | Dispenser | Mechanical |
| LI-02 | Dispenser loads into spacecraft | Launcher / dispenser | EOSAT-1 structure | Mechanical |
| LI-03 | Separation switches on rail feet | Dispenser (actuation) | EOSAT-1 power | Electrical |
| LI-04 | RBF pin and access port | EOSAT-1 power | Integrator | Electrical / operations |
| LI-05 | RF emission after separation | EOSAT-1 TT&C | Launch provider, co-passengers | RF |
| LI-06 | Battery stored energy | EOSAT-1 power | Range safety | Hazard |
| LI-07 | Pressure vessel and propellant | EOSAT-1 propulsion | Range safety | Hazard |
| LI-08 | Thermal and humidity environment in dispenser | Launcher / integrator | EOSAT-1 thermal | Environment |
| LI-09 | Outgassing and particulate contamination | EOSAT-1 PA | Dispenser, co-passengers | Environment |
| LI-10 | Separation state vector and deployment report | Launch provider | EOSAT-1 operations | Operations |
| LI-11 | Registration and licensing evidence | EOSAT-1 project | Launch provider | Programmatic |

### 5.3.1 Mechanical

The mechanical section fixes mass, centre of gravity, envelope, protrusions, rail properties and the loads. Mass is the value a team gets wrong most often, because it changes until the day the spacecraft is weighed. A rideshare provider asks for mass properties to ±15 % for the first mission integration inputs and to ±1 % for the final inputs when the flyaway mass is 10 kg or more (±5 % below that) [SXRPUG]. For EOSAT-1 at 12.378 kg the final tolerance is ±0.124 kg, which a single unrecorded harness bundle can exceed.

Centre of gravity is given as an offset from the geometric centre in each axis, against a box set by the dispenser (Chapter 4). Envelope and protrusions are given against the dispenser's drawing; the CDS allows a maximum RBF protrusion of 6.5 mm from the rail surface when the pin is inserted [CDS14]. Loads are not defined by the spacecraft team at all: the ICD quotes the user's guide's quasi-static, random and shock levels (Chapter 3) and records the spacecraft's agreement to qualify to them.

### 5.3.2 Electrical

The electrical section describes the power system's state during integration and flight to orbit, the switches and the RBF. The CDS requires the power system to be off from delivery to the launch vehicle until deployment, permits powered battery protection circuitry, and requires at least one deployment switch that, when actuated, electrically disconnects the power system from the powered functions and resets the spacecraft to its pre-launch state, timers included, if it toggles [CDS14]. The rideshare guide adds that all payload systems are off during launch apart from circuits that sense the battery inhibits or isolation [SXRPUG].

A CubeSat ICD therefore lists: battery chemistry, configuration, capacity, voltage range and state of charge at hand-over; the number, location and logic of the separation switches; the RBF location and access; and whether any charging or monitoring is possible after integration. For a dispenser without access windows the answer to the last is "none", and the battery state at close-out is the battery state at separation less storage drain (Chapter 8).

### 5.3.3 Radio frequency

The RF section lists every transmitter and receiver, with frequency, bandwidth, RF power, antenna gain and EIRP; the inhibits that prevent transmission while integrated; and the time after separation at which each transmitter first radiates. The launch provider uses EIRP and separation velocity to look up a minimum turn-on delay [SXRPUG], and the CDS requires at least three independent RF inhibits (a timer does not count as one) and no transmission before 45 minutes after deployment [CDS14].

EIRP is the number that the provider's table uses, and it is easy to quote the wrong one. The radio datasheet gives RF output power; the antenna datasheet gives gain; the EIRP is their product less feed losses, and it depends on the commanded power level. A spacecraft whose transmitter can be commanded to several levels should quote the highest level the software can select, because the turn-on rule concerns what the hardware and software could do, whatever the operations plan intends.

### 5.3.4 Propulsion and pressurised systems

The propulsion section gives propellant and pressurant type and mass, tank volume, loading pressure and temperature, maximum expected operating pressure (MEOP), design and test factors, and the inhibits on propellant release. The rideshare guide asks for the MEOP derivation, piping and instrumentation diagrams, parts list and fluids as part of the pressure-system documentation [SXRPUG]. Chapter 9 derives EOSAT-1's MEOP; here the ICD simply records the value and its status.

### 5.3.5 Thermal and contamination

The thermal section exchanges two kinds of number: the environment the dispenser imposes (temperature and humidity ranges from integration to separation) and the spacecraft's limits (maximum battery and tank temperatures, minimum survival temperatures). The contamination section states that materials meet the outgassing limits (total mass loss at most 1.0 % and collected volatile condensable material at most 0.1 % in the CDS [CDS14]) and lists the vacuum-exposed materials, which the rideshare guide asks for in a contamination report [SXRPUG].

### 5.3.6 Operations

The operations section covers the time line from close-out to separation, any constraints on the spacecraft after separation (the rideshare guide's 120 s delay before appendage deployment and seven days before propulsive manoeuvres [SXRPUG]), the format and timing of the separation state vector (Chapter 13), and the registration of the spacecraft with the 18th Space Defense Squadron. The rideshare guide requires registration no later than L-2 months, and delivers its separation state vectors in a CCSDS orbit parameter message (OPM) layout in its Appendix E [SXRPUG; CCSDS502].

*[Source: [SXRPUG] §1.2, §3.3.4, §6.7, §7.6, §9.5.7, App. E, Table G-3; [CDS14] §2.1.7, §2.3.1–2.3.7, §2.4.4–2.4.5]*

---

## 5.4 The documentation set and its milestones

### 5.4.1 What the launch provider expects

A rideshare provider's deliverables table sets out what the customer owes and when. For the SpaceX rideshare programme the customer deliverables group as follows [SXRPUG]:

- **Contract and kick-off.** Technical points of contact at agreement signature; an export-control questionnaire or compliance agreement at mission integration kick-off.
- **Mission integration analysis inputs.** Payload configuration, CAD model in STEP format, dynamic model, mass properties (±15 %), separation verification analysis, transmitter verification, electrical pin-out, environmental test approach and schedule, and propulsion details where they apply. Final inputs follow later: mass properties to ±1 % (or ±5 %), the environmental verification report and the harness verification report.
- **Range safety.** A spacecraft declaration of hazardous systems and a compliance letter against the range user's manual (SSCMAN 91-710) at L-6 months; the ground operations plan and hazardous procedures at L-2 months, preferably 45 days or more before the hardware arrives.
- **Launch campaign readiness.** The payload licensing certification letter (the guide's Appendix F) before shipment, at L-2 months, with copies of on-orbit licences, launch-site training and coordination with the space situational awareness agencies; registration with the 18th Space Defense Squadron by L-2 months; insurance details, additional insureds and the signed cross-waivers the US federal regulator requires.
- **Launch campaign.** As-measured mass, encapsulation and launch readiness certificates, and a post-launch status brief.

An integrator such as the dispenser provider adds its own deliverables: a CubeSat questionnaire, the fit-check and acceptance data, and the dispenser-specific switch and RBF configuration [EXONOVA]. A sponsored programme adds its own reviews and its own certification documents [CS101].

*[Source: [SXRPUG] Appendix G, Tables G-1 to G-3; §9.5]*

### 5.4.2 The EOSAT-1 timeline

Figure 5.1 draws the documentation set as a tree, from the launch service agreement to the separation state vector that hands the spacecraft to operations. Figure 5.2 places EOSAT-1's deliverables on an L-minus axis. The blue points are those whose dates the rideshare guide states (range-safety submissions at L-6 and L-2 months, orbit selection at L-5 months, licensing letter and registration at L-2 months). The green points come from the campaign time line of extension X7: shipment to the integrator at L-60 days and dispenser close-out between L-45 and L-30 days [EXTENSION X7]. The grey points are planning assumptions where the guide gives a deliverable without a date: agreement signature at L-15 months, kick-off at L-14 months, the first mission integration inputs at L-8 months, final mass properties and the environmental verification report at L-3 months, and the readiness certificates at L-1 month.

![Figure 5.1](figures/out/fig_v2_05_1_document_tree.png)

**Figure 5.1** — The launch documentation set as a tree. The launch service agreement makes the user's guide an applicable document; the guide's requirements flow into the mission ICD, which both sides sign; the spacecraft's IDD, compliance matrix, safety data package and licensing evidence support the ICD; verification evidence and readiness certificates close it; the separation state vector hands the spacecraft to operations.

![Figure 5.2](figures/out/fig_v2_05_2_deliverables.png)

**Figure 5.2** — EOSAT-1 launch deliverables against months before launch. Blue: dates stated in the rideshare guide's deliverables table and registration clause; green: campaign extension X7; grey: planning assumptions for deliverables the guide leaves undated. Data: `analysis/ch05_icd.py`.

*[Source: [SXRPUG] Table G-3 and §9.5.7; EOSAT1_EXTENSIONS.md X7]*

The figure makes one scheduling fact plain. The range-safety submission at L-6 months needs the hazardous systems declaration, and that declaration needs final answers for the battery, the pressure vessel, the propellant inhibits and the RF inhibits. Every hazard-related TBD in the ICD must therefore be closed by L-6 months, four months before the spacecraft ships. A team that plans to finish its propulsion design "in time for shipment" has planned to miss the safety submission.

### 5.4.3 Who writes what

On a three- to ten-person university team the same person often writes several of these documents. It still helps to assign an owner per section of the ICD, because the owner is the person who must be asked when the value changes. Table 5.3 (§5.7) carries an owner column for that reason. The systems engineer owns the ICD as a whole, the compliance matrix and the TBD register; the subsystem leads own the lines; the project manager owns the contractual deliverables and the licensing evidence (Chapter 14).

---

## 5.5 Configuration control and waivers

### 5.5.1 The ICD as a configuration item

Once both sides have signed it, the ICD is a baseline. Any change to a line goes through change control: a proposal that identifies the line and its revision, explains the reason, gives the new value, and assesses the effect on cost, schedule, the other side's analyses and the verification plan. A change that alters form, fit, function, an interface or safety is a major (class I) change and needs both signatories; an administrative correction is minor (class II).

The launch side has strong reasons to resist changes late in the flow. A mass change after the final mission integration inputs may invalidate a coupled-loads or separation analysis that covers every passenger on the flight. A new transmitter mode after the transmitter verification may change the turn-on delay. The rideshare guide makes the consequence explicit: a material failure by the customer to meet its responsibilities, including non-compliance with the ICD, can cause a customer delay that requires rebooking onto a later flight, with fees [SXRPUG].

### 5.5.2 Deviations and waivers

Not every non-compliance is corrected. A **deviation** is permission, sought before the work is done, to depart from a requirement; a **waiver** accepts, after the fact, a product that does not meet a requirement. Both need a written rationale, an assessment of the risk to the other side and the signature of the requirement's owner. The rideshare guide treats safety waivers as a last resort that need considerable coordination [SXRPUG], and the CDS points out that after manifesting the launch provider's requirements supersede it, and that each deviation reduces the number of launches a CubeSat can use [CDS14].

EOSAT-1 has two candidate waivers that this volume follows. Its 12.378 kg wet mass exceeds the CDS 6U limit by 0.378 kg (H1b), which the EXOpod Nova 6UXL allowance of 16.0 kg absorbs: here the ICD records compliance with the integrator's requirement, and the CDS figure becomes a note in the ICD with no waiver needed, because the integrator's specification is the governing one (Chapter 4). Its first RF emission at 31.67 minutes after separation (H4b) is 13.33 minutes earlier than the CDS 45-minute rule; this is a true non-compliance, recorded as such in the ICD, with a choice between a configuration change (extension X8) and a waiver request (Chapter 10).

### 5.5.3 Running the TBD register

A TBD is a value that nobody has yet defined; a TBC is a value that has been proposed but not confirmed by its owner or by evidence. Both are open items, and both must be closed before the ICD can be frozen. A usable register has, for each item: the ICD line, the owner, the action that will close it (analysis, test, measurement, decision), the date it is needed by (the earliest deliverable that depends on it), and its status.

The closing rate is what makes the register a management tool. If a register opened at first ICD issue contains $N$ items, and the freeze date is $T$ months later, the team must close on average

$$\dot{N}_{req}=\frac{N}{T}$$

items a month, and more if new items arrive. When new items arrive at a rate $\dot{N}_{new}$ and items close at $\dot{N}_{close}$, the register empties after

$$T_{0}=\frac{N}{\dot{N}_{close}-\dot{N}_{new}}$$

months, which is finite only when closure outpaces arrival. Plotting the open count each month against the straight line from $N$ to zero (a burn-down chart) shows within two or three months whether the freeze date is credible.

---

## 5.6 The ICD as the operations team's first input

The ICD is usually seen as a pre-launch document, finished once the spacecraft is in the dispenser. Several of its lines are, however, the first facts the operations team relies on after separation. The time of first transmission sets when the ground stations listen. The transmitter frequencies and modes set how the demodulators are configured for the first pass. The battery state of charge at hand-over sets how long the spacecraft can wait for a first contact (Chapter 8). The separation state vector format, and how soon after separation the launch provider delivers it, sets how well the first pass can be predicted (Chapter 13).

For EOSAT-1 the operations manual already assumes several of these values: first contact between 30 minutes and 6 hours after separation, beacon on the SAFE tier at 1 kbps on the S-band chain, demodulators set accordingly [`manual/09_leop.md` §2, §3.5, §4.1]. If the ICD changes one of them (a later transmitter timer under X8, for example), the operations procedures change with it. The cleanest way to keep the two in step is to draw both from one source, which is the method of the worked example.

*[Source: sim/configs/eosat1/manual/09_leop.md §2–§4; O1 ch. 14]*

---

## 5.7 Worked example: the EOSAT-1 launch ICD generated from the configuration

### 5.7.1 Purpose and inputs

The aim is a draft EOSAT-1-to-dispenser ICD in which every value is read from the authoritative EOSAT-1 configuration or from a documented extension, so that the ICD and the spacecraft definition cannot drift apart, and in which every line has a status (value, TBC, TBD or non-compliant) that feeds the TBD register.

Inputs are the configuration files `subsystems/prop.yaml` (masses, tank, propellant), `geometry.yaml` (envelope), `subsystems/eps.yaml` (battery), `subsystems/ttc.yaml` (S-band and UHF beacon), `simulation.yaml` (separation timer and initial state of charge), the volume's baseline numbers H1 to H6 (`analysis/00_baseline_check.py`), the volume's extensions X1 to X10, and the clause references of [CDS14], [SXRPUG] and [EXONOVA].

### 5.7.2 Method

The script `analysis/ch05_icd.py` loads the YAML files, computes the derived values (wet mass, battery ampere-hour capacity, EIRP at each commanded power level, first RF time, MEOP), and writes one table row per ICD line with six fields: section, parameter, value, unit, source (config path or clause), owner and status. Two derived quantities need a word.

The battery capacity in ampere-hours follows from energy and nominal voltage,

$$C_{Ah}=\frac{E_{bat}}{V_{nom}}=\frac{100\ \mathrm{Wh}}{28.8\ \mathrm{V}}=3.47\ \mathrm{Ah}$$

The S-band EIRP at a commanded RF power $P$ follows the scaling the configuration states, with the reference EIRP quoted at the antenna port and the patch gain added:

$$\mathrm{EIRP}(P)=\mathrm{EIRP}_{ref}+10\log_{10}\frac{P}{P_{ref}}+G_{ant}$$

with $\mathrm{EIRP}_{ref}=3.0$ dBW at $P_{ref}=2.0$ W and $G_{ant}=3.0$ dBi [`ttc.yaml`]. At the three levels the software can command (1.0, 2.0 and 5.0 W) this gives 3.0, 6.0 and 10.0 dBW. The UHF beacon radiates 1.0 W into a 0 dBi dipole, an EIRP of 0.0 dBW.

### 5.7.3 Result

Table 5.3 is the generated draft. It has 29 lines: 4 TBD, 6 TBC and 1 non-compliant, the rest carrying defined values with their sources.

**Table 5.3** — Draft EOSAT-1-to-dispenser ICD, generated by `analysis/ch05_icd.py` from `sim/configs/eosat1/` and the volume extensions.

| Section | Parameter | Value | Unit | Source (config or clause) | Owner | Status |
|---|---|---|---|---|---|---|
| Mechanical | Launch (wet) mass | 12.378 | kg | prop.yaml sc_dry_mass_kg + propellant_mass_kg | EOSAT-1 systems | value |
| Mechanical | Mass allowance of slot (EXOpod Nova 6UXL) | 16.0 | kg | [EXONOVA] Table 1; X1 | Integrator | value |
| Mechanical | Envelope X × Y × Z (stowed) | 100 × 226 × 366 | mm | geometry.yaml bus.size_m | EOSAT-1 structures | value |
| Mechanical | Centre of gravity (stowed, wet) | TBD | mm | not in configs; S1 / measured (Ch 11) | EOSAT-1 structures | TBD |
| Mechanical | Stowed protrusions (wings, UHF dipole) | TBD | mm | S1 stowed geometry | EOSAT-1 structures | TBD |
| Mechanical | First natural frequency (hard-mounted) | TBD | Hz | S1 | EOSAT-1 structures | TBD |
| Mechanical | Quasi-static design loads | 10 axial / 17 lateral | g | [SXRPUG] Table 4-1; series baseline | Launch provider | value |
| Mechanical | Random vibration, protoflight | 8.19 | grms | series baseline: envelope of MPE + 3 dB and GEVS workmanship (Ch 3) | Launch provider | value |
| Electrical | Battery | BPX 8S1P Li-ion, 100 Wh | – | eps.yaml battery | EOSAT-1 power | value |
| Electrical | Battery capacity | 3.47 | Ah | capacity_wh / voltage_nom | EOSAT-1 power | value |
| Electrical | Battery voltage range (0–100 % SoC) | 24.0–33.6 | V | eps.yaml soc_0_v, soc_100_v | EOSAT-1 power | value |
| Electrical | Separation switches / RBF | 3 switches + 1 RBF (X2) | – | X2; [CDS14] 2.3.2, 2.3.5 | EOSAT-1 power | TBC |
| Electrical | SoC at final charge / at separation | TBC / 90 | % | simulation.yaml eps.initial.soc_pct; X5 | EOSAT-1 power | TBC |
| Electrical | Charging through the dispenser | none | – | X5 | Integrator | value |
| RF | S-band uplink / downlink | 2025.0 / 2200.0 | MHz | ttc.yaml ul_freq_mhz, dl_freq_mhz | EOSAT-1 TT&C | value |
| RF | S-band EIRP LOW / NOMINAL / HIGH | 3.0 / 6.0 / 10.0 | dBW | ttc.yaml eirp_dbw + sc_gain_dbi, pa_*_power_w | EOSAT-1 TT&C | value |
| RF | UHF beacon frequency / RF power | 437.5 / 1.0 | MHz / W | ttc.yaml beacon | EOSAT-1 TT&C | value |
| RF | UHF beacon EIRP | 0.0 | dBW | rf_power_w, sc_gain_dbi | EOSAT-1 TT&C | value |
| RF | RF inhibits | 3 (X2); timer not counted | – | [CDS14] 2.3.7 | EOSAT-1 TT&C | TBC |
| Timers | Deployables timer | 1800 | s | simulation.yaml phases.separation_timer_s | EOSAT-1 software | value |
| Timers | First RF emission after separation | 31.67 | min | H4b | EOSAT-1 software | non-compliant (V2-DR-16) |
| Propulsion | Propellant / load | iodine (solid), 0.378 | kg | prop.yaml | EOSAT-1 propulsion | value |
| Propulsion | Pressure vessel | none (iodine vapour ≤ 12.1 kPa at 113.7 °C) | – | prop.yaml vapour fit; S5 Ch 16 | EOSAT-1 propulsion | value |
| Propulsion | Thruster temperature limit, non-operating | +50 (listed operating maximum; storage limit not published) | °C | supplier listing; V2-DR-11; S2-DR-19 | EOSAT-1 propulsion | TBC |
| Propulsion | Propellant-release inhibits | per the iodine hazard report (Ch 7, H-03, H-03a) | – | [CDS14] 2.1.4; [SXRPUG] 5.5.7 | EOSAT-1 propulsion | TBC |
| Thermal/contam. | Outgassing TML / CVCM | ≤ 1.0 / ≤ 0.1 | % | [CDS14] 2.1.7 | EOSAT-1 PA | TBC |
| Thermal/contam. | Max predicted thruster and battery temperature in dispenser | 50 (thruster, X3 hot case) / TBD (battery) | °C | X3; S2 | EOSAT-1 thermal | TBD |
| Operations | Separation state vector format | OPM (CCSDS 502.0-B-3) | – | [SXRPUG] App. E; [CCSDS502] | Launch provider | value |
| Operations | 18 SDS registration | by L-2 months | – | [SXRPUG] 9.5.7 | EOSAT-1 operations | value |

*[Source: `analysis/ch05_icd.py` output, 2026-12-01; config paths as listed; NUMBERS_ch05.md]*

### 5.7.4 Sanity checks

Each generated value class was checked by an independent route.

- **EIRP by a second route.** At the nominal level the RF power is 2.0 W and the antenna gain is 3.0 dBi, a linear factor of 1.995. The EIRP in watts is therefore 3.99 W, and $10\log_{10}(3.99)=6.01$ dBW, which agrees with the 6.0 dBW of the dB route to rounding.
- **Battery voltage window per cell.** The pack is eight cells in series, so the 24.0–33.6 V range is 3.00–4.20 V per cell, the usual operating window of an 18650 lithium-ion cell. A range that did not divide into a sensible per-cell window would point to a configuration or chemistry error; the configuration's own history records one such correction [`eps.yaml` battery comment].
- **Mass against a second source.** The 12.378 kg is 22 g below the 12.40 kg in O1's number log, which predates the iodine thruster, and the margin to the 6UXL allowance (+3.622 kg) agrees with H1c by hand subtraction.

### 5.7.5 Reading the result

Of the ten open items (4 TBD and 6 TBC), four are structural values that belong to S1 (*Spacecraft Structures*) and to measurement during verification: centre of gravity, stowed protrusions and first frequency, plus the battery's maximum predicted temperature in the dispenser from S2 (*Spacecraft Thermal Control*). Four are hazard-related (switch architecture, RF inhibits, MEOP, propellant inhibits) and are needed by the range-safety submission at L-6 months. Two are confirmations of values the team already holds (outgassing by materials list, and the state of charge).

If the register opens at the first ICD issue at L-12 months and must be empty by the L-6 month range-safety submission, the closure rate required is

$$\dot{N}_{req}=\frac{10\ \mathrm{items}}{6\ \mathrm{months}}=1.67\ \mathrm{items\ per\ month}$$

with no new items. A small team can sustain that rate only if the structural items enter S1's analysis plan now; left to the mass-properties measurement two months before shipment, they would close four months after they were needed.

### 5.7.6 Design-review finding V2-DR-06: two values for one ICD line

Two ICD lines cannot be filled from the configuration with a single value, because the configuration states each twice.

- **State of charge at separation.** `simulation.yaml` sets the post-separation state of charge to 90 %; the simulator's separation-state routine sets 95 % [EXTENSION X5]. The ICD line "SoC at separation" must carry one value, and Chapter 8 shows that the value also determines the final charge before close-out.
- **What is powered during the 30-minute timer.** The simulator keeps everything off until the timer expires; the LEOP manual powers the on-board computer and receiver at separation [EXTENSION X9]. The ICD's electrical section must state which, because the CDS deployment-switch clause and the RF inhibit argument depend on what the switches disconnect, and because the battery drain in the first half hour differs (Chapter 8: 3.75 % of state of charge with the computer and receiver on).

The options are to rule on one value in each case and change the other source (configuration or manual), or to carry both into the ICD as a TBC with the ruling as its closing action. This volume uses the configuration values (90 %, everything off) and records the finding for the author. A script that fills an ICD from configuration files exposes duplicate definitions of this kind, which a hand-written ICD would hide, because the script has to choose a file to read.

*[Source: EOSAT1_EXTENSIONS.md X5, X9; `simulation.yaml`; `engine.py` configure_separation_state; `manual/09_leop.md` §3.1–3.3]*

---

## Summary

Table 5.4 collects the chapter's main points.

**Table 5.4** — Chapter 5 in summary.

| Topic | Main points |
|---|---|
| Interfaces as contracts | The launch interface exchanges mechanical, electrical, RF, stored-energy and operational items; the ICD records both sides of each and is binding through the launch service agreement |
| ECSS and NASA documents | IID lists interfaces, IRD states requirements, IDD defines one side, ICD records the agreement; launch providers use their own user's guide (IRD role) and ICD template; the DUA and DCI are the Arianespace equivalents |
| ICD content | Mass (±1 % final for ≥ 10 kg), CG, envelope, loads; battery state and switches; transmitters with EIRP at the highest commandable level and turn-on times; MEOP and inhibits; outgassing; operations constraints and state-vector format |
| Documentation set | Rideshare deliverables run from contract to post-launch; range-safety submissions at L-6 and L-2 months, licensing letter and registration at L-2 months; hazard TBDs must close before L-6 months |
| Configuration control | Signed ICD is a baseline; late changes risk rebooking; deviations before, waivers after; TBD register with owner, action and need date, tracked by burn-down |
| EOSAT-1 | 29-line ICD generated from configs: 4 TBD, 6 TBC, 1 non-compliance (first RF 31.67 min); closure rate 1.67 items/month to meet L-6 months; finding V2-DR-06 on duplicate SoC and sequence definitions |

---

## Problems

**5.1** **IRD or ICD.** Classify each statement as a requirement (IRD), a definition (IDD) or an agreement (ICD), and say who writes it: (a) "The payload shall not exceed 16.0 kg." (b) "EOSAT-1's wet mass is 12.378 kg." (c) "EOSAT-1 at 12.378 kg is within the 16.0 kg slot allowance." (d) "Payload transmitters shall observe the minimum turn-on delay." (e) "The UHF beacon EIRP is 0.0 dBW." (f) "Materials shall have TML ≤ 1.0 %." (g) "The RBF pin protrudes 5.0 mm when inserted, within the 6.5 mm limit." (h) "The integrator will deliver the separation state vector as an OPM." (i) "The spacecraft has three separation switches on the −Z rail feet." (j) "The dispenser applies 10 g axial and 17 g lateral quasi-static load."

**5.2** **RF section for a UHF-only 1U.** A 1U CubeSat carries one UHF transceiver at 436.0 MHz with 0.5 W RF output into a 0 dBi monopole, and a software timer that enables it 45 minutes after separation. (a) What EIRP does the ICD quote? (b) Write the five RF lines of its ICD (frequency, power, gain, EIRP, first transmission) with source and owner. (c) How many independent RF inhibits must the design show, and does the timer count?

**5.3** **Late mass change.** Two months before shipment, EOSAT-1's harness lead reports that the as-built harness is 0.25 kg heavier than the design value. (a) What is the new wet mass and the margin to the 6UXL allowance and to the CDS 6U figure? (b) The final mass-properties tolerance for a flyaway mass of 10 kg or more is ±1 %. How large is that tolerance for EOSAT-1, and how many times larger is the change? (c) Is this a class I or class II change to the ICD, and which deliverables must be reissued?

**5.4** **Owners of ICD values.** Find three EOSAT-1 configuration values (not already in Table 5.3) that a dispenser or launch provider could reasonably ask for, give their configuration paths, and name the subsystem owner of each.

**5.5** **TBD burn-down.** At PDR an ICD carries 24 open items. The team closes 4 items a month and discovers 2 new ones a month. (a) After how many months is the register empty? (b) If the freeze date is 9 months after PDR, what closure rate would be needed with the same arrival rate? (c) Sketch the burn-down chart and mark the month in which the plan would have been seen to fail.

**5.6** **Deliverables in days.** Convert the following milestones into days before launch, taking one month as 30.44 days: the L-6 month range-safety submission, the L-2 month licensing letter, and the L-60 day shipment of X7. Which two are within one day of each other, and what risk does that coincidence create for a small team?

**5.7** **Duplicate definitions.** Using finding V2-DR-06, write the change proposal that resolves the separation state-of-charge line: identify the items affected, propose the value, list the analyses and procedures that must be updated, and say who must sign.

---

### Answers

5.1 Requirements (IRD): (a), (d), (f), (j) (launch or dispenser provider; (j) is a requirement on the spacecraft to withstand the load). Definitions (IDD): (b), (e), (i) (EOSAT-1 team). Agreements (ICD): (c), (g), (h) (both sides).
5.2 (a) EIRP = 10 log₁₀(0.5) + 0 = −3.0 dBW. (b) Frequency 436.0 MHz; RF power 0.5 W; gain 0 dBi; EIRP −3.0 dBW; first transmission T+45.0 min; source the radio and antenna datasheets and the flight software timer; owner the TT&C lead. (c) Three independent inhibits [CDS14 2.3.7]; the timer does not count.
5.3 (a) 12.63 kg; margin +3.37 kg to 16.0 kg; −0.63 kg to the CDS 12.00 kg figure. (b) ±0.124 kg; the change is 2.0 times the tolerance. (c) Class I (mass is a form/fit property and feeds the launch provider's analyses); reissue the final mass-properties input, the ICD mass line and any separation analysis that used the old mass.
5.4 Open answer; examples are `eps.yaml solar_panels.wing_deploy_time_s` (30 s, power), `prop.yaml thrust_axis` (+X, propulsion), `ttc.yaml beacon.band_mhz` (435–438 MHz, TT&C).
5.5 (a) 12 months (net closure 2 items a month). (b) 24/9 + 2 = 4.67 items a month. (c) The open count after 3 months is 18 against a straight-line target of 16, already visibly above it.
5.6 183 days, 61 days and 60 days. The L-2 month licensing letter and the L-60 day shipment fall within one day, so the licensing evidence must be complete at the same moment the team is packing the spacecraft.
5.7 Open answer; the proposal should name `simulation.yaml eps.initial.soc_pct`, `engine.py configure_separation_state`, the ICD electrical line, Chapter 8's final-charge calculation and the LEOP endurance numbers, with the systems engineer and the integrator signing.

---

## References

Keys refer to `SOURCES.md`.

- [CCSDS502] CCSDS, *Orbit Data Messages*, CCSDS 502.0-B-3, April 2023.
- [CDS14] Cal Poly CubeSat Program, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, February 2022.
- [CS101] NASA CSLI, *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, October 2017.
- [E102403] ECSS, *Space engineering — Interface management*, ECSS-E-ST-10-24C Rev.1, 15 November 2024.
- [EXONOVA] Exolaunch, *EXOpod Nova User Manual*, Rev. 1.2, June 2024.
- [NASASEH] NASA, *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, 2017.
- [SXRPUG] SpaceX, *Rideshare Payload User's Guide*, Version 11, August 2026.
- [VEGACUM] Arianespace, *Vega C User's Manual*, Issue 0 Revision 0, May 2018.
- EOSAT-1 configuration: `sim/configs/eosat1/` (`prop.yaml`, `eps.yaml`, `ttc.yaml`, `geometry.yaml`, `simulation.yaml`, `manual/09_leop.md`).
