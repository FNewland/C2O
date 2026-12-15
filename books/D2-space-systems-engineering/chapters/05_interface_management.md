# Chapter 5 — Interface Management and Interface Control Documents

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 8 §8.3 (the N² matrix, interface-type codes and interface requirements) and Chapter 15 (interfaces as a source of risk); ECSS-E-ST-10-24C Rev.1, *Interface management*; NASA Systems Engineering Handbook, §6.3 (Interface Management). Chapter 2 of this book supplies the requirement identifiers (SR-, IR-, OR-) used here, and Chapter 6 takes the controlled interface documents into configuration management.

PDR, 15 July 2024. The EOSAT-1 board has the allocated baseline in front of it, and many of the review item discrepancies raised in the week before the meeting concern interfaces: a bus voltage range quoted three different ways in three subsystem specifications, an imager readout rate with no tolerance, a launch mass line that names the CubeSat Design Specification but not the dispenser the spacecraft will actually fly in. None of these is a design error yet. Each is a place where two teams believe they have agreed on a number, and only one of them has written it down.

This chapter is about turning the interfaces that D1's N² matrix identified into controlled agreements. It sets out the four interface documents of ECSS-E-ST-10-24C Rev.1 and the review at which each is due, shows how to write an interface control document (ICD) in which every parameter is bounded, owned and verified, treats the two external interfaces every CubeSat has (the launcher with its dispenser, and the ground segment with its frequencies), and uses the loss of Mars Climate Orbiter to show what an uncontrolled software interface costs. It ends with EOSAT-1's interface set and three worked examples taken from the configuration: the power interface between the electrical power subsystem and the imager, the space-to-ground link, and the launch mass line.

## Learning objectives

By the end of this chapter, you will be able to:

1. Run the ECSS-E-ST-10-24C Rev.1 interface process: identify interfaces (IID), state requirements on them (IRD), control them (ICD) and record their as-designed definition (IDD), and place each document on the review calendar.
2. Write an ICD in which every parameter has a value, a tolerance or range, an owner on each side and a verification method, and close its TBD items by CDR.
3. Manage the external interfaces of a CubeSat: the launcher and dispenser, the ground segment and the frequency assignment.
4. Explain how an interface failure propagates from a specification to a mission loss, using the Mars Climate Orbiter investigation.
5. Derive interface numbers from first principles (bus range in state-of-charge terms, rail and input currents, line rate from orbit and optics, link margin from the link equation) and check them against the configuration.

---

## 5.1 From the N² matrix to controlled interfaces

D1 §8.3 built the N² matrix: a square grid with the subsystems on the diagonal and, in each off-diagonal cell, what the row subsystem delivers to the column subsystem, tagged with a type code (M mechanical, E electrical, T thermal, D data, R RF, O optical, S software) [D1]. At the end of Phase A that matrix answers one question, which pairs of subsystems talk to each other. For an eight-subsystem spacecraft there are $8 \times 7 / 2 = 28$ possible pairs, and D1 notes that a typical CubeSat uses 18 to 22 of them.

After SRR the questions change. A team that is about to buy a battery, lay out a printed circuit board for a point-of-load converter and write the imager driver needs three more facts for every filled cell:

- **What exactly crosses.** A number with units, a range, a tolerance, a connector pin, a packet layout or a mounting hole pattern, written so that the two sides cannot read it differently.
- **Who owns it.** One named party is responsible for each side of the interface and one for the document that records the agreement. The NASA handbook calls the agreement a "contract" between the interfacing parties for this reason [NASA-SEH, §6.3].
- **How compliance will be shown.** The verification method (analysis, test, inspection, review of design) and the level at which it is done.

The step from the matrix to controlled interfaces turns a list of pairs into a set of documents, each with an issue number, an approval signature from each side and a place in the configuration baseline. On a small project the documents can be short. What they cannot be is absent: Section 5.5 shows the result of an interface specification that existed but that one side did not follow, and no end-to-end check caught.

Interfaces fall into three classes, which this chapter treats in turn.

- **Internal interfaces** between subsystems or units of the same spacecraft (EPS to imager, OBC to AOCS). The system engineer owns the set.
- **External interfaces** between the spacecraft and another system with its own owner: the launch vehicle and dispenser, the ground segment, the frequency regulator. The other party's document usually governs, and the spacecraft team writes a compliance matrix against it.
- **Human and software interfaces**: the telemetry and telecommand definitions that the operations team uses, and the on-board parameter tables. These look like data, and they are interfaces in every sense that matters (Section 5.3.2).

---

## 5.2 The documents of ECSS-E-ST-10-24C Rev.1

### 5.2.1 IID, IRD, ICD, IDD

ECSS-E-ST-10-24C Rev.1 (15 November 2024) defines the interface management process and gives a document requirements definition (DRD) for each of four documents in its Annexes A to D [ECSS-E-ST-10-24]. The four documents correspond to four questions asked at successive points in the lifecycle.

**Table 5.1** — The four interface documents of ECSS-E-ST-10-24C Rev.1, the question each answers, and when EOSAT-1 needs it.

| Document | Question it answers | First controlled at | Status at later reviews |
|---|---|---|---|
| Interface identification document (IID) | Which interfaces exist, between which parties, of which type, and who is responsible for each | SRR (functional baseline) | Updated when an interface is added or removed |
| Interface requirements document (IRD) | What each side must provide or accept, as requirements with verification methods | PDR (allocated baseline) | Requirements change only through change control |
| Interface control document (ICD) | The agreed design values on both sides, with tolerances, owners and the TBD list | Issue 1 at PDR; issue 2, free of TBDs, at CDR | Updated to as-built at AR; under operations CM after ORR |
| Interface definition document (IDD) | How one side has designed its half of the interface (its own detailed data) | CDR | Updated with measured values during Phase D |

*[Source: ECSS-E-ST-10-24C Rev.1, Annexes A–D (DRDs); review placement from ECSS-M-ST-10C §4.4.3 and the EOSAT-1 schedule X-07]*

The IRD and ICD are easily confused. An IRD states requirements: "the EPS shall supply the imager from a regulated 5.0 V rail able to deliver at least 1.10 A". An ICD states the agreed solution on both sides: "rail 5.0 V ± 2 %, maximum current 1.10 A in imaging mode, connector J3 pins 1–4, over-current trip at 1.5 A owned by the EPS, inrush limited by the imager to 2 A for 10 ms". The IRD is written before the design exists and is verified; the ICD is written as the design converges and is controlled. Small projects often merge the two, which works as long as each line still says which side owns it and how it will be verified.

The IDD is one side's own document. The imager supplier's IDD describes the imager's input filter, its inrush profile and its ground scheme in more detail than the EPS team needs, and the ICD quotes from it only what crosses the boundary.

