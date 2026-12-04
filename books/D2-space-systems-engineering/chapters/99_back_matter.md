# About This Book

*Space Systems Engineering Through the Lifecycle* is an open textbook on the systems engineering of a spacecraft project after its feasibility study: keeping the technical baseline coherent from the system requirements review to disposal, and deciding at each review whether to go on. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, is carried from the kick-off of Phase B to its mission close-out. Part I sets out the lifecycle, requirements, standards and system modelling; Part II the control of the technical baseline through interfaces, configuration, budgets and design files; Part III reviews, risk, cost and schedule, readiness and verification; Part IV the transition to operations, end of life, tailoring for small teams and the lessons of documented failures. The appendices hold the EOSAT-1 data pack, the tool guides, a review cross-reference, a glossary and the register of design-review findings.

It is written for final-year undergraduates, graduate students in systems engineering, early-career engineers and student CubeSat teams who know basic spacecraft design and now have to run a project. It is volume D2 of the open space book series and follows from volume D1, *Concurrent Spacecraft Design*; volume O1, *Spacecraft Mission Operations*, takes up the operations side of the same spacecraft.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition, or is computed from it, or is a stated extension of it. Every computed number is produced by a script kept with the book's sources and recorded with its inputs and an independent check in the number logs, so that a reader can rerun any calculation and a later edition can update them together. The project history (dates, costs, risks, earned value) is a teaching construction built on the configuration's real change records, and the text marks it as such.

**Findings.** Where the analysis exposed a problem in EOSAT-1's baseline, the book presents it as a design-review finding with its options instead of correcting the configuration, and collects the findings in Appendix G for the author's rulings in a later edition.

**Reproducible figures.** Every figure that is a plot or a schematic is drawn by a short Python script kept with the sources. A figure can be redrawn when the numbers behind it change, and a reader who wants to see how a curve was computed can read the script.

**Sources and standards.** ECSS standards, NASA directives and handbooks, GAO guides, the CubeSat Design Specification, open-access papers and the public reports of mission investigation boards are cited at the point of use, and each reference was checked against its source. Closed standards and books, such as ISO/IEC/IEEE 15288 and the INCOSE handbook, appear as further reading only, and no content is drawn from them.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new worked examples, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of generative AI.

---

# Licence

*Space Systems Engineering Through the Lifecycle: An Open Textbook on Running a Spacecraft Project from Requirements to Disposal*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Space Systems Engineering Through the Lifecycle: An Open Textbook on Running a Spacecraft Project from Requirements to Disposal*, Franz Newland, CC BY 4.0.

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

**Software.** The analysis and figure scripts published with the book are released under the MIT licence, as are the planned C2O tools described in Appendices B to D. The EOSAT-1 simulator and its tools, which some worked examples run, are published under the GNU General Public License v3.0 and remain under that licence; the book uses their output and does not reproduce their code. The simulator's configuration files are the author's and are used here as data.

**Third-party material.** Standards, handbooks, reports and papers quoted or summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source. Tables built from a standard's structure (for example the list of document requirements definitions of an ECSS standard) give the standard's identifiers and paraphrase their content. Software products named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checks its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing the first edition it was used to: draft the research plan, the chapters, problems, summaries and appendices from the author's course material, the EOSAT-1 simulator configuration and the earlier volumes of the series; write the analysis scripts that compute every number and the scripts that draw the figures; run those scripts and the simulator's own analysis tools and record the results with their checks in the number logs; look up and check references against their sources, and leave out any that could not be confirmed; propose the extensions to EOSAT-1 that a systems engineering book needs and the design-review findings that the analysis exposed; and review the drafts against the series' house style. Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was checked, and why the few sources whose full text could not be retrieved during drafting are cited only for what their landing pages confirm.

**What the author did.** The choice of flight example, the scope of the book, the series conventions, the rulings recorded in the EOSAT-1 configuration and the final decision on every change and every design-review finding are the author's. The author also wrote the simulator and mission control system from which EOSAT-1's values come.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. The numbers come from Python analysis scripts kept with the sources, the figures from Python scripts with Matplotlib, and the equations are typeset to vector graphics. The chapters are concatenated, converted to HTML and rendered to PDF in the house style of the open space book series, with the structure tags that screen readers use. Body text is set in Crimson Text and headings in Montserrat, both under the SIL Open Font License and bundled with the sources; the figures use Montserrat or DejaVu Sans, which are also open. The page is 6.14 × 9.21 in.
