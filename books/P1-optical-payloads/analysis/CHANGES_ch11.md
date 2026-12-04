# CHANGES — Chapter 11 (The payload data chain and compression)

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/11_data_chain.md` (about 5 800 words): §11.1–11.6 per PLAN.md, four worked examples
  (compression of synthetic scenes; packet/CFDP overhead; strips per day; a product set that closes the budget),
  three tables, four figures, summary, eight problems with answers.
- Script `analysis/ch11_data_chain.py` (fixed seed); numbers in `analysis/NUMBERS_ch11.md`; proposed extensions in
  `analysis/EXTENSIONS_ch11.md` (X-10 4 MiB product definition for Q6, X-11 default near-lossless m = 1, X-12
  SpaceWire rate, A-11 packet assumption).
- Figures: `fig_P1_11_1_data_chain`, `fig_P1_11_2_rate_distortion`, `fig_P1_11_3_packets`, `fig_P1_11_4_data_budget` (order follows the text).
- Plan deviations: compression ratios are computed with an own simplified CCSDS 121 coder and entropy estimates on
  synthetic scenes from the instrument model, because `libaec` is not installed and `tools/eo_imager` and
  `tools/ccsds123_lab` do not exist (TOOL_MAP.md is a plan only). No ratio is taken from BLANES2019. A §11.1.3 on time
  tags and ancillary data was added.
- Uses the series baseline clock drift (12 ppm) and O1 contact statistics (5.6 h/day, 42.5 passes ≥ 10°, standard day).

### Design-review findings (provisional numbers)

- **P1-DR-38** Stated compression ratios (manual 6:1–8:1 over ocean; simulator 3.5) exceed lossless capability
  (ocean ≈ 2.0–2.2, land 1.6–1.7, saturated cloud ≤ 3.4). 3.5 implies a near-lossless limit of 2–4 DN; 6–8 needs
  ≈ 8 DN (26.5 % SNR loss at 865 nm). Recommended: default near-lossless m = 1 (ratio 2.8, 0.26 % SNR loss at 443 nm),
  correct the manual table; larger limits for quick-looks only.
- Proposal for open question Q6 (not a finding): define the 4 MiB image as a 300 m four-band aggregate of
  150 km × 273 km (X-10).
