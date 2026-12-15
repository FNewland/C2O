# Drafting brief for new volumes of the open space book series

For everyone (people or agents) drafting a new volume. Read all of it before starting.
Author and editor: Franz Newland (uOttawa). Licence of every volume: CC BY 4.0.
The series plan is `books/README.md` and the project doc "Proposed full suite of volumes".

## 1. What a volume is

An open textbook for final-year undergraduates, graduate students and early-career engineers
who know basic spacecraft design (volume D1, *Concurrent Spacecraft Design*) and want to
**do** the work of one discipline: design it, analyse it, build it, test it, and hand it to
operations (volume O1, *Spacecraft Mission Operations*). Each volume stands on its own and
refers to other volumes by number and title only ("see S2, *Spacecraft Thermal Control*").

Depth: a complete working textbook, not a survey. Each chapter teaches the method, derives
the equations a practising engineer uses, works at least one numerical example on EOSAT-1,
shows how the result is verified (analysis, test, inspection, review), and ends with
problems. Target 9–16 chapters plus appendices, roughly 70 000–120 000 words.

## 2. The flight example: EOSAT-1

Every volume uses **EOSAT-1**, the 6U Earth-observation CubeSat (513 km SSO, 97.39°,
ocean-colour imager, 12.0 kg dry / 12.378 kg wet; see
`EOSAT1_SERIES_BASELINE.md` for the value in force) flown on the open simulator in `sim/`.

