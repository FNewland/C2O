# About This Book

*On-board Computers: Hardware and FPGAs* is an open textbook on the computing hardware of a small spacecraft: the on-board computer board, its processor, memories, buses and clock, the FPGAs beside it, and the measures that keep them working in low Earth orbit. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, carries the book from the first chapter to the last. Parts I and II design the computer and protect it against radiation and time errors; Part III designs and verifies FPGAs with open tools; Part IV builds the board, tests it and hands it over to flight software and operations; the appendices hold the reference material and the register of design-review findings.

It is written for final-year undergraduates, graduate students and early-career engineers who have met spacecraft design and basic digital electronics. It is volume S6 of the open space book series, follows from volume D1, *Concurrent Spacecraft Design*, and hands over to volumes S7, *Flight Software*, and O1, *Spacecraft Mission Operations*.

**Numbers.** Every EOSAT-1 value comes from the simulator configuration of this edition, from its manuals, or from an extension the volume proposes and marks. Every computed number is produced by a script kept with the book's sources and recorded, with an independent check, in the volume's number logs, so a reader can rerun any calculation and a later edition can update them together.

**Findings.** Where the analysis exposed a problem in the EOSAT-1 baseline, the book records it as a design-review finding with options, and leaves the configuration unchanged until the author rules. The findings are collected in Appendix E.

**Hardware designs.** The four laboratory designs of Chapter 12 (a windowed watchdog, a SEC-DED encoder and decoder, a voter with a protected counter and a memory scrubber), their testbenches and their proofs are published with the book's sources, and run with free tools only.

**Reproducible figures.** Every plot and schematic is drawn by a short Python script kept with the sources, from the results the analysis scripts write. A figure can be redrawn when the numbers behind it change.

**Sources and standards.** ECSS and CCSDS standards, NASA standards and reports, manufacturers' public data sheets, open-source tool documentation and open papers are cited at the point of use, and each reference was checked against its source. Closed documents appear as further reading only, and no content, table or figure is drawn from them.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new designs, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of Generative AI.

---

# Licence

*On-board Computers: Hardware and FPGAs — An Open Textbook for Small Spacecraft*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *On-board Computers: Hardware and FPGAs*, Franz Newland, CC BY 4.0.

The summary that follows is adapted, with UK spelling, from the Creative Commons deed for CC BY 4.0 (creativecommons.org, itself licensed CC BY 4.0). It is a human-readable summary of some key terms and is not a substitute for the licence.

**You are free to:**

- **Share**: copy and redistribute the material in any medium or format for any purpose, even commercially;
- **Adapt**: remix, transform, and build upon the material for any purpose, even commercially.

The licensor cannot revoke these freedoms as long as you follow the licence terms.

**Under the following terms:**

- **Attribution**: You must give appropriate credit, provide a link to the licence, and indicate if changes were made. You may do so in any reasonable manner, but not in any way that suggests the licensor endorses you or your use.
- **No additional restrictions**: You may not apply legal terms or technological measures that legally restrict others from doing anything the licence permits.

You do not have to comply with the licence for elements of the material in the public domain or where your use is permitted by an applicable exception or limitation. No warranties are given. The licence may not give you all of the permissions necessary for your intended use; for example, other rights such as publicity, privacy, or moral rights may limit how you use the material.

The full licence text (legal code) is at [https://creativecommons.org/licenses/by/4.0/legalcode.en](https://creativecommons.org/licenses/by/4.0/legalcode.en).

**Software and hardware descriptions.** The analysis scripts and figure scripts published with this book are released under CC BY 4.0 with the text. The C2O engineering tools in `tools/` are published under the MIT licence, and the EOSAT-1 simulator under the GNU General Public License v3.0; the book's scripts call the simulator as a separate program and read its configuration as data. The HDL of the Chapter 12 laboratory designs is published with the book's sources under CC BY 4.0. IP cores named in the text, such as the GRLIB library, carry their own licences.

**Third-party material.** Standards, handbooks, data sheets, reports and papers summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source. Failure rates and quality factors taken from MIL-HDBK-217F, a US Government work approved for public release, are cited with the handbook. Parts, tools and products named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checks its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing this edition it was used to: draft the research plan, the chapters, the worked examples, the problems and the appendices from the author's simulator, its configuration and manuals, and the series drafting brief; write the analysis scripts that compute every number, the HDL designs, testbenches and proofs of Chapter 12, the fault-injection campaign of Chapter 14 and the scripts that draw the figures; run them and record their results with independent checks in the number logs; look up and check every reference against its source; identify the design-review findings in Appendix E; and review the assembled volume as an independent reviewer, rerunning every script, recomputing key results by separate routes and reconciling the chapters with each other (`REVIEW.md`). Invented or misattributed references are a known failure of generative AI, so every reference in this edition was checked and listed with the date of the check.

**What the author does.** The choice of flight example, the scope of the volume, the rulings on extensions and design-review findings, and the final decision on every change are the author's. The author also wrote the simulator and mission control system on which EOSAT-1 flies.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book is written by its human author with the help of AI tools, which he directs and whose output he checks; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. The figures are drawn by Python scripts with matplotlib from the results of the analysis scripts; the HDL examples are simulated, synthesised, placed, routed and proved with GHDL, Icarus Verilog, Verilator, cocotb, Yosys, nextpnr, IceStorm and SymbiYosys. The chapters are concatenated, converted to HTML and rendered to PDF by WeasyPrint, which also writes the structure tags that screen readers use. Body text is set in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License; the page is 6.14 × 9.21 in, in the house style of the open space book series.
