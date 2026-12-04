# P1 Ch. 7 — Changes

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/07_mtf_image_quality.md` (about 5 600 words): linear-systems view; component MTFs (diffraction,
  aberration allocation, detector, smear, Gaussian and sinusoidal jitter, defocus, electronics); ECSS-E-ST-60-10
  error indices; pointing error vs stability vs knowledge; the manual's attitude-quality table re-expressed;
  EOSAT-1 budget across/along at Nyquist; along-track oversampling; aliasing; allocations to S4/S1/S2
  (Table 7.3); MTF–SNR trade; slanted-edge method; verification through the life cycle. Worked examples
  7.1–7.5 (7.5 added: re-allocation for along-track 0.3); 8 problems with answers.
- Script `analysis/ch07_mtf_budget.py` (M1–M10), asserting equality with H4; `NUMBERS_ch07.md`.
- Figures: `fig_P1_07_1_mtf_budget`, `fig_P1_07_2_jitter`, `fig_P1_07_3_error_indices` (synthetic attitude
  history generated in the script rather than from `aocs_basic`, stated in the caption), `fig_P1_07_4_slanted_edge`.
- `tools/eo_imager` (`optpay` in TOOL_MAP) does not exist; the slanted-edge estimator is in the script and is
  the prototype for the tool's `edge_mtf` (validation case: 40-trial bias −0.020 on a known MTF of 0.328).
- A-01 kept at 0.75: Chapter 4's WFE budget (60 nm rms) gives mean ratios 0.82–0.88 and worst 0.725.

### Design-review findings (provisional IDs)

- **P1-DR-07a** — Manual 06 §2.4 grades image quality by absolute attitude error but describes smear; 0.1° is
  895 m (26.8 GSD) displacement and no blur (blur needs ~0.09 °/s within a dwell). Options: replace with a
  stability criterion (≤ 0.01 °/s) plus a knowledge criterion (≤ 0.01°, 2.68 GSD) (recommended); relabel as
  geolocation grades; or annotate in O1 cards. This formalises `NUMBERS.md` discrepancy 9 / H6 finding.

No new references; no files outside the volume changed; no git commit.
