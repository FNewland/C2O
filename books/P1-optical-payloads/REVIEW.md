# P1 *Optical Payloads* — independent review and integration

Reviewer pass, 2026-12-03. Instructions: `/tmp/prompts/review_P1.txt`. Read first: `books/kit/DRAFTING_BRIEF.md`,
`books/kit/EOSAT1_SERIES_BASELINE.md`, `PLAN.md`, `SOURCES.md`, `NUMBERS.md`, `EOSAT1_EXTENSIONS.md`, every
`analysis/CHANGES_*.md`, `NUMBERS_*.md`, `SOURCES_*.md` and `EXTENSIONS_*.md`. Skills loaded:
`anthropic-skills:systems-engineering`, `anthropic-skills:aerospace-finalyear-space-uk`. Only files inside
`books/P1-optical-payloads/` were edited; no git commit. The reviewer's tools, logs and a copy of the chapters
as found are in `review/` (`review/chapters_before_review/`, `review/tools/*.py`, `review/*.txt|.out|.log`).

## 1. Scripts rerun from a clean shell

Every script was run with `env -i PATH=… HOME=… MPLBACKEND=Agg python3 <script>` (logs `review/run_*.log`,
summaries `review/run_analysis.txt`, `review/run_figures.txt`).

| Set | Scripts | Pass | Fail | Output |
|---|---|---|---|---|
| `analysis/` | 47 (00_baseline_check, ch01–ch14) | 47 | 0 | every JSON byte-identical to the committed file (git shows no change); every `.out` identical to the stdout of the rerun |
| `figures/scripts/` | 57 | 57 | 0 | every PNG byte-identical to the committed file |

**Writes outside the volume.** No script writes data outside the volume (checked with a file-time marker over
`sim/`, `tools/`, `books/kit/`, `design/`, `docs/`, `shared/`). Thirty-nine scripts put `tools/…/src`,
`design/packages/spacecdf-common/src` or the volume's `analysis/` on `sys.path`; on a fresh clone their imports
would have written `__pycache__` into `tools/` or `design/`. Each now sets `sys.dont_write_bytecode = True`
before the path insertion (marked "review 2026-12-03"). The modified scripts were rerun from `/home/claude`
(a different working directory, to confirm path independence): see `review/rerun_after_edits.txt`
(all 40 `rc=0`; outputs unchanged). One docstring was corrected (`ch04_wfe_budget.py`: 120, not 200, random
aberration mixes, as the code and the text say) and worked-example numbers in the docstrings of the Chapter 4–7
scripts were renumbered with the text (§3).

## 2. Numbers

**Scripted search.** `review/tools/number_check.py` extracts every number with three or more significant figures
from each chapter (3 936 numbers after the edits) and looks for it, at its printed precision, among all values in
the chapter's JSON outputs, the baseline JSON and the number logs. Result 3 889 / 3 936 matched
(`review/number_check_after.txt`; 3 654 / 3 837 before the logs were merged, `review/number_check_before.txt`). The
47 unmatched were read one by one: all are inputs (configuration values, published instrument facts such as 886 mm
or 412–867 nm, standard numbers such as CCSDS 727.0, ADC code 4095), cross-chapter values or hand arithmetic shown
in the text (for example 8.2 × 10⁻¹⁷ × 2.18 × 10¹⁰ × 9.08 × 10⁻¹¹ A = 1.62 × 10⁻¹⁶ A, 139 × 65.09 µrad = 9.05 mrad),
each confirmed by hand. **Headline results.** `review/tools/summary_check.py` checks every number in all fourteen
chapter summaries against the script JSON alone: 275 / 275 matched. About 70 further numbers were recomputed by
hand while reading (for example the crab angle, 1.18 px per 100 µm, 82.9 Mbit/s, 13.8-fold dark rise, TDI SNR 108.0
and 104.5, smear MTF 0.720 and 0.929, 1.62 × 10⁻⁴ diffraction tail, κ = 1.727, 16.7 × conductance ratio).

**Mismatches found.** None between text and scripts. Three inconsistencies between chapters were fixed (§3).

**Independent recomputations** (`review/tools/independent_checks.py`, output `review/independent_checks.out`), each
by a route different from the author's:

