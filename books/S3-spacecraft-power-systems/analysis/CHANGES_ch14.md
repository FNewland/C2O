# S3 — Changes, chapter 14 (pass 1, 2026-12-01)

- Wrote `chapters/14_verification_test.md` (about 7 400 words): verification matrix (WE14.1, Table 14.1), model
  philosophy, test flow; cell lot acceptance, simulators and AM0 calibration, panel tests; WE14.2 flasher measurement
  translated to AM0/28 °C and to orbit power with an uncertainty budget (Table 14.2); deployment tests; WE14.3 cell
  screening and matching criteria derived from the battery sizing (Table 14.3) with an illustrative screening of
  seven NASA PCoE cells; battery acceptance, safety tests, AIT handling; unit and protection tests; SAS and battery
  simulators; WE14.4 SAS programme for a day-in-the-life test (Table 14.4); EMC; environmental sequence; test as you
  fly and the in-orbit baseline. 8 problems with answers.
- Scripts: `ch14_iv_translation.py`, `ch14_acceptance.py` (reads the PCoE data set from outside the repository,
  `--pcoe`), `ch14_ditl_profile.py`, `ch14_problems.py`. Numbers in `NUMBERS_ch14.md`.
- Figures: fig_s3_14_1_test_flow (schematic), fig_s3_14_2_iv_cal, fig_s3_14_3_acceptance, fig_s3_14_4_sas.
- No new references (all keys from SOURCES.md); no new EOSAT-1 values.

## Plan deviations
- WE14.2 is a synthetic measurement (no flight data exist); assumptions stated in the text and NUMBERS_ch14.
- Figure 14.3 uses seven PCoE cells tested at 22–24 °C with ~2 A CC discharges (capacity recomputed to a common
  2.7 V cut-off, EIS Re + Rct), not a flight lot; labelled illustrative.
- WE14.4 applies the wing thermal-network temperature history to every SAS channel (body-panel temperatures pending
  S2).

## Findings
- **DR-25 (new):** COM-001 step 3 expects about 74 W Sun-pointed at end of life; the configuration gives 80.2 W
  (0.300 m² × K_EOL), peak 80.8 W. Card correction for O1.
- WE14.2 implies an inherent factor of 0.964 on the 0.1086 m² actually laid out, against 0.85 on 0.120 m² in
  eps.yaml (same wing power within 2.7 %); noted in Appendix B, not a finding.
- WE14.3: capacity criterion ≥ 3.34 Ah (95.5 % of datasheet), matching ±1.5 %: ties screening to DR-17's 4 % margin.

## Notes for the editor
- Chapters 1 and 3 refer to the verification chapter as "Chapter 15"; it is chapter 14 in the final plan.
