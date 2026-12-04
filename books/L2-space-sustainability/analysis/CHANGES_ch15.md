# CHANGES — Chapter 15, appendices, front and back matter (last agent; 2026-12-01 to 2026-12-03)

## Chapter 15
- Wrote `chapters/15_sustainability_case.md` (≈6 300 words): the case as claims–arguments–evidence (Figure 15.1);
  WE 15.1 trace table (Table 15.1, 23 requirements: 10 closed, 3 on assumption/residue, 4 conditional, 6 open);
  operations NOM-014 → EOL-003 with the volume's numbers (Figure 15.2); WE 15.2 extend or dispose (Table 15.2);
  finding L2-DR-03 confirmed; successor changes (Table 15.3); the drag-area question (S5-DR-04); the long tail;
  8 problems with answers.
- Scripts `ch15_extend_or_dispose.py` (≈2 min) and `ch15_successor.py`; figures `fig_l2_15_1_case.py`,
  `fig_l2_15_2_timeline.py`.
- WE 15.2 result: one-year extension fails ISED D11 (P 0.883) with or without drag make-up; make-up also breaks
  the 38 m/s reserve (33.44 m/s left); extension without make-up preserves the reserve (30.08 m/s needed from
  497.6 km). Recommendation: dispose at 2 yr, or extend ≤ 0.5 yr without make-up (P 0.901).

## Appendices and front/back matter
- `00_front_matter.md` (How to use this book; Using this book with the C2O tools), `91_appendix_a_datasheet.md`
  (generated tables from `appA_datasheet.py`, extensions table A.3), `92_appendix_b_sdmp.md` (SDMP by ESA
  template items 1–11, life-cycle table, SDMR outline), `93_appendix_c_tools.md` (capabilities mapped to the
  tool map; validation cases, `appC_validation.py`), `94_appendix_d_notation.md`, `95_appendix_e_glossary.md`
  (EN/FR; French terms proposals to confirm), `96_appendix_f_findings_register.md`, `99_back_matter.md`.
- Plan deviation: a sixth appendix (F, findings register) added, as S5 does. Book subtitle "An Open Textbook on
  Designing, Operating and Disposing of Spacecraft Responsibly" is a proposal: `books/series.yaml` has no L2 entry.

## Findings register (final numbers)
Provisional → final: 01→01 (Ch 2); 02 + 51→02 (Ch 3, 5, merged); 03→03 (Ch 4, with Ch 15); 61→04, 62→05 (Ch 6);
71→06, 72→07, 73→08 (Ch 7); 09→09, 10→10 (Ch 9); 11→11 (Ch 11); 81→12 (Ch 8); 13→13 (Ch 13). Numbers already
used by drafts were kept where free, so Chapters 2–4, 9 and 11 need no edit; Chapters 5–8 still print their
provisional numbers (51, 61, 62, 71, 72, 73, 81) and the editor should replace them using Table F.1.

## Cross-chapter inconsistencies left for the editor (not in files this agent may edit)
- Chapter 5 Table 5.3 marks item 4 (impact break-up) "C", while Chapter 2's L2-DR-01 finds it unverified (Appendix
  B and F use "open"); Chapter 5 item 10 cites 6.92 Vmag, Chapter 4/11 use the 7.0 floor.
- Post-mission > 1 cm estimates differ between Chapter 2/4 (5.30 × 10⁻⁴ / 1.51 × 10⁻³) and Chapter 10
  (3.07 × 10⁻⁴ / 5.48 × 10⁻⁴ expected impacts), from different flux assumptions.
- Chapter 4's ensemble values (natural p50 8.26, disposal p50 4.6, p90 5.41 yr) are the dated forecast, Chapter 5's
  (4.83 / 1.63 / 3.49 yr) the full-cycle method; both are kept and labelled in Chapters 13 and 15 and Appendix B.
- Chapter headings 5–8 use sentence case ("Design for disposal"), the others title case.
- O1 §19.4.1 and Chapter 13 both rely on O1's reading of ISED D19; SOURCES.md flags D19 to be re-read.
- `ch03_lifetime.py` and `ch15_extend_or_dispose.py` are slow (minutes); the build should allow for it.

## Checks
- All numbers in Chapters 13–15 and the appendices come from the scripts named in NUMBERS_ch13/14/15.md, each with
  an independent check. Style pass on all files written (reversal frames, label-colon reveals, stock words, em
  dashes ≤ 1 per 1 000 words, summary closers). No git operations; no files outside those assigned were edited.
