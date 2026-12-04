# CHANGES — Chapter 2 (drafting pass, 2026-12-01)

- Wrote `chapters/02_geomagnetic_field.md` (about 6 000 words): §2.1–2.5 per PLAN, summary, 8 problems with answers.
- Installed open packages for the analysis: `ppigrf` 2.1.0 (IGRF-14 coefficients), SpacePy 0.7.0 (IRBEM), cartopy
  (Natural Earth coastlines for maps). IRBEM's internal IGRF ends at 2025.0 (54 nT rms from IGRF-14 on the track).
- Analysis `analysis/ch02_igrf_track.py`; caches `ch02_track_cache.npz`, `ch02_bmap513.npz`, `ch02_lmap513.npz`
  (the last written by `figures/scripts/fig_d3_02_2_lmap.py` and read by Fig. 4.1). Numbers in NUMBERS_ch02.md.
  Checks: dipole pole/equator ratio; 33.1 % time above 60° invariant latitude vs 33.3 % geometric; 31 vs 30.5
  high-latitude passes; station Lm vs traced field-line apex; bounce-period small-angle limit.
- Figures `fig_d3_02_1_magnetosphere`, `fig_d3_02_2_lmap`, `fig_d3_02_3_bmap`, `fig_d3_02_4_saa_drift` (renumbered in order of first citation).
- SAA working boundary |B| < 23 µT introduced (below the centred-dipole minimum 23.66 µT at the mean radius);
  an analysis convention, not an EOSAT-1 parameter.
- Findings for other chapters/editor (no new DR number): simulator dipole B₀ 5.4 % above the IGRF-14 dipole and no
  SAA (largest error 18.2 µT) — Ch. 13 owns (PLAN Q7); ECSS 0.3°/yr SAA drift approximation exceeds the IGRF-14
  minimum drift (0.24°/yr 2000–2025).
- ECSS-E-ST-10-04 names IGRF-12; the chapter uses IGRF-14 and says so.
- Plan problem 2.6 answered with invariant latitudes; plan problem on 30 MeV gyroradius moved here from Ch. 3.