For a unit bought from a catalogue the IDD already exists before the project starts: it is the vendor's interface control document together with the option sheet as ordered. Vendors of CubeSat boards sell one part number in several electrical variants, chosen on that sheet, so "compatible with" in a brochure means that the board can be configured to be compatible. The project records the revision of the vendor document, the option-sheet issue and which groups of data (electrical, data, mechanical, thermal) the vendor did not supply. ISO 11892:2024 gives a format for a unit-level interface document that can serve as the checklist of what to ask for [ISO-11892]; this book has not read its full text, which is sold by ISO, and cites it as a standard to obtain (§5.3.3).

Figure 5.2 lays the four documents against the EOSAT-1 review calendar.

![Figure 5.2](figures/out/fig_d2_05_2_icd_life.png)

**Figure 5.2** — Lifecycle of the EOSAT-1 interface documents against the reviews of the project schedule (X-07): identification by SRR, requirements by PDR, a preliminary ICD with its TBD list from PDR to CDR, a baselined ICD from CDR, as-built values from QR to ORR, and operations configuration management in Phase E.

*[Source: `figures/scripts/fig_d2_05_2_icd_life.py`; dates from `analysis/d2_extensions.yaml` milestones]*

### 5.2.2 Ownership, approval and the interface control working group

Every interface line needs three owners: one for each side and one for the document. On EOSAT-1 the rules are the following, written into the systems engineering plan (Chapter 3).

1. The **system engineer** owns the IID and every internal ICD, chairs the interface control working group (ICWG), and is the only person who may issue a new ICD issue.
2. Each **subsystem lead** owns the values on his or her side of an interface and signs each ICD issue that involves the subsystem. A value on the other side is never changed by the subsystem that does not own it, even when it is obviously wrong; the change goes through the ICWG.
3. For an **external interface**, the external party's document governs. The EOSAT-1 team owns a compliance matrix against it and one named person (the launch interface lead, or the ground segment lead) speaks for the project.
4. A **TBD** in an ICD carries an owner, a closure date and the review at which it must be closed. A TBD with no owner is a defect in the ICD.

The ICWG is a short, regular meeting of the subsystem leads whose interfaces are open. Its output is a list of agreed values to be written into the next ICD issue and a list of disagreements to escalate to the change control board (Chapter 6). The NASA handbook describes the same function under interface management, including the use of interface working groups between organisations [NASA-SEH, §6.3]. On a team of seven or eight people the ICWG may be the first twenty minutes of a weekly systems meeting; what matters is that its decisions are minuted and that someone then edits the controlled document.

An ICD becomes binding when both sides have signed the issue. The signatures are the reason the ICD is a configuration item: a value in it cannot change without both parties agreeing, and the agreement is recorded.

*[Source: NASA SEH §6.3; ECSS-E-ST-10-24C Rev.1]*

---

## 5.3 Writing an ICD

### 5.3.1 Electrical, data, mechanical, thermal and RF parameters

An ICD line is complete when a reader on either side could build and test his or her half without asking the other side a question. That gives a test for every line: it has a value, a unit, a range or tolerance, the mode or condition in which the value applies, an owner, and a verification method. Table 5.2 lists the parameters that an ICD of each type normally carries.

**Table 5.2** — Parameters an ICD line carries, by interface type (codes from D1 Table 8.2).

| Type | Parameters | Typical failure when missing |
|---|---|---|
| E electrical | Voltage range (minimum, nominal, maximum, including transients), current per mode, inrush profile, over-current protection and its owner, grounding and return scheme (including whether the mounting holes are tied to 0 V, and how), connector and pin allocation, the option-sheet choice that sets them, switching and its default state | A unit designed at the nominal voltage browns out at the end of eclipse |
| D data | Physical bus and electrical levels, bus address, pull-up resistors fitted and on which board, number and place of terminations, protocol and rate, message or packet formats with field units and scaling, timing and latency, error handling, default and reset behaviour | A field read in the wrong unit or scale (Section 5.5) |
| M mechanical | Envelope, mass and centre of mass, mounting pattern and fasteners, alignment and its tolerance, stiffness or first frequency, keep-out zones | A unit that fits the drawing but not the harness bend radius |
| T thermal | Conductance across the mounting, operating and survival temperature ranges at the reference point, dissipated power per mode, radiative surface properties | A unit qualified at a temperature measured at a different point |
| R RF | Frequency, bandwidth, power, EIRP or G/T, polarisation, modulation and coding, spurious emission limits, antenna pattern and pointing | A link that closes on paper with the wrong polarisation loss |
| O optical | Field of view and keep-out cone, stray-light sources, alignment of boresight to the reference cube | A star tracker blinded by a deployed wing |
| S software | Telemetry and telecommand definitions, parameter identifiers, calibration curves, limits, on-board parameter tables | An operator command that the on-board software interprets differently |