| # | Result | Route used by the reviewer | Reviewer | Book |
|---|---|---|---|---|
| 1 | Spherical swath | law of cosines solved numerically for the central angle | 274.34 km | 274.3 |
| 2 | Edge cross-track GSD | finite difference of ground position over one IFOV | 36.08 m | 36.1 |
| 3 | Matched line rate | from the TLE mean motion (Kepler period), not √(GM/r) | 211.5 Hz | 210.9 (0.27 %; the TLE implies a slightly different semi-major axis) |
| 4 | Diffraction MTF at Nyquist, 443 / 865 nm | Monte Carlo pupil-overlap area (2 × 10⁶ points) | 0.8566 / 0.7220 | 0.857 / 0.722 |
| 5 | Signal at 443 nm | photons integrated over a flat 433–453 nm band | 11 373 e⁻ | 11 374 |
| 6 | SNR at 865 nm | first principles from the band-integrated photon flux | 39.50 | 39.5 |
| 7 | Relative illumination at the field edge | Monte Carlo over the exit-pupil disc | 0.8784 | 0.8784 |
| 8 | Defocus for 10 % MTF loss at 443 nm | 2-D FFT of the defocused pupil (author: 1-D integral) | 10.13 µm | 10.1 |
| 9 | Cooler lift, +12 °C sink, imaging | bisection on the heat balance (author: quadratic root) | 31.24 K | 31.24 |
| 10 | Miles response at 300 Hz | closed form on the 0.04 g²/Hz plateau | 13.73 grms | 13.73 |
| 11 | Crab angle at the equator | explicit east/north velocity vectors | 3.712° | 3.71 |
| 12 | Diffraction edge tail at 3 km, 443 nm | polar integration of the 2-D Airy pattern beyond a straight edge (author: MTF→LSF route and asymptote) | 1.612 × 10⁻⁴ | 1.619 × 10⁻⁴ |
| 13 | CTI limit, 8192 transfers | closed form | 1.227 × 10⁻⁶ | 1.23 × 10⁻⁶ |
| 14 | Moon diameter | angular size over IFOV | 138.9 px | 139 |
| 15 | Baffle length, 45° exclusion | root of the ray-clearance condition | 76.77 mm | 76.8 |
| 16 | Aerosol factor κ (α = 1) | band-averaged blackbody irradiance (author: band centre) | 3.370 | 3.373 |
| 17 | Geolocation knowledge budget | RSS of the Table 2.5 terms from the configuration | 33.70 m | 33.7 |

All seventeen agree within the stated tolerance (seventeen results, eighteen values).

## 3. Consistency

**EOSAT-1 values.** Checked against `sim/configs/eosat1/` (payload, orbit, planner, geometry, aocs, tcs, eps, obdh,
ttc) and `payload_basic.py`: pixel count, pitch, focal length, bits, 244 Hz, 96 Mbit/s, 4 MB image, 20 000 MB store,
513 km, 97.39°, R_E, TLE mean motion, FOV and roll limit, solar-elevation gate, FINE_POINT 0.007° and NOMINAL 0.020°,
star-tracker noise and misalignment, cooler 15 W / 0.23 Carnot / 2 W load / 100 J/K / 120 s, setpoint range, 12 ppm
clock, 100 Wh battery. All agree. One correction: Appendix A gave the calibration duration as "30 s per phase"; the
model runs 15 s per phase (30 s for a dark-and-flat run), as Chapters 10 and 14 say. Series baseline values (5.57 /
8.19 grms, 17 g, 2.5 mm shielding, design life, PFM philosophy) agree. Cross-volume values used (D3 fluence and DDD,
S2 imager temperatures and finding IDs, S1 extension E-13) were checked in those volumes' files.

**Between chapters.**
- Geolocation: Chapter 2 budgets 33.7 m with the telemetered attitude; Chapter 14 budgets 66.0 m with the
  commanded attitude and called pointing "the" limit. Chapter 14 now states its case and points to Chapter 2's
  (WE 14.3 method, discussion, summary).
- Band delay: Chapter 8 (non-rotating 210.9 px/s) gives 86.2 ms per 100 µm where Chapter 2 gives 85.3 ms; answer
  8.8 now explains the 1 % difference.
- Glint latitudes in Chapter 9 now match Chapter 2's table (4° S, 23° N, 29° S).
- Section references: "Chapter 14 §14.2.3" for GCP geolocation (Chapters 12, 13) corrected to §14.2.4.

**Numbering and cross-references** (`review/tools/structure_check.py`, now clean).
- Worked examples renumbered in order of appearance: Chapter 4 (4.3→4.1, 4.1→4.2, 4.2→4.3), Chapter 5 (5.3↔5.4),
  Chapter 6 (6.4→6.1, 6.1→6.2, 6.2→6.3, 6.5→6.4, 6.3→6.5), Chapter 7 (7.3→7.1, 7.1→7.2, 7.2→7.3, 7.5→7.4, 7.4→7.5),
  with every in-text reference, Chapter 1's reference to WE 6.4, `NUMBERS_ch04–07.md` and script docstrings.
