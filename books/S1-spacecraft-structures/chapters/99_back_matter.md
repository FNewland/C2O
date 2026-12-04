# About This Book

*Spacecraft Structures: Design, Analysis and Test* is an open textbook on the structural engineering of a small spacecraft: deriving the loads from a launcher and a dispenser, choosing materials, sizing members, panels and joints by hand, predicting natural frequencies and random responses, building and checking a finite element model with free software, designing a deployable and its release, writing the test specification, and correlating the model with what the shaker showed. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, is carried through every chapter. Part I sets out the requirements and environments; Part II the analysis; Part III mechanisms and the accommodation of the units; Part IV test and close-out; the appendices hold material data, validation cases, derivations, EOSAT-1's structural data sheet and the register of design-review findings.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and want to do the structural work themselves. It is volume S1 of the open space book series. It builds on volume D1, *Concurrent Spacecraft Design*, and hands its results to volume O1, *Spacecraft Mission Operations*, and to the other discipline volumes named in the text.

**Numbers.** Every EOSAT-1 value in the book comes from the open simulator's configuration frozen for this edition, from the series baseline that the editor keeps for values several volumes share, or from an extension this volume defines and marks where it is first used. Every computed number is produced by a short Python script kept with the book's sources and recorded in the number log with its inputs and an independent check: a limiting case, a second method, a dimensional check or a published benchmark. A reader can rerun any script and a later edition can update the numbers together.

**Design-review findings.** Where the analysis exposed a problem in EOSAT-1's baseline, the book does not correct it without comment. It presents the problem as a design-review finding with its options and the analysis behind it, and Appendix E collects the findings in one register. The findings are part of what the book teaches, because finding such problems early is much of a structural engineer's value to a project.

**Reproducible figures.** Every plot and schematic is drawn by a Python script kept with the sources, so a figure can be redrawn when the numbers behind it change and a reader can see how a curve was computed. No figure is copied or adapted from a copyrighted source; launcher and standard spectra are redrawn from their published breakpoints.

**Sources and standards.** ECSS standards and handbooks, NASA standards, technical memoranda and reports, the CubeSat Design Specification, the launcher's and dispenser's openly downloadable user guides, open conference papers and open-source software documentation are cited at the point of use, and each reference was checked against its source. Closed sources appear only as further reading, and no content is drawn from them. Where a test or design value is taken from a launcher's guide, the value is cited and the table is not reproduced.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new worked examples, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of Generative AI.

---

# Licence

*Spacecraft Structures: Design, Analysis and Test*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Spacecraft Structures: Design, Analysis and Test*, Franz Newland, CC BY 4.0.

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

**The simulator configuration and the analysis software.** EOSAT-1's values come from the configuration of the author's open simulator, which is published under the GNU General Public License v3.0; the configuration files are data, and the book cites them without reproducing them. The analysis and figure scripts published with this book, and the C2O engineering tools in the repository's `tools/` folder, are released under the MIT licence. The text, tables and figures of the book are under CC BY 4.0.

**Third-party material.** Standards, handbooks, user guides, reports and papers cited in this book remain the property of their publishers. No table or figure has been reproduced or adapted from an all-rights-reserved source; spectra and load tables are redrawn from their published numbers and cited. Hardware products named in the text are examples of openly documented parts; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checked its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing the first edition it was used to: research and verify the open sources and record them with what each supports; propose the chapter plan and the extensions to EOSAT-1's baseline; draft the chapter text, worked examples, summaries and problems; write the analysis scripts that compute every number and the independent checks recorded beside each, and the scripts that draw the figures; assemble the number log, the appendices and the register of design-review findings; and review the drafts against the simulator configuration and the series baseline. Several drafting agents worked on different chapters at the same time under a common brief, and a final pass reconciled their numbers and findings. Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was looked up and confirmed, and why references that could not be confirmed were left out.

**What the author did.** The choice of flight example, the scope and structure of the book, the extensions adopted for EOSAT-1, the rulings on the design-review findings, and the final decision on every change are the author's. The author also wrote the simulator whose configuration supplies EOSAT-1's values.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. Every computed number is produced by a Python script in the volume's `analysis/` folder using only the standard library, NumPy, SciPy and PyYAML; the finite element examples use Gmsh and CalculiX, with their results cached so that the book builds without the solvers installed. The figures are drawn by Python scripts with matplotlib, and the equations are typeset to vector graphics. The chapters are concatenated, converted to HTML and rendered to PDF by WeasyPrint, which also writes the structure tags that screen readers use. Body text is set in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in, in the house style of the open space book series.
