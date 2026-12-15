# Chapter 17 — Product Lines and Repeatable Builds

> **Recommended background.** Chapter 5 (interface management, §5.3.3 on bought units), Chapter 6 (configuration management), Chapter 7 (budgets and margins) and Chapter 15 (the tailored document set). D1, *Concurrent Spacecraft Design*, §16.3 on learning curves. The board specification of the LibreCube project and the hardware documentation of the OreSat project are open examples of a stack defined once and reused, and are worth reading beside this chapter.

*A second order, Monday 6 November 2028.* EOSAT-1 has been disposed of and closed out. A partner asks the same team for a spacecraft with a different imager, on a different launch, in eighteen months. The team's first instinct is to copy the EOSAT-1 repository and start editing. This chapter is about what to do instead: decide which parts of the first project were the platform and which were the mission, and put the two under separate control.

## Learning objectives

By the end of this chapter, you will be able to:

1. Separate what a platform fixes from what a mission varies, and state each variation point as an interface with an owner.
2. Describe a stack backbone as a controlled interface and a bought part as an interface record with a source and a status on every value.
3. Set up configuration management, budgets, reviews and the document set for a platform and for the missions built on it.
4. Identify the parts of a programme that repeat builds do not speed up, and plan for them.

---

## 17.1 One spacecraft or a platform

Every chapter so far has treated EOSAT-1 as one spacecraft built once. Many teams now build the second and third spacecraft from the first one's design, and companies that build in numbers publish enough about their practice to show a pattern. Planet reports more than 400 satellites over more than a dozen design iterations, with common mechanical and electrical attributes across builds and portable automated test stations [PLANET-2019]. Spire describes one in-house bus used for all its satellites through more than 30 design iterations [SPIRE-MFG]. In each published account there is a single bus design, iterated on a plan, with shared interfaces and repeatable test equipment. None of the accounts describes a catalogue of freely mixed parts.

A **product line** is a platform together with the rules for varying it. Three things usually vary: the size (for CubeSats, from 1U to 12U), the payload, and the choice of part within a category, such as one of two radios. Each of these is a **variation point**. A variation point costs more than it appears to, because every option at the point is an interface that must be specified, checked and verified again. A platform with two radios, two computers and three sizes has twelve combinations, and a claim that "the platform is qualified" has to say which of the twelve were built and tested.

The systems engineering of a product line therefore starts with a decision about scope: the fewest variation points that still serve the missions the team expects. Everything else in this chapter follows from holding those points under control.

