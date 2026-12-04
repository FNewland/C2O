# S8 Chapter 2 — Changes

## 2026-12-01 — Pass 1: first draft

- Wrote `chapters/02_spectrum_frequency_plan.md` (about 7 200 words): sections 2.1–2.5 as PLAN.md plus 2.6 verification; Worked Examples 2.1 (coherent check), 2.2 (Doppler from SGP4-propagated TLE, 103 passes in 48 h), 2.3 (oscillator and acquisition budget, added), 2.4 (occupied bandwidth by two definitions); eligibility test for the beacon in §2.2.4/§2.5; 8 problems with answers.
- Scripts: `ch02_doppler.py` (sgp4; skyfield is not installed, so TEME→Earth-fixed is done by GMST rotation), `ch02_frequency_plan.py`. Numbers in `NUMBERS_ch02.md`.
- Figures: `fig_s8_02_1_allocations.py` (simplified Article 5, with a zoom on the 2200 MHz edge), `fig_s8_02_2_doppler.py`, `fig_s8_02_3_rung_spectra.py` (analytic raised-cosine spectra rather than smo_rfsim samples, to keep the analysis independent of simulator code).
- Findings (provisional, range 2x):
  - **S8-DR-21** Both S-band carriers sit on the lower edges of their allocations (2200.0 MHz downlink: HIGH emission 49.8 kHz below the band, 54.2 kHz with TCXO; 2025.0 MHz uplink: 2.7 kHz below, 50.6 kHz with Doppler pre-compensation). Options: coherent pair moved inside (e.g. 2205.0 / 2030.4375 MHz), non-coherent pair moved inside, or keep for teaching with caveat. New finding not in PLAN.md; touches L1 and Ch 15.
  - **S8-DR-22** Non-coherent 2025.0/2200.0 pair with ranging telemetry (= plan Q4, E6).
  - **S8-DR-23** UHF beacon in the amateur-satellite band for a non-amateur mission (= plan Q5, E12; shared with L1).
- Noted: the configured "occupied bandwidth" (1+α)Rs is not the ITU 99 % occupied bandwidth (0.864 of it at α = 0.35); the manual's "symbol rate" column is the uncoded rate. TCXO ageing of 1 ppm/yr is an assumption; with it the ±60 kHz window of E5 has 2.0 kHz left at end of life.
- SFCG recommendations and the 5 MHz per-mission figure remain uncited (not verifiable), as SOURCES.md says.