*[Source: D1 Tables 8.2 and 8.3 (type codes); NASA SEH §6.3; parameter lists are this book's synthesis]*

Each line of the ICD gives **every number as a range**. A voltage written as "28.8 V" is a nominal value, and the unit on the other side has to work across the whole range the source can deliver, from the lowest voltage the battery reaches at the end of the deepest eclipse to the highest at the end of charge. Each line also makes **every value state its condition**: "5.5 W" means nothing until it says "in imaging mode, at the 5.0 V rail input, steady state, excluding inrush".

The derivations a practising engineer uses on an electrical interface are short. If a unit is supplied through a point-of-load converter of efficiency $\eta$ from an unregulated bus of voltage $V_{bus}$, the current it draws from the bus is

$$I_{in} = \frac{P_{load}}{\eta \, V_{bus}}$$

and the worst case for the harness, the connector and the protection is the lowest bus voltage. For a battery-on-bus system with a linear open-circuit voltage model between $V_0$ at 0 % state of charge and $V_{100}$ at 100 %, a voltage threshold $V$ corresponds to a state of charge

$$\mathrm{SoC} = 100\,\frac{V - V_0}{V_{100} - V_0}$$

which lets the ICD state protection thresholds in the quantity the operators actually manage (Worked Example 5A).

### 5.3.2 Software interfaces: telemetry and telecommand definitions as ICDs

The telemetry and telecommand database is the largest interface document on a modern spacecraft, and teams often fail to treat it as one. EOSAT-1's database lists every housekeeping parameter with its identifier (the EPS block runs from 0x0100 to 0x010A, the AOCS block from 0x02xx, the OBDH block from 0x0300), its type and calibration, and every telecommand with its arguments and their legal ranges; the same content is exported as an XTCE file for the ground segment (`sim/configs/eosat1/xtce/eosat1.xml`). Each entry is an interface line between the flight software and the mission control system, and through them between the spacecraft designers and the operators.

A TM/TC definition becomes a controlled interface when it has the following properties:

- **One source.** The definition is generated from one controlled file and never edited in two places. EOSAT-1's configuration records the lesson in a comment in `mission.yaml`, where a duplicated ground-station list was removed because "a second, unenforced copy … is exactly the drift this project's most expensive defects came from".
- **Units and scaling in the definition.** Every numerical field states its unit and its calibration from raw counts. Section 5.5 shows why the unit belongs in the interface definition and in the check that reads it.
- **Change control.** A change to a parameter identifier, a calibration or a limit is a change to an interface, and it is approved by both the flight software owner and the operations owner (Chapter 6).

The on-board parameter tables (control gains, thresholds, mass properties) belong to the same class. Chapter 6 §6.5 uses the Hitomi loss to show what happens when a parameter that crosses the boundary between design and operations is generated and uploaded without the checks an ICD change would receive.

*[Source: sim/configs/eosat1/mission.yaml (ground segment note); telemetry/parameters.yaml; xtce/eosat1.xml]*

### 5.3.3 Interfaces of bought units

Most of a CubeSat's avionics are bought as finished boards, and the interface work changes character when one side of the ICD is a catalogue. The vendor will not attend the ICWG and will not change a value, so the project owns both the line and the check that the unit as delivered matches it.

**The document set.** The vendor's ICD and the option sheet as ordered take the place of the IDD (§5.2.1). The lines that differ between vendors, and between two boards with the same part number, are few and specific: the supply range the unit accepts; its address on a shared bus; whether it fits pull-up resistors on that bus; whether it fits a termination; and whether its mounting holes are tied to its 0 V directly, through a resistor and capacitor, or left open. Each of these is an ICD line with an owner. A stack in which every board fits its default pull-ups or its default termination has too many of them, and a stack ordered with every mounting hole open has no defined path from electronics 0 V to structure. D4, *Product Assurance and Reliability*, measures each of these at incoming inspection (its §15.5.1), and S3, *Spacecraft Power Systems*, owns the grounding scheme.

**The common core of the stack connector.** The 104-pin stack connector used by most CubeSat boards has only a small set of pins on which vendors agree. ISO 17981:2024 fixes that common core as the 5 V and 3.3 V supply pins, the ground pins and the I²C pair, and lists the content of a unit data sheet; the other pins are used differently by each vendor [ISO-17981]. The open GenCube profile GC-A is built on the same core: on connector H1, I²C data on pin 41 and clock on pin 43, with CAN low and high on pins 1 and 3; on H2, 5 V on pins 25 and 26, 3.3 V on pins 27 and 28, ground on pins 29 to 32, and the battery rail on pins 45 and 46, with a second I²C bus on pins 21 and 23 of H1 [GENCUBE-GCA]. Every other pin of the profile is open until a mission assigns it. This book prints those pins because they come from a public standard and an open profile; it prints no vendor's pin table. Vendor pin data belongs in the design tools as data, where a check can read it, and the ICD text is generated from it. LibreCube and OreSat publish complete open board stacks that a reader can study as examples of a backbone defined once and reused.

**Interface records as data.** Held as data, a bought unit's interface becomes a record: its ports, the connector and pin of each, the signal type, direction and voltage range, the alternatives the option sheet offers, and for every value a source document and a status (confirmed from a controlled document, extracted from a public page, or unconfirmed). A machine can then run the checks that people miss when reading eight datasheets side by side: one driver on each pin, every supply rail inside the stated range of every unit on it, the count of terminations and pull-ups on each bus, and no two units at one address. Chapter 17 develops this for a product line.

**Two examples on EOSAT-1.** The register of §5.6.1 carries two lines whose check fails or cannot yet be made, and the series teaches both as design-review findings without changing the design.

The first is a range check. The propulsion line IF-EPS-PROP-01 and the transmitter side of IF-EPS-TTC-01 are fed from the unregulated bus, 24.0 to 33.6 V. The iodine thruster's product sheet states a supply range of 12 to 28 V [NPT30-SHEET], and the configuration names an S-band transceiver with a stated range of 11 to 28 V as its reference part (`eps.yaml`, comment on the S-band transponder). Worked Example 5D in §5.6.5 puts the two ranges against the bus.

The second is a thermal line. IF-TCS-OBC-01 gives the conductance from the computer stack to the structure as 0.6 W/K, the value of `tcs.yaml`. No test stands behind it. Published measurements of board stacks on spacers give far lower values: a vacuum test of a two-board stack at TU Delft measured about 0.04 W/K for the spacers and connector together, modelled as 0.0125 W/K per spacer [PATADIA], and the series baseline quotes 0.0125 to 0.05 W/K per corner path as the measured range. The line therefore states an assumption, and its verification method is a thermal balance test or a test of the joint itself. The value stays at 0.6 W/K in the configuration and in this book; S2, *Spacecraft Thermal Control*, owns the finding.

> **Design-review finding D2-DR-23.** *Thermal ICD line carried as a value with no verification behind it.* IF-TCS-OBC-01 states 0.6 W/K for the stack-to-structure joint. Measured values for comparable joints are lower by a factor of ten or more, and the 3 W of the computer would then sit tens of kelvin above the structure where the configured value gives 5 K. **Options.** (a) Keep 0.6 W/K, mark the line "assumed, to be measured" and schedule a joint test on the engineering model; (b) design the joint (a thermal strap or a clamped board edge) so that the value can be met and then measure it; (c) carry the measured range as a sensitivity case in the thermal budget until a test exists. **Recommended in the text.** (a) with (c). **Owner:** thermal lead with S2 (the series finding is S2's).

*[Source: ISO 17981:2024 (public preview; full text not read); GenCube profile `gc-a.yaml`; ThrustMe NPT30-I2 product sheet, 2021, to be confirmed against the current datasheet; Patadia, TU Delft MSc thesis; `eps.yaml`; `tcs.yaml`; EOSAT1_SERIES_BASELINE.md]*

---

## 5.4 External interfaces

### 5.4.1 Launcher and dispenser

For a CubeSat the launch interface is two documents deep. The CubeSat Design Specification (CDS) sets the generic rules for the form factor, and the dispenser provider's user guide and the launch-service agreement set the mission-specific values. CDS Rev 14.1 gives, in its Table 1, a "typical maximum" mass for each form factor (12.00 kg for a 6U) and allows a larger mass to be evaluated by the launch provider on a mission-specific basis [CDS-14.1]. The CDS also fixes the envelope, the rail dimensions and surface finish, the deployment switches and the inhibit scheme that keep the spacecraft unpowered in the dispenser.

The series baseline for EOSAT-1 is a Transporter-class rideshare in an EXOpod Nova 6UXL slot, a dispenser type whose slot limit is above the CDS figure [EOSAT1_SERIES_BASELINE]. The value of that limit and the rest of the dispenser ICD belong to V2, *Launch Interfaces and Procurement*. What D2 needs from it is the structure of the compliance argument, which has four kinds of line:

1. **Envelope and mass properties.** Mass, centre of mass within a box about the geometric centre, envelope including deployables in their stowed state.
2. **Mechanical environment.** The quasi-static and random vibration levels the spacecraft must survive (the series uses 5.57 grms maximum predicted random and 8.19 grms protoflight; S1 and V1 own them).
3. **Electrical and safety.** Deployment switches, the separation timer and the inhibits that keep transmitters and deployables off; EOSAT-1's configured quiet period after separation is 1800 s (`simulation.yaml phases.separation_timer_s`). The CDS asks for no transmission before 45 minutes, 2700 s, so this line is non-compliant as configured; the series teaches it as a finding owned by V2 and V1 (Chapter 15 §15.2 and Appendix G, Table G.2).
4. **Documentation and verification.** Which lines are verified by test (vibration), by inspection (envelope), by measurement (mass, centre of mass) and by analysis.

The launch interface differs from an internal one in who may change it. EOSAT-1 can change its own EPS–imager interface through its own change board. It cannot change the dispenser: if the spacecraft does not comply, the project either changes the spacecraft or asks the launch provider for a deviation, and the provider decides. Worked Example 5C is exactly that case.

### 5.4.2 Space–ground: frequencies, rates, station characteristics

The space-to-ground interface has three parties: the spacecraft, the ground stations and the frequency regulator. The regulator's assignment fixes the frequencies, bandwidths and power limits; the stations' published characteristics fix G/T, EIRP, antenna size and elevation mask; the spacecraft fixes its own EIRP, receiver sensitivity, modulation, coding and rates. The ICD records all three and the link budget that proves they close.

EOSAT-1 flies an S-band link with the uplink at 2025.0 MHz and the downlink at 2200.0 MHz, inside the near-Earth S-band allocations that `ttc.yaml` cites from the CCSDS radio frequency recommendations. Telecommands go up at 4 kbit/s. Telemetry comes down on a three-rung ladder: 1 kbit/s (SAFE, the boot-loader lifeline), 16 kbit/s (LOW, routine operations) and 128 kbit/s (HIGH, playback and image dumps, allowed only above 10° elevation in dump mode). A separate UHF beacon transmitter at 437.5 MHz sends one housekeeping structure at 1 kbit/s. Five stations (Iqaluit, Troll, Svalbard, Inuvik, O'Higgins) receive with G/T between 18.5 and 22.0 dB/K above a 5° mask.

Two of those facts are open findings in the series register that D2 does not try to settle: the S-band power flux density at nominal power against the ITU Article 21 limits, and the band of the UHF beacon (L1 and S8 own both) [EOSAT1_SERIES_BASELINE]. Both are reminders that an external interface can be non-compliant with a party who has not yet looked, which is a worse position than an internal disagreement.

*[Source: sim/configs/eosat1/subsystems/ttc.yaml; planning/ground_stations.yaml; O1 number log]*

---

## 5.5 Interface verification and the Mars Climate Orbiter lesson

An interface is verified twice. Each side verifies that its half meets the ICD (the EPS shows that the 5.0 V rail stays in tolerance across load and bus range; the imager shows that it works across the rail tolerance). Then the interface itself is verified with both halves connected, as early as the hardware allows and again at system level. The first kind of verification shows compliance with the document. Only the second shows that the document was right and that both sides read it the same way.

Mars Climate Orbiter is the standard case of an interface that passed the first kind of verification by default and never received the second. NASA's Mishap Investigation Board, chaired by Arthur Stephenson, reported on 10 November 1999 that the root cause of the loss was the failure to use metric units in the coding of a ground software file, "Small Forces", used in the trajectory models [MCO-MIB]. The project's Software Interface Specification required the output of the SM_FORCES software in metric units; the software produced the impulse of the spacecraft's thruster firings for momentum desaturation in pound-force seconds; the navigation software read the values as newton seconds. The board found that the trajectory effect of these small forces was therefore underestimated by a factor of 4.45, the conversion from pound-force to newtons [MCO-MIB].

The arithmetic of the error is simple. One pound-force is 4.4482 N, so an impulse written as $J_{lbf}$ in lbf·s and read as newton seconds carries only $1/4.4482$ of its true value:

$$\frac{J_{read}}{J_{true}} = \frac{1}{4.4482} = 0.225$$

and 77.5 % of every desaturation impulse was missing from the navigation model. Each impulse was small, but they acted throughout the cruise and in a consistent direction, so the trajectory estimate drifted. At Mars orbit insertion on 23 September 1999 the board's estimate put the first periapsis much lower than planned; a later estimate gave about 57 km, against a minimum survivable altitude of about 80 km [MCO-MIB]. The spacecraft was lost.

![Figure 5.3](figures/out/fig_d2_05_3_mco.png)

**Figure 5.3** — The Mars Climate Orbiter interface chain, redrawn from the facts in the Phase I report of the Mishap Investigation Board: thruster desaturations on the spacecraft, the SM_FORCES ground software writing impulses in lbf·s, a small-forces file whose interface specification required N·s, a navigation model that read the values as N·s, course corrections planned on the resulting trajectory, and an insertion periapsis estimated at about 57 km.

*[Source: MCO-MIB, 10 November 1999; figure drawn by `figures/scripts/fig_d2_05_3_mco.py`]*

The interface specification existed and was correct. The board's list of contributing causes shows why it did not protect the mission: it names the modelling of spacecraft velocity changes, knowledge of spacecraft characteristics, the decision about the fifth trajectory correction manoeuvre, the systems engineering process, communications among project elements, operations navigation staffing, training, and the verification and validation process [MCO-MIB]. Read as interface management, those causes reduce to three gaps.

1. **No end-to-end check of the interface.** The file passed from one team's software to another's without a test that pushed a known impulse through both halves and compared the output with the input.
2. **No owner of the interface as a whole.** Each side owned its software. Nobody owned the agreement that the numbers crossing between them were in the specified units.
3. **Anomalies did not reach the interface owner.** The board found that navigation discrepancies during cruise were discussed informally and not escalated through a formal process.

Each gap has a direct countermeasure in this chapter. The ICD names an owner for each side and for the document (§5.2.2). Each line carries a verification method, and for a data interface the method includes a test of the connected pair with known values (§5.3). And the ICD is a configuration item, so a question about it goes to the ICWG, where it is minuted, and not to a corridor conversation. Problem 5.6 asks you to write the unit check for an EOSAT-1 propulsion interface in the same pattern.

*[Source: MCO-MIB (root cause, factor 4.45, periapsis estimates, contributing causes); MCO-SRB gives a second view and is used in Chapter 16]*

---

## 5.6 EOSAT-1's interface set

### 5.6.1 The register

D2 builds EOSAT-1's interface register from the configuration, in the way a team would build it from the subsystem designs at PDR. Every power line in `eps.yaml` is an electrical interface; every parameter block and telecommand family in the telemetry database is a data interface; every conductor in the thermal network of `tcs.yaml` is a thermal interface; every unit mounted on the structure is a mechanical interface; the antennas are RF interfaces. The identifier format is `IF-<from>-<to>-nn`, so the identifier itself states the direction.

The register holds 30 internal interfaces over 22 of the 28 possible subsystem pairs: 11 data, 7 electrical, 6 mechanical, 5 thermal and 1 RF interface. Seven external interfaces connect the spacecraft to the dispenser (mass, envelope, separation and inhibits) and to the ground (S-band frequencies, station characteristics, the packet and database definition, and the UHF beacon). Figure 5.1 draws the internal set.

![Figure 5.1](figures/out/fig_d2_05_1_n2.png)

**Figure 5.1** — EOSAT-1 N² matrix with interface identifiers, built from the configuration. Each row is a source and each column a destination; a cell holds one coloured block per interface, labelled with its type and the last field of its identifier. The EPS row is almost entirely electrical and the OBDH row almost entirely data, as D1 predicts; the thermal row of the TCS and the mechanical row of the structure carry the interfaces that teams most often forget.

*[Source: `analysis/ch05_interfaces.py` (register `REG`, counts); `figures/scripts/fig_d2_05_1_n2.py`]*

The count of 22 active pairs is at the top of D1's 18–22 range for a typical CubeSat, which is what a 6U with propulsion, a cooled imager and a solar array drive should show. The six unused pairs are worth checking one by one at PDR, because an empty cell is either a real absence or a forgotten interface. On EOSAT-1, TT&C to AOCS is empty because the S-band patches are body-fixed and need no attitude data; payload to propulsion is empty because the imager is not used during burns, a rule that lives in the operations procedures and not in the hardware.

The register built from the configuration also has gaps of a second kind: interfaces that exist in the hardware and have no key in any file. It has no line for grounding and bonding, although every unit has a tie, or an absence of one, between its 0 V and the structure. It has no line for the inhibit chain, the three separation switches and the remove-before-flight pin that the series baseline places between the battery and the bus with one switch in the return. It has one line for the avionics stack mount and none for the stack connector that the boards share. A complete register adds one grounding and bonding line for each unit (owner: EPS lead, with the unit's lead for its side), one line for the inhibit chain (owner: EPS lead with the launch interface lead) and one for the stack connector profile (owner: system engineer). They are left out of the count of 30 so that the register stays the one the configuration generates; a team writing its own register puts them in at the IID stage.

### 5.6.2 Worked Example 5A: the EPS–payload ICD

**Inputs.** From `eps.yaml`: battery BPX class, 8S-1P Li-ion, open-circuit voltage 24.0 V at 0 % and 33.6 V at 100 % state of charge, nominal 28.8 V, unregulated battery-on-bus; imager supply on the 5.0 V rail, 5.5 W imaging and 2.4 W standby (TriScape100 datasheet values used as the power analogue); FPA cooler line 15.0 W. From `simulation.yaml`: bus-protection levels and the load-shed order (payload, FPA cooler, TT&C transmitter, AOCS wheels, propulsion) with one shed level per line. From `payload.yaml`: 8192 pixels of 5.5 µm, focal length 84.5 mm, 12 bit, four bands, configured line rate 244 Hz, image size 4 MiB. Assumed: point-of-load converter efficiency $\eta = 0.85$ (plain assumption; S3 owns the converter).

**Method.** (i) Express every bus threshold in state of charge with the linear OCV model of §5.3.1, slope $(33.6 - 24.0)/100 = 0.096$ V per percent. (ii) Compute rail currents $I = P/V$ and bus-side input currents with the converter equation. (iii) Check the data line from first principles: ground-track speed $v_g = \sqrt{\mu/r}\,R_E/r$, ground sample distance $\mathrm{GSD} = h\,p/f$, and the velocity-matched line rate

$$f_{line} = \frac{v_g}{\mathrm{GSD}}$$

with readout rate $R = N_{px} \times N_{bands} \times b \times f_{line}$.

**Result.** The protection ladder and the shed levels in state-of-charge terms are in Table 5.3; the ICD lines are in Table 5.4.

**Table 5.3** — EOSAT-1 bus thresholds converted to state of charge with the BPX linear OCV (24.0 V + 0.096 V per %).

| Threshold | Bus voltage (V) | State of charge (%) | Action |
|---|---|---|---|
| Under-voltage flag, payload shed | 28.4 | 45.8 | Imager line opened; S5 warning event |
| FPA cooler shed | 27.8 | 39.6 | Cooler line opened |
| EPS safe mode | 27.7 | 38.5 | FDIR safe mode, S12 alarm |
| TT&C transmitter shed | 27.2 | 33.3 | Transmitter line opened |
| AOCS wheels shed | 26.5 | 26.0 | Wheel line opened |
| AOCS safe mode | 26.1 | 21.9 | FDIR AOCS safe mode |
| Propulsion shed | 26.1 | 21.9 | Propulsion line opened (burn abort) |
| Under-voltage cascade | 25.9 | 19.8 | Fault-propagation cascade |

*[Source: `analysis/ch05_interfaces.py`; simulation.yaml `eps.bus_protection` and `load_shed`; O1 number log]*

**Table 5.4** — Extract from the EPS–payload ICD (IF-EPS-PL-01, IF-EPS-PL-02, IF-PL-OBC-01). Owners: EPS lead for supply-side values, payload lead for load-side values.

| Line | Parameter | Value and range | Condition | Owner | Verification |
|---|---|---|---|---|---|
| E-1 | Unregulated bus at the PCDU input | 24.0–33.6 V (28.8 V nominal) | All modes, battery OCV 0–100 % | EPS | Analysis (cell data), test on FlatSat |
| E-2 | Imager rail | 5.0 V, tolerance TBD-01 (closure: CDR, EPS) | Steady state | EPS | Test at unit level and on FlatSat |
| E-3 | Imager rail current | 1.10 A imaging; 0.48 A standby | 5.0 V rail input, steady state | Payload | Test (unit acceptance) |
| E-4 | Bus-side input current of the imager converter | 193–270 mA | 33.6 V to 24.0 V, $\eta$ = 0.85 assumed | EPS | Analysis, then FlatSat measurement |
| E-5 | Inrush at switch-on | TBD-02 (closure: CDR, payload) | Line switched by OBC | Payload | Test |
| E-6 | Payload line shed | Opens at 28.4 V (45.8 % SoC), first in order | Autonomous, in-model shed | EPS | Test on FlatSat with bus simulator |
| E-7 | FPA cooler line | 15.0 W | Cooler running | Payload | Test; consistency with payload.yaml and tcs.yaml |
| E-8 | FPA cooler shed | Opens at 27.8 V (39.6 % SoC), second in order | Autonomous | EPS | Test |
| D-1 | Raw frame per capture | 4 MiB (see finding D2-DR-01) | One capture | Payload | Review of design, test |
| D-2 | Focal-plane readout | 244 Hz line rate, 95.9 Mbit/s (see finding D2-DR-03) | During capture | Payload | Analysis, test |

The rail draws 1.10 A in imaging and 0.48 A in standby. On the bus side, with the assumed converter efficiency, the imager converter draws between 193 mA at a full battery (33.6 V) and 270 mA at an empty one (24.0 V); the harness, connector and protection are sized for the 270 mA end. Imaging with the cooler running takes 20.5 W from the bus at the user (5.5 W + 15.0 W), before converter losses.

**Sanity check.** The midpoint of the OCV range, $(24.0 + 33.6)/2 = 28.8$ V, equals the datasheet nominal voltage, so the linear model is anchored at both ends and in the middle. The ratio of the two input currents, $270/193$, equals $33.6/24.0 = 1.40$, as it must for a constant-power load. The shed order in the O1 number log matches the order in `simulation.yaml`, which the analysis script asserts.

**What the check of the data line found.** At the 450 km altitude declared when the imager was sized, the geometry gives $v_g = 7.137$ km/s, GSD 29.3 m and a velocity-matched line rate of 243.7 Hz, which is the configured 244 Hz. At the 513 km orbit EOSAT-1 flies, the same optics give $v_g = 7.039$ km/s, GSD 33.4 m, a swath of 273.5 km and a matched line rate of 210.8 Hz, which would read out 82.9 Mbit/s instead of 95.9 Mbit/s. The configured line rate over-samples along track by a factor of 1.157. The second data line has a related problem that `payload.yaml` already records: the frame geometry (8192 pixels × 4 bands × 12 bit × 2048 lines) implies a raw frame of 100.7 MB, about 24 times the 4 MiB the ICD carries.

> **Design-review finding D2-DR-03.** *Imager line rate and readout rate not re-derived after the orbit change.* The ICD line D-2 (244 Hz, 95.9 Mbit/s) was sized at 450 km. At 513 km the velocity-matched values are 210.8 Hz and 82.9 Mbit/s; the configured values over-sample along track by 15.7 % and make the pixels non-square on the ground. **Options.** (a) Re-derive the line rate at 513 km and update `payload.yaml`, the ICD and the readout electronics' timing (preferred if the imager is still in Phase C); (b) keep 244 Hz and record the over-sampling as an accepted deviation with its effect on along-track GSD (28.8 m along track against 33.4 m across); (c) re-derive the field of view to restore the 240 km swath, which the configuration leaves as an owner decision. The finding is a direct consequence of change ECR-002 (Chapter 6), whose impact analysis did not reach the payload ICD. **Owner:** payload lead with P1, *Optical Payloads*.

> **Design-review finding D2-DR-01.** *Image size on the data interface is a courseware abstraction.* The 4 MiB raw frame in the ICD is about 1/24 of the 100.7 MB the frame geometry implies. `payload.yaml` records this deliberately (defect #82) so that downlink stays the binding constraint in training. D2 records it as an ICD line whose value is not physical, so that any analysis using it (data budget, mass memory sizing) carries the caveat. **Options.** Keep and label (current choice); or carry the physical frame with an on-board compression ratio as a separate ICD line. **Owner:** payload lead with O1.

*[Source: `analysis/ch05_interfaces.py` §5A; eps.yaml; payload.yaml; simulation.yaml]*

### 5.6.3 Worked Example 5B: the space–ground ICD

**Inputs.** From `ttc.yaml`: downlink 2200.0 MHz; power amplifier 2.0 W RF, 3.0 dBW at the antenna port; spacecraft antenna gain 3.0 dBi (EIRP 6.0 dBW); atmospheric loss 0.5 dB at and above 30° elevation, scaled by $\sin 30°/\sin\varepsilon$ below; polarisation loss 0.3 dB; implementation loss 2.0 dB; G/T derate 1.5 dB below 10°; required $E_b/N_0$ 9.6 dB before coding gain; HIGH rung 128 kbit/s QPSK with Reed–Solomon coding, coding gain 6.0 dB; LOW rung 16 kbit/s with 7.5 dB. From `ground_stations.yaml`: G/T from 18.5 dB/K (Troll) to 22.0 dB/K (Inuvik), 5° mask. Altitude 513 km.

**Method.** Slant range at elevation $\varepsilon$ from altitude $h$:

$$d = R_E\left[\sqrt{\left(\frac{R_E + h}{R_E}\right)^2 - \cos^2\varepsilon} - \sin\varepsilon\right]$$

free-space path loss $L_{fs} = 20\log_{10} d_{km} + 20\log_{10} f_{MHz} + 32.45$ dB, carrier-to-noise density

$$\frac{C}{N_0} = \mathrm{EIRP} - L_{fs} - L_{atm} - L_{pol} - L_{impl} + \frac{G}{T} - \Delta_{G/T} + 228.6$$

and margin $M = C/N_0 - 10\log_{10}R_b - (E_b/N_0)_{req} + G_c$, at the worst geometry (5° elevation, the station with the lowest G/T, the highest rate).

**Result.** At 5° the slant range is 2111.7 km and the path loss 165.79 dB. With the atmospheric loss scaled to 2.87 dB and the 1.5 dB derate at Troll, $C/N_0 = 80.64$ dB·Hz, $E_b/N_0 = 29.57$ dB at 128 kbit/s against a requirement of 3.60 dB after coding gain, and the margin is **26.0 dB**. The LOW rung at the same geometry closes with 36.5 dB.

**Sanity check.** The repository's own tool, `sim/tools/link_budget_ladder.py`, run on the same configuration, reports "Worst case: HIGH at Troll, 5 deg = 26.0 dB", and O1's number log carries the same value; the script asserts the agreement. The step between the rungs, 10.53 dB, equals $10\log_{10}(128/16) = 9.03$ dB of rate plus the 1.5 dB difference in coding gain, so the two budgets are consistent with each other. At the 450 km altitude of the SRR baseline the same link has a 1944.5 km slant range and 26.7 dB, 0.72 dB more, which bounds the effect of the orbit change on this interface.

The space–ground ICD therefore records a requirement (SR-LNK-001: at least 3 dB at 5° on the HIGH rung) and a design value 23 dB above it. A margin that large leaves room to resolve the open finding on power flux density (§5.4.2): reducing the transmitted power by 10 dB would still leave 16 dB. That trade belongs to S8 and L1. The ICD's job is to state the numbers both sides rely on: frequencies, rates, EIRP, station G/T, mask, and the time it takes to move one 4 MiB image at 128 kbit/s, 262.1 s.

*[Source: `analysis/ch05_interfaces.py` §5B; sim/tools/link_budget_ladder.py output 2026-12-01; ttc.yaml; ground_stations.yaml; O1 number log]*

### 5.6.4 Worked Example 5C: the launch ICD mass line

**Inputs.** Dry mass 12.0 kg and iodine propellant 0.378 kg (`prop.yaml`), so a wet mass of 12.378 kg; CDS Rev 14.1 Table 1, 6U typical maximum 12.00 kg [CDS-14.1]; requirement SR-MASS-001 written at SRR as "wet mass within the launch allocation, ≤ 12.00 kg" (X-02).

**Method.** Compare the mass line with the requirement and with the dispenser rule; identify who can change which number.

**Result.** The wet mass exceeds the CDS figure by 0.378 kg, 3.2 % of 12.00 kg, before any margin is applied. Under D2's margin schedule (Chapter 7) the predicted mass at PDR, including the system margin, is 14.96 kg, so an allocation of at least that value would have been needed for zero margin at PDR (NUMBERS 1.10).

**Sanity check.** The excess is visible in the configuration alone, 12.0 + 0.378 − 12.00 = 0.378 kg, with no margin policy involved. With the former 0.400 kg monopropellant load the excess was 0.40 kg; the iodine thruster changed it by 22 g because `prop.yaml` kept the 12.0 kg dry allocation. The margin policy only makes the gap larger at earlier phases.

Because the CDS lets the launch provider accept a larger mass mission by mission, the project's action is a **request for deviation** against SR-MASS-001, supported by the dispenser's own slot limit, and a change to the requirement once the launch-service agreement fixes the mission-specific allocation. Chapter 6 follows the request through the change control board (Worked Example 6C), and Chapter 7 shows the margin history against both the CDS figure and the allocation the project needed.

> **Design-review finding D2-DR-04.** *Launch mass interface not controlled against the dispenser actually flown.* SR-MASS-001 and the launch ICD quote the CDS 6U typical maximum (12.00 kg); EOSAT-1's 12.378 kg wet mass exceeds it by 0.378 kg (3.2 %). **Options.** (a) Raise an RFD now and replace the CDS figure with the EXOpod Nova 6UXL slot limit from the launch-service agreement (preferred; value owned by V2); (b) remove 0.38 kg of dry mass (the configuration offers no unit whose removal keeps every function, although 1.10 kg of the dry allocation is unallocated, D2-DR-06); (c) off-load iodine (each 10 g removed costs 9.23 m/s of a ΔV margin of 288.6 m/s, but SR-DV-001 needs at least 69 g, Chapter 2, so off-loading alone stops at least 69 g above 12.00 kg). **Owner:** launch interface lead with V2.

*[Source: `analysis/ch05_interfaces.py` §5C; prop.yaml; CDS Rev 14.1 Table 1 and §2.2.10.1; series baseline]*

The figure of 9.23 m/s per 10 g in option (c) follows from the rocket equation at the design specific impulse: $\partial \Delta v/\partial m_p \approx I_{sp} g_0 / m_{wet} = 1165 \times 9.807 / 12.378 = 923.0$ m/s per kg. With the former module (208 s, 12.40 kg) it was 164.5 m/s per kg.

### 5.6.5 Worked Example 5D: the supply range of two bought units

**Inputs.** Bus range 24.0 to 33.6 V and the linear open-circuit model of Worked Example 5A (`eps.yaml`). Shed levels of Table 5.3: the propulsion line opens at 26.1 V and the transmitter line at 27.2 V (`simulation.yaml`). Stated supply range of the iodine thruster, 12 to 28 V [NPT30-SHEET]; stated supply range of the S-band transceiver named in `eps.yaml` as the reference part, 11 to 28 V. Both lines are switched from the unregulated bus with no converter between the bus and the unit (D4 Table 10.2).

**Method.** An ICD range check has two sides: the range the source can present and the range the load accepts. The line passes when the first lies inside the second. Where it does not, express the overlap in state of charge with the relation of §5.3.1 to show how much of the operating range is covered.

**Result.** The upper limit of both units, 28.0 V, corresponds to a state of charge of $(28.0 - 24.0)/0.096 = 41.7$ %. Above that the bus is outside the stated range of both units, by up to 5.6 V at full charge. The propulsion line is closed only above 26.1 V (21.9 %), so the thruster is inside its stated range between 21.9 % and 41.7 % state of charge, a band of 19.8 points. The transmitter line is closed only above 27.2 V (33.3 %), so the transceiver is inside its range between 33.3 % and 41.7 %, a band of 8.3 points. EOSAT-1's deepest regular discharge leaves the battery far above 41.7 %, so in normal operations both units are powered above their stated maximum whenever they are on.

**Table 5.5** — ICD range check for the two bus-fed bought units.

| Line | Source range (V) | Unit's stated range (V) | Line closed above | In range between | Result |
|---|---|---|---|---|---|
| IF-EPS-PROP-01, prop | 24.0–33.6 | 12–28 | 26.1 V (21.9 %) | 21.9 % and 41.7 % SoC | Fails above 28.0 V |
| IF-EPS-TTC-01, ttc_tx | 24.0–33.6 | 11–28 | 27.2 V (33.3 %) | 33.3 % and 41.7 % SoC | Fails above 28.0 V |

**Sanity check.** The nominal bus voltage, 28.8 V, is itself above 28.0 V, so the check fails at the nominal point and needs no worst case. The two stated ranges are single lines from a product sheet and a configuration comment; neither says whether 28 V is an absolute maximum or a recommended one, and the answer to that question is in the vendors' interface documents.

> **Design-review finding D2-DR-21.** *Thruster supply range not inside the bus range.* IF-EPS-PROP-01 feeds a unit with a stated supply range of 12 to 28 V from a bus of 24.0 to 33.6 V; the line has no voltage entry, so the ICD could not show the conflict. **Options.** (a) Obtain the vendor's ICD and confirm the absolute maximum input; (b) add a converter on the propulsion line (mass, 82 W of conversion loss to reject, a new failure mode); (c) lower the charge limit of the bus (capacity given up); (d) select a unit variant rated for the bus. **Recommended in the text.** None; the series keeps the design and teaches the finding. Add the voltage line to the ICD with its status. **Owner:** S5 with S3 (series finding); the ICD line is the system engineer's.

> **Design-review finding D2-DR-22.** *S-band transceiver supply range not inside the bus range.* The transmitter side of IF-EPS-TTC-01 feeds a reference part with a stated range of 11 to 28 V from the same bus, with the same gap in the ICD. **Options.** As for D2-DR-21, the converter here carrying 11 W. **Recommended in the text.** None; taught as a finding. **Owner:** S8 with S3 (series finding); the ICD line is the system engineer's.

*[Source: `analysis/ch05_interfaces.py` §5D; eps.yaml; simulation.yaml; ThrustMe NPT30-I2 product sheet, 2021 (to be confirmed against the current datasheet and the vendor ICD); transceiver range from the `eps.yaml` comment (to be confirmed against the vendor datasheet); owner ruling of 15 December 2026]*

---

## Summary

Interface management turns the filled cells of the N² matrix into controlled agreements. ECSS-E-ST-10-24C Rev.1 gives four documents for the four questions asked along the way: the IID (which interfaces exist and who owns them) by SRR, the IRD (what each side must provide) by PDR, the ICD (the agreed values on both sides) at a first issue by PDR and free of TBDs by CDR, and the IDD (one side's detailed design). An ICD line is complete when it has a value with a range, the condition in which it applies, an owner on each side and a verification method; the ICWG keeps the lines moving, and the signatures of both sides make the ICD a configuration item.

External interfaces differ in who can change them. The dispenser and the frequency regulator set rules the project can only comply with or ask to deviate from. The telemetry and telecommand database is the largest interface on the spacecraft and needs one source, units in the definition and change control. Mars Climate Orbiter shows what an interface specification without an end-to-end check and an owner costs: a factor of 4.45 in every small-force impulse and a spacecraft lost at insertion.

EOSAT-1's register holds 30 internal interfaces over 22 of 28 possible pairs and 7 external ones. The EPS–payload ICD states its protection thresholds in state of charge (payload shed at 28.4 V, 45.8 %) and its currents across the full bus range (193–270 mA at the converter input). The space–ground ICD closes with 26.0 dB at 5° on the HIGH rung, reproduced independently of the simulator's tool. The launch mass line exceeds the CDS figure by 0.378 kg. The range check of Worked Example 5D shows two bought units, the thruster and the S-band transceiver, with stated supply ranges that end at 28 V on a bus that reaches 33.6 V (D2-DR-21, D2-DR-22). The check of the data line found that the imager readout was never re-derived after the orbit change (D2-DR-03), an example of an interface broken by a change made elsewhere, which is where Chapter 6 begins.

---

## Problems

**5.1** Write the AOCS–OBC data ICD for EOSAT-1 (IF-OBC-AOCS-01 and IF-AOCS-PL-01): list the lines you need, with owners and verification methods. Then add the electrical line for the AOCS suite and compute the current it draws from the unregulated bus in FINE_POINT (15 W, fed directly from the bus) at both ends of the bus range.

**5.2** A draft ICD for a camera contains the lines "supply 12 V", "power 4 W", "data over SPI", "mass about 300 g", "operating temperature room temperature". Identify what is missing from each line and rewrite each as a bounded, owned, verifiable line.

**5.3** Write the ICD for the EOSAT-1 UHF beacon downlink (IF-SC-GS-04). Using the `ttc.yaml` beacon block (437.5 MHz, 1.0 W RF, 0 dBi, 1 kbit/s, coding gain 7.5 dB, required $E_b/N_0$ 9.6 dB, atmospheric 0.2 dB, polarisation 3.0 dB, implementation 2.0 dB, ground G/T −8 dB/K), compute the margin at 5° elevation from 513 km with no elevation scaling of the atmospheric loss and no G/T derate.

**5.4** Build the dispenser compliance table for EOSAT-1 for mass, envelope, separation inhibits and quiet period, marking each line compliant, non-compliant or TBD. For the mass line, state the excess over the CDS figure in kilograms and percent, and the smallest allocation that would have given zero margin at PDR under D2's margin policy.

**5.5** Treat the EOSAT-1 real-time housekeeping definition as an ICD between the flight software and the ground. `ttc.yaml` states that the shipped housekeeping structures generate 1378.5 bit/s of packets, which becomes 1588 bit/s of channel after framing and coding. What fraction of the LOW rung does real-time housekeeping occupy? Which ICD lines would change if a new housekeeping structure were added?

**5.6** Write an MCO-style unit check for EOSAT-1's propulsion interface. One arc at the N1 thrust of 0.80 mN lasts 20 min. Compute the impulse, the number a tool would write if it reported pound-force seconds, the error if the navigation software read that number as newton seconds, and the true and modelled velocity changes for the 12.378 kg wet spacecraft. Describe the test that would catch the error before flight.

**5.7** A three-organisation project (a university building the bus, a company supplying the imager, a national agency providing the ground stations) has the interfaces EPS–imager, OBC–imager, spacecraft–ground and spacecraft–dispenser. Assign the owner of each side and of each document, and state which party's document governs each external interface.

## Answers

**5.1** Lines: physical bus and levels, protocol and rate, command set with argument ranges, telemetry block 0x02xx with units and calibration, mode transition timing, reset behaviour, the FINE_POINT dependency of image capture. Bus current 0.625 A at 24.0 V and 0.446 A at 33.6 V.

**5.2** Each line needs a range and a condition (for example "12.0 V ± 0.6 V at the camera connector, all modes"), a per-mode power, the SPI mode, clock rate and message formats, a mass with a tolerance and a measurement method, and operating and survival temperature ranges at a defined reference point; each line needs an owner and a verification method.

**5.3** Path loss 151.76 dB; $C/N_0$ 63.64 dB·Hz; $E_b/N_0$ 33.64 dB; margin 31.5 dB.

**5.4** Mass: non-compliant with the CDS figure by 0.378 kg (3.2 %), deviation required; 14.96 kg allocation for zero margin at PDR. Envelope and inhibits: TBD against the 6UXL user guide (V2). Quiet period: non-compliant, 1800 s configured against the 2700 s (45 minutes) of the CDS; finding owned by V2 and V1.

**5.5** 1588/16 000 = 9.9 % of the LOW rung. Lines affected: housekeeping structure list and rates, the generated packet rate, the channel load on each rung, the ground database version.

**5.6** Impulse 0.80 × 10⁻³ × 1200 = 0.960 N·s; written as 0.2158 lbf·s; read as N·s the error is 0.744 N·s (77.5 % missing); true Δv 77.6 mm/s, modelled 17.4 mm/s. Over the 459 arcs of the disposal campaign the navigation model would expect a perigee drop of less than a quarter of the true one. The test passes a known impulse from the propulsion model through the tool chain to the navigation input and compares the two values with a stated tolerance.

**5.7** One owner per side (the party that builds or operates it); the system engineer of the bus owner owns the internal ICDs and the compliance matrices; the agency's station document governs the space–ground interface and the dispenser provider's document governs the launch interface.

---

## References

[CDS-14.1], [D1], [ECSS-E-ST-10-24], [ECSS-M-ST-10], [EOSAT1_SERIES_BASELINE] (`books/kit/EOSAT1_SERIES_BASELINE.md`), [MCO-MIB], [MCO-SRB], [NASA-SEH], [O1], [ISO-17981], [ISO-11892], [GENCUBE-GCA] (GenCube backbone profile GC-A, `data/profiles/gc-a.yaml`, 15 December 2026), [NPT30-SHEET] (ThrustMe, NPT30-I2 product sheet, 2021), [PATADIA] (TU Delft MSc thesis on reduced thermal modelling of CubeSats); EOSAT-1 configuration files `sim/configs/eosat1/` (eps.yaml, ttc.yaml, payload.yaml, prop.yaml, simulation.yaml, mission.yaml, planning/ground_stations.yaml); analysis script `analysis/ch05_interfaces.py`.