- Figures out of first-reference order in Chapters 6 and 7: Figure 6.1 (signal chain) moved to the chapter
  opening and Figure 7.1 (MTF budget) to the opening of §7.2, so the file names keep their numbers; Figure 6.4 moved
  to §6.4.3 where it is discussed.
- Every figure and table is now cited in the text before or at its caption (fifteen figures and nine tables had no
  text reference; sentences added). Two appendix E tables had no caption (added as Tables E.1 and E.2). All 57
  figure files referenced exist; no orphan figure or script.
- Headings harmonised: `## Learning outcomes` everywhere (seven chapters said "objectives"); unnumbered `## Summary`
  (four chapters numbered it); chapter titles of 9–14 put in title case like 1–8; two unnumbered `###` headings
  numbered (1.6.1/1.6.2, 3.2.5); worked examples all `#### Worked Example N.M — Title` with bold step labels
  (three formats before); problems numbered N.M in every chapter (Chapters 9–14 used 1, 2, …) with one paragraph
  per problem and per answer; findings in one blockquote format (Chapters 2 and 4 used inline paragraphs).
- Chapters 12–14 had no "Recommended background" block (added). Every chapter now ends with a uniform "Sources
  cited in this chapter" section generated from its citations (Chapters 1–8 had none; 12–14 had "References").

## 4. Findings

The provisional IDs were replaced in all fourteen chapters by the final `P1-DR-01 … 17` of Appendix F, through
temporary tokens (the provisional and final ranges overlap), with "(provisional)" labels removed. The duplicate
glint finding (Chapter 2 P1-DR-01, Chapter 9 P1-DR-32) is now P1-DR-03 in both, the Chapter 9 box headed "continued
from Chapter 2". Text ↔ register: all seventeen IDs appear in the chapters, and every finding box in the chapters is in
the register. The register's chapter columns were completed (P1-DR-09: 9, 10; P1-DR-12: 9, 10, 14; P1-DR-15: 5, 7,
12) and its "chapters still carry provisional numbers / renaming for the editor" text replaced by a record that
the mapping has been applied. Merged volume files carry the final IDs; `CHANGES.md` keeps the historical ones, as
stated there.

## 5. Merges and plan

- `NUMBERS.md`: `analysis/NUMBERS_ch01…14.md` appended by chapter (headings demoted, IDs converted).
- `SOURCES.md`: `analysis/SOURCES_ch05.md` merged as entries 60–61 (new section G), plus review entries 62–64.
- `EOSAT1_EXTENSIONS.md`: `EXTENSIONS_ch02…12.md` appended by chapter, with the X-10…X-16 / A-03…A-05 mapping
  of Appendix A.
- `CHANGES.md`: `CHANGES_ch01…14.md` appended as the pass-1 record. Per-chapter files left in place.
- `PLAN.md`: shape line corrected (six appendices A–F; about 103 500 words as written); new closing section "The
  plan as written" lists every chapter's sections, worked examples, figure/table/problem counts, the appendices
  and the deviations from pass 0.

## 6. Sources

Every `[Key]` cited in the chapters is in `SOURCES.md` (scripted check; the only non-SOURCES bracket key is the
internal `[EOSAT1_SERIES_BASELINE]`). No entry was marked unverified or RECHECK. Three facts used without a source
were given one, each opened with WebFetch on 2026-12-03:
- **RD50-NIEL** (Vasilescu and Lindström, CERN RD50 compilation): the 95 MeV mb normalisation behind the 1 MeV
  neutron NIEL in WE 5.3, which Chapter 5 had flagged as an unverified assumption;
- **IAU-B3** (IAU 2015 Resolution B3): the 5772 K nominal solar temperature of Chapter 9's blackbody Sun;
- **ECSS-E-ST-70-41** (PUS, 15 April 2016): named in Chapter 11 without a key.
Removed citations: none. Three entries (ECSS-E-ST-10-04, ECSS-E-ST-32, NASA-SOA2026) are listed but not cited in
the chapters; marked so in SOURCES.md. A fetch of arXiv:1510.07674 was blocked (permission not answered) and was not
needed after the IAU PDF confirmed the value. No content is drawn from closed sources.

## 7. House style

