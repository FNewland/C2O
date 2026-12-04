# D3 Chapter 6 — change log

## 2026-12-01 — first draft (agent D3b)

- Wrote `chapters/06_total_ionising_dose.md` (about 7 900 words), 8 problems with answers.
- Scripts: `ch06_orbit_spectra.py` (SGP4 7 d × 60 s; AP-8 MIN/AE-8 MAX via IRBEM `fly_in_nasa_aeap1` with the ECSS
  SAA drift shift; McIlwain L; Størmer 16/L²; ESP with Table I-4 benchmark; writes `data/ch06_spectra.json`),
  `ch06_dose_depth.py`, `ch06_sector.py` (10 000 rays), `ch06_problems.py`. Figures 6.1–6.3.
- Software installed in the workspace: `spacepy` 0.7.0 (pip; provides IRBEM). Its IGRF table ends at 2025.
- Headline: OBC sector dose 2.91 krad(Si), 3 yr, ESP 95 %; RDM 6.9 for 20 krad parts.
- **Design-review finding D3-DR-21** (provisional number): minimum shielding to the OBC is 1.88 mm Al-eq through the
  ±X panels, below X-1's 2.5 mm; options A (0.43 kg walls), B (0.066 kg enclosure), C (restate X-1). See
  EXTENSIONS_ch06.md.
- **Plan deviations:** sector analysis uses 10 000 Fibonacci rays (ECSS-E-ST-10-12 6.2.3a.8 requires ≥ 1800; the
  plan's 12 × 24 = 288 sectors would not comply). Plan problem "recompute for 600 km" replaced by the 2-yr/90 %
  sensitivity problem (a new altitude needs a new IRBEM run; left for a later pass). Tungsten replaces tantalum for
  the spot shield (no PSTAR Ta). Sizing uses the 3-yr design life (series baseline) with 2-yr values reported.
  SPENVIS/OMERE benchmark (check b of the plan) not run here: no access from the workspace; listed as open for
  Appendix C. The H6 published value (ALENA2022) is still unverified; the text says so.
- **Consistency items for the editor:** (1) Ch. 4 uses a computed Størmer constant 14.19 GV (2026 dipole) with a
  shadow factor; Ch. 6–7 use ECSS eq. B-14 (16/L²). Transmission differs by 5–13 % at 10–100 MeV. (2) Ch. 3's
  AP-8/AE-8 orbit averages are identical to Ch. 6's (same method), so Ch. 6 could import Ch. 3's file in a later pass.
- ECSS-Q-ST-60-15 Rev.1 TID MRDM 1.2 noted against X-4's RDM 2 (§6.4.1).
