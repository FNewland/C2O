# L2 *Space Sustainability* — independent review and integration

Reviewer and integrating editor, 2026-12-03. Scope: every file in `books/L2-space-sustainability/`.
Nothing outside the volume folder was edited; no git operations. Read first: `books/kit/DRAFTING_BRIEF.md`,
`books/kit/EOSAT1_SERIES_BASELINE.md`, PLAN.md, SOURCES.md, NUMBERS.md, EOSAT1_EXTENSIONS.md and every
`analysis/CHANGES_ch*`, `NUMBERS_ch*`, `SOURCES_ch*` and `EXTENSIONS_ch*` file. The systems-engineering and
aerospace-finalyear-space-uk skills were loaded for the subject checks.

Reviewer's working files outside the volume (scratch only, not part of the book): the rerun driver, the
number-matching and style-scan scripts and the run logs under `/home/claude/l2review/`. The independent
recomputations are kept in the volume as `analysis/review_independent_checks.py` (output
`analysis/review_independent_checks.out.txt`).

---

## 1. Scripts rerun from a clean shell

Every script was run with `env -i` (only PATH and HOME), `PYTHONDONTWRITEBYTECODE=1` and a private
`MPLCONFIGDIR`, from its own folder, in the order of dependence. Outputs were saved beforehand and compared
byte by byte afterwards.

| Group | Scripts | Result |
|---|---|---|
| Analysis | `00_baseline_check`, `ch01_datasheet`, `ch02_population`, `ch03_lifetime` (681 s under load), `ch03_text_values`, `ch04_rules_matrix`, `ch05_lifetime_compliance`, `ch06_disposal_trade`, `ch07_passivation`, `ch08_demise_screen`, `ch09_collision`, `ch10_footprint`, `ch11_brightness`, `ch12_lca_screen`, `ch13_obligations`, `ch14_ssr_self_assessment`, `ch15_extend_or_dispose`, `ch15_successor`, `appA_datasheet`, `appC_validation` (20) | **20 pass** (exit 0). All 33 output files (JSON, TXT, NPZ, generated MD) byte-identical to the drafted versions. |
| Data extract | `ch02_gcat_extract.py` on the downloaded GCAT `currentcat.tsv` | **Pass**; `data/gcat_inorbit_20261201.csv` byte-identical. It *reads* its download from `/tmp/dl_gcat/` by default (input only; it writes inside the volume). |
| Figures | all 40 `figures/scripts/fig_l2_*.py` | **40 pass**; 40 PNGs written to `figures/out/`. |

- No script writes outside the volume folder (checked by reading every output path; the only out-of-volume
  path is the GCAT input default above). Matplotlib's font cache is environmental and was redirected for
  the run.
- `ch03_lifetime.py` prints numpy RuntimeWarnings (overflow and invalid sqrt in the vectorised ensemble
  integrator, lines 140–170) for members that have already re-entered; the results are unchanged and
  identical to the drafted output. Left as is; noted for the author.
- Renamed during the review (figure order, §3 below): `fig_l2_5_1_sdmp_reviews.py` → `fig_l2_5_2_sdmp_reviews.py`,
  `fig_l2_5_2_vflow.py` → `fig_l2_5_1_vflow.py`, `fig_l2_10_1_footprint.py` → `fig_l2_10_2_footprint.py`,
  `fig_l2_10_2_index.py` → `fig_l2_10_1_index.py`; the four were rerun (pass) and their old PNGs removed.

## 2. Numbers

**Scripted search.** Every number of three or more significant figures in all chapter files (3 121
numbers) was matched against every numeric value in the analysis outputs at its printed precision:
3 033 (97.2 %) match. The 88 unmatched were read one by one: they are constants and identifiers (ISO 24113,
μ, R_E, g₀, 18650, years, DOIs, unit conversions written out in worked examples) except **one real
mismatch**: the Sun's V magnitude was −26.74 in Appendix C and Appendix D against −26.76 in Chapter 11, the
script and Willmer2018. Fixed to −26.76.

**Strict key sample.** 59 rows of the chapter number logs whose value and output key are both stated were
checked key by key against the script output: 59 agree, 0 mismatches. A further 16 values from Chapters
10–15 (SSR totals 0.362/0.614/0.767, screening bound 6.78 Vmag, 385 km, 57.8/63.8 dB, 103 passes,
524 350 kg, 303 days, 1.48, 366.4 km, 0.551, 4.26, 11.51, 7.67) were looked up in the JSON and found in
the text. Total sampled: 75 numbers by key plus the full scripted scan.

**Chapter summaries.** All 155 numbers of three or more significant figures in the 15 summaries match
script output (the three unmatched are ISO 24113 and the 406.1 MHz band edge).

