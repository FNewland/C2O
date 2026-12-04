# About This Book

*Assembly, Integration and Test* is an open textbook on the work that turns a reviewed spacecraft design into a spacecraft that can be handed to a launch provider and an operations team: planning the verification, assembling and integrating the hardware, testing it against its environments, handling what the tests find, reviewing the evidence, and shipping the result. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat, is followed from a bench of qualified units to its dispenser at the launch site. Part I plans the evidence; Part II sets up the integration environment, from facilities and cleanliness to handling and test software; Part III tests the spacecraft; Part IV proves the system end to end and closes the loop on anomalies, documents and reviews; Part V takes it to the launch site and hands it over. The appendices hold the test-level functions and their validation, the EOSAT-1 verification control document, document templates, derivations, a glossary of ECSS and NASA terms, and the register of design-review findings.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and will work on, or lead, the AIT of a small spacecraft. It is volume V1 of the open space book series. It follows from volume D1, *Concurrent Spacecraft Design*, and hands its spacecraft to volume O1, *Spacecraft Mission Operations*, at separation.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition, from the series baseline that the volumes share, or from the volume's own extensions, each marked where it is first used. Every computed number is produced by a script kept with the book's sources and recorded, with its inputs and an independent check, in the volume's number logs, so a reader can rerun any calculation and a later edition can update them together.

**Design-review findings.** Where the analysis exposed a problem in the EOSAT-1 baseline, the book presents it as a design-review finding with its options and a recommendation, and leaves the configuration unchanged. The findings are collected in Appendix F with their owners. They are part of the teaching: a real AIT campaign finds problems of exactly this kind.

**Reproducible figures.** Every plot and schematic is drawn by a short Python script kept with the sources. A figure can be redrawn when the numbers behind it change, and a reader who wants to see how a curve was computed can read the script.

**Sources and standards.** ECSS and CCSDS standards, NASA standards and reports, the CubeSat Design Specification and launch-provider guides are cited at the point of use, and each reference was checked against its source. The SpaceX Rideshare Payload User's Guide is a free download under the publisher's copyright: its values are cited and no table is reproduced. Closed sources appear as further reading only, and no content is drawn from them. Hardware is named only where an openly downloadable datasheet supports the values used.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new examples, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of Generative AI.

---

# Licence

*Assembly, Integration and Test: An Open Textbook on Verifying and Shipping a Small Spacecraft*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Assembly, Integration and Test: An Open Textbook on Verifying and Shipping a Small Spacecraft*, Franz Newland, CC BY 4.0.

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

**The simulator, the procedures and the analysis scripts.** The EOSAT-1 configuration, procedures and mission control system used as examples come from the author's open simulator, published under the GNU General Public License v3.0; the author holds the copyright in the procedures and quotes them in this book under CC BY 4.0, while the simulator software itself remains under GPL-3.0. The book's analysis and figure scripts are published with its sources; the C2O engineering tools they prototype are published under the MIT licence when built.

**Third-party material.** Standards, handbooks, guides, datasheets and papers quoted or summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source. Products, facilities and organisations named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checked its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing the first edition it was used to: research and plan the volume against the series brief; draft chapters, worked examples, problems, summaries and appendices from the author's plan, the simulator configuration and the cited standards; write the analysis scripts that compute every number and the scripts that draw the figures; run the independent checks recorded in the number logs; check every reference against its source and drop references that could not be verified; collect the design-review findings into one register; and review the drafts against the house style. Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was looked up and its title, issuer, date and identifier confirmed before it was cited.

**What the author did.** The choice of flight example, the scope of the book, the series baseline decisions, the model philosophy and launch environment adopted for EOSAT-1, the rulings on the design-review findings and the final decision on every change are the author's. The author also wrote the simulator and mission control system that the book uses as its test software.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. Every computed number comes from a Python script in the volume's `analysis/` folder, using the standard library, NumPy, SciPy, PyYAML and the SGP4 propagator, and every figure from a script in `figures/scripts/` using matplotlib, drawn at 200 dpi. Body text is set in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in, in the house style of the open space book series, and the cover follows the series layout.
