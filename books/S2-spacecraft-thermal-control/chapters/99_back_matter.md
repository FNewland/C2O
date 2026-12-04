# About This Book

*Spacecraft Thermal Control: Design, Analysis and Test* is an open textbook on the work of a thermal engineer on a small spacecraft: setting thermal requirements, predicting the orbital environment, building and solving a thermal mathematical model, choosing coatings, insulation, radiators, heaters and the occasional variable device, setting uncertainty and margins, planning and running thermal-balance and thermal-vacuum tests, correlating the model to the test, and handing operations the limits, heater logic and predictions it will fly with. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, is carried from the first chapter to the last. Part I covers the problem and its physics, Part II the thermal hardware, Part III the design cases, margins and a full study of one unit, Part IV verification and operations, and Part V the reference appendices.

It is written for final-year undergraduates, graduate students and early-career engineers who have met spacecraft design and now want to do the thermal work themselves. It is volume S2 of the open space book series and follows from volume D1, *Concurrent Spacecraft Design*; its last chapter hands over to volume O1, *Spacecraft Mission Operations*.

**Numbers.** Every EOSAT-1 value in the book comes from the open simulator's configuration frozen for this edition, from a value the book adds and records as an extension, or from a calculation on them. Every computed number is produced by a short Python script kept with the book's sources and recorded, with its inputs and an independent check, in the number log. A reader can rerun any script and check any number, and a later edition can update them all together.

**Design-review findings.** Analysing a real configuration exposes real problems. Where the book's analysis found that EOSAT-1's baseline violates a margin, contradicts a datasheet or disagrees with itself, the finding is presented in the chapter with its options and collected in the register of Appendix F. The findings are left in the text as found, because learning to raise one is part of the work the book teaches.

**Reproducible figures.** Every figure that is a plot or a schematic is drawn by a script kept with the sources, from the analysis scripts' outputs. A figure can be redrawn when the numbers behind it change, and a reader who wants to see how a curve was computed can read the script.

**Sources and standards.** ECSS standards and handbooks, NASA standards, technical reports and open conference papers are cited at the point of use, and each reference was checked against its source. Closed handbooks appear as further reading only, and no content is drawn from them. Hardware is named only where a public datasheet exists.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open, and corrections, improved problems, figures, real thermal test data for the correlation chapter, and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of Generative AI.

---

# Licence

*Spacecraft Thermal Control: Design, Analysis and Test*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Spacecraft Thermal Control: Design, Analysis and Test*, Franz Newland, CC BY 4.0.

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

**The simulator and the tools.** The EOSAT-1 configuration and the thermal network the book analyses come from the author's open simulator, published under the GNU General Public License v3.0; the configuration values are quoted as data. The book's analysis scripts are published with the book's sources. The C2O engineering tools in `tools/` that some scripts use are published under the MIT licence.

**Third-party material.** Standards, handbooks, reports, papers and datasheets cited in this book remain the property of their publishers. No table or figure has been reproduced or adapted from an all-rights-reserved source; numerical values taken from open reports are cited at the point of use, and every figure was drawn for this book from its own calculations. Products named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checked its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing this edition it was used to: plan the volume against the series brief; draft the chapters, worked examples, problems and appendices; write the analysis scripts that compute every number and the scripts that draw the figures; build the number log and record an independent check for each number; analyse the simulator's thermal configuration and raise the design-review findings of Appendix F; and check references against their sources. Invented or misattributed references are a known failure of generative AI, so every reference in the book was looked up before it was cited, and why sources that could not be found were not used.

**What the author did.** The choice of flight example, the scope of the book, the thermal design of EOSAT-1 in the simulator, the rulings on the open questions and on the findings, and the final decision on every change are the author's. The author also wrote the simulator whose thermal network the book analyses.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. Every computed number comes from a Python script (standard library, NumPy, SciPy, PyYAML) in the volume's `analysis` folder, and every plot and schematic from a script in `figures/scripts` using matplotlib and the series' figure style. The chapters are concatenated, converted to HTML and rendered to PDF with the series' typesetting kit, which also writes the structure tags that screen readers use. Body text is set in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in, in the house style of the open space book series. The thermal network analysed throughout is the one that flies on the EOSAT-1 simulator, read from its configuration as frozen for this edition.
