# Chapter 13 — changes log

## 2026-12-01 — drafting pass (last agent of the volume)

- Wrote `chapters/13_workmanship.md` (≈7 900 words; 10 problems with answers): §13.1 workmanship as a reliability driver (Swartwout 2013 causes), §13.2 soldering (ECSS-Q-ST-70-61C facility, alloys, gold, inspection 4–10× / ≥ 20×, defects, rework), §13.3 crimping and harness (ECSS-Q-ST-70-26C Rev.1 tool control, 75 % pull test, success-run limits of a 3-sample test, MSFC-STD-3012A wire and bundle derating), §13.4 polymerics, §13.5 ESD, §13.6 training and certification on a small team, §13.7 EOSAT-1 PDM harness worked example and inspection checklist.
- Script `analysis/ch13_harness.py`; numbers in `NUMBERS_ch13.md`; sources read listed in `SOURCES_ch13.md` (no new keys).
- Figures: `fig_d4_13_1_joints`, `fig_d4_13_2_crimp`, `fig_d4_13_3_trip_coordination` (13.3 added to the plan's two).
- **Plan deviations.** (1) The plan's "current at 24.0 V minimum OCV" became the Chapter 10 worst-case convention (constant-power loads at their load-shed level, heaters at the 34.0 V OV flag) so that Tables 10.2 and 13.4 agree line by line; the script reproduces `ch10_derating.py` exactly. (2) Crimp pull-force data source (plan: "to be verified") resolved: ECSS-Q-ST-70-26C Rev.1 Table B-1 (typical values) and cl. 5.4.3.2. (3) Wire derating taken from MSFC-STD-3012A (already in SOURCES.md); the ECSS-Q-ST-30-11C Rev.2 wire table was not read.
- **Design-review finding D4-DR-13** (final number; provisional P13A): the payload line's 2.5 A trip exceeds the derated 24 AWG bundle current (2.35 A at 200 °C, 1.53 A at 150 °C); trip/load ratios 1.60–12.73 against the config comment's "about 150 %". The OBC line's 2.0 A threshold is not enforced at all by `eps_basic.py` (non-switchable lines), which is D4-DR-04 (Chapter 5); SEL visibility on the payload line is D4-DR-10 (Chapter 11). Options and recommendation in §13.7.6. Owner S3 with D4.
- Observation for S3: a resistive heater rated 8 W at 28.8 V dissipates 11.15 W at 34.0 V; the simulator bills a constant 8 W.
- House-style pass: reversal frames, label colons, closers, stock words and dashes checked with a script and by reading; fixed.
