# About This Book

*Flight Software: Processor and FPGA* is an open textbook on the software and programmable logic of a small spacecraft: how the on-board software and the functions in an FPGA beside it are specified, designed, verified, made safe and secure, and maintained in flight. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, is the worked example from the first chapter to the last. Part I sets out the role, the process and the real-time foundations of flight software; Part II its platforms and the space link; Part III the services of a PUS-based on-board software; Part IV the FPGA functions and their verification; Part V fault tolerance, verification and validation, and security. The appendices hold the EOSAT-1 service and CCSDS references, the tool validation cases, a glossary, laboratory exercises and the register of design-review findings.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and want to work on flight software, and for engineers moving into space software from other fields. It is volume S7 of the open space book series and builds on volume D1, *Concurrent Spacecraft Design*, and volume O1, *Spacecraft Mission Operations*.

**The simulator as the flight software.** EOSAT-1's on-board software is modelled in the author's open-source simulator and mission control system, and the book reads that model as an engineer reads flight code: its service dispatcher, boot loader, monitoring, event-action rules, memory map and link layers are measured, tested and reviewed in the worked examples. Where the analysis found a problem in the model or its configuration, the chapter presents it as a design-review finding with its options, and Appendix F lists them all. The book changes nothing in the simulator, so every finding can be reproduced against the configuration frozen for this edition.

**Numbers.** Every EOSAT-1 value in the book comes from the frozen simulator configuration or from the series baseline shared by all volumes, or is computed from them. Each computed value is produced by a Python script published with the book's sources and is recorded, with its inputs and an independent check, in the number log, so a reader can check any number and a later edition can update them all together. Values the configuration does not define are added as extensions, marked where first used and listed in the volume's extensions file.

**Reproducible figures and designs.** Every figure that is a plot or a schematic is drawn by a short Python script kept with the sources. The VHDL designs and testbenches of Part IV are published with the sources and run under the open-source simulator GHDL; the results printed in the book are the output of those runs.

**Sources and standards.** ECSS and CCSDS standards, NASA directives, standards and technical reports, ESA material, published accident reports and open-source software documentation are cited at the point of use, and each reference was checked against its source. Standards that are not openly available, such as RTCA DO-178C and MISRA C, are mentioned only for context, and no content is drawn from them.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new laboratory exercises, figures, designs and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of Generative AI.

---

# Licence

*Flight Software: Processor and FPGA — An Open Textbook on the On-Board Software and Logic of a Small Spacecraft*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Flight Software: Processor and FPGA*, Franz Newland, CC BY 4.0.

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

**Software and designs.** The EOSAT-1 simulator and mission control system that the book reads are published separately under the GNU General Public License v3.0; the excerpts of its configuration and code discussed in the text are quoted for commentary, and the simulator itself remains under GPL-3.0. The analysis scripts, VHDL designs and testbenches published with this book are part of the book and are licensed with it under CC BY 4.0. The C2O engineering tools, including the HDL reference designs planned for `tools/hdlkit`, are published under the MIT licence (`tools/LICENSE`).

**Third-party material.** Standards, handbooks, reports, papers and software documentation quoted or summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source, and every figure was redrawn from first principles or from open data. Software products, frameworks and processors named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checked its output and is responsible for every claim, number, figure, design and citation in the book.

**What the AI did.** In preparing this edition it was used to: draft the volume plan and the chapters from the author's plan, the simulator's configuration and code, and the open standards; draft problems, summaries and section text; write the analysis scripts that compute every number, the VHDL designs and testbenches, and the scripts that draw the figures and generate Appendix A; run those scripts and record their results in the number log; review the simulator's code and configuration against the standards and present the problems found as design-review findings; and check every reference against its source, replacing references that could not be found or that pointed to closed sources. Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was looked up and recorded with the date it was checked.

**What the author did.** The choice of flight example, the scope of the book, the rulings on the open questions recorded in the volume plan, the disposition of every design-review finding and the final decision on every change are the author's. The author also wrote the simulator and mission control system that the book reads.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. The figures are drawn by Python scripts with matplotlib, Appendix A is generated from the simulator configuration by a script, and the VHDL testbenches are run with GHDL; all of these are kept with the sources. The chapters are concatenated and typeset with the series tooling in the house style of the open space book series, with body text in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in.
