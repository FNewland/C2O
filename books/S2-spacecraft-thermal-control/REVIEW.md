# S2 — independent review and integration log

Volume: *Spacecraft Thermal Control: Design, Analysis and Test*. Review pass of 2026-12-03 by an independent
reviewer (Claude), who did not draft any chapter. Only files inside `books/S2-spacecraft-thermal-control/` were
edited; nothing in `sim/`, `tools/`, `books/kit/` or another volume was touched; nothing was committed.
Reviewer's working scripts for the scans are described below; the one kept in the volume is
`analysis/review_independent_checks.py` (→ `review_independent_checks.json`).

## 1. Scripts rerun from a clean shell

Every script was run with `env -i PATH=/usr/bin:/bin HOME=…` from `/tmp`, so no inherited environment or working
directory could help it.

| Set | Scripts | Pass | Fail |
|---|---|---|---|
| `analysis/` | 46 (00_baseline_check, appB, appD, ch01–ch15) | 46 | 0 |
| `figures/scripts/` | 51 | 51 | 0 |

- Every analysis JSON reproduced byte for byte against the committed copy, except the wall-clock `runtime_s` field
  of `ch11_monte_carlo.json` (the Monte Carlo is seeded) and one value of `ch08_imager_radiator.json` that moved in
  the 16th significant digit after the solver fix below. All 51 PNGs were regenerated; every one referenced in the
  text exists, and every PNG in `figures/out/` is referenced.
- **Writes outside the volume.** No script writes a result file outside the volume (all outputs go to
  `analysis/` or `figures/out/`). However, 37 scripts import code from `tools/c2o_core` or load
  `sim/…/thermal_network.py` by file path, which makes Python write `__pycache__` byte-code into `tools/` and `sim/`.
  Fixed by setting `sys.dont_write_bytecode = True` before the import in each of them (34 by path insertion, 3 by
  `importlib` file loading: `ch06_network.py`, `ch09_harness.py`, `ch14_simarticle.py`). All modified scripts rerun:
  pass, outputs unchanged.
- **Solver warning.** `ch08_imager_radiator.py` printed SciPy's "iteration is not making good progress" from
  `fsolve(…, xtol=1e-12)` in the island steady state. The tolerance was below round-off; changed to `xtol=1e-10`
  with an explicit residual check (raise if > 1e-6 W). All 727 JSON values unchanged to 1e-6.

## 2. Numbers

**Scripted checks.**