**Mismatches fixed in the text.** Sun magnitude (above). No script error was found, so no dependent number
changed.

## 3. Independent recomputations

Different route from the authors' scripts; only the CIRA-72 table and constants were taken from
`00_baseline_check.py` as data (`analysis/review_independent_checks.py`).

| # | Result | Author | Reviewer's route | Reviewer |
|---|---|---|---|---|
| R1 | Natural lifetime 513 km, mean / ×0.35 | 4.95 / 14.15 yr | Adaptive quadrature (scipy.quad) layer by layer, exact layer breakpoints | 4.951 / 14.145 yr |
| R2 | Disposal Δv to 390 km perigee | 34.32 m/s | Numerical two-body propagation of the post-burn state and root-finding on the perigee | 34.320 m/s |
| R3 | Residual lifetime 513 × 390 km, mean / ×0.35 | 1.46 / 4.17 yr | Fixed-step RK4 on (a, e), orbit averages by 400-point Gauss–Legendre in true anomaly | 1.459 / 4.169 yr |
| R4 | Tumbling mean cross-section (X-1) | 0.214 m² | Cauchy closed form (S/4 for the box, A/2 per plate) | 0.2139 m² |
| R5 | Pc, WE 9.1, HBR 0.5 / 1.0 m | 5.34 × 10⁻⁶ / 2.14 × 10⁻⁵ | 2-D adaptive integration of the Gaussian over the disc | 5.340 × 10⁻⁶ / 2.136 × 10⁻⁵ |
| R6 | CAM Δv for 500 m after one orbit | 29.3 mm/s | Two-body propagation of two states, root on separation (no CW linearisation) | 29.27 mm/s |
| R7 | Depletion burn Δv; perigee after | 6.23 m/s; 368.0 km | Rocket equation and vis-viva at apogee | 6.234 m/s; 367.95 km |
| R8 | Flywheel radius from rotor inertia | 32.2 mm | r = √(2I/m) | 32.25 mm |
| R9 | S-band pfd at zenith; brightness formula at 513 km | −119.2 dB(W/m²); 6.92 | Spreading loss by hand; formula | −119.19; 6.924 |
| R10 | P_disposal at 2 / 3 yr; time at 0.90 | 0.920 / 0.883; 2.54 yr | Sum of constant failure rates | 0.9203 / 0.8828; 2.536 yr |
| R11 | GEO re-orbit, C_R 1.5 | 255.0 km | IADC formula by hand | 255.0 km |
| R12 | Relative speed, limiting case | 9 923 m/s (band mean) | Monte Carlo SSO-against-SSO 9 603 m/s; polar-polar closed form 4v/π = 9 684 m/s. Band mean is higher because the band includes lower-inclination objects; consistent | — |
| R13 | Drag make-up, design case | 7.56 m/s/yr | ρv²/(2B) × 1 yr at ×1.136 | 7.564 m/s/yr |
| R14 | Battery discharge from 70 % at 7.5 W | 9.3 h | Energy over power | 9.33 h |
| R15 | Area-time product with disposal, mean | 0.242 m²·yr | 0.07 × (2 + R3) | 0.2421 m²·yr |
| R16 | Sutton–Graves constant for air | 1.7415 × 10⁻⁴ kg^0.5/m (estimate) | From the report's Table II, K = 0.1112 kg s^-1 m^-3/2 atm^-1/2, with p_s ≈ ρv², h_s ≈ v²/2: k = K/(2√101 325) | 1.747 × 10⁻⁴ (0.3 % from the value used) |
| R17 | Controlled re-entry burn, 390 → 50 km perigee at 513 km apogee | 99.0 m/s | Vis-viva by hand | 99.1 m/s |
| R18 | Natural-decay closed form (Ch 3) | 5.28 yr | HB/(ρ₀√(μa)) by hand | 5.29 yr × 0.998 = 5.28 yr |

All agree to the printed precision.

## 4. Consistency

