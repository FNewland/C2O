# CHANGES — Chapter 2 (drafting pass 2026-12-01 to 2026-12-03)

- Wrote `chapters/02_debris_environment.md` (≈6 300 words): population by size class (DISCOS2026, dated),
  open-catalogue counts, residence-weighted density derivation, flux with finite-size cross-section and
  inclination-dependent relative speed, Poisson probability, one-shell source–sink model with critical density,
  ESA trend indicators, WE 2.1 (Table 2.1) and WE 2.2; 8 problems with answers.
- Data: Orrery is not on this machine, so shell densities come from GCAT (McDowell, CC BY 4.0). First run used
  `satcat.tsv`, whose orbits are registration/injection orbits; the comparison with O3's published 450–475 km
  value (6 226 objects) exposed a factor-10 error. Switched to `tsv/derived/currentcat.tsv` (1 Dec 2026):
  5 707 objects, −8 % against O3's 13 Nov value. Extract committed as `data/gcat_inorbit_20261201.csv` (1.6 MB).
  New source GCAT2026 in `SOURCES_ch02.md` (verified by WebFetch of the catalogue page).
- Plan deviation: WE 2.1 uses finite-size cross-sections (√a + √A_j)²; the plan's N = S·v·A·t is shown as the
  point-target limit, two to three orders of magnitude lower. Intact-object area 10 m² [ASSUMPTION], with 1 and
  30 m² sensitivity.

## Design-review finding L2-DR-01 (provisional number; editor to renumber)

ESSB-ST-U-007 5.4.2.3 a.2 (cumulative collision probability with objects > 1 cm, end of life to re-entry,
< 10⁻³) is not assessed in the configuration or O1. Screening estimate (catalogue + 1–10 cm population scaled
from catalogued fragments by 140.4, tumbling area 0.214 m², intact objects 10 m²): disposal orbit 5.30 × 10⁻⁴
(CIRA mean) and 1.51 × 10⁻³ (× 0.35); natural decay 3.67 × 10⁻³ and 1.04 × 10⁻². Dominated by the intact
constellation population below 513 km; sensitive to the assumed intact area (2.80 × 10⁻⁴ to 3.99 × 10⁻³ for
the disposal orbit at × 0.35). Options in §2.5: MASTER/DRAMA assessment (Ch 5), agree counting of manoeuvrable
objects, shorter post-mission phase (Ch 6, propellant-limited), or record for non-ESA licences. Ch 9 should take
this up.
