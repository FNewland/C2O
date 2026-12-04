# About This Book

*RF Payloads* is an open textbook on the radio-frequency payloads of small satellites: receivers of signals transmitted by others, microwave radiometers and radars. It teaches how to design one, analyse it, verify it and hand it to operations. One spacecraft carries the book: EOSAT-1, the 6U Earth-observation CubeSat of the series, extended for this volume into a design-study variant, EOSAT-1/AIS, that hosts a software-defined AIS receiver. Part I builds the foundations (payload classes and the payload–bus contract, noise and sensitivity, antennas, front ends, converters and processing); Part II applies them to AIS, ADS-B and spectrum monitoring; Part III treats radiometry, GNSS radio occultation and reflectometry, and synthetic aperture radar; Part IV takes the payload through verification to operations. The appendices hold the reference formulae, the signal formats, the analysis scripts and their validation cases, laboratory exercises with software-defined radios, a glossary and the register of design-review findings.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and want to work on payloads. It is volume P2 of the open space book series and follows from volume D1, *Concurrent Spacecraft Design*; it hands its payload to the operations practice of volume O1, *Spacecraft Mission Operations*.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration or is computed from it, and the values the variant adds are defined once, with their reasoning, as extensions that do not change the configuration. Every computed number is produced by a script published with the book's sources, recorded with its inputs and checked by an independent route. A reader can rerun any calculation, and a later edition can update all of them together.

**Reproducible figures.** Every figure is drawn by a short Python script kept with the sources, from first principles or from open data. No figure or table is reproduced from a copyrighted source.

**Sources and standards.** ITU Recommendations and Reports, ECSS and CCSDS standards, NASA documents, open mission papers and open-source software documentation are cited at the point of use, and each reference was checked against its source. Sources under non-commercial licences are cited and paraphrased only. Closed sources appear as further reading only, and no content is drawn from them.

**Design-review findings.** Where the analysis found a problem in the EOSAT-1 baseline or in the variant, the book says so, with options and a recommendation, and the findings are collected in Appendix F for the author's ruling.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new laboratory exercises, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of generative AI.

---

# Licence

*RF Payloads: An Open Textbook on Radio-Frequency Payloads for Small Satellites*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *RF Payloads: An Open Textbook on Radio-Frequency Payloads for Small Satellites*, Franz Newland, CC BY 4.0.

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

**The analysis scripts and the simulator.** The analysis and figure scripts published with the book are released under the MIT licence, as the C2O tools are. They read the EOSAT-1 simulator's configuration as data and do not include simulator code. The simulator software itself remains under the GNU General Public License v3.0. Commands, parameters and the commissioning card that this book proposes for the EOSAT-1/AIS variant are published under CC BY 4.0 with the book.

**Third-party material.** Standards, Recommendations, handbooks, reports, papers and datasheets summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source. Two sources used in this book are published under the CC BY-NC-SA 4.0 licence (Sun, *The 1090 Megahertz Riddle*, and the MIT OpenCourseWare notes of course 6.661); they are cited and paraphrased, and nothing is adapted from them. Software, missions, products and companies named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checks its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing this edition it was used to: draft the research plan, the chapters, the problems and their answers from the author's plan for the volume and the EOSAT-1 simulator configuration; write the analysis scripts that compute every number and the scripts that draw the figures, and run them; check each derivation by a second route and record the checks in the number logs; look up and verify every reference against its source and record the ones that could not be found or were withdrawn, so that they are not cited; propose the EOSAT-1/AIS extensions and raise the design-review findings collected in Appendix F; and review the drafts against the series house style. Several agents drafted groups of chapters in parallel, and the last of them reconciled the front matter, the findings register and the cross-references. Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was checked and the unverifiable ones were left out.

**What the author did.** The choice of the flight example and of the AIS variant, the scope of the book, the series conventions, the rulings on the design-review findings, and the final decision on every change are the author's. The author also wrote the simulator whose configuration the book uses.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. The figures are drawn by Python scripts with matplotlib and the numbers by Python scripts with NumPy, SciPy and the `sgp4` package, all kept with the sources. In the house style of the open space book series, the chapters are concatenated, converted to HTML and rendered to PDF by WeasyPrint, which also writes the structure tags that screen readers use; body text is set in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License and bundled with the sources, on a 6.14 × 9.21 in page.
