# P1 Ch. 13 — Changes

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/13_optical_ait.md` (about 6 400 words): lens assembly and centring, focusing and the depth of
  focus; MTF, radiometric (EMVA 1288 photon transfer), spectral and geometric tests; vibration and TVAC with
  optical checks (levels from `tools/testlevels`); contamination control during test; verification matrix tied
  to Ch. 1 PLR-01…12 and the Ch. 12 ICD; test reports; university test facilities. Worked examples 13.1 (bench
  MTF and collimator removal), 13.2 (photon-transfer plan), 13.3 (focus through TVAC), 13.4 (verification
  matrix); 8 problems with answers.
- Scripts: `ch13_test_uncertainty.py`, `ch13_ptc_plan.py`, `ch13_problems.py`; results in `NUMBERS_ch13.md`.
- Figures: `fig_P1_13_1_through_focus`, `fig_P1_13_2_mtf_bench`, `fig_P1_13_3_tvac_focus`, `fig_P1_13_4_test_flow`.
- Plan deviations: Fig 13.4 (verification matrix excerpt) replaced by the test-flow figure and the matrix is a
  Markdown table (Table 13.2); Fig 13.1 is the through-focus MTF curve; worked examples renumbered in order of
  appearance. The bench MTF requirement is derived from PLR-08 (0.2 incl. smear and jitter) as 0.2919 static.
- EMVA 1288 R4.0 Linear clauses (≥ 50 exposure steps, image pairs, 0–70 % gain regression, 5–95 % linearity)
  confirmed by WebFetch of the document already in SOURCES.md (no new reference).
- No design-review findings raised. No files outside the volume changed; no git commit.
