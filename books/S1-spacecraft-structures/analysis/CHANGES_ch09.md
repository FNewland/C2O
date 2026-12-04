# CHANGES_ch09 — Chapter 9, Random vibration, sine and shock response

## 2026-12-01 — first draft

- Wrote `chapters/09_random_sine_shock.md` (about 7 900 words): sections 9.1–9.7 as PLAN.md, four worked examples,
  five figures, five tables, summary and eight problems with answers.
- Scripts: `ch09_psd.py` (shared spectra and SDOF helpers, also used by Ch. 10–11), `ch09_random_response.py`,
  `ch09_fatigue.py`, `ch09_sine.py`, `ch09_srs.py`, `ch09_problems.py`; results in `out/ch09_*.json`; numbers in
  `NUMBERS_ch09.md`. Figures `fig_s1_09_1`–`fig_s1_09_5` (scripts import `figures/scripts/_style.py`).
- Headline results: WE 9.1 imager 13.72 g rms Miles / 13.73 exact, 41.2 g 3σ, 444 N (reproduces H5); 503 N at the
  384.7 Hz bracket allocation (matches Ch. 13); WE 9.2 stowed panel on the 12-point grid 127.96 Hz (Ch. 6 127.97 Hz),
  largest point load 28.8 N 3σ (45.7 N at Q 25), base reaction 39.7 N rms; WE 9.3 bolt fatigue damage 2.2e-14,
  allowable stress 410× actual; sweep effects within 2 % at EOSAT-1 rates; WE 9.4 synthetic shock within −2.4/+3.4 dB
  of the E-05 SRS.

**Plan deviations.**
- WE 9.2 uses Chapter 6's adopted twelve-point FR-4 panel (S1-DR-22) with an independent Ritz implementation; an
  extra Fig 9.5 shows its first mode. WE 9.3 uses Chapter 7's M2.5 hinge-bracket bolts (S1-X7-02).
- WE 9.4 compares a synthetic shock with the E-05 SRS but does not quantify dispenser attenuation; S1-DR-02 (Ch. 2)
  stays open.
- `tools/randvib/` does not exist; the chapter says so and uses the scripts.

**Observation for Chapter 8 / editor (not a DR).** The twelve-point panel's first mode carries only 11.6 % of the
panel mass; the mass-dominant mode is 189.5 Hz with 67.9 %. Chapter 8 (and Chapter 10) model each wing as one
oscillator at 127.97 Hz with the whole mass, which is conservative for the first-mode requirement.

**Assumptions introduced:** snubber stiffness 1e6 N/m (sensitivity only); bolt load factor 0.2; illustrative S–N
curve N = 1e6 (100 MPa/S)^5; exposures 60 s acceptance and 120 s flight at MPE; life factor 4.
