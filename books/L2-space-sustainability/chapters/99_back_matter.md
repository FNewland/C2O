# About This Book

*Space Sustainability* is an open textbook on designing, operating and disposing of a spacecraft so that it leaves the orbital environment, the Earth's atmosphere and the night and radio sky in a state that others can still use, and on showing that it has done so to a regulator, an agency and the public. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat in a 513 km Sun-synchronous orbit, carries every chapter. Part I describes the problem: space as a shared environment, the debris population and the natural cleansing of an orbit by drag. Part II sets out the rules and the debris mitigation plan that answers them. Part III designs for sustainability: disposal, passivation, re-entry and collision avoidance. Part IV measures the mission's use of the orbital environment, its effect on the sky and its life-cycle impacts on the Earth. Part V turns to governance, rating and the whole sustainability case, and the appendices hold the data sheet, the debris mitigation plan, the tool reference, the notation, the glossary and the register of design-review findings.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and want to do the sustainability work of a mission. It is volume L2 of the open space book series. It builds on volume D1, *Concurrent Spacecraft Design*, gives the design rationale behind the end-of-life cards of volume O1, *Spacecraft Mission Operations*, takes the debris population and conjunction mathematics from volume O3, *Space Situational Awareness Analysis*, and leaves treaty law and licensing procedure to volume L1, *Space Law, Licensing and Export*.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition, from the series baseline that settles values shared between volumes, or from an extension defined once in this volume and marked where it is used. Every computed number is produced by a script kept with the book's sources and recorded with its inputs and an independent check, so a reader can rerun any calculation and a later edition can update them all together. Where a number rests on an assumption, such as the unit reliabilities behind the probability of successful disposal, the text says so.

**Design-review findings.** Where the analysis showed a problem in the EOSAT-1 baseline, the book presents it as a design-review finding with its options and leaves the configuration unchanged. The findings are collected in Appendix F with their owners. They are part of what the book teaches, and they are open for the author's rulings in the next edition.

**An unofficial rating.** Chapter 14 scores EOSAT-1 against the published framework of the Space Sustainability Rating. The score is a teaching exercise built on stated assumptions; it has not been reviewed by the rating's operator, it is not a rating, and it may not be quoted as one.

**Reproducible figures.** Every plot and schematic is drawn by a short Python script kept with the sources, from the configuration and the analysis outputs. A figure can be redrawn when the numbers behind it change, and a reader who wants to see how a curve was computed can read the script.

**Sources and standards.** Guidelines, standards and requirements of the IADC, the United Nations, ESA, ECSS and NASA, regulators' published decisions, open-access papers and public reports are cited at the point of use, and each reference was checked against its source. Closed standards and papers, such as ISO 24113, appear as further reading only, and no content is drawn from them; ISO 24113's requirements are taught through its open ECSS adoption and ESA's implementing documents. Products named in the text are examples taken from public sources on the date checked; naming them does not endorse them. Nothing in the book is legal advice; a real operator works from the conditions of its own licences.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new worked examples, figures, validation cases for the tools and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Contributions on the cultural and Indigenous relationships with the night sky, which this edition leaves out for want of community-authored sources, would be especially welcome. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of Generative AI.

---

# Licence

*Space Sustainability: An Open Textbook on Designing, Operating and Disposing of Spacecraft Responsibly*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Space Sustainability: An Open Textbook on Designing, Operating and Disposing of Spacecraft Responsibly*, Franz Newland, CC BY 4.0.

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

**The simulator, the configuration, the cards and the tools.** EOSAT-1's simulator and its configuration files are published by the author under the GNU General Public License v3.0; the author holds the copyright in the configuration values and the procedures quoted in this book and publishes them here under CC BY 4.0, while the simulator software itself remains under GPL-3.0. The end-of-life cards referred to throughout are those of volume O1. The C2O engineering tools in `tools/` are published under the MIT licence. The analysis and figure scripts of this volume are published with it under CC BY 4.0.

**Third-party material.** Standards, handbooks, guidelines, regulatory decisions, treaties, papers and reports quoted or summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source, and every figure was drawn for this book. The framework of the Space Sustainability Rating is described from its open conference paper and redrawn; the rating and its name belong to its operator. The *Dark and Quiet Skies* report cited in Chapter 11 is published under CC BY 4.0. The NRLMSIS density model, where a chapter uses it, is used through the reader's own pymsis installation under its own terms and is not redistributed. Product names are trademarks of their owners.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checks its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing this first draft it was used to: plan the volume from the author's series plan, the EOSAT-1 configuration and the companion volumes; draft the chapters, worked examples, problems, summaries and appendices; write and run the analysis scripts that compute every number and the scripts that draw every figure; reproduce the configuration's own lifetime and disposal figures and test them, which exposed the design-review findings of Appendix F; look up and record the references, checking each against its source and leaving out those that could not be confirmed; and check the drafts against the house style of the series. Several chapters were drafted in parallel by separate AI agents working from the same plan and number log, and the last pass reconciled them. Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was checked against its source and the unverifiable ones were not cited.

**What the author did.** The choice of flight example, the scope and structure of the series and of this volume, the EOSAT-1 configuration and simulator from which every value is taken, the rulings recorded in the configuration, and the decision on every change and on every design-review finding are the author's. The author reviews the draft chapter by chapter before publication.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book is written by its human author with the help of AI tools, which he directs and whose output he checks; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. The figures are drawn by Python scripts with matplotlib from the analysis outputs, and the analysis scripts use the standard library, numpy, scipy and PyYAML, with sgp4 (Chapters 11 and 12) and pymsis (Chapter 3). The chapters are concatenated, converted to HTML and rendered to PDF, which also writes the structure tags that screen readers use, in the house style of the open space book series: body text in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License and bundled with the sources, on a 6.14 × 9.21 in page.
