# CHANGES — Chapter 13 (Verification Planning and Close-out)

## 2026-12-01 — first draft (agent D2d)
- Wrote `chapters/13_verification.md` (about 7 900 words incl. tables): §13.1–13.6 per PLAN; worked examples 13A (30-line VCD, roll-up at AR), 13B (`sim/tools/power_budget.py` as verification by analysis, run 2026-12-01, exit status 0), 13C (OR-001…003 by demonstration; procedure audit 73 scanned, 0 findings), plus a success-run derivation and the ΔV closure as a CI check; 8 problems with answers.
- Script `analysis/ch13_verification.py` (stores the tool's raw output in `ch13_power_budget_run.json`; `--cached` reuses it); results `ch13_results.json`, `NUMBERS_ch13.md`. The procedure auditor is run in-process with its report redirected to a temporary folder (nothing written in sim/).
- Figures `fig_d2_13_1_vflow`, `fig_d2_13_2_vcd`.
- Extensions: `EXTENSIONS_ch13.md` (nine new requirement IDs for the VCD sample; closure stages).
- Plan deviations: VCD computed by the chapter script (tool T1 `se_trace` not built; TOOLS.md's `reqtrace`). The VCD uses Chapter 2's IDs SR-AOCS-001 and SR-PL-001 for pointing and GSD; an earlier draft used SR-PNT-001/SR-GSD-001, which Chapter 9 §9.8.2 still prints (editor: replace).
- Finding **D2-DR-15** (final; provisional D2-DR-13): the power CI gate checks the `nominal` profile, SR-PWR-001 names `nominal_imaging`. Options (a)–(c); (a) recommended.
- Cross-volume findings shown as open VCD lines (not D2's): SR-THM-001 (S2), SR-WDG-001 and SR-CLK-001 (S6/S7), SR-ITU-001 (L1/S8), SR-CDS-001 (V2/V1), SR-DRAG-001 (S5).
- Cites the series baseline file as `[EOSAT1_SERIES_BASELINE]` (internal document, not in SOURCES.md).
- House-style pass done (reversal frames, stock words, em dashes in prose: none).
