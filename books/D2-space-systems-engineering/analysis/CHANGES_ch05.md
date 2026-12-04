# CHANGES — Chapter 5 (Interface Management and ICDs)

## 2026-12-01 — first draft
- Wrote `chapters/05_interface_management.md` (≈7 300 words): sections 5.1–5.6 per PLAN, worked examples 5A
  (EPS–payload ICD), 5B (space–ground link, 26.0 dB at 5°), 5C (launch mass line), 7 problems with answers.
- Analysis `analysis/ch05_interfaces.py` (results `NUMBERS_ch05.md`); figures `fig_d2_05_1_n2`, `fig_d2_05_2_icd_life`,
  `fig_d2_05_3_mco` (scripts in `figures/scripts/`, PNG 200 dpi in `figures/out/`).
- Link budget recomputed by hand-coded equations and checked against `sim/tools/link_budget_ladder.py` (run
  2026-12-01): 26.0 dB both ways. MCO facts re-read from the MIB Phase I report (WebFetch, 2026-12-01).
- No new references; all citations are SOURCES.md keys. The series baseline file is cited as an internal document.
- Plan deviations: script named `ch05_interfaces.py` (task naming) instead of a PLAN name; the N² figure uses the
  `IF-` register derived from the configs (PLAN said "reqtrace IR-xxx", tool not built).
- Design-review findings (provisional IDs, to be renumbered):
  - **D2-DR-51** imager line rate/readout (244 Hz, 95.9 Mbit/s) not re-derived at 513 km (matched 210.8 Hz,
    82.9 Mbit/s; 15.7 % over-sampling). Options in §5.6.2. Owner payload/P1.
  - **D2-DR-52** 4 MiB image on the data ICD is 1/24 of the 100.7 MB physical frame (known config abstraction). Owner payload/O1.
  - **D2-DR-53** launch mass line controlled against CDS 12.00 kg, not the 6UXL slot; 0.40 kg excess. Owner V2.
