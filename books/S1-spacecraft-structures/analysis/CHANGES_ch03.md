# S1 — Change log, Chapter 3

## 2026-12-01 — Drafting pass (chapters 1–4 agent)

**Written.** `chapters/03_materials_and_processes.md` (about 7 900 words). Sections 3.1–3.10 per PLAN.md (§3.7.4 thermal
mismatch added; §3.10 verification statement). Worked examples 3.1 (CLT, FR-4 vs CFRP stowed panel), 3.2 (outgassing
screen and bound), 3.3 (A286 in 7075 thermal mismatch), 3.4 (frame material weighted trade with SCC gate and sensitivity).
Eight problems with answers.

**Scripts.** `analysis/ch03_materials.py`; numbers in `analysis/NUMBERS_ch03.md`. New/extended references in
`analysis/SOURCES_ch03.md` (MIL-HDBK-5J added, existence only; NASA-RP-1228 content read and recorded).

**Figures.** fig_s1_03_1_material_chart, fig_s1_03_2_clt, fig_s1_03_3_galvanic (from the NASA RP-1228 ranking, which was
read, instead of ECSS-E-HB-32-20, whose PDF had no text layer), fig_s1_03_4_rail.

**Plan deviations and limits.**
- Material properties are typical values recorded as assumptions (NUMBERS_ch03 N3.1), stated as such in the chapter
  opening and in Table 3.1. No open controlled source of allowables could be read this pass (ECSS-E-HB-32-20 PDF had no
  text; MIL-HDBK-5J PDF too large to fetch). Appendix A must replace them.
- WE 3.3 (outgassing): the NASA database is interactive only, so no TML/CVCM values were retrieved; the example gives the
  screening record as a template (Table 3.2) and computes the outgassing bound at the CDS limits instead.
- Worked examples renumbered to follow section order (PLAN: 3.1 trade, 3.2 CLT, 3.3 outgassing, 3.4 mismatch; chapter:
  3.1 CLT, 3.2 outgassing, 3.3 mismatch, 3.4 trade in §3.9).
- The trade gives every candidate the same specific-stiffness score because the four alloys differ by 1.6 % in E/ρ.
