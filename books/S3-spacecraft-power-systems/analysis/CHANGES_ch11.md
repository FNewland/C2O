# S3 — Changes, chapter 11 (pass 1, 2026-12-01)

- Wrote `chapters/11_fault_management.md` (about 7 000 words): EPS FMECA (17 modes), propagation and detection,
  voltage vs SoC ladders, EOSAT-1 ladder in SoC terms, shed order, hysteresis, safe-mode energy balance and recovery,
  negative balance in sunlight, ECSS one-string and one-cell rules, card trace to O1. Worked examples WE11.1 (ladder),
  WE11.2 (safe mode), WE11.3a (string loss), WE11.3b (one cell shorted), WE11.4 (card trace). 8 problems with answers.
- Scripts: ch11_fmeca.py, ch11_ladder.py, ch11_safe_mode.py, ch11_sim_failure_runs.py (imports
  sim/tools/power_budget.py read-only and ticks the production EPS+TCS models with failure injections),
  ch11_problems.py. Numbers in NUMBERS_ch11.md.
- Figures: fig_s3_11_1_fmeca, fig_s3_11_2_ladder, fig_s3_11_3_recovery, fig_s3_11_4_cards.

## Plan deviations
- Worked examples renumbered (11.2 safe mode, 11.3a/b fault-tolerance rules) to follow the section order.
- The deep-discharge simulator run uses the nominal-attitude sun vector (the budget harness has no Sun-pointing law);
  stated in the text as a conservative stand-in.

## Findings for the editor / design review (open question 3 addressed as a finding, not resolved)
- C11-1. One shorted cell (7S) puts the UV flag at 88.1 % SoC, above the nominal eclipse minimum (86.9 %): payload
  shed every orbit; at 4.0 V/cell EOCV the full pack (28.0 V) sits below the flag. A charger still regulating 33.6 V
  drives the seven remaining cells to 4.80 V (4.57 V at 32.0 V), above the 4.2 V cell maximum: an overcharge hazard.
  Recommended: cell-count-aware ladder and EOCV (× 7/8), plus a per-cell over-voltage charge cut-off in the BMS.
  Needs the author's ruling (PLAN open question 3); confirms and extends F1.
- C11-2. The simulator's cell-failure model (fixed −3.7 V) is exact only at 58.3 % SoC; at the nominal minimum it
  leaves the bus 0.24 V above the UV flag and the production models show no shed (bus min 28.77 V), so students will
  not see the physical behaviour. Suggest modelling the failed cell as a 7/8 scaling (simulator request).
- C11-3. The AOCS line (wheels, magnetorquers and all AOCS sensors) is shed at 26.5 V, before AOCS safe mode at
  26.1 V, so safe mode would run without sensors or actuators on hardware. Suggest splitting the line or reordering.
- C11-4. SoC stage 2 sets the heater duty to 0 at 20 % and stage 3 restores only 10 %; a cold battery could then be
  charged at up to 68 W of surplus. Recommend a temperature charge inhibit in the charge controller, independent of
  the FDIR stage.
- C11-5. Cell failure and soft short have cards (CTG-013; CTG-001/023) but no on-board monitor; two cheap software
  monitors recommended (battery-voltage step; unaccounted current).
