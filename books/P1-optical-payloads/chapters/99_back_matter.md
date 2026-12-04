# About This Book

*Optical Payloads: Designing, Calibrating and Flying an Earth-Observation Imager* is an open textbook on the work of a payload engineer on a small satellite: turning a mission need into instrument requirements, choosing the optical form, the detector and the spectral bands, predicting the signal, the noise and the image quality, designing the calibration and the data chain, setting the instrument's thermal, structural and contamination interfaces, testing it, and commissioning it and handing it to operations. One instrument, the four-band ocean-colour pushbroom imager of EOSAT-1, a 6U Earth-observation CubeSat, is carried from the first chapter to the last. Part I goes from mission need to instrument requirements, Part II designs the instrument, Part III calibrates it and handles its data, Part IV builds, tests and flies it, and the appendices hold the instrument baseline, the derivations, the tools, the glossary, the open data and the register of design-review findings.

It is written for final-year undergraduates, graduate students and early-career engineers who have met spacecraft design and now want to do the work of a payload team, and for systems engineers who must judge a payload supplier's numbers. It is volume P1 of the open space book series and follows from volume D1, *Concurrent Spacecraft Design*; its last chapter hands over to volume O1, *Spacecraft Mission Operations*.

**Numbers.** Every EOSAT-1 value in the book comes from the open simulator's configuration frozen for this edition, from a value the book adds and records as an extension (the aperture, optical form, detector parameters, transmittance and calibration set that the configuration does not define), or from a calculation on them. Every computed number is produced by a short Python script kept with the book's sources and recorded, with its inputs and an independent check, in the number logs. A reader can rerun any script and check any number, and a later edition can update them all together.

**Design-review findings.** Analysing a real configuration exposes real problems. Where the book's analysis found that EOSAT-1's baseline violates a margin, contradicts itself or rests on a simplification that a hardware design would not make, the finding is presented in the chapter with its options and collected in the register of Appendix F. The findings are left in the text as found, because learning to raise one is part of the work the book teaches, and none of them has been acted on in the simulator for this edition.

**Reproducible figures.** Every figure that is a plot or a schematic is drawn by a script kept with the sources, from the analysis scripts' outputs or from the simulator configuration. No figure is copied from a source; figures that show published data, such as the IOCCG reference radiances, are redrawn from the values. A figure can be redrawn when the numbers behind it change, and a reader who wants to see how a curve was computed can read the script.

**Sources and standards.** IOCCG reports, CCSDS recommendations, ECSS standards and handbooks, NASA standards and technical reports, the EMVA 1288 standard and open-access papers on flown instruments are cited at the point of use, and each reference was checked against its source. Closed books appear as further reading only, and no content is drawn from them. No hardware part is named for the detector, because no public datasheet for a sensor of the required format was verified; the reference part named in the configuration for power, mass and envelope is used for those quantities only.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open, and corrections, improved problems, figures, real instrument test data, flight images from small ocean-colour imagers, and translations are welcome through the book's repository, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), and colleagues who would like to collaborate on future editions as reviewers, chapter contributors or co-authors are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described in the Acknowledgement of Generative AI.

---

# Licence

*Optical Payloads: Designing, Calibrating and Flying an Earth-Observation Imager*, Franz Newland, is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Optical Payloads: Designing, Calibrating and Flying an Earth-Observation Imager*, Franz Newland, CC BY 4.0.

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

**The simulator, the tools and the scripts.** The EOSAT-1 configuration values and procedures quoted in this book come from the author's open simulator, which is published under the GNU General Public License v3.0; the author holds the copyright in that material and publishes the extracts in this book under CC BY 4.0. The simulator software itself remains under GPL-3.0. The C2O engineering tools used in worked examples (for example `tools/testlevels`) and the SpaceCDF design software are published under the MIT licence. The book's analysis and figure scripts are published with the book.

**Third-party material.** Standards, reports and papers quoted or summarised in this book remain the property of their publishers and are cited at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source. Values transcribed from open reports (for example the IOCCG reference radiances) are cited where used, and the figures that show them are redrawn. Launch-environment values from the SpaceX rideshare user's guide are cited as inputs and its tables are not reproduced. Products and missions named in the text are examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of Generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic's Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checked its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing the first edition it was used to: plan the volume's chapters against the series brief; draft the chapters, worked examples, problems, summaries and appendices from the author's instrument baseline, the simulator configuration and open sources; write the analysis scripts that compute every number, with their independent checks, and the scripts that draw the figures; check each reference against its source and record it; compare the text with the simulator configuration and record the inconsistencies found as design-review findings; and review the drafts against the series house style. Several chapters were drafted in parallel by separate AI sessions working from the same plan, number logs and extensions, and a final pass reconciled them. Invented or misattributed references are a known failure of generative AI, which is why every reference in this edition was checked and references that could not be confirmed were left out.

**What the author did.** The choice of flight example, the scope of the book, the instrument decisions adopted as extensions, the rulings on the design-review findings, and the final decision on every change are the author's. The author also wrote the simulator and mission control system whose configuration the book uses.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked; it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)).

Readers who adapt this book are encouraged to keep the same practice and say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation. The figures are drawn by Python scripts with matplotlib from the outputs of the analysis scripts, which read the simulator configuration directly, and the equations are typeset to vector graphics. The chapters are concatenated, converted to HTML and rendered to PDF by WeasyPrint, which also writes the structure tags that screen readers use. Body text is set in Crimson Text and headings and figures in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in, in the house style of the open space book series.
