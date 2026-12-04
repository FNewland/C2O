# CHANGES — Chapter 14 (Testing AOCS hardware on the ground)

## 2026-12-01 — first drafting pass

- Wrote `chapters/14_hardware_testing.md` (about 6 300 words): what ground tests prove; wheel run-down, torque and current tests; rod dipole; gyro Allan record length and temperature; tracker and sun-sensor stimulators; Helmholtz cage design (WE14.1); residual dipole (WE14.2); air bearing (WE14.3); polarity chain (WE14.4, Table 14.1); system functional tests. 9 problems with answers.
- Scripts: `ch14_helmholtz.py` (Biot–Savart, square and circular pairs, three closed-form checks), `ch14_unit_and_bench.py`. Numbers in `NUMBERS_ch14.md`.
- Figures: `fig_S4_14_1_helmholtz`, `fig_S4_14_2_airbearing`, `fig_S4_14_3_polarity`.
- Plan deviations: WE numbering (WE14.2 is residual dipole, WE14.3 air bearing, WE14.4 polarity); added a wheel run-down test as a parameter and bearing-health test; facility kept generic (PLAN open question 8 unresolved).
- Assumptions stated in text and log: local field to null 60 µT, 50 turns per coil, 50 µT representative field.
- No new design-review finding: the chapter uses findings from Chapters 4–6 (residual dipole dominance, field sign S4-DR-03 is referenced in Chapter 15) and sets the in-orbit sign check that Chapter 15's S4-DR-15b proposes.
- No new sources; no new EOSAT-1 extensions.
