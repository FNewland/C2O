# S6 Chapter 9 — drafting log

## 2026-12-01 — first full draft (agent pass S6c)

- Wrote `chapters/09_time_and_clocks.md` (about 6 600 words): sections 9.1–9.5 as planned, three worked examples (WE9.1 CUC field design and round trip; WE9.2 drift and synchronisation interval; WE9.3 time-tag error budget for an imaging pass), summary, 8 problems with answers.
- Scripts: `ch09_clock_budget.py`, `ch09_cuc.py` (stdlib + numpy + PyYAML). Outputs `ch09_*_output.txt`, `results_ch09_*.json`. All numbers in `NUMBERS_ch09.md` with checks; the text was compared with the script output after the final run.
- Figures: `fig_S6_09_1_adev.png`, `fig_S6_09_3_offset_timeline.png`, `fig_S6_09_2_cuc_layout.png` (scripts in `figures/scripts/`, 200 dpi).
- New source `[BIPM-LEAPTAB]` in `SOURCES_ch09.md` (one WebSearch, one WebFetch). New extension proposals in `EXTENSIONS_ch09.md`.

### Design-review findings (provisional IDs; the volume's last agent renumbers)

- **S6-DR-90** — The epoch configured as "J2000" is 2000-01-01T12:00:00 UTC, which is 64.184 s after J2000.0 (TT); the packet layer subtracts naive UTC datetimes, so the CUC omits the five leap seconds since 2000 (840 499 200 vs 840 499 205 s at T-0). Options: rename the epoch and document calendar seconds (recommended); count TAI seconds; adopt the 1958 epoch (not attractive with 4 coarse octets).
- **S6-DR-91** — No image time-tag or geolocation requirement. One GSD (33.4 m) of along-track error is 4.74 ms of clock error; only GPS-disciplined time meets it (1.01 ms, 0.21 GSD), and only for 395 s of holdover. Ground-only time is 2.5–7.4 km out; ground post-correction about 127 m. Options: image time-tag requirement with `time_ref = GPS` as imaging precondition (recommended, P1 owns the requirement); accept post-correction; better oscillator.
- Inconsistency I1 (manual 04 §8.1 "< 1 ms/day" vs 12 ppm) is cited, not re-raised; the text uses 12 ppm per the series baseline.

### Deviations from PLAN.md

- `tools/obc-budget` does not exist; the clock budget is computed in `ch09_clock_budget.py` instead.
- F9.1: no oscillator data sheets are verified in SOURCES.md, so the figure uses synthetic power-law noise with illustrative (assumed) levels, computed with an overlapping Allan-deviation estimator and self-checked (white-FM slope −0.500, drift ratio 1.000). Replace with sourced data-sheet curves when available.
- WE9.3 uses the sub-satellite ground speed (7.04 km/s); the plan's problem list quoted 7.6 km/s, which is the orbital speed; both are given in Problem 9.3.
- Section 9.2.2 adds the leap-second and TT/UTC treatment that finding S6-DR-90 needs.
