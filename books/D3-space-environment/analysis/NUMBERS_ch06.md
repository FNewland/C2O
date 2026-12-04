# D3 Chapter 6 — number log

Scripts (run 2026-12-01, in this order): `analysis/ch06_orbit_spectra.py` (writes `analysis/data/ch06_spectra.json`,
log `analysis/ch06_orbit_spectra.log`), `analysis/ch06_dose_depth.py` (`ch06_dose_depth.out.json`),
`analysis/ch06_sector.py` (`ch06_sector.out.json`, `data/ch06_sector_sigma.npy`), `analysis/ch06_problems.py`
(`ch06_problems.out.json`). Software: sgp4 2.27, spacepy 0.7.0 (IRBEM; its IGRF table ends at 2025 and IRBEM
uses the 2025 coefficients for 2026 dates), numpy 2.5, scipy 1.18.

Inputs: TLE from `orbit.yaml` (epoch 2026-08-20T12:00Z), 7 days at 60 s (10 080 points); AP-8 MIN and AE-8 MAX
through IRBEM `fly_in_nasa_aeap1` (field models per ECSS-E-ST-10-04 Table 9-1); track longitudes shifted 19.99° east
(0.3°/yr × 66.64 yr, ECSS-E-ST-10-04 9.2.1.1e NOTE); design life 3 yr (`eps.yaml`), active phase 2 yr (`prop.yaml`);
ESP model (ECSS-E-ST-10-04 Annex B.6, Table B-8); years of high activity by the Annex B.1 rule (Cycle 25 maximum
2024.5, active 2022.0–2029.0); Størmer vertical cutoff 16/L² GV (eq. B-14) with IRBEM McIlwain L (IGRF, no
external field; open field lines treated as zero cutoff).

## Spectra (C)

| # | Quantity | Value | Unit | Check |
|---|---|---|---|---|
| 6-1 | Orbit-average AP-8 MIN flux > 10 / > 30 / > 100 MeV | 25.1 / 18.4 / 8.69 | cm⁻² s⁻¹ | Monotonic; 7-day vs 1-day mean of derived SEU rate agree to 1.7 % (7-4); Chapter 3's separate run (`ch03_trapped_spectra.py`, same IRBEM call) gives identical orbit averages, confirming the implementation (not an independent physics check) |
| 6-2 | Orbit-average AE-8 MAX flux > 0.5 / > 1 / > 2 MeV | 7.95 × 10³ / 2.47 × 10³ / 461 | cm⁻² s⁻¹ | AE-8 returns zero above 6 MeV here (C) |
| 6-3 | 3-yr trapped fluence p > 10 MeV; e > 1 MeV | 2.38 × 10⁹; 2.33 × 10¹¹ | cm⁻² | flux × 9.467 × 10⁷ s (C) |
| 6-4 | Share of > 10 MeV proton flux inside the SAA box (lat −55…10°, lon −110…30°) | 99.8 | % | PLAN expectation > 90 % confirmed (C) |
| 6-5 | Fraction of time with > 10 MeV proton flux above 1 cm⁻² s⁻¹ | 6.8 | % | (C) |
| 6-6 | Share of > 1 MeV electron flux at \|lat\| > 55° | 74.7 | % | Outer-belt horns (C) |
| 6-7 | Fraction of time at L > 5 (incl. open lines 0.19 %) | 27.7 | % | ECSS-E-ST-10-04 I.4: between the 50 % and 75 % rules; cutoff applied (stated) |
| 6-8 | Years of high solar activity in the 3-yr / 2-yr window | 2.36 / 2.00 | yr | Annex B.1 arithmetic (C) |
| 6-9 | ESP benchmark: our code vs ECSS Table I-4 (>10 MeV, 90 %, 1/2/3 yr) | 1.97/4.11/6.19 × 10¹⁰ vs 1.97/4.11/6.19 × 10¹⁰ | cm⁻² | All eight checked entries agree to 3 significant figures (C) |
| 6-10 | ESP fluence > 10 / > 30 / > 100 MeV, 2.36 active yr, 95 % | 7.88 × 10¹⁰ / 1.86 × 10¹⁰ / 1.83 × 10⁹ | cm⁻² | Between Table I-4 2- and 3-yr values (C) |
| 6-11 | Orbit-average geomagnetic transmission at 1 / 10 / 30 / 100 / 300 MeV | 0.072 / 0.141 / 0.181 / 0.240 / 0.301 | — | Limiting case: → fraction of time near the poles at low energy; rises with energy. Chapter 4 (dipole constant 14.19 GV for 2026 with a shadow factor) gives 0.159 / 0.198 / 0.253 at 10 / 30 / 100 MeV, 5–13 % higher: consistency item for the editor (C) |
| 6-12 | Same, storm-time cutoff (eq. B-15) | 0.115 / 0.192 / 0.241 / 0.295 / 0.350 | — | Storm raises transmission (C) |
| 6-13 | Transmitted solar fluence > 10 MeV, 3 yr, 95 % vs trapped > 10 MeV | 1.11 × 10¹⁰ vs 2.38 × 10⁹ | cm⁻² | (C) |

