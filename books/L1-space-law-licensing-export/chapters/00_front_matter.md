---
title: "Space Law, Licensing and Export Control — An Open Textbook on Authorising and Operating a Small Spacecraft"
authors: "Franz Newland"
version: "OER edition 1.0 — draft, December 2026"
licence: "CC BY 4.0"
language: en
toc: true
---

# Space Law, Licensing and Export Control

*An Open Textbook on Authorising and Operating a Small Spacecraft*

Franz Newland

Volume L1 of the open space book series · Licensed under CC BY 4.0

# How to Use This Book

A small spacecraft cannot be launched, cannot transmit and cannot take a picture of the Earth until several governments have said yes, and it remains bound by the conditions of those approvals until it has re-entered. This book is about getting the approvals and keeping them. It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and will be the people in a university or small-company team who own the licensing and export file, or who must design a spacecraft that a regulator will accept. It treats law and regulation as engineering inputs: each obligation becomes a requirement with a verification method, a number with its calculation, a filing with its date, a step on an operations card or a line in a compliance register.

It is volume L1 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, surveys the same ground in its Chapters 2 and 3 in a few pages each; this book takes it to working depth and, where the rules have moved since D1 was written, gives the dated position. Volume O1, *Spacecraft Mission Operations*, flies the end-of-life cards whose regulatory basis Chapters 12 and 13 set out. Other volumes are referred to by number and title where they own a method: S5, *Orbit Determination, Control and Propulsion*, for disposal manoeuvres; S8, *Spacecraft Communications*, for link budgets; L2, *Space Sustainability*, for the debris environment and re-entry survivability; D4, *Product Assurance and Reliability*, for the reliability numbers regulators ask for.

### An engineering guide and its limits

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

Every regulatory statement in the book is dated, as of 1 December 2026, and cited to its primary source: the treaty, statute, regulation, decision or condition of licence, by identifier and version. The book explains what each instrument requires and how an engineer produces the evidence it asks for. It does not tell a reader what the law requires of their project. Where a question belongs to counsel, to a university's export-control or research office, or to the regulator itself, the text says so, and Chapter 1 §1.7 sets out which decisions an engineer may take on documented analysis and which must be referred. Rules change: a reader who acts on the book first checks the current text of each instrument, using the publication sites listed in Appendix A. The book has not been reviewed by a lawyer for this draft edition, and no university legal, research or export-control office has reviewed it. Statements that the author could not confirm in the primary source are marked "to be confirmed" with the document that would settle them.

### How the book is organised

**Part I — Foundations (Chapters 1–3)** treats regulation as an engineering input, reads the international space treaties as an engineer must, and works through registration and the State of registry.

**Part II — The radio spectrum (Chapters 4–6)** covers the ITU Radio Regulations as they constrain a spacecraft design, the ITU and ISED filing and licensing procedures, and the amateur, experimental and developmental routes.

**Part III — Authorisations beyond spectrum (Chapters 7–9)** covers remote-sensing licensing under the Remote Sensing Space Systems Act, export control in Canada and the United States, and launch licensing, with the US, UK and EU regimes compared with Canada's.

**Part IV — Responsibility over the mission life (Chapters 10–13)** covers liability and insurance, compliance processes in a university, debris mitigation as a licence condition, and operating under licence through to close-out.

**Part V — Synthesis (Chapter 14)** assembles the complete compliance case for EOSAT-1: register, calendar, evidence index, open issues and their presentation at a review.

**Appendices.** A explains where each regime publishes and how to cite and date a source; B is the EOSAT-1 compliance register; C lists the volume's analysis scripts and their validation cases; D is a bilingual English–French glossary; E holds teaching specimens of an ITU advance-publication data sheet and an RSSSA application outline; F is the register of design-review findings.

Each chapter opens with a short paragraph and its learning outcomes, works at least one EOSAT-1 example with its inputs, method, result and check, states how compliance is verified, and closes with a summary, problems with answers and references.

### Canada first, with comparisons

EOSAT-1 is operated from Canada, so Canadian instruments are the main case: ISED's space station licensing and its 2026 debris decision, the Remote Sensing Space Systems Act, the Export and Import Permits Act and the Export Control List, the Aeronautics Act and Bill C-28. The United States, the United Kingdom and the European Union appear as comparisons, chiefly in Chapters 8 and 9, because a Canadian mission meets US export rules through its parts and its launch, and because a reader may one day license a mission elsewhere.

### The flight example: EOSAT-1

