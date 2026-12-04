# P1 Ch. 6 — Changes

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/06_radiometry.md` (about 5 300 words): radiometric quantities, etendue, units; scene and TOA
  decomposition; reference radiances (Ltyp, Lhigh, Lmin, Lmax from IOCCG-13 Table 4.1, refetched and confirmed
  2026-12-01); camera equation by etendue and exact-cone routes; transmittance budget behind X-05; SNR,
  aggregation, NEΔL (IOCCG-1 targets); saturation and the short-dwell alternative; ADC gain; SNR vs solar
  zenith and latitude; 1σ uncertainty budget (Table 6.6). Worked examples 6.1–6.5; 7 problems with answers.
- Script `analysis/ch06_radiometry.py` (R1–R8), asserting equality with H3; `NUMBERS_ch06.md`.
- Figures: `fig_P1_06_1_signal_chain`, `fig_P1_06_2_ltyp`, `fig_P1_06_3_snr_aggregation`, `fig_P1_06_4_well_fill`.
- Chapter is below the plan's 8 000-word estimate (the plan itself suggested trimming Ch. 6 toward 7 000).

### Corrections and findings

- **X-08 correction** (`EXTENSIONS_ch06.md`): the "2.7 × Ltyp(443)" saturation multiple is the Lmax fill in full
  wells; computed saturation is 3.52/2.23/4.80/19.57 × Ltyp. All bands stay linear above IOCCG-13 Lhigh
  (margin ≥ 1.45), which meets IOCCG-13 §4.8.1's no-saturation-below-Lhigh rule. Not raised as a DR because it
  is an internal correction of this volume's own extension.
- At 300 m the 443 nm NEΔL (0.075) misses even IOCCG-1's 0.05 minimum; at 1 km all bands meet the targets.
  Reported in text; no DR (consistent with the 1 km open-ocean requirement).
- The 560 nm band uses the 555 nm Ltyp; interpolation gives 3.1 % less (carried to Ch. 8).

### Assumptions

- θref = 30° for Ltyp (Ch. 2 gives SZA 29.7° at the equator at equinox) with cos θs scaling; constant local
  time for the latitude band. Transmittance-budget terms and most uncertainty-budget terms are assumptions,
  labelled as such in the tables.

No new references; no files outside the volume changed; no git commit.