**EOSAT-1 values.** Spot-checked against `sim/configs/eosat1/`: altitude 513 km and inclination 97.39°
(orbit.yaml, mission.yaml), dry mass 12.0 kg, blowdown 22.0 → 9.33 bar and 0.33 → 0.14 N (prop.yaml),
100 Wh battery and 3-year design life (eps.yaml), S-band EIRP 6 dBW and UHF beacon 437.5 MHz / 1.0 W / 0 dBi
(ttc.yaml), five ground stations (orbit.yaml). All agree; `00_baseline_check.py` asserts the rest. Series
baseline: drag-area finding owned by S5 and cited as S5-DR-04 (values 0.265 m², 21.3 kg/m², 27.65 m/s/yr
checked against S5's Appendix F); F10.7 cases 70/140/200; design life 3 yr; launch on a Transporter-class
rideshare. Consistent.

**Cross-chapter conflicts resolved.**
- *Impact break-up status (Ch 5 vs Ch 2/4).* Table 5.3 item 4 changed from "C" to "Open (L2-DR-01)", with
  the evidence now naming both screening routes and the MASTER/DRAMA run to follow.
- *Brightness target.* Table 5.3 item 10 now reads 7.0 Vmag (ESA floor); Chapter 11's closing sentence
  that pointed to NUMBERS N-4 rewritten; NUMBERS.md N-4 corrected to 7.0 Vmag governing, 6.92 as formula
  only; EOSAT1_EXTENSIONS X-8 and PLAN WE 11.1 corrected. Every remaining "6.92" is presented as the bare
  formula value.
- *Post-mission collision estimates (Ch 2/4 vs Ch 9/10).* Reconciled, not merged: they are two routes to
  the same quantity. Chapter 2 follows the GCAT density shell by shell and gives the intact objects 10 m²
  (disposal orbit 5.30 × 10⁻⁴ mean, 1.51 × 10⁻³ ×0.35); Chapter 9 inverts ESA's 6U curve to a constant
  effective flux (1.30 × 10⁻⁴ / 3.71 × 10⁻⁴); the factor of about four comes from the constellation shells
  below 513 km and the size of their satellites. Chapter 10's 3.07 × 10⁻⁴ / 5.48 × 10⁻⁴ are whole-life
  impact counts including the two operational years on Chapter 9's flux (post-mission only: 1.30 × 10⁻⁴).
  Added an explanatory paragraph to §9.5.2 ("Reading the result"), §10.4.1 and Appendix B item 4; added
  the second route to Table 15.1 (DISP-04), to the Chapter 9 summary and to the L2-DR-01 register row;
  rewrote the Appendix F observation. L2-DR-01 stays open until a MASTER/DRAMA run.
- *Dated vs full-cycle lifetimes (Ch 3/4 vs Ch 5).* Already labelled as answering different questions in
  §5.5.5 and Chapters 13, 15 and Appendix B; no change.

**Cross-references, numbering, files.**
- Chapter 3: Figure 3.3 was first referenced in §3.2.3 before Figures 3.1–3.2; reworded so first reference
  order is 3.1, 3.2, 3.3.
- Chapter 5: generated Figure 5.2 (verification flow) was never placed in the chapter. Placed in §5.3.2 with
  caption and source line; renumbered with the gates chart so figures run in order of first reference
  (5.1 flow, 5.2 gates, 5.3 epoch sweep); scripts and PNGs renamed.
- Chapter 8: §8.6.4 preceded §8.6.3; swapped (8.6.3 re-entry in the operations plan, 8.6.4 finding).
- Chapter 9: "Table 9.4 at the end of the section compares them with the Canadian licence" pointed to the
  wrong table (Table 9.4 is the descent burden) and claimed a comparison no table makes; now points to
  Table 9.2 and to §9.6.4.
- Chapter 10: Figure 10.2 appeared before 10.1; renumbered (10.1 index against altitude, 10.2 footprint),
  scripts and PNGs renamed, PLAN and NUMBERS_ch10 updated.
- Chapter headings 5–8 put in title case like the others.
- After the changes: every referenced figure file exists (39 PNGs referenced, 40 written; the extra one was
  the unplaced Figure 5.2, now placed), captions and first references are in order in all chapters, no
  dangling internal figure/table references. `§` references that the scan flags are to O1 Chapter 19, CFR
  sections and ESSB clauses, checked by reading.
- Assumption/extension IDs: chapter-local IDs renumbered X-10 (pressurant N₂), X-11 (magnetorquer cores),
  X-12 (battery cells), X-13 (launch date); X-ch8-3 and X-ch8-4 folded into X-4 and X-3. Chapters 7, 8, 13
  and Appendices A and F now use the new IDs and mark them `[EXTENSION …]` where first used.
- Per-chapter file references in the text (SOURCES_chNN, EXTENSIONS_chNN) changed to the merged volume files.

## 5. Findings

Final identifiers from Appendix F applied throughout: L2-DR-51 → 02 (Ch 5, merged with Ch 3), 61 → 04,
62 → 05 (Ch 6), 71 → 06, 72 → 07, 73 → 08 (Ch 7), 81 → 12 (Ch 8). "Provisional" removed from every
chapter heading (Ch 2, 3, 4, 9, 11 also carried the word). No provisional ID remains in any chapter or
appendix; Table F.1 rewritten as a finding-to-section map (it previously listed the provisional numbers).
The thirteen findings in the text and the thirteen in the register match one to one. L2-DR-04's title
corrected: P_disposal crosses 0.90 at 2.54 yr, i.e. *about six months after* the planned end of mission,
not "within six months".

## 6. Merges and plan

- `analysis/NUMBERS_ch01–15.md` appended to NUMBERS.md by chapter (headings demoted, finding and extension
  IDs updated); N-3 rewritten with the non-reproduced NRLMSIS figures; N-4 corrected.
- `analysis/SOURCES_ch02/08/11/12/13.md` merged into SOURCES.md as section J, entries 60–65 (SuttonGraves1971,
  RA769, Willmer2018, GCAT2026 (the two drafts merged into one entry), OST1967, ZDCText); series volumes
  renumbered 66–68; SSR2021 entry extended with the Chapter 14 details; count and still-to-verify list
  updated.
- `analysis/EXTENSIONS_ch06/07/08/13.md` appended to EOSAT1_EXTENSIONS.md with the renumbering table;
  status line updated.
- `analysis/CHANGES_ch01–15.md` appended to CHANGES.md (original provisional IDs kept there as history).
- Per-chapter files left in place.
- PLAN.md: "As written" section added (chapter files and word counts, six appendices, deviations by
  chapter), length line, WE 11.1, Figure 5.x and 10.x entries and Appendix F updated.

## 7. Sources

- Every `[Key]` cited in the chapters is in SOURCES.md after the merge (scripted check; 65 keys). ESASER2025
  is listed but not cited (kept as background).
- No entry is marked unverified or RECHECK. Weakly verified items rechecked:
  - **ISEDSMSE00926 D19** (flagged "to be re-read"): read on the ISED page; the updated conditions apply to
    existing and new licences but only to satellites launched two years after publication. The book's
    reading (a 2026 launch formally under the earlier conditions) is confirmed. The annex condition of
    licence requiring LEO satellites to "undergo controlled re-entry" within five years with ≥ 90 % success
    was also read, which confirms the basis of L2-DR-13.
  - **SuttonGraves1971** constant (flagged as an estimate): the report PDF gives K = 0.1112 for air; the
    conversion reproduces the constant used within 0.3 % (R16). Chapter 8 now states the conversion.
- **Removed:** ISO 14040/14044, cited in Chapter 12's references as "further reading, not verified"; the
  sentence naming them now refers to "international standards" without a citation.
- **Not verified (no web approval available):** ESSB-ST-U-007 Issue 1 Rev. 1 (Oct 2025) change log; the
  chapters already state that clause numbers are from Issue 1 Rev. 0. The SpaceCDF sail effective-area
  factor 0.38 (CanX-7 calibration) is attributed to SpaceCDF's open code with a caveat in §6.3; its
  primary source was not checked.
- Closed sources appear as further reading only. Chapter 3 uses the CIRA-72 coefficients "as tabulated in
  Vallado's textbook" (closed) and says the coefficients are physical data; acceptable, but the author may
  prefer to cite an open tabulation of CIRA-72.

## 8. House style

Scripted scan of every chapter and appendix for reversal frames, ", not", label-colon reveals, announced
counts, summary closers, the stock-word list, US spellings and em-dash density.

- **Hits fixed by rewriting: 44** (reversal frames 4; emphatic ", not" 12; announced counts 24; summary
  closers 2; plus two related sentences). Examples: "Five years, not 25." → "A five-year lifetime limit.";
  "Three lessons follow. First, …" → plain sentences; "for two reasons" constructions rewritten.
- Remaining scan hits are false positives or allowed uses: "sizing", "licensed" (UK verb), "Defense"
  (proper noun), "incentivize" (in a quoted paper title); "two great circles meet at two points"; the
  "method in four steps" heading followed by a numbered list; definitional "not applicable" in Table 5.1.
- Stock words: none found. Em dashes: 19 in about 89 000 body words outside headings and captions
  (0.2 per 1 000), under the target.
- UK spelling: no US forms in running text.
- Figure and table format checked by script: every `![Figure N.M]` is followed by `**Figure N.M** — …`, every
  table caption is directly above its table. Chapter summary tables (Ch 1–8) and Appendix B's form tables
  carry no caption, as in O1; Chapters 9–15 use bulleted summaries. Left as drafted; the author may want one
  form.

## 9. Subject review (technical corrections)

- Ch 3 §3.1.2: the closed-form lifetime HB/(ρ₀√(μa₀)) was described as "the time to fall the first scale
  height"; it is the time to fall one scale height *at the initial rate* (the first scale height takes
  0.63 of it). Corrected.
