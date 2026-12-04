# CHANGES — Chapter 13 (and appendices, front and back matter, by the same agent)

## 2026-12-01 — Draft pass 1

- Wrote `chapters/13_thermal_testing.md` (about 7 500 words): TB vs TVAC, ECSS-E-ST-10-03C and GEVS §2.6 / App. B
  parameters (Table 13.2, read from GEVS on 2026-12-01), chamber environment simulation with per-face equivalent
  sinks, flight-vs-chamber error, instrumentation, stabilisation (WE13.1), campaign duration (WE13.2), unit test
  levels and system plateaus (WE13.3), EOSAT-1 campaign; 9 problems with answers; figures 13.1–13.3.
- Scripts: `ch13_netlib.py` (independent network model, shared by Ch. 13–15 and App. B), `ch13_test_levels.py`,
  `ch13_stabilisation.py`, `ch13_chamber.py`, `ch13_problems.py`; figure scripts `fig_S2_13_1_profiles.py`,
  `fig_S2_13_2_chamber.py`, `fig_S2_13_3_stability.py`. Numbers in `NUMBERS_ch13.md`.
- Plan deviations: script names follow the drafting instruction (`ch13_*.py`) rather than PLAN.md's `13_*.py`; an
  extra script `ch13_chamber.py` (equivalent sinks and the flight-vs-chamber comparison). The tool `tools/thermnet`
  does not exist; all numbers come from `ch13_netlib.py`, checked against the simulator's measured cases.
- Assumptions: LN2 shroud 100 K; plate conductance 1.0 W/K; 10 K overdrive; 2 h functional test per plateau;
  pump-down 8 h, bakeout 24 h, return 6 h; hot-case AOCS line 8.6 W and battery heat 0.7 W (to match the simulator's
  41.6 W).

## Design-review findings raised (provisional IDs)

- **S2-DR-13** (provisional) — X1 AFTs equal the datasheet ratings, so GEVS protoflight levels lie 10 K outside the
  ratings (Table 13.6). Options: re-base X1 inside the ratings; obtain supplier qualification data; test inside the
  ratings and record the reduced margin as a deviation. Analysis: `ch13_test_levels.py`.
- Supporting evidence for the baseline imager-survival finding (owned in Ch. 8): the imager limits the system cold
  plateau to −12.8 °C on the structure, 5.8 K warmer than the structure's cold-season minimum.

## 2026-12-01 — Last-agent pass: front and back matter, appendices, findings register

- Waited for the other chapter files (all of 01–12 present by 16:07); read their CHANGES and the parts of Chapters 1,
  2, 5, 6, 8, 11 and 12 my chapters depend on, and aligned:
  - environment: Chapters 13–15 use the simulator's hot/cold sets for comparability with [Sim], stated in the text;
    Chapter 2's TM 90-min hot set added to WE15.2 (`ch15_fpa_duty.py`; hold 10.0 %, ready 26.9 %);
  - seasons: WE15.4 corrected to read NUMBER_LOG days 345/95 as days from the TLE epoch (31 July 2027, 23 November
    2026), matching Chapter 2; seasonal result changed (−Y +0.71 K, others −1.0…−2.2 K) and text, problem 15.5,
    NUMBERS_ch15 updated;
  - conductivity: App. B fin check uses Chapter 5's NIST value 154.4 W/m·K;
  - solver: Chapters 13–15 state that `ch13_netlib.py` is a second implementation beside Chapter 6's reference solver,
    with its load convention (AOCS 12 W; hot case 8.6 W).
- Wrote `00_front_matter.md`, `91_appendix_a_constants.md`, `92_appendix_b_derivations.md` (checks in
  `appB_checks.py`), `93_appendix_c_tools.md`, `94_appendix_d_eosat1_model.md` (tables from `appD_model_tables.py`),
  `95_appendix_e_glossary.md`, `96_appendix_f_design_review_register.md`, `99_back_matter.md` (modelled on O1's).
- Renumbered all findings into Appendix F (final IDs S2-DR-01 … S2-DR-18). Map from provisional IDs:
  01/96/15a → 01 (OBC red-high); 02/52/94 → 02 (imager survival); 03 → 03 (environment sets); 04 → 04 (−Z back
  coupling); 05 → 05 (wing–body radiation); 51 → 06 (battery radiative coupling); 53 → 07 (FPA heat routing);
  91 → 08 (FDIR duty limits on battery heater); 92 → 09 (6 W vs 8 W); 99 → 10 (sim duty limit stops stuck heater);
  95 → 11 (imager hot margin, continuous hot imaging); 93 → 12 (array surplus discarded); 13 → 13 (AFT = ratings);
  15b → 14 (limits inconsistent); 15c → 15 (rate monitor); 15d → 16 (heater-power limit); 15e → 17 (imaging duty);
  15f → 18 (stuck battery heater protection).
  Chapters 13–15 and the appendices use the final IDs. **Chapters 1–12 still carry their provisional IDs** (this agent
  may not edit them): the editor should apply the map above to Chapters 1, 2, 4, 7, 8, 9, 10, 11, 12.
- Plan deviation: an Appendix F (findings register) was added to the five appendices of PLAN.md, as the drafting
  instruction requires; PLAN.md itself not edited (outside the files assigned).
