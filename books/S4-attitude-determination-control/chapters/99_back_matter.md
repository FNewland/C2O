# About This Book

*Attitude Determination and Control* is an open textbook on the attitude and orbit control subsystem (AOCS) of a small spacecraft: how to specify it, analyse it, design its estimator and its control laws, budget its pointing, build its modes and fault protection, verify it on the ground and in simulation, and commission and operate it in orbit. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, is the worked example in every chapter. Chapters 1 to 4 set out requirements, frames, dynamics and the disturbance environment; Chapters 5 to 8 cover sensors, actuators and attitude determination; Chapters 9 to 12 cover magnetic and reaction-wheel control, pointing budgets, modes and FDIR; Chapters 13 to 15 cover software and simulation-based verification, hardware testing, and commissioning and operations; the appendices hold the quaternion toolkit, the EOSAT-1 AOCS data sheet, the validation cases, the longer derivations, a glossary and the register of design-review findings.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and want to do the work of an AOCS engineer. It is volume S4 of the open space book series and follows from volume D1, *Concurrent Spacecraft Design*, whose Chapter 10 treats the AOCS at concept level; the operations side of the same subsystem, including the cards this book's last chapter discusses, is in volume O1, *Spacecraft Mission Operations*.

**The flight example.** EOSAT-1 is flown on the author's open-source simulator and mission control system. This book documents the simulator's AOCS model from its source code and configuration, uses it for the closed-loop examples, and checks it against closed forms and an independently written model. Where the analysis exposed a problem in the EOSAT-1 baseline or in the simulator, the book presents it as a design-review finding with its options, and Appendix F collects them; the configuration itself was not changed to suit the book.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition or is computed from it by a script kept with the book's sources. The number logs published with the sources record the inputs, the script, the result and an independent check for each computed value, so a reader can rerun any calculation and a later edition can update them all together. Values the configuration does not define are added as labelled extensions and kept few.

**Reproducible figures.** Every plot and schematic is drawn by a short Python script kept with the sources, from configuration values or from an analysis output. A figure can be redrawn when the numbers behind it change, and a reader who wants to see how a curve was computed can read the script.

**Sources and standards.** ECSS standards and handbooks, NASA monographs and reports, open conference papers and open-source software documentation are cited at the point of use, and each reference was checked against its source. Closed texts appear as further reading only, and no content, table or figure is drawn from them. Datasheets of real hardware are used only where they are publicly downloadable, and naming a product does not endorse it.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new worked examples, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of Generative AI.

---

# Licence

*Attitude Determination and Control*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Attitude Determination and Control*, open space book series volume S4, Franz Newland, CC BY 4.0.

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

**The simulator, the analysis scripts and the tools.** The EOSAT-1 simulator and mission control system, whose configuration and AOCS model this book documents, are published by the author under the GNU General Public License v3.0; the configuration values and the procedure texts quoted in the book are the author's and are published here under CC BY 4.0, while the simulator software itself remains under GPL-3.0. The analysis and figure scripts kept with the book's sources run the simulator's AOCS model as an unmodified library and are distributed with the book's sources. The C2O engineering tools referred to in the text (`tools/`) are published under the MIT licence.

**Third-party material.** Standards, handbooks, reports, papers and datasheets summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source. Products, simulation tools and missions named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023), if shown on the credits page, is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing this first draft it was used to: plan the volume from the author's simulator, configuration and course material; draft the chapters, worked examples, problems and summaries; write the analysis scripts that compute every number and the figure scripts that draw every figure, and run them; run the simulator's AOCS model and an independently written model to check one against the other; compile the number logs and the register of design-review findings; look up every reference and record it with the date it was checked; and, in a separate review pass by an AI agent that had not drafted the chapters, rerun every script from a clean shell, recompute key results by independent routes, and check the numbers, sources, cross-references and house style (recorded in the volume's `REVIEW.md`). Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was checked against its source and why closed sources appear only as further reading. The draft is pending the author's review; the author's review, rulings and final decision on every change are recorded in the volume's change log before publication.

**What the author did.** The choice of flight example, the scope of the book, the series conventions, the EOSAT-1 configuration and its rulings, the decisions on the design-review findings and the final decision on every change are the author's. The author also wrote the simulator and mission control system whose AOCS model the book documents.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo carries the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. The figures are drawn by Python scripts with matplotlib in the series figure style (white background, Montserrat, from `tools/c2o_core`), and every computed number comes from a script in the volume's `analysis/` folder, run against the frozen EOSAT-1 configuration. In the house style of the open space book series the chapters are concatenated, converted to HTML and rendered to PDF by WeasyPrint, which also writes the structure tags that screen readers use; body text is set in Crimson Text and headings, tables and figures in Montserrat, both under the SIL Open Font License, on a 6.14 × 9.21 in page.
