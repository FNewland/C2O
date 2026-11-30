---
title: "Spacecraft Mission Operations — An Open Textbook on Flying a Small Satellite"
authors: "Franz Newland"
version: "OER edition 1.0 — 2027"
licence: "CC BY 4.0"
language: en
toc: true
---

# How to Use This Book

This is an open textbook on the operations of a small spacecraft: what a team does, from the moment the spacecraft leaves the launcher to the moment it is switched off for good, to keep it healthy and make it deliver its mission. It is written for final-year undergraduates, graduate students and early-career engineers who have met spacecraft design and now want to know how a spacecraft is flown, and for anyone joining an operations team for the first time.

It is volume O1 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, takes a mission from need to a reviewed design and treats operations as far as the design must support them. This book starts where that one stops. It refers back to it by title where a design topic matters to the operator, and it leaves the radio-frequency chain to *Signals from Orbit* (O2) and orbit determination and conjunction analysis to *Space Situational Awareness Analysis* (O3). Every subsystem is seen here from the operator's side: what you monitor, what you command and what goes wrong.

**Part I — Foundations (Chapters 1–3)** bridges from design to operations, introduces the spacecraft the book flies and its ground segment, and follows a telecommand from the operator's console to the spacecraft and back.

**Part II — The mission operations centre and its tools (Chapters 4–11)** describes the operations centre: its rooms, positions and lines of authority; the voice loop and shift handover; the mission control system; procedures and the tools that run them; planning and scheduling; flight dynamics; ground stations and networks; and the archive, trend analysis, reporting and anomaly tracking.

**Part III — Operations phases and their cards (Chapters 12–16)** walks through the phases of a mission and the readiness reviews between them, the preparation of the team, the launch and early orbit phase, commissioning and routine operations, with the operations cards for each phase.

**Part IV — Anomalies, contingencies and emergencies (Chapters 17–19)** gives a method for handling anomalies, the contingency cards, and the emergency, end-of-life and disposal cards.

**Part V — Reference** holds the card catalogue (Appendix A), the telemetry, monitoring and FDIR reference, which is published online (Appendix B), the only description in the book of the open simulator's user interface (Appendix C), and a bilingual glossary (Appendix D).

Every chapter of Parts I–IV opens with a short paragraph and a list of learning objectives and closes with a summary, problems and references. Most problems need a calculator or a spreadsheet; some ask you to fly a card on the open simulator described in Appendix C.

### The flight example: EOSAT-1

One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg, flying a Sun-synchronous orbit at a mean altitude of 513 km and an inclination of 97.39°, with a local time of ascending node of about 10:00. It completes an orbit every 94.5 minutes and is tracked by a network of five high-latitude stations. Its S-band downlink has three rates: a 1 kbit/s safe rung, a 16 kbit/s rung for routine housekeeping and a 128 kbit/s rung for image dumps. EOSAT-1 carries propulsion, a GPS receiver, a cooled imager detector and redundant units, so it can go wrong in all the ways an operations book needs.

EOSAT-1 is flown on an open-source simulator and mission control system written by the author. Every card in this book, apart from the three end-of-life cards written for Chapter 19, comes from a procedure in that simulator and can be flown there, which is how the cards were checked. The subject of the book is operations. The chapters describe operations centres and tools in general, with the simulator as one running example, and the simulator's screens and keys appear only in Appendix C. EOSat-3U, the 3U spacecraft of *Concurrent Spacecraft Design*, appears in the bridge of Chapter 1 and in some problems.

### Numbers

Every EOSAT-1 number in this book comes from the simulator configuration frozen for this edition, or is computed from it. The configuration version and the derivation of each number are recorded in the number log published with the book's sources, so a reader can check any value and the next edition can update them all together. Source lines under tables and figures name the number log and, where a value is read directly, the simulator configuration file it comes from (for example `ttc.yaml` or `procedure_index.yaml`); both are part of the book's public sources.

### Conventions

The book uses SI units and British/Canadian spelling. Telecommands and telemetry reports of the ECSS Packet Utilisation Standard are written TC[service, subtype] and TM[service, subtype], as in the first volume. Parameter names (such as `eps.bus_voltage`) and command mnemonics (such as `AOCS_SET_MODE`) are EOSAT-1 identifiers; they are printed in a sans-serif face and are not translated. Times are UTC. Operations positions are named by the call-signs of the position table in Chapter 4.

# How to Read an Operations Card

Every procedure in this book is printed as a card that a console operator can follow under time pressure, sometimes at the end of a night shift, often photocopied in black and white. A card says what must be true before it starts, what to watch, what to send and what to see after each step, when to stop, and where to go next. Cards are identified by family and number, such as `LEOP-001` or `CTG-005`. The numbers are the simulator's, so a card, the simulator procedure it comes from and any course material that cites it share one identifier.

### Card families

The family of a card is shown four ways at once, so that a black-and-white copy reads exactly as the colour original: a text tag, a shape, a band style and a colour.

{{card-key}}

### Formats

A full card is printed as a **two-page spread**. It always starts on a left-hand page so that the book opens flat at it: the brief (what, when, who, limits, abort criteria) is on the left and the steps are on the right. A short card fits on **one page**. An outline card for a contingency, an emergency or a handover is printed as a **quick card** of half a page, two to a page, with a dashed line to cut along. A card never breaks anywhere else.

### Reading rules

1. **Read the whole card before step 1**, including the abort box. Tick every GO precondition. A box you cannot tick is a NO-GO.
2. **One step, one verification.** Do not send the next telecommand until the telemetry in the verification column has been seen. If it is not seen, do what the italic **IF NOT** line says.
3. **Rows tagged HOLD are hold points.** Nothing below one is sent until the Flight Director has given GO on the voice loop.
4. **Indented IF rows are branches.** A boxed card number, such as `CTG-005`, means: leave this card and fly that one.
5. **The hatched box stops the card.** Abort criteria apply at every step, including steps where they are not printed.
6. **Telecommands use PUS-C notation**: the boxed TC[service, subtype], then the command mnemonic and its arguments, then the function in words.
7. **The end state of one card is the precondition of the next.** Every card names its next card; a contingency card names the card that recovers from it. A contingency card that ends with the spacecraft back where it was when the problem began prints **RETURN → interrupted card**: go back to the card you left, at the step you noted on entry.
8. **Sign the card** at the end: the lead, the Flight Director, the pass or anomaly number, and the times in UTC. The signed card is part of the operations log.