`review/tools/style_scan.py` scans for reversal frames, label-colon reveals, "think about it", announced counts,
summary closers, the stock-word list, US spellings, slogan cues and dash density. First scan 59 hits
(`review/style_scan_pass1.txt`). Rewritten: 21 announced counts or count lead-ins ("Two features of the matrix
deserve comment", "Three boundaries emerge", "Two limitations rule it out", "Three kinds of site are used", "Four
quantities describe…", the "First/Second/Third is" sequence in Chapter 5, and others), five reversal frames
("It is computed, not measured", "the downlink, not the detector", ", not here", ", not a design decision", "does
not show but… must"), one stock word ("genuine"), one evaluative phrase ("thin but honest"), "Oversampling is not
wasted", one label sentence ("The figure makes the design lesson visible"), three US spellings ("toward"), and an
incorrect count ("five families" for four; "three answers" for a four-row table). The final scan
(`review/style_scan_final.txt`) leaves 41 matches, read one by one and kept: factual counts that the same sentence
enumerates ("by two routes", "three capacity cases", "the three operating points computed by S2"), proper names
(Ocean Color Instrument, Coastal Zone Color Scanner, Archive Center) and the table header "Program". No summary
closers or label-colon reveals were found. Em dashes in running text: 5 in 83 345 words (0.06 per 1 000), below the
target. Figure and table caption format checked by script: all `![Figure N.M](figures/out/fig_P1_…)` lines are
followed by `**Figure N.M** — …`, all table captions precede their tables.

## 8. Subject review (technical corrections)

Read every chapter as an examiner. The technical content is sound; derivations carry their checks and the worked
examples state inputs, method, result and check. Corrections made:
- §1.3: "five families of requirements" counted four (the fifth subsection is about writing requirements).
- §2.4: the 0.98-day median gap at 75° is fifteen orbital periods, not "one day less one orbit" (0.93 day).
- §3.5: Q at 865 nm is 0.503 at N = 3.2, so "below 0.5 down to N = 3.2" became "at or below 0.5 up to N = 3.2".
- Chapter 14 geolocation case and Chapter 8 band delay reconciled with Chapter 2 (§3 above).
- WE 10.3: the simulator's ten frames per phase is a bookkeeping abstraction; the statistics of WE 10.1 assume
  continuous line readout (now stated).
- Finding P1-DR-04 given the standard Observation/Options/Recommendation form and the open question it feeds (Q2).
- Problems: every problem in every chapter has an answer. Model answers were added where the answer was only
  "Open answer" (13.4, 14.1, and guidance for 14.3).
- Front matter: "problems with numerical answers and references" now matches the chapters ("answers and a list of
  the sources it cites"). Back matter (About, Licence, AI statement, Colophon) and Appendices A–F exist and agree
  with the chapters.

## Remaining open items for the author

1. Q1–Q8 of PLAN.md and all seventeen findings (P1-DR-01 … 17) await rulings; nothing in `sim/` was changed.
2. PACE-SDT units check (WE 6.1): the chapter converts IOCCG values to PACE units but does not quote PACE's own
   tabulated values; confirm against PACE-SDT Appendix II that they are 7.02 and 0.45 mW cm⁻² µm⁻¹ sr⁻¹.
3. Glass data in Chapter 4 (Sellmeier coefficients of the crown/flint pair; n, α_g, dn/dT of the singlet) and the
   effective filter index n* = 2.0 remain assumptions to be replaced from an open catalogue or vendor data.
4. The blackbody Sun for κ (Chapter 9) and the desert radiances (WE 10.4) carry a 10–15 % band-ratio error the
   text acknowledges; a verified open solar spectrum (TSIS-1 HSRS) would remove it.
5. No real detector is named (X-03/X-04 generic); a public datasheet for an 8192-pixel multi-line sensor is still
   sought (P1-DR-05, Q4).
6. `tools/eo_imager` (T15) is not built; Appendix C lists its validation cases, two of which are incomplete
   (CCSDS 121 round trip with libaec; revisit comparison).
7. Answer layout differs: Chapters 1–4 put answers under each problem, Chapters 5–14 in an "Answers" subsection.
   Both are complete; choose one for the edition if desired.
8. The `Ocean Color Instrument` and similar US-spelled proper names are kept as names.
9. The 40 scripts edited at review were rerun afterwards (`review/rerun_after_edits.txt`): all pass and their outputs are unchanged; no `__pycache__` was written outside the volume. The `review/` folder (tools, logs, pre-review copy of the chapters) can be deleted before publication.
