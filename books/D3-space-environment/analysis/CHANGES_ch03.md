# CHANGES — Chapter 3 (drafting pass, 2026-12-01)

- Wrote `chapters/03_trapped_radiation.md` (about 5 600 words): §3.1–3.6 per PLAN, summary, 8 problems with answers.
- Analysis `analysis/ch03_trapped_spectra.py` using batch IRBEM wrappers in `ch01_04_common.py`
  (`aep8_fly` = fly_in_nasa_aeap1 with Table 9-1 fields; `aep8_flux` = get_ae8_ap8_flux with user B/B₀, L).
- Method aligned with ECSS-E-ST-10-04 9.2.1.1 b/c/e and with `analysis/ch06_orbit_spectra.py` (other agent):
  AP-8 MIN + AE-8 MAX, Table 9-1 fields, 0.3°/yr eastward translation (20.0° for 2026.64). Results agree with ch06 to
  the printed precision.
- Figures `fig_d3_03_1_spectra`, `fig_d3_03_2_ap8_map`, `fig_d3_03_3_ae8_map` (shared helper `_trapped_map_d3_ch03.py`),
  `fig_d3_03_4_timeline` (renumbered in order of first citation).
- **Plan deviations:** (1) Fig. 3.3 shows AP-8/AE-8 MIN/MAX and the modern-field error case instead of AP9/AE9, which
  needs an AFRL account (PLAN Q5 unresolved); AE9/AP9 described qualitatively. (2) The SPENVIS benchmark (±10 %,
  Appendix C) was not run (account needed) — **open item**. (3) `tools/raddose` does not exist; scripts compute
  directly.
- Key result: SAA share of > 10 MeV proton fluence 99.998 % (plan expectation > 90 % confirmed); 78.5 % of
  > 1 MeV electron fluence collected outside the SAA box; modern-field misuse overstates p > 10 by 3.15×.
