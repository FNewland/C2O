# About This Book

*Launch: Interfaces and Procurement* is an open textbook on getting a small spacecraft from a finished flight model to a commissioned spacecraft in orbit through the launch interface: choosing and buying a launch, meeting a dispenser's and a launch provider's requirements, proving that the spacecraft is safe to fly beside other payloads, running the launch campaign, and handing the spacecraft to its operations team at separation. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, is taken through the whole interface. Parts I and II cover the choice of launch, the user's guides and the physical interface; Part III the interface control document and the contract; Part IV the safety case; Part V verification, the campaign, separation and licensing; the appendices hold the generated ICD and compliance matrix, the deliverables timeline, the derivations, the tool validation cases, a glossary and the register of design-review findings.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and are about to take a CubeSat through launch integration, and for the systems engineer or project manager who signs the launch contract. It is volume V2 of the open space book series and follows from volume D1, *Concurrent Spacecraft Design*; it hands over to volume O1, *Spacecraft Mission Operations*, at separation.

**Design-review findings.** Taking EOSAT-1 through a real launch interface exposed problems in its configuration, among them a mass above the CubeSat Design Specification's 6U figure, a first transmission earlier than the specification allows and a battery state of charge defined twice. They are left in the configuration as found, worked where they arise and collected in Appendix F as nineteen findings with their options and recommendations, for the author's rulings in a later edition.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition or is computed from it, or is an extension defined once with its reasoning. Every computed number is produced by a script kept with the sources and recorded in the number logs with an independent check, so a reader can rerun any of them and a later edition can update them all together.

**Reproducible figures.** Every figure that is a plot or a schematic is drawn by a short Python script kept with the sources. A figure can be redrawn when the numbers behind it change, and a reader who wants to see how a curve was computed can read the script. No figure or table is reproduced from a copyrighted source; where a guide's spectrum or limit is used, its numbers are re-tabulated and redrawn.

**Sources and standards.** User's guides, dispenser manuals, ECSS and CCSDS standards, NASA standards and handbooks, open conference papers, and the texts of treaties, statutes, regulations and licence conditions are cited at the point of use, and each reference was checked against its source. Closed sources appear as further reading only, and no content is drawn from them. Regulatory requirements are described as an engineer meets them at the launch interface; the book is not legal advice.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of generative AI.

---

# Licence

*Launch: Interfaces and Procurement: An Open Textbook on Getting a Small Spacecraft to Orbit*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Launch: Interfaces and Procurement: An Open Textbook on Getting a Small Spacecraft to Orbit*, Franz Newland, CC BY 4.0.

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

**The simulator and the tools.** The EOSAT-1 configuration and simulator in `sim/` are the author's and are published under the GNU General Public License v3.0; the configuration values quoted in this book are used as data. The C2O engineering tools in `tools/` used by the book's worked examples are published under the MIT licence. The analysis and figure scripts kept with the book's sources are published with the book.

**Third-party material.** Standards, user's guides, manuals, handbooks, papers and legal texts quoted or summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source, and values taken from such sources are cited as values. Launch vehicles, dispensers, launch services and companies named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checks its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing this edition it was used to: research and verify the open sources and record them in the source list; plan the chapters; draft the chapters, worked examples, problems, summaries and appendices; write the analysis scripts that compute every number and the scripts that draw the figures; run the scripts and record their results with independent checks in the number logs; compare the chapters with one another and with the simulator configuration; and collect the design-review findings into the register of Appendix F. Several drafting agents worked on different chapters at the same time under a common brief, and the last of them reconciled their results. A separate review agent, which had written none of the text, then reran every script, checked the numbers against the scripts and by independent recomputation, rechecked sources, applied the final finding identifiers and edited the book for consistency and house style; its log is kept with the sources. Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was looked up and checked against its source, and why references that could not be found were not cited.

**What the author did.** The choice of flight example, the scope of the book, the series conventions, the drafting brief and the series baseline that the chapters follow, and the final decision on every change are the author's. The author also wrote the simulator and mission control system whose configuration supplies EOSAT-1's numbers. The design-review findings of Appendix F await the author's rulings.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checks; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. Every computed number comes from a Python script in the `analysis/` folder of the book's sources, using the standard library with numpy, scipy, sgp4 and PyYAML, and the C2O tools `c2o_core` and `testlevels`; every plot and schematic is drawn by a Python script with matplotlib in the `figures/scripts/` folder and written at 200 dpi. The house figure style, a white background and the series palette, comes from `c2o_core`. In the series layout the chapters are concatenated, converted to HTML and rendered to PDF by WeasyPrint, with body text in Crimson Text and headings, tables and figures in Montserrat, both under the SIL Open Font License, on the 6.14 × 9.21 in page of the open space book series.
