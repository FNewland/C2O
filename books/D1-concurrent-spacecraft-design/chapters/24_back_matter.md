# About this book

*Concurrent Spacecraft Design* is an open textbook on the design of small spacecraft by the concurrent-engineering method. It takes a mission from a stated need, through requirements, orbit selection, architecture and subsystem sizing, to verification, cost, design review, the ground segment and operations, with two running CubeSat examples, a 3U Earth-observation spacecraft (EOSat-3U) and a 1U magnetometer demonstrator (UniSat-1), carried through every chapter. Part IV briefs each engineering position at a concurrent-design table; Part V derives the equations from first principles.

It is written for final-year undergraduates, graduate students and early-career engineers with an engineering background but no prior spacecraft design experience, and for practising engineers who want a compact, standards-referenced account of how the pieces of a mission constrain one another. Each chapter has learning objectives, a summary, problems and references; the problems need no software beyond a calculator or spreadsheet.

**Reproducible figures.** Every plotted figure in this book is generated procedurally by a short script kept alongside the book's sources, from a reproducible numerical input. There are no hand-drawn plots: a figure can be regenerated when the underlying numbers change, and a reader who wants to see how a curve was computed can read the script that drew it. Schematic diagrams are drawn as vector graphics in the sources.

**Tool-computed examples.** Every numerical worked example (the EOSat-3U and UniSat-1 budgets, the orbit timings, the link closures, the thermal cases, the cost roll-ups) was computed with the open-source SpaceCDF tool described in Appendix A, from mission descriptors published with it, and then checked by hand against the equations in the text and derived in Part V. Where the editors of this edition found an arithmetic slip in an earlier version, the corrected value is used consistently in every chapter that quotes it, and the derivation in Part V shows the corrected working. Readers who want to reproduce an example can run the published descriptor; readers who want to challenge one can follow the derivation.

**Standards.** ECSS standards, NASA handbooks and the SMAD texts are cited at the point of use. Textbooks that are not open access, the SMAD texts among them, are listed as further reading only: wherever an open or public-domain source exists for a fact, number or equation, that source is the one cited. Where a standard's wording and common practice differ, as they do for the verification methods of Chapter 14, the book says which is which.

**Corrections, contributions and future editions.** This edition has one human author, Franz Newland. The book is open: corrections, improved problems, new figures, new examples and translations are welcome through the repository given in Appendix A, and colleagues who would like to collaborate on future editions (as reviewers, chapter contributors or co-authors) are invited to get in touch there. Every contribution will be acknowledged by name in the edition that includes it, with a description of what each person did. The role of generative AI in preparing this edition is described separately in the Acknowledgement of generative AI.

---

# Licence

*Concurrent Spacecraft Design: An Open Textbook*, Franz Newland et al., is licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

**Attribution.** When reusing or adapting this work, please attribute it as:

> *Concurrent Spacecraft Design: An Open Textbook*, Franz Newland et al., CC BY 4.0.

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

**Third-party material.** Standards, handbooks and papers quoted or summarised in this book remain the property of their publishers and are cited at the point of use. Tables that reproduce US government works (NASA and GSFC standards and handbooks, the NASA TRL definitions) and the CubeSat Design Specification, which Cal Poly classifies as public domain, are marked as such at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source. Vendor products named in worked examples are representative examples; naming them does not endorse them, and their trademarks belong to their owners. The AIA logo of Peters (2023) shown on the credits page and referred to in the acknowledgement below is published under its own CC BY-NC-SA 4.0 terms, which govern its reuse separately from the CC BY 4.0 licence of this book.

---

# Acknowledgement of generative AI

This book was written by Franz Newland with the assistance of generative AI, specifically Anthropic’s Claude models, used through Claude and Claude Code. The AI is a tool. It holds no authorship or copyright, it is not listed as a contributor in the book or in its ISBN records, and the author directed its work, checked its output and is responsible for every claim, number, figure and citation in the book.

**What the AI did.** In preparing the first edition it was used to: convert the author's earlier course material into textbook prose and restructure it into chapters; draft problems, summaries and worked-example text; write the scripts that generate the figures and the cover, and the software that typesets the book; translate the English text into the French edition; and, in a review in November 2026, check every reference and web link, search for text copied from published sources, move citations to public-domain and open sources, recompute the engineering budgets after re-selecting equipment against current datasheets, and check the figures for errors. That review found and removed citations that did not exist and quotations that could not be traced. Such errors are a known failure of generative AI and the reason every reference in this edition was checked against its source. The numerical examples were computed with the SpaceCDF tool (Appendix A) and with published calculation scripts, and checked against the equations of Part V.

**What the author did.** The mission concepts, the selection of what to include and omit, the editorial framing, the engineering rulings recorded during the review, and the final decision on every change are the author's.

Attribution follows the transparent-use-of-AI labels of Peters (2023). The label that applies to this book is **AIA (artificial intelligence aided)**: the book was written by its human author with the help of AI tools, which he directed and whose output he checked, and it is neither AIG (artificial intelligence generated) content nor NAI (no artificial intelligence) work. The AIA logo is reproduced on the credits page with the attribution "Logos for transparent use of artificial intelligence © 2023 by Martine Peters is licensed under CC BY-NC-SA 4.0" (Peters, M., *Logos for Transparent Use of Artificial Intelligence*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/](https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/)). The AIA logo is used under its own licence terms, which differ from the licence of this book (see the Licence page above).

Readers who adapt this book are encouraged to keep the same practice: say where generative AI was used and how. There is no expectation to use AI, but any use should be declared.

---

# Colophon

The book is written in Markdown, one file per chapter, with mathematics in LaTeX notation; the plotted figures are generated by matplotlib scripts kept with the sources, and the schematic diagrams are inline SVG. The chapters are concatenated in order, converted to HTML, and rendered to PDF by WeasyPrint. Body text is set in Crimson Text and headings, figures and diagrams in Montserrat, both under the SIL Open Font License and bundled with the sources; the page is 6.14 × 9.21 in, in the house style of *Because we need you: Learning advocacy for educational change* (2025). The cover is generated by a script kept with the sources, from a day of computed sun-synchronous ground tracks over Natural Earth coastlines (public domain).
