# P1 Ch. 8 — Changes

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/08_spectral_design.md` (about 5 500 words): band rationale; EOSAT-1 vs IOCCG-1 channels and
  IOCCG-13 widths (IOCCG-1 band sets refetched and confirmed 2026-12-01); interference-filter angular shift with
  cone averaging; strip/butcher-block filters and the line-spacing derivation; filter wheels; dispersive
  spectrometers; spectral response and out-of-band leakage; band-to-band registration and its budget;
  polarisation sensitivity (IOCCG-13 §4.7.8, §4.8.4.2); band-width reconciliation. Worked examples 8.1–8.4;
  8 problems with answers.
- Script `analysis/ch08_spectral.py` (S1–S6, Sx); `NUMBERS_ch08.md`.
- Figures: `fig_P1_08_1_bands`, `fig_P1_08_2_filter_shift`, `fig_P1_08_3_fpa_layout`, `fig_P1_08_4_filter_layouts`.
- New EOSAT-1 values in `EXTENSIONS_ch08.md`: line spacing 165 µm (30 px), filter gap 0.30 mm, dead zone 50 µm,
  edge CRA ≤ 5°, 865 nm blocking ≤ 1.3 × 10⁻⁴ over 400–700 nm.

### Plan deviations

- Fig 8.4 compares EOSAT-1 strip filters, a Dove-class split frame, a SuperDove-class butcher block and a
  filter wheel; HawkEye is not drawn because its focal-plane filter arrangement was not verified in an open
  source this pass (HawkEye appears in the text only with its verified band range and GSD).
- WE 8.2 uses a 5° edge CRA allowance (assumed) alongside Ch. 3's telecentric model (0°) and the
  non-telecentric 14.93° case. Cone-mean shifts differ from Ch. 3's script by ≤ 0.2 nm (different pupil sampling).

### Findings

- **P1-DR-08a** — Band widths: manual 20/35/30/40 nm vs `payload_basic.py` 20/20/20/40 nm; with 35 nm the green
  band reaches 10.5 nm into the 567–637 nm water-vapour band (IOCCG-1). Options: adopt manual widths in the
  simulator; adopt model widths in the manual (SNR 1 km 2943 / 2115, still ≥ spec); 20 nm green with 30 nm red
  (recommended). Formalises `NUMBERS.md` discrepancy 3 / X-06.
- Design result (not a baseline problem): a 0.1 % visible leak in the 865 nm filter gives a 6.4 % ocean
  radiance error while meeting IOCCG-13's "< 1 % of total response" metric; blocking requirement added.
- Registration needs GPS altitude in processing (TLE-only altitude gives 0.213 px > 0.2 px goal).

No files outside the volume changed; no git commit.