One spacecraft carries the book, as it carries every volume of the series. EOSAT-1 is a 6U Earth-observation CubeSat of 12.0 kg dry and 12.40 kg wet, in a Sun-synchronous orbit at a mean altitude of 513 km and an inclination of 97.39°, carrying a four-band ocean-colour imager. It downlinks in S-band at 2 200 MHz on three rates (1, 16 and 128 kbit/s), receives commands at 2 025 MHz, transmits a UHF beacon at 437.5 MHz, and is tracked by five high-latitude stations: Iqaluit and Inuvik in Canada, Svalbard, Troll in Antarctica and O'Higgins on the Antarctic Peninsula. It carries a small green-monopropellant thruster that lowers its orbit at end of life. It is flown on the author's open-source simulator, whose configuration is the source of every EOSAT-1 value.

A licensing book needs facts that a spacecraft configuration does not hold: who operates the spacecraft, from where, under what data policy, and on which launch. This volume defines them once, as extensions to EOSAT-1, and marks them [EXTENSION] where first used: a Canadian university operating from Ottawa and launching on a US rideshare (E-2), open data with no revenue (E-3), a 30 mm imager aperture (E-1), the origins of the named reference parts (E-4), a power cap that the radio regulations require (E-5) and the re-entry casualty expectation that L2 will own (E-6). Several of them are still to be ruled on by the author, and the chapters say where a result depends on one.

Working the rules honestly on a real configuration exposes problems. As configured, EOSAT-1's S-band downlink exceeds the Radio Regulations' power flux-density limit by 12 to 25 dB, its UHF beacon does not qualify for the amateur-satellite service it sits in, and its debris case has a smaller margin than the uncertainty of the models behind it. The book leaves them in the configuration and presents each as a design-review finding, with the analysis and the options, and Appendix F collects all twenty.

### Numbers

Every computed number in the book is produced by a short Python script in the volume's `analysis/` folder and logged with its inputs and an independent check (a limiting case, a second method, a dimensional check or a published benchmark). The text quotes the script output. Values read from the simulator configuration name the file they come from, for example `ttc.yaml` or `prop.yaml`; values assumed for teaching are labelled as assumptions.

### Conventions

The book uses SI units and British/Canadian spelling. ECSS terminology is used for project phases and reviews (Phases 0 to F; PDR, CDR, AR, ELR), with the NASA equivalent given once where it helps. Provisions of the Radio Regulations are written as "RR No. 9.1" and its tables as "Table 21-4"; sections of Canadian regulations as "RSSSR s. 17"; US rules by title, part and section ("47 CFR §25.122"). Source keys in square brackets, such as [ISED-N2], refer to the volume's list of sources; *[Source: …]* lines after a paragraph, table or figure name the source it rests on. Dates are written year-month-day.

# Using This Book with the C2O Tools

The open space book series is supported by C2O, a repository of open engineering tools, the EOSAT-1 simulator and SpaceCDF, an open concurrent-design facility. This volume uses them in four ways.

**The simulator configuration as the source of truth.** EOSAT-1's values are read from `sim/configs/eosat1/`: the orbit and ground stations (`orbit.yaml`), the radio links (`subsystems/ttc.yaml`), the imager (`subsystems/payload.yaml`), the propulsion and disposal design (`subsystems/prop.yaml`) and the telecommand catalogue (`commands/tc_catalog.yaml`). A reader who changes a value there and reruns the analysis scripts sees every dependent number, date and register entry move.

**The operations procedures as compliance evidence.** The disposal, passivation, transmitter shut-down and close-out procedures (NOM-014, EOL-001, EOL-002 and EOL-003, printed as cards in O1) carry the end-of-life licence obligations. They can be flown on the simulator, which is how the book verifies that the cessation of emissions required by RR No. 22.1 is possible by telecommand and in what order (Chapters 6 and 13). The simulator itself also serves as Chapter 8's worked example of a controlled item released by publication.

**SpaceCDF physics modules.** The re-entry casualty screening (Chapters 10 and 12) and a second, independent orbital-lifetime model with an NRLMSIS 2.1 atmosphere and a solar-cycle prediction (Chapter 12) come from SpaceCDF's MIT-licensed `physics` package. The book says where each is used and treats both as screening models: a licence application quotes the tools a regulator names.

**The volume's analysis scripts.** The volume plan proposed a small C2O tool, `tools/compliance`, for emission designators, the Article 21 check, the regulatory calendar and the register. It did not exist when this edition was drafted, and the series tool map has since assigned a debris-compliance tool of that name (T20) to L2. The book therefore computes with its own scripts, listed in Appendix C with their validation cases. To reproduce any number, run the script named in its *[Source: …]* line from the repository root, for example `python3 books/L1-space-law-licensing-export/analysis/ch12_debris.py`.

A reader with no interest in software can ignore this section: every number, date and table is printed in the text with its method.
