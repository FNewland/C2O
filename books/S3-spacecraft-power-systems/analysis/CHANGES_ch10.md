# S3 — Changes, chapter 10 (pass 1, 2026-12-01)

- Wrote `chapters/10_distribution_protection_emc.md` (about 6 500 words): distribution architecture, fuses, LCLs,
  trip coordination, inrush, harness sizing, battery-side faults, grounding and bonding, conducted emission,
  susceptibility, magnetic moment of current loops, EOSAT-1 PDM summary table. Worked examples WE10.1–WE10.5.
  8 problems with answers.
- Scripts: ch10_trip_levels.py, ch10_harness.py, ch10_battery_fault.py, ch10_emc.py, ch10_problems.py.
  Numbers in NUMBERS_ch10.md.
- Figures: fig_s3_10_1_pdm, fig_s3_10_2_trip, fig_s3_10_3_grounding, fig_s3_10_4_ce.
- No new references. The conducted-emission limit line in figure 10.4 is labelled illustrative (ECSS-E-ST-20-07's
  limit was not quoted).

## Plan deviations
- WE10.4 (POL conducted emission) and WE10.5 (loop magnetic moments) added. Figure 10.2 uses an illustrative fuse
  I²t curve, labelled as such.

## Findings for the editor / design review
- C10-1. Configured over-current trips do not follow their own "150 % of nominal at 28 V" comment: ratios to the
  worst-case current at 24 V range from 1.28 (AOCS) to 10.9 (payload). A payload fault could draw 83.5 W without
  tripping. Proposed uniform rule 1.5 × Pmax / 24 V (Table 10.1); AOCS and propulsion trips to be confirmed against
  S4/S5 transient current profiles (the simulator's 1 Hz tick cannot show them).
- C10-2. No protection against a fault upstream of the line LCLs: the BPX has no internal over-current protection;
  hard short 96 A (420 A with the config's 0.05 Ω). Recommend a 5 A fuse pair at the battery terminal and a main-bus
  limiter set between 3.33 and 6 A. A soft short (simulator `bus_short`, 80 W) drains the battery in about 1.8 h even
  after full shed; recommend an unaccounted-current monitor (battery current minus sum of line currents).
- C10-3. Array-side `harness_efficiency` 0.95 is conservative against a bottom-up 0.983 (blocking diode dominant);
  keep until measured.
- C10-4. Cold-redundant PDM switchover: 220 µF of bus capacitance droops 3.6 V per ms at nominal load; lifelines
  need make-before-break switching or the computer must tolerate a reset.
