# About This Book

*Product Assurance and Reliability* is an open textbook on the dependability, safety and quality work of a small spacecraft project: predicting and analysing reliability, running FMECAs and fault trees, writing the launch safety case, controlling parts, materials, processes and workmanship, assuring flight software and its on-board tables, and running the nonconformance and critical-item systems that keep a flight build honest. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, carries the book from the first chapter to the last. Part I sets out what product assurance is for; Part II covers dependability; Part III safety; Part IV parts, materials, processes and software; Part V nonconformances, records and the tailoring of product assurance for CubeSats; the appendices hold the reference material.

It is written for final-year undergraduates, graduate students, early-career engineers and student CubeSat teams who know basic spacecraft design and now have to make a spacecraft dependable. It is volume D4 of the open space book series and follows from volume D1, *Concurrent Spacecraft Design*, alongside volume D2, *Space Systems Engineering*.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition, or is computed from it, or is a stated extension of it. Every computed number is produced by a script kept with the book's sources and recorded with its inputs and an independent check in the volume's number logs, so a reader can check any value and a later edition can update them all together.

**Findings.** Where the analysis exposed a problem in EOSAT-1's baseline, the book presents it as a design-review finding with its options instead of correcting the configuration, and collects the fifteen findings in Appendix F for the author's rulings in a later edition.

**Reproducible figures.** Every figure that is a plot or a schematic is drawn by a short Python script kept with the sources. A figure can be redrawn when the numbers behind it change, and a reader who wants to see how a curve was computed can read the script.

**Sources and standards.** ECSS standards and training material, NASA standards, technical reports and handbooks, the CubeSat Design Specification, the NASA Small Satellite Reliability Initiative, open-access papers and the public investigation report on Hitomi are cited at the point of use, and each reference was checked against its source. Closed standards, such as IEC 61025, ASTM E595 and IPC J-STD-001, appear as further reading only, and no content is drawn from them. Several ECSS standards cited here were reissued in 2025; the revisions cited are those current when the edition was drafted.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new worked examples, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of generative AI.

---

# Licence

*Product Assurance and Reliability: An Open Textbook on Dependability, Safety and Quality for Small Spacecraft*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Product Assurance and Reliability: An Open Textbook on Dependability, Safety and Quality for Small Spacecraft*, Franz Newland, CC BY 4.0.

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

**The simulator and the analysis scripts.** The EOSAT-1 configuration and flight manual quoted in this book come from the author's simulator, which is published under the GNU General Public License v3.0; the author holds the copyright in that material and publishes the excerpts in this book under CC BY 4.0. The simulator software itself remains under GPL-3.0. The series' engineering tools in `tools/` are published under the MIT licence.

**Third-party material.** Standards, handbooks, reports and papers quoted or summarised in this book remain the property of their publishers and are cited at the point of use. Tables of values taken from open standards (for example wire derating currents and crimp strengths) are reproduced as data with their source; no table or figure has been reproduced or adapted from an all-rights-reserved source, and every figure was drawn for this book. Products and organisations named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checked its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing the first edition it was used to: plan the volume from the author's series brief; draft the chapters, worked examples, problems and summaries; write the analysis scripts that compute every number and the independent checks that test them; write the scripts that draw the figures; read the EOSAT-1 configuration and flight manual to build the worked examples and the design-review findings; check every reference against its source and leave out references that could not be found or that pointed to closed sources; and assemble the register of findings, the number logs and the validation cases. Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was checked and the unverified ones are listed as such in the volume's source register rather than cited.

**What the author did.** The choice of flight example, the scope of the book, the series conventions and baseline values it follows, the rulings recorded in the EOSAT-1 configuration and the final decision on every change are the author's. The author also wrote the simulator and mission control system whose configuration the book analyses. The design-review findings are presented for the author's rulings, which a later edition will record.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. The figures are drawn by Python scripts with Matplotlib in the series plotting style of the shared C2O core package, and every computed number comes from an analysis script in Python with NumPy, SciPy and PyYAML. The chapters are concatenated, converted to HTML and rendered to PDF in the house style of the open space book series, which also writes the structure tags that screen readers use. Body text is set in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in. This first edition is in English; a French edition will follow the author's review, as for the other volumes of the series.