## Dose–depth, solid sphere, 3-yr design life, ESP 95 % (C; method conservative for electrons)

| # | Depth (mm Al) | Trapped p | Trapped e | Solar p | Brems. | Total | Semi-inf. slab |
|---|---|---|---|---|---|---|---|
| 6-14 | 1.0 | 458 | 20 202 | 3 824 | 1.7 | 24 485 | 5 198 |
| 6-15 | 2.5 | 296 | 4 924 | 1 599 | 2.2 | 6 821 | 1 283 |
| 6-16 | 5.0 | 237 | 946 | 768 | 2.4 | 1 953 | 358 |
| 6-17 | 10.0 | 186 | 13.7 | 340 | 2.5 | 542 | 138 |

Units rad(Si). Check (6-18): proton term at 2.5 mm by a second route — penetrating fluence 1.80 × 10⁹ cm⁻² × mean
residual stopping power 10.26 MeV cm²/g = 296 rad; crude version with S(50 MeV) gives 284 rad (4 % lower) ✓.
Limiting cases: electron term → 0 beyond the 6 MeV AE-8 cut-off (13.7 rad at 10 mm, 0.0 at 15 mm) ✓; slab dose
< sphere dose at every depth ✓. Bremsstrahlung is an upper-bound estimate (half the radiated energy inward,
μ_en/ρ(Si, 0.3 MeV) = 0.02932 cm²/g from NIST, no photon attenuation).

| # | Quantity | Value | Unit | Check |
|---|---|---|---|---|
| 6-19 | Dose shares at 1 mm: e / p / solar | 82.5 / 1.9 / 15.6 | % | (C) |
| 6-20 | Dose shares at 5 mm: e / p / solar | 48.4 / 12.1 / 39.3 | % | (C) |
| 6-21 | Ratio 2-yr / 3-yr total at 2.5 mm | 0.710 | — | Trapped scales 2/3; solar scales with active years (C) |
| 6-22 | Ratio ESP 90 % / 95 % total at 2.5 mm | 0.903 | — | (C) |

## Sector analysis at the OBC (C)

| # | Quantity | Value | Unit | Check |
|---|---|---|---|---|
| 6-23 | Panel areal densities ±X / ±Y / +Z / −Z | 0.508 / 0.519 / 0.531 / 0.664 g/cm² (1.88 / 1.92 / 1.97 / 2.46 mm Al-eq) | | tcs.yaml node masses ÷ face areas (C) |
| 6-24 | Modelled mass | 5.84 | kg | Panels 1.49 kg + boxes 4.35 kg; < 70 % of 12.0 kg dry → conservative per ECSS-E-ST-10-12 5.4b |
| 6-25 | Minimum areal density along any ray | 0.508 g/cm² = 1.88 mm Al-eq | | Normal to ±X (C) |
| 6-26 | Rays below 2.5 mm Al-eq; their dose share | 24.7 %; 75.6 % | | (C) |
| 6-27 | Sector dose at OBC, 3 yr, 95 % | 2 907 | rad(Si) | Upper bound: solid sphere at minimum thickness 10 613 rad ✓; 1 800-ray run 2 914 rad (0.2 %) ✓ |
| 6-28 | Same, walls only (no internal units) | 6 414 | rad(Si) | Six-face hand estimate with normal thicknesses 10 306 rad ≥ ray trace (normal paths are shorter) ✓ |
| 6-29 | Sector dose, 2 yr, 95 % / 3 yr, 90 % | 2 070 / 2 613 | rad(Si) | (C) |
| 6-30 | Dose share by exit face +X / −X / +Y / −Y / +Z / −Z | 55.9 / 1.5 / 21.1 / 21.1 / 0.3 / 0.1 | % | −X shielded by the propulsion module (C) |
| 6-31 | Part rating for RDM 2 | 5.8 | krad(Si) | 2 × 6-27 (C) |
| 6-32 | RDM achieved by 10 / 20 / 50 / 100 / 300 krad parts | 3.4 / 6.9 / 17 / 34 / 103 | — | (C) |
| 6-33 | Option A: all faces to 2.5 mm Al-eq: added mass; dose | 0.43 kg; 1 919 rad | | (C) |
| 6-34 | Option B: OBC enclosure +0.62 mm Al (0.167 g/cm², 0.0396 m²): mass; dose | 0.066 kg; 2 029 rad | | Extra path added at normal incidence (lower bound on benefit) (C) |
| 6-35 | Six-face solid angles from the OBC: ±X / ±Y / ±Z | 0.344 / 0.112 / 0.044 each | of 4π | Sum = 1.000 ✓ |
| 6-36 | 0.5 mm W spot shield under +X panel (semi-infinite slab): dose before/after; factor; mass 20 × 20 mm | 2 052 / 309 rad; 6.6; 3.86 g | | W treated as its areal density in Al (sector-method assumption; ECSS-E-ST-10-12 6.2.3a.3 caveat) (C) |

Assumption register: `[ASSUMPTION: internal-unit layout of Table 6.3]`, `[ASSUMPTION: homogeneous unit boxes]`,
`[ASSUMPTION: straight-ahead CSDA for electrons]`, `[ASSUMPTION: brems half-inward, no attenuation]`.
