# About This Book

*Spacecraft Communications: Transceivers and Antennas* is an open textbook on the spacecraft side of a small satellite's radio link: how its telemetry, tracking and command chain is specified, designed, analysed, built, tested, licensed and handed to operations. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, carries the book from the first chapter to the last. Part I sets out the radio's functions, its spectrum and its link budget; Part II covers modulation, coding, transceiver architectures and power amplifiers; Part III treats antennas and their accommodation on the body; Part IV covers feed networks, electromagnetic compatibility, RF verification and the licensing and operations interfaces; the appendices hold reference material, the EOSAT-1 RF data sheet and the register of design-review findings.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and want to do the work of a spacecraft radio engineer. It is volume S8 of the open space book series, follows from volume D1, *Concurrent Spacecraft Design*, and is the spacecraft-side companion of volume O2, *Signals from Orbit*.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition, from the volume's documented extensions to it, or from a calculation on them. Each computed number is produced by a Python script kept with the book's sources and recorded with its inputs and an independent check, so a reader can rerun the calculation and a later edition can update every number together.

**Design-review findings.** Where the analysis found that EOSAT-1's configuration does not hold together (a power flux-density above the international limit, a threshold written for a different definition of signal strength, a criterion whose number disagrees with its words), the book presents the finding with its analysis and options and leaves the correction to the author's ruling. The findings are collected in Appendix F.

**Reproducible figures.** Every plot and schematic is drawn by a short Python script kept with the sources and can be redrawn when the numbers behind it change.

**Sources and standards.** CCSDS, ECSS and ITU documents, NASA and JPL reports and open conference papers are cited at the point of use, and each reference was checked against its source. Closed textbooks appear only as further reading, and no content is drawn from them. Hardware is named only where a public datasheet or product page exists.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, worked examples, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. A French edition will follow the author's review of the English text. The role of generative AI in preparing this edition is described in the Acknowledgement of generative AI.

---

# Licence

*Spacecraft Communications: Transceivers and Antennas*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Spacecraft Communications: Transceivers and Antennas*, Franz Newland, CC BY 4.0.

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

**The analysis scripts, the simulator and the tools.** The Python scripts that compute the book's numbers and draw its figures are part of the book's sources and are published with it. The EOSAT-1 simulator and mission control system, whose configuration the book quotes, are published by the author under the GNU General Public License v3.0; the configuration values quoted in the book are facts about a fictional spacecraft and are reproduced here under CC BY 4.0 by their author. The book runs simulator tools as separate programs and does not include simulator code. The C2O engineering tools proposed in the book are to be published under the MIT licence.

**Third-party material.** Standards, recommendations, reports and papers summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source, and tables of values from open standards were re-typed and checked. Products, facilities and organisations named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checked its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing this edition it was used to: research and check the open sources and record each one with the date it was verified; draft the chapter plan, the chapters, the worked examples, the problems and their answers, the summaries and the appendices; write the Python scripts that compute every number from the simulator configuration, together with the independent checks recorded beside each number; write the scripts that draw the figures; compare the book's numbers with the simulator's own tools and with the companion volumes of the series; and identify places where the configuration was internally inconsistent, which the book presents as design-review findings for the author's ruling. Several AI agents drafted different chapters of the volume in parallel under a common drafting brief, and a final pass reconciled their chapters, numbers and findings. A separate AI review pass, which had not drafted any chapter, then reran every script from a clean shell, recomputed the headline results by independent routes, checked the cross-references and sources, and applied the final finding identifiers; its log is the volume's REVIEW.md. Invented or misattributed references are a known failure of generative AI; every reference in this edition was looked up, and references that could not be confirmed were left out and listed as such in the sources file.

**What the author did.** The choice of flight example, the scope and structure of the series and of this volume, the drafting brief and writing rules the AI followed, the simulator and its configuration that the book quotes, the rulings on the open questions and design-review findings, and the final decision on every change are the author's.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. Its numbers are computed by Python scripts (numpy, scipy, PyYAML and sgp4) that read the EOSAT-1 simulator configuration, and its figures are drawn by Python scripts with matplotlib, one script per figure. Appendix B is generated from the configuration by a script, so the printed data sheet and the configuration cannot drift apart. The chapters are concatenated, converted to HTML and rendered to PDF in the house style of the open space book series: body text in Crimson Text and headings in Montserrat, both under the SIL Open Font License, on a 6.14 × 9.21 in page. The figures of this draft are set in DejaVu Sans, because the Montserrat build available to the figure scripts rendered only its thinnest weight; the final figures will use Montserrat.
