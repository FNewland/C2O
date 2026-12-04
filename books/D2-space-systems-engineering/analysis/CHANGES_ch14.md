# CHANGES — Chapter 14 (Transition to Operations, In-Orbit SE and End of Life)

## 2026-12-01 — first draft (agent D2d)
- Wrote `chapters/14_operations_eol.md` (about 7 000 words): §14.1–14.6 per PLAN; worked examples 14A (ORR evidence, O1 Table 12.4 + three SE lines), 14B (ELR ΔV: vis-viva 34.32 m/s, six-burn perigees, reserve 45.7 m/s at ELR, break at 1.51× design drag), 14C (nine-step in-flight parameter change procedure against the Hitomi findings); 8 problems with answers.
- Script `analysis/ch14_operations_eol.py`; results `ch14_results.json`, `NUMBERS_ch14.md`; extensions `EXTENSIONS_ch14.md` (decommissioning date assumption, ΔV timing, review split, reserve trigger).
- Figures `fig_d2_14_1_handover`, `fig_d2_14_2_dv_reserve`.
- Reconciled with Ch 7 (1.16× is the budget-margin break point; 1.51× the reserve break point; both stated), Ch 9 (CRR finding D2-DR-09 cited), Ch 10 (drag-area finding D2-DR-11 cited). Perigee after burn 2 is 471.7 km; O1 Table 19.3 prints 471 (rounding; not a finding).
- Findings (final IDs; provisional 14/15/16): **D2-DR-16** reserve vs drag; **D2-DR-17** ISED six-month notice 156 d before the ELR; **D2-DR-18** parameter- and memory-writing telecommands without criticality class (Hitomi pattern; owner S7/O1).
- ISED/IADC obligations taken from O1 Chapter 19 (cited as [O1]); no new external source.
