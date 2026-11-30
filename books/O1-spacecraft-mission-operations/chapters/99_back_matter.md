# About This Book

*Spacecraft Mission Operations* is an open textbook on flying a small satellite: the work an operations team does from separation to switch-off to keep a spacecraft healthy and make it deliver its mission. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, is flown from the first chapter to the last. Parts I and II describe the operations centre, its positions, voice loops, tools and data; Parts III and IV take the spacecraft through launch, commissioning, routine operations, anomalies, emergencies and disposal; Part V holds the reference appendices.

It is written for final-year undergraduates, graduate students and early-career engineers who have met spacecraft design and now want to know how a spacecraft is operated, and for anyone joining an operations team for the first time. It is volume O1 of the open space book series and follows from volume D1, *Concurrent Spacecraft Design*.

**Operations cards.** The 73 operations cards printed in Parts III and IV are taken from the procedures of the author's open-source EOSAT-1 simulator and mission control system, apart from three end-of-life cards written for Chapter 19. The cards taken from the simulator were checked by flying them there, and every card is generated from its source file by a script kept with the book's sources, so a card and the procedure it prints stay in step.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition or is computed from it. The number log published with the sources records the configuration version and the derivation of each value, so a reader can check any number and a later edition can update them all together.

**Reproducible figures.** Every figure that is a plot or a schematic is drawn by a short Python script kept with the sources, and the French figures come from the same scripts. A figure can be redrawn when the numbers behind it change, and a reader who wants to see how a curve was computed can read the script.

**Sources and standards.** ECSS and CCSDS standards, NASA and ESA documents and published accident and investigation reports are cited at the point of use, and each reference was checked against its source. Real operations centres are described only from public material. Standards that are not openly available, such as ISA-101 and ISA-18.2, appear as further reading only, and no content is drawn from them. The full telemetry, monitoring and FDIR reference for EOSAT-1 is published online (Appendix B).

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new cards, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of generative AI.

---

# Licence

*Spacecraft Mission Operations: An Open Textbook on Flying a Small Satellite*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Spacecraft Mission Operations: An Open Textbook on Flying a Small Satellite*, Franz Newland, CC BY 4.0.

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

**The operations cards and the simulator.** The procedures printed as cards come from the author's EOSAT-1 simulator, which is published under the GNU General Public License v3.0. The author holds the copyright in those procedures and publishes them in this book under CC BY 4.0. The simulator software itself remains under GPL-3.0.

**Third-party material.** Standards, handbooks, reports and papers quoted or summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source. Software products and operations centres named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checked its output and is responsible for every claim, number, figure, card and citation in the book.

**What the AI did.** In preparing the first edition it was used to: turn the author's course material, simulator manuals and operations procedures into textbook chapters; draft problems, summaries and section text; convert the simulator's procedures into the printed cards and check them against the simulator configuration; build the number log; write the scripts that draw the figures and the cover and the software that typesets the book and its cards; review the drafts chapter by chapter against the simulator baseline; check every reference against its source and replace references that could not be found or that pointed to closed sources; and translate the English text into the French edition. Invented or misattributed references are a known failure of generative AI, and some were found and removed in the source material, which is why every reference in this edition was checked.

**What the author did.** The choice of flight example, the scope of the book, the operations rules adopted on the cards, the rulings recorded during the reviews, and the final decision on every change are the author's. The author also wrote the simulator and mission control system the cards come from, and flew the cards on it.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. The operations cards are generated from their procedure files, the figures by Python scripts with matplotlib, and the equations are typeset to vector graphics. The chapters are concatenated, converted to HTML and rendered to PDF by WeasyPrint, which also writes the structure tags that screen readers use. Body text is set in Crimson Text and headings, cards and figures in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in, in the house style of the open space book series. The cover is drawn by a script kept with the sources: a sky plot of one day's EOSAT-1 passes over the Svalbard station above the contact timeline of the five-station network, computed from the frozen simulator configuration.
