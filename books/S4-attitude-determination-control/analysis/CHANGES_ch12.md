# S4 Chapter 12 — Changes

## 2026-12-01 — First draft (chapters 9–12 agent)

- Wrote `chapters/12_modes_fdir.md` (about 6 200 words): why modes, the EOSAT-1 mode set and transition table (WE12.1), safe-mode requirements, FDIR detection/levels/persistence/phase gating with a false-alarm table and the 420 s persistence derivation (WE12.2), single-string items: magnetometer (WE12.3, NEOSSat case), three-wheel operation, tracker handover with the 45° exclusion (WE12.4), fault cases and the debris-strike diagnosis (WE12.5); 8 problems with answers.
- Scripts: `ch12_mode_fdir.py` (tables, false alarms, power, debris CSV features), `ch12_sim_fdir.py` (acquisition times, magnetometer failure cases, COARSE_SUN eclipse coasting, star-tracker exclusion cases; `st` argument reruns only the tracker cases). The tracker exclusion was changed for the run by setting the module constant at run time; no file in `sim/` was edited. Numbers in `NUMBERS_ch12.md`.
- Figures: `fig_S4_12_1_modes` (transition labels T1–T14 keyed to Table 12.2), `_2_fdir`, `_3_mag_fail`, `_4_handover`.
- Design-review findings (provisional):
  - **S4-DR-38** With the datasheet 45° sun exclusion (E4) and ST1 selected, FINE is lost for 22.8 % of every orbit around orbit noon, knowledge falls to the TRIAD level (7.80° 3σ) and pointing reaches 1.75°; the model has no autonomous tracker handover. ST2 selected: no loss.
  - **S4-DR-39** Magnetometer dependence: DESAT and the wheel-based COARSE_SUN rate damping read the true field in the model, so a dump still works with the only magnetometer failed (19.89 → 7.79 mN m s), contrary to manual §2.1.1; a magnetometer failure during DETUMBLE leaves the AOCS in DETUMBLE indefinitely at 1.39 °/s with no timeout or FDIR; in COARSE_SUN on wheels without a tracker, the magnetometer-aided estimate diverged in eclipse (82° and 154° from the Sun at eclipse exit) while gyro-only coasting held 4.1° (root cause not isolated).
  - Minor: aocs_mode_codes.yaml mode 2 description (B7) and manual §3.1 COARSE_SUN guard (10° vs configured 15°).
- No new references were added in Chapters 9–12; all citations use keys verified in SOURCES.md, so no `SOURCES_ch09`–`ch12` files were needed.