*[Source: PLANET-2019; SPIRE-MFG (figures as stated by the companies; the reading of a common pattern is this book's)]*

## 17.2 The backbone as a controlled interface

In a CubeSat built from stacked boards the platform's central interface is the stack connector. Chapter 5 §5.3.3 noted that vendors agree on only a small core of its 104 pins, which ISO 17981:2024 fixes as the 5 V and 3.3 V supplies, ground and the I²C pair [ISO-17981]. A product line makes the rest explicit by writing a **backbone profile**: the list of pins that pass from board to board, the function of each, and the rule that every pin not on the list is open and passes nothing between boards.

The open GenCube profile GC-A is an example for 1U to 3U stacks. Its pass-through core is sixteen pins: two for a CAN bus, four for two I²C buses, two each for 5 V and 3.3 V, four for ground and two for the battery rail, with a battery class of two cells in series (6.0 to 8.4 V) and the rule that a bus carries two CAN terminations and one set of I²C pull-ups, wherever the boards come from [GENCUBE-GCA]. A board whose own pin map differs from the profile joins the stack through an adapter that re-routes its signals.

A profile is a baselined ICD in the sense of Chapter 5, and a configuration item in the sense of Chapter 6. It has an issue number, both sides sign it (here, every board owner), and a change to it goes to the change board of the platform, because it touches every mission built on that platform. The battery voltage class belongs in the profile for the same reason. Three classes are on sale for CubeSats, roughly 6 to 8.4 V, 12 to 16.8 V and 24 to 33.6 V, and every unit that draws from the battery rail must accept the whole range of the class chosen. EOSAT-1's two supply-range findings (D2-DR-21 and D2-DR-22) are what the absence of that rule looks like on a single spacecraft.

*[Source: ISO 17981:2024 (public preview only; full text not read); GenCube profile `gc-a.yaml`, 15 December 2026; battery classes from vendor catalogues as surveyed for the GenCube project]*

## 17.3 Parts as interface records

A product line keeps each part it may use as a record. The record lists the part's ports; for each port the connector, the pins, the signal type, the direction and the voltage range; the alternatives its option sheet offers; and its mass, power, thermal limits and mounting. Every value carries the document it came from and a status: confirmed from a controlled vendor document, extracted from a public page, or unconfirmed. ISO 11892:2024 gives a format for a unit interface document that can serve as the list of fields [ISO-11892].

Two properties of such a library matter to the systems engineer. The first is **completeness by data group**. A record may have a confirmed mechanical outline and no pin data at all, and a check that needs pins must then report "not checked" for that part instead of passing. The second is **tiers of data**. Much vendor pin and protocol data is supplied under a non-disclosure agreement. A team keeps such data in a private tier that it does not publish, and the public tier holds only what the vendor has published. This book follows the same rule: it prints no vendor pin tables, and it includes no vendor-restricted or export-controlled technical data.

## 17.4 Configurable to be compatible

With a profile and a library of records, compatibility becomes something a tool can check. For a chosen set of parts and options the checks are:

- each pin of the backbone has at most one driver of each kind, and no board puts a supply on a pin another board uses as a signal;
- every supply rail lies inside the stated input range of every unit on it, over the whole range of the rail;
- each shared bus has the number of terminations and pull-up sets the profile allows;
- no two units answer to one address on a bus;
- every option needed to make the above true is one the vendor's option sheet offers.

The output is a report with one line per check and per part, each marked pass, fail or not checked for lack of data. That report is review evidence: it is attached to the interface section of the PDR and CDR data packs (Chapter 9) in place of a statement that the parts are "compatible".

Where a board cannot be configured to fit, an adapter board carries its signals to the profile's pins. An adapter is a part of the platform with its own record and its own drawing, built for a specific board and option set. It may re-route, level-shift and terminate. It carries no inhibit function: the lines of the inhibit chain between the battery and the bus run by harness, where they can be inspected and where no board swap can alter them (D4 §8.3.3).

*[Source: GenCube build brief and profile notes, 15 December 2026; the check list is this book's summary of them]*

## 17.5 Configuration management for a line

A product line has two kinds of baseline. The **platform baseline** holds the backbone profile, the structure for each size, the part records approved for use, the adapters, the platform's flight software and the generic documents of §17.7. The **mission baseline** holds the selection: which size, which part at each variation point with its option sheet as ordered, the payload and its ICD, the orbit and the launch.

A change request states which baseline it touches. A change to one mission, such as a different radio from the approved list, goes to that mission's board and needs the compatibility report rerun. A change to the platform, such as a new pin in the profile or a new issue of an adapter, goes to the platform board, and its impact analysis lists every mission built or in build, because a platform change can invalidate evidence that those missions rely on.

Each spacecraft built is identified by a **variant identity** (the selection it implements) and a serial number, and the configuration status accounting records **effectivity**: from which serial number a platform change applies. The as-ordered configuration of each bought unit (Chapter 6 §6.1.1) is part of the record for that serial number. Without effectivity a team cannot answer the first question of any anomaly investigation on the third spacecraft, which is whether the first two are affected.

## 17.6 Budgets and margins for a line

A single mission has one mass budget and one power budget. A platform has an **envelope budget** for each size: the largest mass, power and volume the platform's units may take for any allowed selection, and what is left for the payload. The mission budget is then a line-by-line instance of the envelope, and the first check at mission level is that every line is inside it.

Some quantities are too dependent on the build to be given as one number, and a platform gives them as **classes**. A thermal interface class states how a board is coupled to the structure (for example through spacers only, or through a clamped edge or a strap) with a conductance range for each and the test behind the range. A grounding class states how a board's mounting holes are tied to its 0 V: a direct tie, a resistor and capacitor, or open. A class is an allocation with a stated confidence, and a mission that selects a part inherits the class with it. EOSAT-1's stack conductance finding (D2-DR-23) shows the need: a single assumed value of 0.6 W/K with no joint design or test behind it, where published measurements for spacer-mounted boards are more than ten times lower.

The margin rule of Chapter 7 carries over with one addition already made there: the maturity class of a line follows the status of its data. A part whose mass is confirmed from the vendor's controlled document for the variant ordered is in the 5 % class; one whose mass was read from a web page is in the 10 % class until the document arrives.

## 17.7 Reviews, documents and verification for a line

The platform is reviewed once, through its own PDR and CDR, on the envelope budgets, the profile, the compatibility checks for every allowed combination and the generic analyses. A mission built on a reviewed platform holds a **delta review**: the board looks at the selection, the payload interfaces, the mission budgets against the envelope, the compatibility report for this selection, and every place where the mission falls outside what the platform review covered.

The tailored document set of Chapter 15 sorts into three groups for a platform. Table 17.1 gives the sorting; about half of what a launch provider asks for is stable for a fixed platform.

**Table 17.1** — The twelve tailored documents of Table 15.2 sorted for a product line: written once for the platform, written once with fields filled for each mission, or written for each mission.

| Group | Documents (numbers from Table 15.2) | What changes for a mission |
|---|---|---|
| Platform (written once) | Project and SE plan (1); design file (4); platform ICDs and the backbone profile (6, in part); verification and AIT plan (7); structural, venting and inhibit analyses and the qualification reports (8, in part) | Nothing, unless the mission falls outside the envelope; then a delta justification |
| Hybrid (generic body, mission fields) | Requirement baseline (2); RTM and VCD (3); technical budgets (5); payload ICDs (6, in part); risk and nonconformance log (9); launch compliance matrix and safety data (12, in part) | Payload, orbit, launch provider's requirement list and load factors, serial-number data |
| Mission (written each time) | Acceptance test reports and measured mass properties for each serial number (8, in part); schedule and cost (10); operations plan and payload cards (11); licences, frequency filings, registration and signed letters (12, in part) | All of it |

*[Source: classification after the GenCube survey of launch-provider deliverables (NASA CubeSat 101, the rideshare and dispenser user guides); the mapping onto Table 15.2 is this book's]*

Verification follows the same split. Analyses done to the envelope loads and environments are platform evidence, and acceptance tests on each serial number are mission evidence. How a repeated build is qualified, and how much of one unit's qualification a later unit may claim, is outside this book; the GenCube documentation treats it for that product line, and the launch provider's rules govern in every case. ISO 19683, whose second edition of 2026 adds material on constellation programmes, is the international standard to obtain on the subject [ISO-19683].

## 17.8 What stays slow

A platform shortens design and assembly. The published record suggests that three other things then set the pace of a programme. The first is licensing. Swarm's first application to the United States regulator was filed in April 2017 and denied in December 2017 on a property of the spacecraft itself, its trackability at a very small size [FCC-18-184]; a product line that spans sizes and orbits should therefore hold the regulator-facing limits (minimum size, disposal lifetime, altitude limits for spacecraft without propulsion) as design rules of the platform. The second is launch cadence: Planet reports a line balanced to one spacecraft a day while launches came about quarterly [PLANET-2019]. The third is procurement and customer-specific work. Quoted lead times for a commercial bus start at about four months [NANOAVIONICS-2024] while assembly takes days, which points at parts supply, payload integration and paperwork; that reading is an inference from the published figures and no company states it.

For the schedule of Chapter 11 the consequence is that the critical path of a repeat build runs through the licence applications, the long-lead orders and the launch manifest, and the platform team's first actions on a new mission are on those three lines.

*[Source: FCC order FCC 18-184 (2018); PLANET-2019; NANOAVIONICS-2024. The statements about licensing are subject to the Notice at the front of this book]*

## 17.9 The examples of this book

EOSAT-1 was designed as one spacecraft with generic units, and it remains this book's teaching example: its findings on supply range, stack conductance and unallocated mass are the kind a platform's rules exist to prevent. A second, buildable example built with GenCube is planned.

---

## Summary

- A product line is a platform and the rules for varying it. Each variation point is an interface to specify, check and verify again, so the scope decision is the fewest variation points that serve the expected missions.
- The backbone profile is a baselined ICD and a configuration item: a small pass-through core, every other pin open, and the battery voltage class stated.
- Parts are held as interface records with a source and a status on every value, complete or incomplete by data group, in public and private tiers. Compatibility is a report produced by checks on those records and filed as review evidence.
- Platform and mission have separate baselines and change boards; each spacecraft has a variant identity and a serial number, and platform changes carry effectivity.
- Budgets become envelopes for each size, and build-dependent quantities become classes with a stated range and test.
- Licensing, launch cadence and procurement set the pace of a repeat build.

---

## Problems

**17.1** A platform offers two computers, two radios and three sizes. List the combinations. Propose a rule that reduces the number that must be checked and tested, and state what a customer loses by it. *(Answer: twelve; open, for example fixing the computer per size.)*

**17.2** Write the change request for adding a second I²C pull-up option to an adapter board on a platform with two spacecraft delivered and one in build. Which baseline does it touch, which board decides, and what does the effectivity statement say? *(Answer: platform baseline; platform board; effectivity from the serial number in build or the next, with a statement on whether the delivered units are affected.)*

**17.3** A team wants to add a payload that draws 9 W from the battery rail of a platform whose class is 6.0 to 8.4 V. The payload's stated input range is 7 to 9 V. Run the range check of Worked Example 5D and state the result and the options. *(Answer: fails between 6.0 and 7.0 V; a converter on the payload line, a payload variant with a wider range, or a rule that the payload is off below the state of charge at which the rail reaches 7.0 V.)*

**17.4** One catalogue board is to be replaced by another vendor's board in the same category. List the records, checks and documents that must be redone, and those that stand. *(Answer: open; at least the part record, the compatibility report, the adapter, the grounding and thermal classes, the mass and power lines and the affected ICDs; the profile, the structure analyses and the generic safety analyses stand if the envelope is respected.)*

**17.5** Sort the documents a launch provider asked EOSAT-1 for (V2, *Launch Interfaces and Procurement*) into platform, hybrid and mission. Which would a second EOSAT-1 with a different imager have to rewrite? *(Answer: open.)*

---

## References

- [FCC-18-184] Federal Communications Commission, *In the Matter of Swarm Technologies, Inc.*, Order FCC 18-184, adopted 14 December 2018.
- [GENCUBE-GCA] GenCube project, backbone profile GC-A (`data/profiles/gc-a.yaml`) and build brief, 15 December 2026.
- [ISO-11892] ISO 11892:2024, *Space systems — Subsystems/units to spacecraft interface control document* (full text not read; cited as a standard to obtain).
- [ISO-17981] ISO 17981:2024, *Space systems — Cube satellite (CubeSat) interface* (public preview read; full text not read).
- [ISO-19683] ISO 19683:2026, *Space systems — Design qualification and acceptance tests of small spacecraft and units*, second edition (preview read; cited as a standard to obtain).
- [NANOAVIONICS-2024] NanoAvionics, company statement on bus lead times, May 2024.
- [PLANET-2019] Planet Labs, paper on Dove manufacturing and test at scale, Small Satellite Conference, 2019 (full citation in SOURCES.md).
- [SPIRE-MFG] Spire Global, satellite manufacturing page, read December 2026.