1. *NUMBERS → JSON.* All 1 293 decimal values in the Value/Result columns of `analysis/NUMBERS_ch01…15.md` were
   matched against the JSON written by the scripts that each log names (rounded to the digits shown, allowing
   K/°C and %/fraction forms). 1 285 match. The 8 unmatched are inputs or derived arithmetic, each checked by hand:
   393.6 K (plate at α/ε = 1, $(1361/σ)^{1/4}$ = 393.61 K), 95.9 mm (a board dimension), 34.9/33.3 min (harness
   eclipse, consistent with H1), 41.55 / 4.25 W, 939.2 J/K and 143.0 h (sums of stated inputs), 77.9 % (quoted from
   O1's NUMBER_LOG). No mismatch.
2. *Chapter text → JSON/NUMBERS/configuration.* Every distinct decimal number in Chapters 1–15 (2 285 distinct
   values, including the 231 numeric tokens of the chapter summaries) was matched against that chapter's own script
   outputs, its NUMBERS log and the EOSAT-1 configuration. 21 were not found there; each was read in context: all
   are physical constants or published coefficients (TM-2001-211221 polynomial, IAU solar radius, Wien constant
   2897.77), problem inputs (0.9856°/day, 0.04/99.96 percentiles), simple arithmetic shown in the text (0.2795 =
   0.85 × 0.17 + 0.15 × 0.90; 0.989 = 0.889 + 0.1; 65.67 = 2/0.03 − 1; 22.26°/157.74° = 90° ∓ β*), or values whose
   script is another chapter's (52.1 % from `ch09_heater_duty`, 0.5086/0.5088 from `ch02` problems). No mismatch
   between text and script was found, so no text number was changed.
3. *Problem answers spot-checked by hand* (1.7, 1.8, 2.1, 5.1, 5.5, 5.6, 13.2, 13.7, WE 8.1a heat-pipe capillary
   limit): all agree.

**Independent recomputations** (`analysis/review_independent_checks.py`, different routes from the authors'):

| # | Result in the book | Author's route | Reviewer's route | Reviewer's value | Agreement |
|---|---|---|---|---|---|
| 1 | Eclipse fraction 0.367 / 0.354 (β −20.8 / −31.2°), 0.376 at β = 0 | closed form (D1 eq. V.5) | 400 000-point sampling of the orbit against the shadow cylinder | 0.3672 / 0.3540 / 0.3763 | to 4 digits |
| 2 | Earth VF nadir 0.8565 | closed form | Monte Carlo, 2 × 10⁶ cosine-weighted rays to the sphere | 0.8570 (σ ≈ 0.0002) | 2.5σ, < 0.1 % |
| 3 | Earth VF side 0.2647 | closed form | same Monte Carlo | 0.2650 | to 0.1 % |
| 4 | Orientation-average VF 0.3106 | closed form | ½(1 − √(1 − (R/r)²)) and Monte Carlo over 3 000 random orientations | 0.3106 / 0.315 ± 0.005 | exact / 1σ |
| 5 | Ideal MLI ε* = 7.25 × 10⁻⁴ (N 20, ε 0.03) | series-gap formula | linear system for the 22 radiosity potentials | 7.2516 × 10⁻⁴ | exact |
| 6 | Single node +23.7 / +7.1 / −11.2 °C | algebraic $T_{eq}$ | ODE integrated to steady state | +23.69 / +7.05 / −11.19 | exact |
| 7 | OBC τ 481 s, authority 6.1 K; battery authority 26.7 K | `ch06_network.Model` | direct from `tcs.yaml` numbers | 481.5 s, 6.11 K, 26.67 K | exact |
| 8 | Two-node explicit limit 276 s | eigenvalues | bisection on explicit-Euler growth | 276.4 vs 276.6 s | to 0.1 % |
| 9 | Perpendicular unit squares F = 0.20004 | Howell closed form | Monte Carlo of the double-area integral, 4 × 10⁶ pairs | 0.1985 ± 0.0009 | 1.7σ (edge singularity inflates variance) |
| 10 | ±X α/ε 0.710/0.869; −Z 0.2795/0.914 | area weighting | same, by hand | identical | exact |
| 11 | Stuck-heater rates 0.89 / 0.76 / 14.4 K/min | `ch15_limits_audit` | P/C | 0.889 / 0.762 / 14.4 | exact |
| 12 | Solar flux 1407.6 / 1316.7 W/m² | `ch02` | 1361/r² at 0.98329 / 1.01671 au | 1407.65 / 1316.63 | to 0.1 W/m² |
| 13 | Cooler Carnot COP 9.56 | `00_baseline_check` H6 | T_c/ΔT at −15 °C, 27 K lift | 9.561 | exact |

Also checked by hand: Chapter 13 Problem 13.2 (τ = 1.96 h, t* = 6.35 h from a linearised one-node chamber model) and
WE 8.1a (KA_w = 8.53 × 10⁻¹⁴ m⁴, 105 Pa, 155 W, 17.5 mm, 2.5°). Mismatches fixed: none needed.

## 3. Consistency

- **EOSAT-1 values against `sim/configs/eosat1/` and the series baseline.** Heater powers and setpoints (8 W +5/+10 °C;
  4 W −10/−5 °C; 12 W 190/230 °C), node capacitances (body 9013 J/K, all nodes 10 939 J/K, battery 540, prop 1830,
  thruster 50), conductors, couplings and coatings, β range (−31.2 to −20.8° everywhere it is quoted), eclipse
  33–35 min, 12.0 kg dry / 12.40 kg wet, 513 km, 97.39°, the 11.23 kg vs 12.0 kg mass-accounting finding and the
  two series findings S2 owns (OBC red-high, imager survival) all agree with the configuration and the baseline.
  OBC limits quoted as yellow −10/+60, red −20/+70 °C, as in `mcs/limits.yaml`.
- **Cross-references.** Scripted check of every `Figure N.M`, `Table N.M` and `§N.M` reference: no dangling internal
  reference (the remaining hits are external: GEVS §2.6.x and Table 2.6-1, SOA-2022-TH §7.2.x, CDS §2.1.7, D1
  §9.4.7/§9.4.11, TP-1999-209263 §4.1.3, CR-134477 §4.1.6.2, OBC_THERMAL_ANALYSIS §8.x). Figures and tables are
  numbered without gaps and in order of first reference in every chapter; every figure's file name matches its
  number (`fig_S2_<ch>_<n>_…`); every figure is followed by a `**Figure N.M** — …` caption and every table caption
  precedes its table.
- **Structure made uniform.** Chapters 1–4 used "Learning objectives", 5–12 "Learning outcomes", 13–15 a bold run-in
  paragraph; Chapters 5–8 and 13–15 numbered their Summary and Problems sections and 13–15 used `## Answers`. All
  now use `## Learning outcomes`, `## Summary`, `## Problems` and `### Answers` (no internal reference pointed to
  the removed section numbers). Chapter titles of 9–12 changed from title case to the sentence case of the rest.
- Assumption IDs: extensions X1–X7 used consistently; X8 is proposed only (Chapter 7 / S2-DR-06) and not used as a
  baseline value.

## 4. Findings

Appendix F's register (S2-DR-01 … S2-DR-18) was applied throughout. Provisional numbers replaced in the chapters:
S2-DR-51 → 06, -52 → 02, -53 → 07, -91 → 08, -92 → 09, -93 → 12, -94 → 02 (duplicate of -52 merged), -95 → 11,
-96 → 01 (duplicate merged), -99 → 10 (Chapters 7–12). Chapters 13 and 15 already used final numbers and were
checked against the register entry by entry. All "(provisional)" / "(provisional number)" labels removed, and
Chapter 11's sentence calling its numbers provisional rewritten. Scripted check: every S2-DR ID in the text is in
the register and every register entry is cited in at least one chapter; the register's "Provisional IDs" column is
kept as the mapping for readers of earlier drafts.

## 5. Merges and plan

- `NUMBERS.md` ← `analysis/NUMBERS_ch01…15.md` (15 files, by chapter); `SOURCES.md` ← `SOURCES_ch01, 02, 05, 07, 10,
  13`; `EOSAT1_EXTENSIONS.md` ← `EXTENSIONS_ch02, 03, 04, 05, 07, 10, 12, 13`; `CHANGES.md` ← `CHANGES_ch01…15`.
  Each merged block is headed with its source file; the per-chapter files are left in place.
- `PLAN.md`: new section *Plan as written* (file list with word, figure and table counts; ## sections of every
  chapter as drafted; deviations: Appendix F added, script names `chNN_*.py`, tools not built, NREL data not
  downloaded, X8 proposed, mapping of open questions to findings); length line, Part V and App. D generator name
  corrected; App. F added to the appendix list. Drafted length 105 363 words including front and back matter.

## 6. Sources

- 61 distinct keys are cited in the chapters (scripted scan). All are in `SOURCES.md` (numbered entries or the merged
  per-chapter notes) with a check date. The scan's other hits are not citations (configuration labels, author
  names in running text such as "Smay, Hose and Spangler", which is SSC21-P2-06).
- **NREL-E490** was listed as checked although the Chapter 2 notes say nrel.gov was unreachable. Re-verified by
  WebFetch on 2026-12-03 (title and 1366.1 W/m² read from the page); entry annotated.
- **KOPP-2011** (marked "re-verify"): the publisher page refused the fetch again. It is not cited in any chapter;
  marked unverified and not to be cited. Nothing removed from the text.
- **PETERS-2023** (the AI-use labels in the back matter) was cited but missing from SOURCES.md. Verified by
  WebFetch of the UQO page (author, © 2023, CC BY-NC-SA 4.0) and added. Because the logo is CC BY-NC-SA, the
  back matter's Licence section now says it is excluded from the book's CC BY licence.
- No content was found drawn from the closed further-reading entry (Gilmore); the closed environment values the
  simulator uses are presented as finding S2-DR-03, not as a source.

## 7. House style

Scripted scan of all chapter files (outside headings, captions, tables and code/maths):

| Check | Hits | Fixed |
|---|---|---|
| Reversal frames ("not … but", "is not … it is") | 0 | — |
| ", not " contrast | 3 (Ch 9, 10, 12) | 3 rewritten |
| Label-colon reveals, "Think about it" | 0 | — |
| Announced counts | 17 | 11 rewritten (Ch 1 ×3, 2, 3 ×2, 4 ×2, 13, 14, 15); 6 kept because a numbered list or labelled paragraphs follow and the count helps, as the brief allows (Ch 1 findings lead, Ch 2 §2.5, Ch 10 §10.1, Ch 13 §13.3 and §13.4, Ch 15 §15.1) |
| Summary closers ("That is why", "This is what", "That is the reason", sentence-final "which is why") | 4 | 4 rewritten (Ch 7, 9, 10, back matter); mid-sentence causal "which is why" left where it carries the mechanism |
| Stock words | 0 | — |
| Em dashes | 0–1.06 per 1 000 words per chapter (front matter 5.4, all in the title and the Part labels) | none needed |
| US spelling | 0 (16 scanner hits were all "sizing") | — |

Also corrected in Chapter 7 (two places, §7.1.1 and the Figure 7.2 discussion): the ideal effective emittance
falls as 1/(N+1), not 1/N, matching the equation in §7.1.1. Figure and table caption format checked (§3).

## 8. Subject review

Read as an examiner: the ECSS-E-ST-31C temperature chain and its mapping to GEVS (Ch 1), eclipse and view-factor
derivations (Ch 2, 4, App. B), the N-shield MLI result and the CR-134477 correlation (Ch 7), the heat-pipe capillary
limit and worked example (Ch 8), the explicit-stability and stiffness analysis (Ch 6), heater authority and duty
(Ch 9), the margin table (Ch 11), chamber stabilisation (Ch 13). The derivations hold, worked examples state inputs,
method, result and a sanity check, and every chapter's problems have numerical answers (Ch 9–12 inline, the others
under `### Answers`). Technical corrections made: the 1/(N+1) statement above; the solver tolerance in Chapter 8's
script. Front matter (how to use, EOSAT-1, numbers and sources, conventions, using the C2O tools), appendices A–F
and back matter (About, Licence, AI statement, Colophon) exist and agree with the chapters (Appendix F's eighteen
findings, tools not yet built, scripts named as in the text).

