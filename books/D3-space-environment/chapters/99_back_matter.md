# About This Book

*The Space Environment and Its Effects* is an open textbook on the natural environment of a spacecraft and what it does to the hardware: the Sun and the solar cycle, the geomagnetic field and the radiation belts, solar particles and cosmic rays, radiation effects in electronics and solar cells, plasma and charging, the neutral atmosphere and atomic oxygen, vacuum and contamination, the thermal environment, the geomagnetic field as seen by attitude control, drag and lifetime, meteoroids and debris, and the environment specification that brings them together. One spacecraft, EOSAT-1, a 6U Earth-observation CubeSat in a 513 km Sun-synchronous orbit, carries every chapter, and an environment specification for it is built chapter by chapter and assembled in Appendix D.

It is written for final-year undergraduates, graduate students and early-career engineers who have met mission design and now need to do environment and effects work in a project: write the specification, run the dose and upset-rate analyses, choose materials, size the shielding and hand operations a space-weather plan. It is volume D3 of the open space book series and follows from volume D1, *Concurrent Spacecraft Design*; it hands its results to the subsystem volumes and to O1, *Spacecraft Mission Operations*.

**Numbers.** Every EOSAT-1 value in the book comes from the simulator configuration frozen for this edition, from the series baseline that the volumes share, or from an extension defined once in the volume's extensions register and marked where it is first used. Every computed number is produced by a Python script kept with the sources, and each is recorded in the volume's number logs with its inputs and an independent check: a limiting case, a second method, a dimensional check or a published benchmark. A reader can rerun any script and should get the number printed in the text.

**Models and data.** The environment models used are open: IGRF-14, NRLMSIS 2.1, AE-8 and AP-8 through IRBEM, IRI, the NIST stopping-power tables, the analytic meteoroid and debris models documented with ECSS-E-ST-10-04, and the solar and geomagnetic index series of NOAA, Natural Resources Canada and GFZ. Models that cannot be redistributed (AE9/AP9, CRÈME, ORDEM, MASTER) are described and their use is explained, but no result in the book depends on their output. Appendix F lists where every dataset comes from and how to cite it.

**Design-review findings.** Where the analysis exposed a problem in the EOSAT-1 baseline (a margin that does not close, a configuration value that disagrees with physics), the problem is presented as a design-review finding with its options and a recommendation, and collected in the register of Appendix G. They are left unresolved in the text on purpose: resolving them is the work a project team does after a review, and the series editor rules on them across volumes.

**Reproducible figures.** Every plot and schematic is drawn by a short Python script kept with the sources from the analysis outputs. None is copied from another source; where a figure compares with published data, the data are cited.

**Sources and standards.** ECSS standards and handbooks, NASA standards and technical reports, open journal papers and the documentation of open software are cited at the point of use, and each reference was checked against its source. Closed sources appear as further reading only, and no content is drawn from them.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new worked examples, figures and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of generative AI.

---

# Licence

*The Space Environment and Its Effects*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *The Space Environment and Its Effects*, Franz Newland, CC BY 4.0.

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

**The analysis scripts and the simulator.** The Python scripts that compute the book's numbers and draw its figures are published with the book's sources under the same CC BY 4.0 licence; the C2O engineering tools they call are under the MIT licence. The EOSAT-1 simulator whose configuration supplies the spacecraft's values is published under the GNU General Public License v3.0. The scripts read its configuration files as data and do not include or link its code.

**Third-party data and material.** Standards, handbooks, reports and papers summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source. Data series are used under their own terms, which Appendix F records: the GFZ Kp series under CC BY 4.0, the NOAA and Natural Resources Canada products as open government data, the IGRF coefficients as published by IAGA through NOAA, and NRLMSIS through pymsis under the NRL licence for its model code. Software products named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checked its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing the first edition it was used to: draft the chapter plan and the chapters from the author's direction, the EOSAT-1 simulator configuration and the open standards and data the book cites; write the analysis scripts that compute every number and the scripts that draw the figures; run those scripts and record their results with independent checks in the number logs; draft problems and their worked answers; check each reference against its source and replace references that could not be found or that pointed to closed sources; and review the drafts against the series baseline and the house style. Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was looked up and recorded with the date it was checked.

**What the author did.** The choice of flight example, the scope and structure of the book, the environment cases adopted for EOSAT-1, the rulings on the design-review findings, and the final decision on every change are the author's. The author also wrote the simulator and mission control system whose configuration the book uses.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. The figures are drawn by Python scripts with matplotlib from the outputs of the analysis scripts, which use numpy, scipy, sgp4, pymsis and IRBEM, and the equations are typeset to vector graphics. The chapters are concatenated, converted to HTML and rendered to PDF by WeasyPrint, which also writes the structure tags that screen readers use. Body text is set in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in, in the house style of the open space book series.
