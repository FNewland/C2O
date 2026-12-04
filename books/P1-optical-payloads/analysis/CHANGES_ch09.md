# CHANGES — Chapter 9 (Ocean colour from a small satellite)

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/09_ocean_colour.md` (about 7 200 words): learning objectives, §9.1–9.7 per PLAN.md, three
  worked examples (WE 9.1 NIR noise through atmospheric correction; WE 9.2 glint fraction of the swath; WE 9.3
  aggregation for front detection), three tables, four figures, summary, nine problems with answers.
- Scripts: `analysis/ch09_instrument.py` (shared EOSAT-1 instrument model for Ch. 9–11; reproduces H1–H3
  exactly), `analysis/ch09_ocean_colour.py`, `analysis/ch09_glint.py`. Numbers in `analysis/NUMBERS_ch09.md`.
- Figures: `fig_P1_09_1_lw_noise_vs_snr`, `fig_P1_09_2_ac_noise`, `fig_P1_09_3_glint`, `fig_P1_09_4_resolution_snr` (glint and resolution swapped from the plan order to follow the text).
- Plan deviations: Fig 9.1 is a noise-versus-SNR chart in place of the TOA-components bar chart (no verified open
  source for per-component TOA radiances was available; IOCCG-13 gives only the water-leaving share). Fig 9.3 is a
  glint map in place of a HawkEye Level-2 image (redistribution not cleared; the SeaDAS exercise in §9.7 uses the
  data from NASA directly). WE 9.4 (glint window) is merged into WE 9.2. Script names follow the `chNN_` pattern.
- No new references; Cox–Munk glint statistics are attributed through the KAY2009 review. The solar irradiance ratio
  uses a 5772 K blackbody (stated as an assumption; the TSIS-1 spectrum remains unverified).
- Cross-check with Chapter 2: `ch02_sun_glint.out` gives the same minimum glint angles (12.1, 12.8, 6.2 deg, east
  side). Note for the Chapter 2 author: PLAN.md WE 2.4 expected the glint "west of nadir"; both scripts place it east
  of the track for the 10:01 ascending node.

### Design-review findings (provisional numbers; the last agent renumbers)

- **P1-DR-31** Single NIR band for atmospheric correction (IOCCG-13 §4.8.1 requires two). Aerosol exponent error
  0.5 gives a 30.7 % error in Lw(443). Options: fifth band; external aerosol type; restrict claims to fronts and
  relative indices. Recommended: relative/front products as baseline, external aerosol for absolute products, fifth
  band as a change request.
- **P1-DR-32** Glint covers 37–54 % of the daylit swath at 5 m/s (east side) with no imaging roll and a 10:01 node.
  Options: westward roll; flag and NIR-based deglint; seasonal/latitude target planning. Recommended: flag + planning;
  roll to be assessed with S4.
- **P1-DR-33** Diffraction alone puts 1.53 % of Lw(443) into water 3 km from a cloud at Lmax; 1 % reached at 4.59 km;
  correction hampered by cloud saturation (X-08, Q3). Recommended: 5 km cloud buffer; carry into Q3.
