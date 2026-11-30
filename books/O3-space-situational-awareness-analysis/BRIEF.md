# Textbook brief: *Space Situational Awareness Analysis*

A graduate textbook (MEng/MASc, first-year graduate course in space systems or space
operations) on analysing the health and risk of the orbital environment, critical space
infrastructure and space assets from public data, built on the Orrery tool in this repository
(/home/claude/orrery-gh). Author: Franz Newland. Format: LaTeX book (book/main.tex). This is a
full first draft: complete chapters, not outlines.

## Reader and voice
- Reader: a graduate engineer who knows undergraduate orbital mechanics (two-body problem,
  orbital elements), linear algebra, probability and some statistics, and can read Python.
  Assume less in Chapter 2 (a brisk refresher with the perturbations analysts need).
- Voice: clear, direct, British/Canadian spelling (analyse, manoeuvre, colour, programme for
  space programmes, metre). Present tense. No hype. Define every symbol on first use.
  Short paragraphs. Each chapter teaches a method, derives it, shows it on real data with
  Orrery, then is honest about what the data and the model cannot say.
- Every chapter follows this structure:
  1. `\chapter{...}\label{ch:NN}` then a one-paragraph opening that says why it matters.
  2. `\begin{outcomes}` 4-6 measurable learning outcomes (verbs: derive, compute, explain,
     critique, interpret).
  3. Sections that build the theory with derivations (`derivation` boxes for the longer ones),
     numbered equations with `\label{eq:NN-name}`, and `workedexample` boxes with numbers.
  4. At least one `orrerybox` showing how Orrery implements it: module names in
     `\orrery{...}`, short `lstlisting` excerpts (<= 25 lines, real code from the repo, cite
     the file), and the result on real data.
  5. At least two `holebox`es: concrete holes in the data or the model (what is missing,
     which way it biases the result, how big, what would fix it). The critical review in
     docs/build/fixes_brief.md and ARCHITECTURE_V2.md section 9 list many; the method cards in
     docs/methods/ list caveats.
  6. A short summary section.
  7. `\begin{exercises}` 8-12 exercises: mix of derivations, calculations with stated
     numbers, short coding tasks using Orrery (name the module/command), and critique
     questions. Mark harder ones with `($\star$)`.
  8. `\begin{furtherreading}` a short annotated paragraph.
- Length: 15-25 pages per chapter (roughly 6,000-9,000 words plus equations and figures).
  Preface and appendices shorter.

## Notation and LaTeX rules
- Use only the macros in book/notation.tex (e.g. `\Rearth`, `\GM`, `\Ften`, `\Ap`, `\Bstar`,
  `\BC`, `\Pc`, `\HBR`, `\vrel`, `\Ec`, `\Ac`, `\Tcrash`, `\vect{}`, `\mat{}`, `\E`, `\Var`,
  `\dd`, `\mean{}`, `\orrery{}`). Need a new macro? Define it locally at the top of your
  chapter with `\providecommand` and list it in your report so the lead can move it to
  notation.tex. Never edit preamble.tex, notation.tex or main.tex.
- Units with siunitx (`\SI{550}{km}`, `\si{\metre\squared}`); vectors bold; matrices upright
  bold. Labels prefixed by chapter: `eq:06-pip`, `fig:06-latitude`, `sec:06-pc`, `tab:...`.
  Cross-reference other chapters with `\cref{ch:05}` (labels ch:00..ch:16, ch:A, ch:B).
- Figures: generate them with a Python script per figure in
  book/figures/scripts/chNN_<name>.py writing a PDF to book/figures/generated/chNN_<name>.pdf
  (matplotlib, vector, 6.5 in wide max, readable at print size, colour-blind safe, never
  colour alone; title in the caption, not the plot). Scripts must run from the book folder
  with `python figures/scripts/chNN_<name>.py` and be deterministic. TikZ is fine for
  diagrams.
- Data for figures: analytic results; Orrery's demo database (build your own:
  `rm -f /tmp/bookX.db && ORRERY_DB_URL=sqlite:////tmp/bookX.db orrery init-db && orrery demo-data && orrery analyze`);
  or the author's live snapshot of 13 November 2026 at /tmp/snap/live.db (real catalogue:
  COPY it to your own /tmp path before use, because Orrery writes caches; use aggregates only,
  never re-publish raw Space-Track element sets; label figures "Orrery live snapshot,
  13 Nov 2026" or "Orrery demo data (synthetic)").
