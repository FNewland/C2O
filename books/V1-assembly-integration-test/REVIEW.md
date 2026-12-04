# V1 — Independent review and integration

Reviewer and integrating editor for *Assembly, Integration and Test*. Review started 2026-12-01, completed 2026-12-03.
The reviewer did not draft any chapter. Read first: `books/kit/DRAFTING_BRIEF.md`, `books/kit/EOSAT1_SERIES_BASELINE.md`,
PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS and every `analysis/CHANGES_*`, `NUMBERS_*`, `SOURCES_*`, `EXTENSIONS_*`.
Skills loaded: `anthropic-skills:systems-engineering`, `anthropic-skills:aerospace-finalyear-space-uk`.
Only files inside `books/V1-assembly-integration-test/` were edited. No git commit.

## 1. Scripts rerun

All scripts were run from a clean shell (`env -i PATH=… HOME=… MPLBACKEND=Agg python3 <script>`, cwd = volume folder),
twice: before any edit (2026-12-01) and after all edits (2026-12-03).

| Group | Scripts | Result |
|---|---|---|
| `analysis/` | 24 (00_baseline_check, ch01–ch15, ch91, ch92, ch94) + reviewer's `review_independent_checks.py` | 25/25 pass (rc 0). `00_baseline_check`: 35 results, 0 failed checks. `ch10_tvac.py` takes 3.5–8 min. |
| `figures/scripts/` | 45 figure scripts | 45/45 pass; 45 PNGs in `figures/out/`, every one referenced by a chapter and every reference resolves. |