## Summary of the review

- **Scripts rerun:** 97 of 97 pass (46 analysis, 51 figure); outputs reproducible; byte-code writes into `sim/` and
  `tools/` stopped; one solver warning removed.
- **Numbers checked:** 1 293 NUMBERS-log values against script JSON and 2 285 distinct text values (all summaries
  included) against JSON, logs and configuration; 0 mismatches; 13 independent recomputations, all agree.
- **Findings:** provisional IDs replaced by S2-DR-01…18 in all chapters; text and register agree.
- **Sources:** 61 cited keys present and checked; NREL-E490 re-verified; PETERS-2023 verified and added; KOPP-2011
  left unverified and uncited; nothing removed.
- **Style:** 18 sentences rewritten; headings and section structure made uniform.
- **Technical corrections:** two (Ch 7 statement; Ch 8 script tolerance) plus the CC BY-NC-SA note for the AIA logo.

## Open items for the author

1. Rule on the eighteen findings in Appendix F, in particular the two series findings S2 owns (S2-DR-01 OBC red-high,
   S2-DR-02 imager survival) and the battery heater set (S2-DR-06, -08, -09), and on the proposed extension X8.
2. Plan questions Q5 (margin convention, D1 alignment), Q6 (tool ownership) and Q8 (real TVAC data) remain open;
   D1 §9.4.7's MLI value (0.002 against 7.25 × 10⁻⁴ ideal) still needs the editor's reconciliation.
3. KOPP-2011 cannot be verified from this environment; verify or drop from SOURCES.md.
4. The NREL E-490 data file was never downloaded; Figure 2.2 and the 96.56 % / 99.85 % band fractions use a 5772 K
   blackbody. Replacing it with the AM0 data would change Chapter 2–3 band fractions slightly.
5. The AIA logo's CC BY-NC-SA licence sits inside a CC BY book; the series should decide whether to keep it (now
   excluded explicitly in the Licence section) or use text only.
6. The heat-pipe example uses rounded ammonia properties that the text flags as unchecked against a property
   database; replace with an open source (for example NIST WebBook) before publication.
7. Chapters 13–15 carry their own reference lists while Chapters 1–12 do not; choose one convention for the series.
