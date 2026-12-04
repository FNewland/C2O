# About This Book

*Space Law, Licensing and Export Control* is an open textbook on the authorisations a small spacecraft needs and on keeping it compliant from the first design review to the notice that it has re-entered. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, is carried through every regime in the book: its radio links are checked against the Radio Regulations and filed with the ITU through ISED, its remote-sensing system is licensed under the Remote Sensing Space Systems Act, its parts and software are classified under the Canadian and US export lists, its launch and its liability are traced through the treaties and national law, its debris-mitigation plan is computed against ISED's 2026 conditions, and its operations are run to a licence-driven calendar. Part I sets out the foundations; Parts II to IV take the spectrum, the other authorisations and the obligations over the mission life in turn; Part V assembles the whole compliance case; the appendices hold the register, the specimen filings, the computation reference, the design-review findings and a bilingual glossary.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and will be the people in a university or small-company team who own the licensing and export file, or who must design a spacecraft that a regulator will accept. It is volume L1 of the open space book series and builds on volume D1, *Concurrent Spacecraft Design*, whose Chapters 2 and 3 survey the same ground in a few pages.

**An engineering guide.** The book is not legal advice. It explains what each instrument requires, what evidence satisfies it, how to compute the numbers a regulator asks for and when each filing is due. Every regulatory statement is dated (as of 1 December 2026) and cited to its primary source: the treaty, statute, regulation, decision or condition of licence, by identifier and version. Where a decision belongs to counsel, a university export-control office or the regulator itself, the text says so. Rules change; a reader who acts on the book checks the current text of every instrument first.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition, from the series' shared baseline, or from a small number of extensions that this volume defines and argues for (the operator and launch arrangement, the data policy, the imager aperture, the power cap that the radio regulations require). Every computed number is produced by a short Python script kept with the sources and logged with its inputs and an independent check, so a reader can rerun any calculation and a later edition can update them together. Where the analysis exposed a problem in the EOSAT-1 baseline, the book presents it as a design-review finding with its options and leaves the configuration unchanged; Appendix F collects them.

**Reproducible figures.** Every figure that is a plot or a schematic is drawn by a script kept with the sources. A figure can be redrawn when the numbers or the rules behind it change.

**Sources and standards.** Treaties, UN documents, ITU publications, Canadian statutes, regulations and ISED and Global Affairs Canada documents, the US Code of Federal Regulations, UK legislation and CAA guidance, IADC and agency standards are cited at the point of use, and each reference was looked up and checked against its source. Closed standards, such as ISO 24113, appear as further reading only, and no content is drawn from them. Law-firm notes and news reports may point to a development but never carry a requirement.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, updates when a rule changes, improved problems, new worked cases from other jurisdictions and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. A review by a lawyer or a university export-control officer is particularly welcome. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of Generative AI.

---

# Licence

*Space Law, Licensing and Export Control: An Open Textbook on Authorising and Operating a Small Spacecraft*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Space Law, Licensing and Export Control: An Open Textbook on Authorising and Operating a Small Spacecraft*, Franz Newland, CC BY 4.0.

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

**Legal and regulatory texts.** Treaties, statutes, regulations and official decisions quoted or summarised in this book remain subject to the terms of their publishers; the book paraphrases them, quotes them only briefly and gives the official source for each. The specimen filings in Appendix E are teaching specimens built on a fictional operator's data. They are not forms issued by any authority and must not be submitted as such.

**The simulator and the analysis scripts.** The EOSAT-1 configuration and operations procedures referred to in the text come from the author's open-source simulator, published under the GNU General Public License v3.0; the C2O engineering tools and the SpaceCDF physics modules used in worked examples are published under the MIT licence. The software remains under its own licence. The analysis and figure scripts of this volume are published with the book's sources.

**Third-party material.** Standards, handbooks, reports and papers cited in this book remain the property of their publishers; no table or figure has been reproduced or adapted from an all-rights-reserved source. Organisations, products and facilities named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checked its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing this edition it was used to: plan the chapters and research the primary sources; draft chapter text, worked examples, problems and their answers; write the analysis scripts that compute every number and the scripts that draw the figures; check each computed number by an independent route; check every reference against its source and record the date it was checked; assemble the compliance register and the design-review findings; and review the drafts against the series' house style and the EOSAT-1 baseline. Invented or misattributed references, and confident statements of law that the source does not support, are known failures of generative AI. For that reason every reference in this edition was looked up, every regulatory statement is dated and tied to a primary source, and statements that could not be verified were removed or marked as open.

**What the author did.** The choice of flight example, the scope of the book, the decisions on the open questions of the plan (the operator and launch arrangement, the data policy, the treatment of the radio-regulation findings) and the final decision on every change are the author's; where a question was still open at this edition, the text says so. The author also wrote the simulator and mission control system the EOSAT-1 configuration comes from.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. Every computed number comes from a Python script in the volume's `analysis/` folder, and the figures are drawn by Python scripts with matplotlib from those scripts' outputs. The chapters are concatenated, converted to HTML and rendered to PDF by WeasyPrint, which also writes the structure tags that screen readers use. Body text is set in Crimson Text and headings, tables and figures in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in, in the house style of the open space book series.