**Writes outside the volume.** Checked statically (every `open(…,'w')`, `write_text`, `savefig`, `subprocess`) and by
`git status sim tools` before and after: nothing outside the volume is written. `ch07_egse.py` imports
`sim/tools/procedure_audit.py` and redirects its `OUT_DIR` to `analysis/out_v1b/procedure_audit/`;
`ch13_rf_test_matrix.py` runs `sim/tools/link_budget_ladder.py`, which only prints. `sim/` is clean after both runs.
(Files that changed elsewhere in the repository during the runs belong to other volumes' agents working in parallel.)
No script needed a fix to pass; the first run reproduced every committed output byte for byte.

**Run order.** Since this review `ch04_ait_schedule.py`, `ch07_egse.py` and `ch08_electrical.py` read
`analysis/ch10_tvac.json`; run `ch10_tvac.py` first whenever its inputs change.

## 2. Numbers

**Scripted search.** `numcheck` (reviewer's script, kept outside the volume) parsed the Value column of all 22
`analysis/NUMBERS_ch*.md` files: **947 numeric values**, of which **899 appear verbatim in their own chapter**. The 48
others were inspected one by one: all are intermediate values not quoted in the text (break-point tables, per-rung
thresholds, Problem 2.7 sum), composite cells, or values the text rounds (0.0829 → 0.083 %/day, 9.13 → "about nine
times", 299.6 s → 300 s). **Summary tables:** 312 numbers in the 15 chapter summaries checked against the number logs
and chapter bodies; all trace (two false positives from table-cell concatenation).

**Mismatches found and fixed.**

| Where | Problem | Fix |
|---|---|---|
| Ch. 3, 4, 5, 7, 8; App. F; NUMBERS H4.7/H4.8 | TVAC chamber time 104.7 h (linear 12.2 h cycle, NUMBERS H4.8) used in five chapters after Ch. 10 had replaced it with 144 h (22.0 h network cycle) | Ch. 10 adopted throughout. `ch04_ait_schedule.py`, `ch07_egse.py`, `ch08_electrical.py` now read `ch10_tvac.json`. New values: TVAC shifts 19 / 38 person-shifts / 6.3 each (was 14/28/4.7); Problem 4.8 188.2 h, 24 shifts, 48 person-shifts (was 129.1/17/34); archive 1038 MB and 8303 MB (was 754/6031); powered hours 337 h, 0.34/0.96 of GEVS, 0.65 of the vacuum share, 837 h with burn-in, 70.3 h (2.9 d) extra vacuum, P8.5 87/13 h (was 302 h, 0.30/0.86, 0.47, 802 h, 105.8 h, 52/48); V1-DR-11 "130 h in vacuum" (was 94). The 7-working-day TVAC activity and the 85-day schedule are unchanged (144 h = 6.0 d continuous). Ch. 3 keeps 104.7 h explicitly as the linear first estimate. |
| Ch. 3 Table 3.5, Fig. 3.3, `ch03_test_levels.py`, NUMBERS C3.21, H3.2 | OBC hot rating assumed +85 °C; Ch. 10 uses the S2 X1 allowable range −25…+65 °C | Rating +65 °C; hot margin +22.0 K (was +42.0 K). Figure regenerated. |
| Ch. 4 §4.3.3 | Chamber requirement quoted the superseded −22.6…+43.0 °C plateaus | Ch. 10 targets −25.0…+48.0 °C. |
| Ch. 11 Worked example 11.1, Table 11.2, summary, Problem 11.6; `ch11_emc_magnetic.py` | Uplink budget used the 0.5 dB zenith atmospheric loss at 5°, giving 42.1 dB; Ch. 13 and S8 N3 use the configured cosecant rule (2.87 dB), 39.7 dB — two chapters disagreed on the same quantity | Script uses the cosecant rule. Received −82.2 dBm, C/N₀ 87.3 dB-Hz, Eb/N₀ 49.3 dB, margin 39.7 dB; desense table 39.7/39.3/36.7/26.0/6.2 dB; closing interference −93.8 dBm (50 dB above the limit); P11.6 29.3 dB, −106.8 dBm, 37 dB. Ch. 13's reconciliation sentence and NUMBERS C13.17 updated. |
| Ch. 12 Problem 6 | Answer did not give the number of periods asked for | 0.05 % at 20 periods, scales as 1/n: about 10 periods reach 0.1 %. |
| Ch. 9 Problem 8 | 18.6 mm (zero-to-peak) compared with a peak-to-peak random figure without saying so | States 18.6 mm 0-pk (37.3 mm p-p); factor of about 25. |

**Independent recomputations** (`analysis/review_independent_checks.py`, 21/21 agree; different route from the author's):

| Result (chapter) | Book | Reviewer | Route |
|---|---|---|---|
| Protoflight random envelope (3, 9) | 8.19 grms | 8.189 | numerical trapezoid on 2 × 10⁵ log points of max(2 × SpaceX MPE, GEVS) |
| GEVS workmanship level (3) | 6.8 grms | 6.784 | same, benchmark |
| SDOF response 200 Hz, Q 10 (9 P1) | 11.20 grms | 11.198 | numerical |H|² integral (Miles closed form 11.21) |
| Shaker 3σ random force (4) | 6.02 kN | 6.023 | F = m a, dimensional |
| Sine crossover for 25.4 mm p-p (4) | 6.06 Hz | 6.056 | x = a/(2πf)² |
| Sine 5 Hz stroke (4, 9) | 37.3 mm p-p | 37.26 | same law |
| Overhead-pass Doppler at 5° mask (13) | 51.48 kHz | 51.483 | numerical range-rate in the orbit plane (author: closed form) |
| Doppler upper bound (13) | 55.84 kHz | 55.841 | v f / c |
| Software upload 512 KiB (13) | 23.95 min | 23.948 | byte count of CLTUs |
| SoC at 30 V bus (5) | 62.5 % | 62.5 | linear OCV from `eps.yaml` |
| Bus at 96.6 % SoC (5, 15, DR-06) | 33.27 V | 33.274 | same |
| Standby drain at 120 µA (15) | 0.0829 %/day | 0.08294 | Ah route |
| 1 nT axial distance (11) | 1.31 m | 1.308 | dipole field from `aocs.yaml` |
| Time to < 0.1 K/h after 10 K step (10) | 8.3 h (linear) | 8.15 h | nonlinear one-node ODE (shows the linear rule is slightly conservative) |
| Timer for 1 % tolerance (6, 15, D) | 1818.2 s | 1818.2 | T/(1 − δ) |
| 45-min timer energy (15) | 1.875 Wh | 1.875 | P t |
| Receiver floor 800 K, 4 kHz (11) | −133.5 dBm | −133.55 | kTB |
| Unallocated mass (1, 12) | 6.4 % dry, 6.2 % wet | 6.42, 6.21 | ratio |
| Gravity torque / 60 mN·m spring (12) | 9.1 | 9.13 | ratio |

By hand during the subject read: hoisting example (Ch. 6: 92.9 N, 203.9 N, MoS 28.6, governing-case crossover at
β = 30°), sine response at 100 Hz (Ch. 9: 18.84 g, 46.91 g, −6.9 dB), BER demonstration times (Ch. 13: 3/BER bits),
tumbling generation 9.05 W (Ch. 15, mean projected area A/4). All agree.

## 3. Consistency

- **EOSAT-1 values** spot-checked against `sim/configs/eosat1/` (separation timer 1800 s, wet 12.40 / dry 12.0 kg,
  battery 24.0–33.6 V / 100 Wh, residual dipole, uplink rate, atmospheric loss, memory slot) and the series baseline
  (11.23 / 0.77 kg, 5.57 / 8.19 grms, PFM + EM, 45-min finding): consistent. The 11.29 / 0.71 kg pair survives only
  where Ch. 1 and Ch. 12 explain the catbed difference. `00_baseline_check.py` passes.
- **Same quantity, same value**: fixed TVAC chamber time, OBC plateaus and rating, uplink margin (above). Checked and
  consistent: 8.19 grms (25 uses), 5.57, 7.87, 6.8 grms, 59.9–667 Hz, 1.875 g, 24.6 g 3σ, 2.15 h / 0.89 h, 13.4 days,
  52.06 kHz, 23.95 min, 31 min / 14 min beacon, 85 working days.
- **Cross-references.** All Figure/Table numbers resolve; every image file exists; captions follow the house format.
  Figures were out of first-reference order in four chapters and were renumbered, with files and scripts renamed:
  Ch. 1 (1.2 reviews ↔ 1.3 units), Ch. 2 (2.2 method tree ↔ 2.3 VCD matrix), Ch. 10 (10.1 unit ranges, 10.2
  settling, 10.3 cycle profile), Ch. 11 (11.1 ripple, 11.2 desense set-up, 11.3 dipole). An uncaptioned body table in
  Ch. 2 became Table 2.1 (old 2.1, 2.2 → 2.2, 2.3). Internal § references all resolve (the unresolved ones point to
  O1 or to standards). No numbered equations are cross-referenced.
- **Extensions.** Provisional V1-X61 → V1-X18 (battery storage SoC), V1-X81 → V1-X19 (bonding and isolation).

## 4. Findings

The register (Appendix F) holds V1-DR-01 to V1-DR-18. Its own mapping table was wrong for Chapters 10 and 12, whose
drafts used 101–104 and 121–122, not 92–97. Applied mapping:

| Draft ID | Final | Draft ID | Final |
|---|---|---|---|
| 51 (Ch. 5) | 05 | 101 (Ch. 10) | 04 (merged with Ch. 3) |
| 52 (Ch. 5) | 06 | 102 (Ch. 10) | 13 |
| 61 (Ch. 6) | 07 | 103 (Ch. 10) | 14 |
| 71, 72 (Ch. 7) | 08, 09 | 104 (Ch. 10) | 15 |
| 81, 82 (Ch. 8) | 10, 11 | 121 (Ch. 12) | 02 (merged with Ch. 2) |
| 91 (Ch. 9) | 12 | 122 (Ch. 12) | 01 (merged with Ch. 1) |
| 13a (Ch. 13) | 16 | 15a (Ch. 15) | 18 |

All "(provisional)" labels removed; Ch. 10 and Ch. 12 now say which chapter opened the merged finding. Added the ID
where the text discussed a finding without naming it (V1-DR-03 in Ch. 5, V1-DR-02 in Ch. 6, V1-DR-16 in Ch. 11,
V1-DR-17 in Ch. 7 and Ch. 10). Appendix F: "Raised as" lines replaced by "Developed in", §F.3 mapping table replaced
by a short note on identifiers, V1-DR-11 updated. Scripted check: every ID in the text is in the register and every
register entry is used in at least one chapter. The historical CHANGES logs keep their draft IDs; the table above
maps them.

## 5. Merges

- `NUMBERS.md`: H3.2, H4.7, H4.8, H6.3 annotated as superseded/qualified; all 22 per-chapter logs appended in chapter
  order with final IDs.
- `SOURCES.md`: SOURCES_ch01 (series-internal keys), ch06 (68 NOAA-NP-MIB-2004), ch13 (renumbered 69 CCSDS-231)
  appended; the NOAA item removed from "Not yet verified".
- `EOSAT1_EXTENSIONS.md`: notes under V1-X04, X06, X07, X08, X12, X13, X15; all chapter proposals appended (X17–X19).
  Chapter 10's proposal to move the OBC AIT red-low to −28 °C is **not adopted** (below the −25 °C rating); V1-DR-17
  governs.
- `CHANGES.md`: all chapter logs appended plus a review entry. Per-chapter files left in place.
- `PLAN.md`: new section "The book as written" (files, titles, word counts, 20 deviations); Appendix F added to the
  structure and appendix list.

## 6. Sources

- Every bracketed key cited in the chapters is in `SOURCES.md` (74 keys). Fifteen bracket citations that used document
  numbers instead of keys (ECSS-E-ST-10-02C, GSFC-STD-7000B, LSP-REQ-317.01 …) were normalised to their keys.
- No cited entry is marked unverified or RECHECK; all entries carry [read], [page] or [repo]. The "Not yet verified"
  list contains no cited item.
- Re-verified by WebFetch on 2026-12-03: KLESH-2019 (title, authors, 2019), NOAA-NP-MIB-2004 (title, board,
  13 September 2004), CCSDS-231 (231.0-B-4, July 2021). **Removed: none.**
- Closed sources: only ISO 14644-1 (Ch. 5) and Sarafin appear, as further reading; no content drawn.

## 7. House style

Scan: `books/kit/style/ai_tells_scan.py` on all chapter files plus reviewer greps for ", not", "not … but",
summary closers, stock words, UK spelling, dash density.

- **Hits fixed (12):** reversal frames in Ch. 3 (simulator cannot replace hardware), Ch. 10 (balance first),
  Ch. 2 (post-landing; problem answer), Ch. 8 (pin-out caption), Ch. 9 (caption), Ch. 13 (operations team in
  charge), Ch. 14 (paused, not aborted; reviewer's own draft answer); announced counts in Ch. 1 and Ch. 3; Ch. 3
  "Two things follow"; US spelling "containerized" (Ch. 3, 9).
- **Kept, with reason:** "Three rules follow" (Ch. 7) and "Three questions decide" (Ch. 14) introduce numbered lists;
  "robust" in Ch. 10 is a GEVS quotation; "a boolean, not a wattage" quotes COM-010.
- **Summary closers:** none. **Stock words:** none outside quotation. **Em dashes:** 0.06 per 1 000 words of prose
  (5 in 87 500 words, all in the front-matter part titles); all others are in headings, captions, references and
  worked-example labels as the format requires.
- **Format:** every figure is `![Figure N.M](…)` + `**Figure N.M** — caption.`; every captioned table has its caption
  directly before it. Uncaptioned tables remain in the chapter summaries (uniform across chapters) and in Appendices C
  and E (under their own headings).

## 8. Subject review: technical corrections

1. Ch. 3 §3.4.3 claimed the GEVS ±10 °C and ECSS 5 + 5 K routes "give the same plateaus". They do only if the
   predicted range already contains the model uncertainty (GEVS Table 2.6-1 note 5: 5 °C; ECSS-E-ST-31: ≥ 10 K before
   correlation). Rewritten as the first pass of V1-X06, with V1-DR-04 and Ch. 10 adding the allowance.
2. OBC hot rating (+65 °C, S2 X1), TVAC chamber time and uplink margin (section 2).
3. Answers added for the 30 discussion problems that had none (Ch. 1: 1, 3, 4, 5, 8; Ch. 2: 1–6; Ch. 3: 6, 7;
   Ch. 4: 1, 4, 5; Ch. 13: 8, 9; Ch. 14: 1, 4, 5, 6, 8; Ch. 15: 2, 3, 4), as answer outlines. Chapters 5–12 already
   had answers to every problem.
4. Front matter (title page, how to use, EOSAT-1, numbers, findings, tools, conventions), back matter (About, Licence,
   AI statement, Colophon) and Appendices A–F exist and agree with the chapters (eighteen findings, six appendices,
   test-level tool, 22.0 h cycle in App. A).

The worked examples read soundly: inputs, method, result with units and a sanity check are present in each one
sampled (Ch. 4.1, 6.1, 9 sine/random, 11.1, 13.1, 13.3, 15.1).

## 9. Open items for the author

1. **V1-DR-17**: choose the OBC cold-plateau target (raise by the demonstrated chamber tolerance) at the TVAC TRR.
2. PLAN open questions Q1–Q8 still stand, in particular Q5 (propellant loaded before environmental tests?) and Q7
   (name a real test facility?).
3. EPS manual §2.5 (automatic antenna release at timer expiry) contradicts O1 Ch. 14 and V1 Ch. 12 (ground-commanded
   deployables); affects V1-DR-07. Needs the simulator owner's ruling.
4. S8 E11's desensitisation limit (−135 dBm) appears to be the noise floor rather than floor − 10 dB; reconcile with
   S8 (Ch. 11 uses −143.5 dBm with the manual's 800 K). The 800 K itself is unsettled (V1-DR-16).
5. Reference-list format differs between chapters (bulleted `[KEY]` lists in Ch. 1–4; numbered lists elsewhere).
   Harmonise in the build or by hand.
6. The 30 answer outlines added in this review are the reviewer's and should be read by the author; Ch. 1 Problem 3
   relies on KLESH-2019, whose full text was not retrieved by any pass.
7. PLAN chapter sections still give the original figure numbers for Ch. 1, 2, 10, 11; "The book as written" records
   the renumbering.
8. Wanted but unverified sources (open ESD standard, rideshare guides other than SpaceX, SmallSat AIT papers, an open
   magnetic-cleanliness paper) remain uncited.
9. Ch. 7's converted procedure has been checked statically only; running AIT-EPS-001 on the simulator is still to do.
10. Ch. 1 learning outcome 4 (published AIT schedule share) is met only from the EOSAT-1 schedule; no verified
    published figure.