- Ch 8 §8.2: Sutton–Graves constant now derived from the report's coefficient (R16).
- Ch 9 §9.5.2 and summary: the conclusion "meets the 10⁻³ condition with disposal in every case" was
  stated without the competing Chapter 2 estimate; qualified (§4 above).
- Ch 10 §10.4.1: whole-life impact counts distinguished from post-mission probabilities.
- Ch 5 Table 5.3: impact break-up status and brightness target corrected.
- Ch 6 / App F: L2-DR-04 timing wording corrected.
- Front matter and colophon: sgp4 and pymsis added to the software list (they are required by Chapters 3,
  11, 12; the front matter called pymsis optional although `ch03_lifetime.py` needs it).
- Checked and found correct (no change): circular decay equation and per-revolution loss; orbit-averaged
  Gauss equations; Hohmann/vis-viva disposal and GEO re-orbit; alert-rate bound λ/(eP_th) and risk-removed
  fraction 1 − P_th/P_c,max (re-derived); pressurant energy bounds pV/(γ−1) and pV ln(p/p₀); casualty-area
  formula; SSR S_a; ISED controlled-re-entry burn (R17).
- Every problem in every chapter has an answer (inline in Ch 1–4 and 9–12, an Answers subsection in Ch 5–8
  and 13–15).
