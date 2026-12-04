# CHANGES — Chapter 4 (drafting pass, 2026-12-01)

- Wrote `chapters/04_sep_gcr.md` (about 6 500 words): §4.1–4.6 per PLAN, summary, 8 problems with answers.
- Analysis `analysis/ch04_cutoff_transmission.py` (cutoff, transmission, ESP, JPL-type MC, King and S3 cases,
  shielding trade, GCR force field) and `analysis/ch04_let_spectra.py` (PSTAR/ASTAR LET, Barkas Z_eff, worst-day and
  worst-5-minute ion LET flux behind 1 g/cm² Al). ECSS Tables B-10 to B-12 extracted to
  `analysis/data/ch04_ecss_tables_B10_B12.json`.
- Baseline aligned with ECSS-E-ST-10-04 and with `analysis/ch06_orbit_spectra.py`: ESP (Tables B-8/B-9, Table I-4
  reproduced within 0.30 %), active years by eq. B-1 (2.0 and 2.36), cutoff 16/L² (eq. B-14), storm eq. B-15.
- **Plan deviations:** (1) PLAN's vertical Størmer constant 14.9 GV replaced by the ECSS 16 GV (the pure-dipole
  constant is 14.19 GV for 2026, 14.86 GV for 1955; shown as sensitivity, +4.9 %). (2) CRÈME96 GCR and SEP exports and
  the CRÈME geomagnetic-shielding comparison not run (account needed); the ECSS-published CREME-96 ion tables used
  instead. (3) ISO 15390 (closed ISO text) replaced for teaching by the force field with the Corti et al. (2016) LIS,
  protons only; a full Z = 1–92 GCR LET spectrum is an **open item** for Ch. 7/Appendix C. (4) Fig. 4.3 is LET vs
  energy per nucleon instead of a CRÈME LET spectrum; Figs 4.4 (proton spectra) and 4.5 (worst-case ion LET flux)
  added. (5) JPL-type Monte Carlo (SPENVIS parameters) kept as a second statistical route.
- New source CORTI2016 (SOURCES_ch04.md). Assumptions flagged: 3.6 eV per pair; Barkas effective charge.
- No design-review finding. Shielding trade noted for Ch. 6: 90 % → 95 % confidence costs 2.28 kg of Al skin.
