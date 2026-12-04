# P2 Chapter 5 — changes

## 2026-12-01 — first draft (agent P2b, chapters 5–8)
- Wrote `chapters/05_adc_sdr_processing.md` (≈7200 words), 3 worked examples, 10 problems.
- Scripts: `analysis/ch05_orbit_util.py` (shared SGP4 helper for Ch. 5–8), `analysis/ch05_adc_sdr.py`; log `NUMBERS_ch05.md`.
- Figures: fig_P2_5_1_bandpass, 5_2_ddc, 5_3_cic, 5_4_data_ladder (scripts in figures/scripts/, use shared `p2style.py` read-only).
- Plan deviations: script names follow the chNN_ convention; added Fig 5.4 (CIC response); WE5.1 refines H5 with SGP4 union contact.
- **P2-DR-51 (provisional):** H5's HIGH capacity (370.8 MB/day) is an upper bound; with station overlap (3015 s/day), the 10° HIGH policy and frame/HK overhead the payload capacity is 196.4 MB/day; decoded AIS is 24.4 % of it (H5: 13 %). H5 check (b) compared two sums and could not detect the overlap. Recommend replacing the H5 figure and planning HIGH time between imager and AIS.
- Sources: AD9361 data sheet facts added (`SOURCES_ch05.md`, also covers Ch. 6–8). Extension notes in `EXTENSIONS_ch05.md`.
