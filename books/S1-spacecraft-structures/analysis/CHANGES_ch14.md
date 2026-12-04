# S1 — Change log, Chapter 14

## 2026-12-01 — Drafting pass (agent for Chapters 12–14, appendices, front and back matter)

**Written.** `chapters/14_correlation_closeout.md` (about 6 400 words): §14.1–14.8 per PLAN.md, four worked examples
(14.1 correlation, 14.2 update, 14.3 final margins, 14.4 handover), six tables, three figures, eight problems with answers.

**Scripts.** `ch14_correlation.py` (Ch. 8 X model with rail-end springs; synthetic test stated as such), `ch14_final_margins.py`,
`ch14_handover.py`, `ch14_problems.py` → `out/ch14_*.json`; `NUMBERS_ch14.md`.

**Figures.** fig_s1_14_1_mac, _2_freq_corr, _3_vmatrix.

**Results and checks.** Rigid-spring limit reproduces Ch. 8 WE 8.1 to all digits. Before update the 49.8 %-mass mode is 8.1 %
off (fails 5 %) and XOR off-diagonal 0.114 (fails 0.10) while all MAC ≥ 0.925; after update all Δf ≤ 0.11 %, MAC ≥ 0.998, XOR
0.028. Three of four parameters recovered within 4.5 %; k_θ unidentified (sensitivity ≤ 0.019; scan shows 0.05–0.4 fit within
0.33 %). Final margins with K_M 1.0: all ECSS-chain margins rise (rail end +42.97 equals Ch. 4's direct value); the tie line
(factor 2, no K_M) falls from +1.17 to +1.12 because the update stiffens the wing hold-downs. Verification matrix: 15
requirements (STR-01–12 from Ch. 1; STR-13–15 added from Ch. 12). Handover: no structural slew limit (root moment 1.11 mN·m);
deployed-wing settling 35 s at assumed ζ = 0.01.

**Plan deviations.** The synthetic test perturbs the stick model of Ch. 8 instead of the Ch. 10 FE model (keeps the
correlation reproducible without CalculiX). The WE 8.4 slew constraint of the plan becomes "no structural limit" plus a
settling recommendation.

**Design-review findings.** None new; the chapter uses the final IDs of Appendix E.

Nothing outside the named files was changed. No git commit.
