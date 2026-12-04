# Chapter 15 — changes log

## 2026-12-01 — drafting pass (last agent of the volume)

- Wrote `chapters/15_nonconformances_records.md` (≈6 700 words; 8 problems with answers): NCR process of ECSS-Q-ST-10-09C Rev.1 (detection, Annex A fields, internal/customer NRB, major/minor, five dispositions, corrective/preventive action, close-out, NCTS); critical items (ECSS-Q-ST-10-04C Annex C, lifecycle PDR→AR, retention rationale); alerts (Q-ST-10C Rev.1 cl. 5.2.9); lessons learned (NASA OIG IG-12-012 with Wilson intervals); OTS items (Q-ST-20-10C); logbook and EIDP (Q-ST-20C Rev.2 Annex B); link to O1; EOSAT-1 NCRs from the configuration history (battery heater thermostat; `wheels_enabled` latch) and the 20-item CIL with burn-down.
- Script `analysis/ch15_ncr_cil.py` (imports `ch05_fmeca.py` so the CIL follows the FMECA); numbers in `NUMBERS_ch15.md`; sources read in `SOURCES_ch15.md` (no new keys).
- Figures: `fig_d4_15_1_ncr_lifecycle`, `fig_d4_15_2_cil_burndown`.
- **Plan deviations.** (1) `analysis/data/eosat1_cil.yaml` not created (the CIL is built in the script from the Chapter 5 worksheet, avoiding a second copy). (2) Three CIL candidates added beyond the FMECA (Ch 13 harness item, battery and wheel limited life). (3) The NCRs are presented as illustrative flatsat NCRs; dates and people are not given.
- No new design-review finding.
- House-style pass done.
