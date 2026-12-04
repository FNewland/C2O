# P1 Ch. 14 — Changes

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/14_commissioning_handover.md` (about 6 800 words): power-on and outgassing period, cooler start
  and margin baseline, first light as an end-to-end test, acceptance criteria for COM-009/010/012/011; on-orbit
  dark, SNR, MTF, geolocation, registration and site radiometry; trending; readiness gates and limits, imaging
  planning rules, a proposed FDIR rule for loss of FPA regulation; lessons from HawkEye, OLI and MSI. Worked
  examples 14.1–14.4; 8 problems with answers.
- Scripts: `ch14_onorbit_snr.py`, `ch14_geolocation.py`, `ch14_constraints.py`, `ch14_problems.py`; results in
  `NUMBERS_ch14.md`. Trend statistics agree with Ch. 10 §10.5.1 (31 months, 0.193 %/yr after 3 years).
- Figures: `fig_P1_14_1_commissioning`, `fig_P1_14_2_trend`, `fig_P1_14_3_constraints`.
- Ch. 10 findings on COM-011 (dark limits, desert saturation, lunar scan) are cited, not duplicated.

### Design-review findings (provisional IDs; final IDs in Appendix F)

- **P1-DR-14a** — Manual 06 §3.2/§7.1 allow imaging in AOCS NOMINAL or FINE with attitude error < 0.5°
  (4476.9 m, 134 GSD); the payload model refuses a capture unless FINE_POINT with total error < 0.05° (447.7 m),
  as COM-012 states. Recommendation: align the manual with the capture gate. Related to P1-DR-07a (Ch. 7).

No new references; no files outside the volume changed; no git commit.

## 2026-12-01 — Pass 1 (last agent of the volume): front matter, appendices, back matter, register

- Waited for all chapter files (01–14) and read every `CHANGES_ch*.md` and `EXTENSIONS_ch*.md`.
- Wrote `chapters/00_front_matter.md` (title page, How to Use This Book, EOSAT-1 and its imager, numbers,
  conventions, Using This Book with the C2O Tools), `91_appendix_a_baseline.md` (configuration values,
  series values, extensions with final IDs X-10…X-16 and A-03…A-05, 13 inconsistencies),
  `92_appendix_b_derivations.md` (14 derivations with checks), `93_appendix_c_tools.md` (software used,
  `testlevels`, validation cases for the unbuilt T15/eo_imager tool with this volume's script results),
  `94_appendix_d_glossary.md`, `95_appendix_e_open_data.md`, `96_appendix_f_design_review_register.md`
  (plan deviation: a sixth appendix, as S2 did, for the register), `99_back_matter.md` (modelled on O1).
- Register: 17 final findings P1-DR-01…17; Ch. 2's P1-DR-01 and Ch. 9's P1-DR-32 (glint) merged as P1-DR-03.
  Chapter texts keep provisional IDs; Appendix F gives the mapping and the safe replacement order for a global
  editor pass (not applied to other agents' chapters, which this agent may not edit).
- Reconciliations made in Ch. 12–13: doubling temperature 7 K (Ch. 5); lens focal coefficient 3.81 ppm/K from
  Ch. 4's singlet (new finding P1-DR-12b → P1-DR-16: titanium barrel narrowly fails S2's imager range; Ch. 4's
  ±8.6 K lens requirement against S2's ±13.5 K); front element 56.3 mm from Ch. 3's layout (baffle lengths
  updated); bench MTF requirement derived from Ch. 1 PLR-08 and Ch. 7 smear/jitter (0.2919); verification
  matrix rows keyed to PLR-01…12; on-orbit trend 31 months matches Ch. 10.
- Open for the editor: chapter-title capitalisation differs between chapters (Ch. 1–8 title case, Ch. 9–14
  sentence case); provisional DR IDs in chapter texts; extension IDs to merge into EOSAT1_EXTENSIONS.md.