- Front matter (title block, How to Use This Book, Using This Book with the C2O Tools), back matter (About,
  Licence, AI statement, Colophon) and Appendices A–F exist and agree with the chapters after the edits
  above (13 findings, six appendices, extension IDs, software list).

## 10. Summary of the review

| Item | Result |
|---|---|
| Scripts rerun | 20 analysis + 1 data extract + 40 figure scripts: all pass; outputs byte-identical |
| Numbers checked | 3 121 scanned (97.2 % matched, remainder constants/IDs), 59 strict by key + 16 by hand, 155 summary numbers; 1 mismatch fixed (Sun magnitude, App C/D) |
| Independent recomputations | 18 (R1–R18), all agree |
| Sources | 65 keys all in SOURCES.md; 2 weak entries rechecked (ISED D19, Sutton–Graves); 1 citation removed (ISO 14040/14044); 6 drafting entries merged |
| Style hits fixed | 44 rewrites; em-dash density 0.2 per 1 000 words |
| Technical/consistency corrections | Ch 3 closed-form wording; Ch 5 Table 5.3 (two rows) and missing Figure 5.2; Ch 8 section order and constant; Ch 9 wrong table reference and collision-estimate qualification; Ch 10 figure order and estimate scope; DR-04 wording; findings renumbered; extensions renumbered; headings |

## 11. Open items for the author

1. **prop.yaml's NRLMSIS lifetimes (4.7 / 33 / 7.2 yr) are not reproduced**: L2 gets 5.45 / 29.24 / 6.59 yr
   with NRLMSIS 2.1 global mean, Ap 12 (two independent L2 scripts; S5 agrees). Record how the configuration's
   figures were made, or correct them (NUMBERS.md N-3; App F Table F.4).
2. **L2-DR-01 verdict** depends on the route (factor of about four) and on whether manoeuvrable
   constellation satellites are counted; a MASTER/DRAMA run on EOSAT-1's trajectory is the only way to close
   it.
3. ESSB-ST-U-007 Issue 1 Rev. 1 (Oct 2025) change log not checked; clause numbers are Rev. 0.
4. Extensions X-2 to X-6 and X-8 to X-13 are assumptions for the owning volumes (O3, S5, P1, S4, D4, S2, V2,
   S3) to confirm; X-6's unit reliabilities drive L2-DR-04 and Chapter 15's recommendation.
5. SpaceCDF's sail effective-area factor 0.38: primary source (CanX-7 decay) not checked.
6. CIRA-72 table cited through Vallado (closed); consider an open tabulation.
7. PLAN open questions 1–8 still stand (drag area, tool ownership, regulatory frame, LCA data, night-sky
   cultural content, publishing the unofficial SSR score, Orrery API); the book subtitle is a proposal
   (`books/series.yaml` has no L2 entry, which the reviewer may not edit).
8. Summary format differs between Chapters 1–8 (table) and 9–15 (bullets); problem answers are inline in some
   chapters and in an Answers subsection in others. Choose one form for the edition.
9. `ch03_lifetime.py` (about 5 min, 11 min under load) and `ch10_footprint.py`, `ch11_brightness.py`,
   `ch15_extend_or_dispose.py` (minutes) are slow; `ch03_lifetime.py` emits harmless numpy warnings.
