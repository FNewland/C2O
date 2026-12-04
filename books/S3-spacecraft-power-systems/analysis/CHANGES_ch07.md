# S3 — Changes, Chapter 7

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/07_battery_design_safety.md` (≈5 750 words): sections 7.1–7.6, WE7.1 (four sizing cases; governing
  case cycle life with fade, 96.3 Wh), WE7.2 (one failed cell against the ladder), WE7.3 (battery heater duty against
  the simulator's thermal network), 8 problems.
- Scripts: `ch07_battery_sizing.py`, `ch07_cell_failure.py`, `ch07_heater.py` (simulator run read-only, TCS nodes logged
  through a subclass), `ch07_problems.py`; `NUMBERS_ch07.md`.
- Figures: fig_s3_07_1_sizing, fig_s3_07_2_cell_failure, fig_s3_07_3_inhibits (schematic), fig_s3_07_4_heater.
- Design-review finding F1 worked in full with three options (cell-count-aware ladder recommended); carried to Ch. 11.
  New minor finding F10 (simulator tumbling branch's cos β factor, conservative).
- Plan deviation: the LEOP case is presented as a time limit (16.6 h / 6.2 h to the 50 % abort rule) rather than a
  battery size; the safe-mode load was recomputed from aocs.yaml (11.5 W; 19.5 W with heater), matching the manual's ~20 W.
- No new references.