- Authoritative values: `sim/configs/eosat1/` (subsystems/*.yaml, orbit.yaml, mission.yaml,
  geometry.yaml, telemetry, procedures), the subsystem manuals in
  `sim/configs/eosat1/manual/`, and O1's `books/O1-spacecraft-mission-operations/NUMBER_LOG.md`
  and `numbers.json`. Use these values; never contradict them.
- When the volume needs a value EOSAT-1 does not define (a structural frequency, a cell
  efficiency, a part's TID rating), define it once in the volume's `EOSAT1_EXTENSIONS.md`
  with the reasoning and source, keep it consistent with the configs, and mark it
  `[EXTENSION]` where first used. The editor reconciles extensions across volumes, so keep
  them few and well argued.
- Use real, openly documented CubeSat hardware (datasheets that are publicly downloadable)
  where a part must be named, and say which.
- Print no vendor pin tables and no vendor command sets. Name the part, the document and its
  revision instead. The GenCube neutral profile pins and the common pins of ISO 17981 may be
  printed, and LibreCube and OreSat may be named as open examples.
- Include no vendor-restricted data and no export-controlled technical data.
- A second, buildable example built with GenCube is planned; EOSAT-1 stays the teaching example.

## 3. Sources: open first, every reference checked

- Prefer sources a student can read free: ECSS standards (free after registration at
  ecss.nl, cite as open), CCSDS Blue/Magenta/Green books, NASA Technical Reports Server
  (ntrs.nasa.gov), NASA standards (standards.nasa.gov, e.g. GSFC-STD-7000 GEVS,
  NASA-STD-5001/5002, NASA-HDBK-4002), ESA ECSS handbooks, NASA SmallSat State of the Art
  report, open course notes (MIT OCW), arXiv, open-access journals and conference papers
  (DigitalCommons@USU SmallSat papers), government sites (ISED, CSA, Global Affairs,
  UNOOSA, ITU free downloads), open-source software documentation.
- Closed sources (paywalled books, ISA standards, Wertz/Larson) may appear as **further
  reading only**; no content, table or figure is drawn from them.
- Every reference must be looked up with WebSearch/WebFetch and confirmed to exist with the
  stated title, authors, year and identifier. Record each in `SOURCES.md` with: full
  citation, URL, open/closed, date checked, what it supports. Invented or unverifiable
  references are the worst failure in this series; if you cannot find it, do not cite it.
- Paraphrase. Quotes under 15 words, at most one per source. Do not reproduce tables or
  figures from copyrighted sources; redraw from first principles or from open data and cite.

## 4. Check everything analytically

- Every number in the text that is computed (a margin, a frequency, a link margin, a
  temperature, a reliability) is computed by a script in the volume's `analysis/` folder,
  run, and its output recorded in `NUMBERS.md` (value, unit, script, inputs, date). The text
  and the script must agree; a reviewer will rerun the scripts.
- Each derivation is checked by at least one independent route: a limiting case, a
  dimensional check, a second method (closed form vs numerical), or a published benchmark.
  Record the check next to the number in `NUMBERS.md`.
- Label inputs as calculated, estimated (with basis) or assumed (`[ASSUMPTION: …]` in
  `NUMBERS.md`, plain words in the text).
- Worked examples state inputs, method, result with units, and the sanity check.

## 5. Use the skills

Load, with the Skill tool, `anthropic-skills:systems-engineering` (SE lifecycle, ECSS/NASA/ISO
15288, V&V, risk, trade studies, diagrams), `anthropic-skills:aerospace-phd-space-uk`
(research methods, MBSE, frontier topics, academic writing) and
`anthropic-skills:aerospace-finalyear-space-uk` (discipline content: structures,
propulsion, thermal, GNC, comms, environment, analytical checks). The systems-engineering
skill's reference files are on disk at `/home/claude/se-skill/references/` (lifecycle/,
methods/, standards/, reviews/, frameworks/); read the ones that apply (for example
methods/verification-validation.md for V1, methods/specialty-engineering.md for D4,
standards/ecss-se.md and standards/nasa-se.md for D2). The aerospace skills' references are
under `/root/.claude/skills/synced/*/aerospace-*/references/`. The skills are guidance;
paraphrase them, never quote them, and verify any factual claim against a primary source.

## 6. House style (from the author's writing rules)

- No reversal frames ("X is not A — it is B", "not A but B", "A, not B" for emphasis).
- No label-colon reveals ("The lesson: …", "Key insight: …") and no "Think about it." asides.
- No announced counts ("Three rules keep…") unless a numbered list follows and the number helps.
- No summary closers at paragraph ends ("That is why …", "This is why …").
- No aphorisms or slogan sentences; never reuse a line in two places.
- Em dashes rarely: about one per 1 000 words. Never two dash pairs in one sentence.
- Avoid: crucial, vital, pivotal, robust (outside its technical sense), seamless, leverage,
  landscape, realm, foster, underscore, holistic, nuanced, myriad, paramount, genuinely,
  truly, quietly, silently (unless literal).
- Vary rhythm; no strings of short punchy fragments or triplets for cadence.
- Concrete statements with numbers, sources and the mechanism over evaluative adjectives.
- UK spelling (as D1 and O1: "organise", "colour", "modelling"), SI units, ECSS terminology
  with NASA equivalents given once.
- Headings: `# Chapter N — Title` per chapter file, `## N.M Section`, `### N.M.K Subsection`.
- Figures: `![Figure N.M](figures/out/fig_<vol>_<ch>_<n>_<slug>.png)` followed by a caption
  paragraph `**Figure N.M** — caption.` Tables: caption paragraph `**Table N.M** — caption.`
  directly before the Markdown table. Source lines: `*[Source: …]*` after the paragraph,
  table or figure they support.
- Equations in LaTeX: `$…$` inline, `$$…$$` display, one equation per display, matplotlib
  mathtext-compatible where possible (no `\text{}`; use `\mathrm{}`).

## 7. Folder layout of a volume

```
books/<ID>-<slug>/
  PLAN.md               chapter plan: outcomes, sections, worked examples, figures, tools, sources per chapter
  SOURCES.md            every reference, verified (section 3)
  NUMBERS.md            every computed or assumed number (section 4)
  EOSAT1_EXTENSIONS.md  values the volume adds to EOSAT-1 (section 2)
  TOOLS.md              what the volume needs from C2O tools; which exist, which to build
  CHANGES.md            dated log of drafting passes
  chapters/00_front_matter.md, 01_….md … NN_….md, 9N_appendix_….md, 99_back_matter.md
  analysis/             Python scripts producing every computed number (stdlib + numpy/scipy/matplotlib)
  figures/scripts/      one script per figure; figures/out/ for the PNG/SVG they write
```

Front matter: title page text, the legal notice (below), preface (who it is for, how to read
it, what EOSAT-1 is, how it connects to D1/O1 and the other volumes), and "Using this book
with the C2O tools".

**Legal notice (required).** Every volume carries the series legal notice in its front matter,
directly after the title page text and before the preface, under its own first-level heading
`# Notice` (the draft build drops everything above the first heading after the title, so the
notice needs its own). The text is the same in every volume and is kept between the two HTML
comment markers, each on its own line, so that a script can replace it; do not reword it in a
volume. An English edition prints the English paragraph without the "EN:" label and the
quotation marks; a French edition prints the French paragraph the same way. A chapter section that states law,
licensing, spectrum or export rules may point to the notice in one sentence. The French text
goes in the French edition in the same place; a volume with no French edition carries the
English paragraph only. The author approved this wording on 15 December 2026:

<!-- legal-notice:v1 -->
EN: "Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned."

FR: « Avis. Ce document est fourni à des fins de formation. Ses énoncés sur le droit, les licences, le spectre, le contrôle des exportations et les autres questions réglementaires présentent la compréhension de l'auteur à la date de rédaction. Ils ne constituent pas un avis juridique, leur exactitude et leur actualité ne sont pas garanties, et aucun service juridique ou de contrôle des exportations ne les a examinés. Avant d'agir sur la base de l'un d'eux, lisez le texte en vigueur de la loi ou de la procédure et vérifiez auprès de l'autorité compétente. »
<!-- /legal-notice:v1 -->

Back matter: About This Book, Licence, Acknowledgement of Generative AI, Colophon, modelled
on O1's `chapters/99_back_matter.md` (adapt, do not copy facts that differ).

## 8. Tools in C2O

Engineering tools that support design, development and AIT go in `C2O/tools/<tool>/` as small
open-source Python packages under the MIT licence (`tools/LICENSE`, as `design/`), each with a README, a CLI, input files in YAML, and tests that
reproduce published benchmark cases. A volume's chapters use the tool for worked examples and
problems, and the tool's validation cases appear in an appendix. The tool map is
`tools/TOOL_MAP.md`; do not create a tool another volume owns without checking it.

## 9. Working rules for agents

- Write only inside your volume folder (and your assigned `tools/<tool>/` if any). Never edit
  other volumes, `sim/`, `books/kit/` or the series register. Never run git commit or push.
- Work in files, chapter by chapter, so a stopped run leaves usable output. Update CHANGES.md
  at the end of each pass.
- English only for now; French follows after the author's review. The target is a French
  mirror of every volume under `<volume>/fr/chapters/` with the same file names, as D1 has.
  Where a French copy of a file already exists, make every change in both.
- If the plan and a chapter disagree, the chapter wins and you update the plan.
