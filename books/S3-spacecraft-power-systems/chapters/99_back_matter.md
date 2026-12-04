# About This Book

*Spacecraft Power Systems* is an open textbook on the electrical power system of a small spacecraft: how it is designed, analysed, built, tested and handed over to operations. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, carries the book from the first chapter to the last. Chapters 1 and 2 set out the requirements and the power available from the Sun; Chapters 3 to 10 cover generation, storage, conditioning, distribution and protection; Chapters 11 to 13 bring the system together through fault management, budgets and modelling; Chapters 14 and 15 cover verification and the hand-over to operations; and five appendices hold the derivations, the EOSAT-1 data sheet, the tool validation cases, the glossary and the register of design-review findings.

It is written for final-year undergraduates, graduate students and early-career engineers who know the basics of spacecraft design and want to do the work of one discipline. It is volume S3 of the open space book series and follows from volume D1, *Concurrent Spacecraft Design*; it hands over to volume O1, *Spacecraft Mission Operations*.

**Numbers and scripts.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition or is computed from it by a script published with the book's sources. Each computed number is recorded in a number log with its script, its inputs and an independent check, so a reader can rerun any calculation and a later edition can update them all together.

**Reproducible figures.** Every figure is drawn by a short Python script kept with the sources, from data computed by the analysis scripts or from open data sets. No figure is copied from another publication.

**Design-review findings.** The analyses exposed twenty-six problems in the EOSAT-1 baseline, from the protection logic's response to a shorted battery cell to the simulator's handling of the solar-array drive in eclipse. Each is presented where it arises, with its options, and listed once in Appendix E. The configuration was not changed to make the analyses come out well.

**Sources and standards.** ECSS standards, NASA standards and technical reports, open-access papers, open data sets and openly downloadable datasheets are cited at the point of use, and every reference was checked against its source. Closed books are listed as further reading only, and no content is drawn from them.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new worked examples, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of generative AI.

---

# Licence

*Spacecraft Power Systems: An Open Textbook on the Electrical Power System of a Small Spacecraft*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Spacecraft Power Systems: An Open Textbook on the Electrical Power System of a Small Spacecraft*, Franz Newland, CC BY 4.0.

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

**The simulator, its configuration and the tools.** The EOSAT-1 configuration values, procedure excerpts and model descriptions quoted in this book come from the author's open simulator, which is published under the GNU General Public License v3.0. The author holds the copyright in that material and publishes the quoted parts in this book under CC BY 4.0; the simulator software itself remains under GPL-3.0. The analysis and figure scripts are published with the book's sources in the same repository; the planned C2O engineering tools will be published under the MIT licence (`tools/LICENSE`).

**Third-party material.** Standards, handbooks, reports, papers, datasheets and data sets cited in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source. Data transcribed from open reports for the chapters' calculations are credited at the point of use and stored with the analysis scripts. Products and companies named in the text are examples of openly documented hardware; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directs its work, reviews its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing this edition it was used to: research and verify the open sources and record each in the volume's source list; draft the chapter plan from the author's brief; draft chapters, worked examples, problems and summaries from that plan, chapter by chapter; write the analysis scripts that compute every number and the scripts that draw every figure; run those scripts and the simulator's budget tool and record the results and their independent checks in the number logs; cross-check the chapters against one another and against the EOSAT-1 configuration; and collect the design-review findings into one register. Invented or misattributed references are a known failure of generative AI, which is why every reference was looked up and checked against its source, and why references that could not be found were left out.

**What the author did.** The choice of flight example, the scope and structure of the book, the series' drafting brief and house style, the simulator and its configuration that the book analyses, the rulings on the design-review findings and the final decision on every change are the author's.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. Every number is computed by Python scripts using NumPy, SciPy and PyYAML, and every figure is drawn by a Python script with Matplotlib; the simulator runs that some chapters use are made with the open EOSAT-1 simulator's own models. The chapters are concatenated, converted to HTML and rendered to PDF by WeasyPrint, which also writes the structure tags that screen readers use. Body text is set in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in, in the house style of the open space book series.
