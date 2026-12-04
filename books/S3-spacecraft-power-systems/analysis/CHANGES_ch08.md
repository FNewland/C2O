# S3 — Changes, Chapter 8

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/08_power_architectures.md` (≈5 400 words): sections 8.1–8.4, WE8.1 (DET vs MPPT over one orbit
  with the simulator's wing temperatures and bus voltage), WE8.2 (five-option weighted trade with one-at-a-time and
  Monte-Carlo weight sensitivity), 7 problems.
- Scripts: `ch08_det_vs_mppt.py` (simulator run read-only), `ch08_trade.py`, `ch08_problems.py`; `NUMBERS_ch08.md`.
- Figures: fig_s3_08_1_blocks (schematic), fig_s3_08_2_det_point, fig_s3_08_3_det_vs_mppt, fig_s3_08_4_trade.
- Open question 1 answered provisionally: buck MPPT on a battery-clamped 24.0–33.6 V bus (EXTENSIONS_ch08.md), for the
  author's ruling. Finding F6 worked with a recommendation (publish 18 × Vmp(T), correct the "DET" comment). New
  finding F11: the simulator's thermal network puts the sunlit wing mean at 31.6 °C while generation uses 65 °C.
- Plan deviations: the trade has five options (buck-boost added, because the simulator's 32.4 V string needs one); the
  boost option uses 7-cell strings (cold Voc below the bus minimum). Rojas2020 cited for architecture description only;
  its numerical results were not reproduced (the TOOLS benchmark 6 remains open).
- No new references.