- Bibliography: natbib author-year (`\citet`, `\citep`). Put your entries in
  book/refs/book.bib (merged; it was split per chapter while drafting). Key style: `kessler1981derivation`,
  `vallado2013fundamentals`. CITATIONS MUST BE REAL: verify each one you add (web search the
  title/authors/venue/year); include DOI or URL only when you have verified it; never invent
  a DOI, page range or URL; if a detail is uncertain, leave the field out. Prefer primary
  sources (papers, agency reports, standards) and standard texts (Vallado; Montenbruck &
  Gill; Klinkrad; Curtis; Kessler; Johnson et al. NASA SBM; Foster & Estes; Alfano; Chan;
  Hoots & Roehrich / Vallado et al. "Revisiting Spacetrack Report #3"; Picone et al.
  NRLMSISE-00; King-Hele; Liou & Johnson; Letizia et al.; Rossi et al.; McKnight et al.;
  Thiele et al. 2025; ESA Space Environment Reports; NASA ODPO Orbital Debris Quarterly News;
  NASA-STD-8719.14; IADC guidelines; OECD/JRC Handbook on composite indicators 2008; INFORM;
  Sen 1968; Mann 1945; Kendall; Killick et al. 2012 PELT; Adams & MacKay 2007; Shapley 1953;
  Byers et al. 2022; Wright, Boley & Byers 2025; Schulz et al. 2025; Ferreira et al. 2024;
  Ryan et al. 2022). Duplicate keys across chapter .bib files are fine if identical.
- Compile check: from book/, `make` (XeLaTeX; `make print` builds main-print.pdf with 0.125 in bleed). Page design: 6.14 x 9.21 in, Crimson Text 10.2/19.85 ragged right, Montserrat headings, after "Because we need you!" (2025). Text width is 4.4 in: keep tables and diagrams within it, and draw figures at ~6.3 in with 10.5-11 pt fonts.
  must succeed with your chapters in (others may still be placeholders). Fix every error in
  your files; overfull boxes > 10pt in your chapters too. If another chapter breaks the build,
  compile with your chapter alone by copying main.tex to /tmp/main_<you>.tex with only your
  \input lines (keep preamble) and report the breakage.

## Chapter plan (what each chapter must cover)

Part I Foundations
- 00 Preface: who it is for, how to use it with Orrery, course plans (12-week graduate course;
  short course), prerequisites, conventions, acknowledgements placeholder.
- 01 Introduction: SSA/SDA and space traffic; analysis as distinct from tracking; the
  health-and-risk framing in three tiers (environment; critical infrastructure; assets);
  public data as a constraint and an opportunity; what "risk" means (hazard, exposure,
  vulnerability, coping; INFORM); a tour of Orrery; how the book is organised.
- 02 Orbits for the analyst: two-body motion; elements; mean vs osculating; perturbations
  (J2 secular rates, sun-synchronous condition, drag, SRP, third body) with orders of
  magnitude; regimes (LEO/MEO/GEO/HEO) and their populations; GP elements, TLE/OMM formats,
  6-digit catalogue numbers (2026) and why OMM; SGP4/SDP4 and their accuracy; frames
  (TEME, ITRF, GCRF); time systems.
- 03 Data sources and their holes: catalogues (Space-Track, CelesTrak SATCAT/GP/SupGP, GCAT,
  ESA DISCOS, Launch Library), observation sources (radar, optical, SatNOGS), space weather
  (GFZ Kp/Ap/Hpo, NOAA SWPC, NASA DONKI), GNSS status (IGS broadcast, NAVCEN, GSC), incident
  records (McDowell, SWF ASAT), population grids; completeness (10 cm LEO, ~1 m GEO),
  latency, survivorship, status-code staleness, naming, licences (CC BY, CC BY-NC, Space-Track
  user agreement aggregates), provenance and demo/live separation; how Orrery ingests
  politely (rate limits, halting, cursors).
