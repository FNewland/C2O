# About This Book

*Orbit Determination, Orbit Control and Propulsion* is an open textbook on the engineering of a small spacecraft's orbit and of the propulsion system that changes it. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, carries every chapter. Part I designs its orbit and quantifies the forces on it; Part II determines where it is and exchanges that knowledge with others; Part III plans its manoeuvres, its Δv budget and its collision avoidance; Part IV derives and designs its propulsion, chemical and electric; Part V designs its disposal and verifies its propulsion system for flight and for launch safety.

It is written for final-year undergraduates, graduate students and early-career engineers who have met spacecraft design and want to do the work of a flight dynamics team and a propulsion design review. It is volume S5 of the open space book series. It follows from volume D1, *Concurrent Spacecraft Design*, and hands its products to volume O1, *Spacecraft Mission Operations*.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition, from the series baseline that settles values shared between volumes, or from an extension defined once in this volume and marked where it is used. Every computed number is produced by a script kept with the book's sources and recorded with its inputs and an independent check, so a reader can rerun any calculation and a later edition can update them all together.

**Design-review findings.** Where the analysis showed a problem in the EOSAT-1 baseline, the book presents it as a design-review finding with its options, and leaves the configuration unchanged. Fourteen findings are collected in Appendix F with their owners. They are part of what the book teaches, and they are open for the author's rulings in the next edition.

**Reproducible figures.** Every plot and schematic is drawn by a short Python script kept with the sources, from the configuration and the analysis outputs. A figure can be redrawn when the numbers behind it change, and a reader who wants to see how a curve was computed can read the script.

**Sources and standards.** ECSS and CCSDS standards, NASA and ESA reports and handbooks, regulators' decisions, open-access papers and public datasheets are cited at the point of use, and each reference was checked against its source. Closed textbooks appear as further reading only, and no content is drawn from them. Products named in the text are examples taken from their public datasheets on the date checked; naming them does not endorse them.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new worked examples, figures, validation cases for the tools and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of Generative AI.

---

# Licence

*Orbit Determination, Orbit Control and Propulsion: An Open Textbook for Small Spacecraft*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Orbit Determination, Orbit Control and Propulsion: An Open Textbook for Small Spacecraft*, Franz Newland, CC BY 4.0.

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

**The simulator, the configuration and the tools.** EOSAT-1's simulator and its configuration files are published by the author under the GNU General Public License v3.0; the author holds the copyright in the configuration values and procedures quoted in this book and publishes them here under CC BY 4.0, while the simulator software itself remains under GPL-3.0. The C2O engineering tools in `tools/` and the `spacecdf-common` package used for lifetime calculations are published under the MIT licence. The analysis and figure scripts of this volume are published with it under CC BY 4.0.

**Third-party material.** Standards, handbooks, reports, regulatory decisions, papers and datasheets quoted or summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source, and every figure was drawn for this book. The MIT OpenCourseWare course [MIT-16.522], cited as an open pointer for propulsion theory, is licensed CC BY-NC-SA 4.0; it is referred to, and none of its text or figures has been adapted into this book. The NRLMSIS 2.1 density model is used through the reader's own pymsis installation under its own terms and is not redistributed. Product names are trademarks of their owners.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checks its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing this first draft it was used to: plan the volume from the author's series plan, the EOSAT-1 configuration and the companion volumes; draft the chapters, worked examples, problems, summaries and appendices; write and run the analysis scripts that compute every number and the scripts that draw every figure; reproduce the configuration's own figures and test them, which exposed the design-review findings of Appendix F; look up and record the references, checking each against its source and leaving out those that could not be confirmed; and check the drafts against the house style of the series. Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was checked against its source and the unverifiable ones were not cited.

**What the author did.** The choice of flight example, the scope and structure of the series and of this volume, the EOSAT-1 configuration and simulator from which every value is taken, the rulings recorded in the configuration, and the decision on every change and on every design-review finding are the author's. The author reviews the draft chapter by chapter before publication.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book is written by its human author with the help of AI tools, which he directs and whose output he checks; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. Every computed number comes from a Python script in the volume's `analysis/` folder, and every figure from a script in `figures/scripts/` using matplotlib, most of them with the series style of `tools/c2o_core`, rendered at 200 dpi on a white background. The chapters are concatenated, converted to HTML and rendered to PDF by WeasyPrint, which also writes the structure tags that screen readers use. Body text is set in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in, in the house style of the open space book series.