- 04 Orbit determination and uncertainty: batch least squares, covariance, process noise;
  GP error growth (radial/along/cross), empirical error models and their calibration
  against SupGP (Orrery's calibrate-errors); angles-only optical OD and light curves from
  Orrery's ground chain; manoeuvre detection from element histories (robust z-scores);
  what covariance realism means for everything downstream.

Part II The orbital environment
- 05 Population modelling: residence fractions from Kepler's equation; spatial density in
  shells; latitude crowding (Kessler 1981 density 2/(pi sqrt(sin^2 i - sin^2 phi)) and its
  derivation); flux; inclination families; how shell averaging biases rates (the ratio
  table: 53x53 0.79, SSO x 82.5 deg ~2.6); catalogue reconstruction back in time
  (survivors, coverage corrections).
- 06 Collision probability and rates: particle in a box; cross-sections and bus tables;
  catastrophic criterion (40 J/g); the CRASH clock (Thiele et al.); conjunction screening
  (Hoots filters); Pc (Foster/Chan 2-D short encounter, Alfano maximum Pc), dilution, the
  hard-body radius conventions; SOCRATES max Pc; counting high-Pc events honestly.
- 07 Collision avoidance and controllability: who can move (evidence from names,
  regimes, manoeuvre detection, holding station; expiry); operator thresholds (1e-4, Starlink
  3e-7) and residual risk; why measuring avoidance from public-orbit Pc fails (dilution);
  the effect on rates and attribution; the CRASH clock as a no-avoidance stress measure.
- 08 Fragmentation and debris evolution: NASA standard breakup model (explosions and
  collisions; catastrophic vs non-catastrophic; size, A/m, delta-v distributions); breakup
  detection; source-sink shell models (species S, Su, D, N), drag residence, Monte Carlo,
  scenarios vs predictions, calibration and hindcasts; Kessler critical density and runaway.

- 09 Drag, space weather and orbital decay: thermosphere density models (CIRA-72, NRLMSISE-00,
  JB2008) and solar/geomagnetic drivers (F10.7, Ap, Kp, Hpo); King-Hele decay; B* and why it
  double-counts solar activity; fitting ballistic coefficients from observed decay; lifetime
  forecasts and their bands; storms and the Drag Stress Index; Gannon storm 2024 and
  Starlink Feb 2022 as cases; disposal rules (25-year, 5-year) and compliance.
- 10 Re-entry, ground and atmospheric risk: re-entry prediction windows and ensembles;
  ground tracks; casualty expectation (NASA-STD-8719.14 casualty area, latitude weighting,
  population grids), demise classes and the designed-for-demise dispute, controlled
  re-entries; aviation exposure; atmospheric loading (ablation, alumina, black carbon) and
  the uncertainty in each factor.

Part III Infrastructure and assets
- 11 Critical space infrastructure: what makes a system critical; required numbers and
  availability (GNSS service standards), service-status data, Weibull survival with
  right-censoring (retirements censored), replenishment forecasts, dependency graphs, single
  points of failure, stress tests, concentration (HHI) of launchers and ground segments.
- 12 Assets, attribution and concentration: country/sector/operator/constellation groups;
  risk faced vs risk caused; mission loss including 1-10 cm debris; Shapley attribution of
  pairwise rates; HHI, equivalent actors, Pareto; PCA and Ward archetypes; league tables
  with rank intervals.

Part IV Indicators, change and the future
- 13 Composite indicators and uncertainty: goalposts (linear/log), INFORM-style
  aggregation (arithmetic within dimensions, geometric across, min-override at Severe),
  bands and words, Monte Carlo sensitivity, structural model uncertainty and what cancels in
  ratios to a reference year; communicating scores honestly.
- 14 Change, trends and incidents: Theil-Sen and Mann-Kendall; change points (PELT, BOCPD);
  waterfalls and LMDI; the Orrery Severity Index; incident rates (negative binomial),
  F-N curves, recurrence; detectors (fragmentation, collisions) and their false-positive
  traps (partial ingests).
- 15 Forecasting and critical boundaries: damped trends and fans; scenarios vs
  predictions; Poisson expectations over a year; boundary-crossing analysis (crossing-year
  distributions from Monte Carlo members) for the boundaries in orrery/data/boundaries.json
  (being built now; read docs/build/replay_forecast_brief.md and the code under
  orrery/risk/forecast/ when it lands); replaying 65 years (orrery/risk/replay/).
- 16 Holes, honesty and practice: a catalogue of the holes (what public data cannot see),
  validation (hindcasts, cross-checks against ESA/NASA figures quoted with citation),
  communicating risk to decision makers, licensing and ethics of public SSA, open research
  problems.
- A Notation: every symbol in notation.tex and the chapters, with units.
- B Orrery reference: installing, running on real data (scripts/live.sh), the data model,
  the assessment contract, the API, building the snapshot report, extending it with a new
  indicator (worked example).

## Writers and ownership
| Writer | Chapters (files in book/chapters, refs, figure scripts chNN_*) |
|---|---|
| W1 | 00, 01, 02, 03, 04 |
| W2 | 05, 06, 07, 08 |
| W3 | 09, 10, 11, 12 |
| W4 | 13, 14, 15, 16, A, B |
Edit only your chapter files, book/refs/book.bib and your figure scripts/outputs.
