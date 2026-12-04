# Chapter 1 drafting log

**2026-12-01, pass 1 (drafting agent S2a).** Wrote `chapters/01_thermal_control_lifecycle.md` (≈6 900 words), script
`analysis/ch01_aft_bands.py`, figures `fig_S2_01_1_temperature_chain`, `fig_S2_01_2_lifecycle`, `fig_S2_01_3_architecture`,
`NUMBERS_ch01.md`, `SOURCES_ch01.md` (adds ECSS-M-ST-10C). GEVS §2.6 read from the PDF to confirm every margin quoted.

Plan deviations
- Figure order: the lifecycle figure appears before the architecture figure in the text, so it is Figure 1.2
  (`fig_S2_01_2_lifecycle`) and the architecture is Figure 1.3 (`fig_S2_01_3_architecture`); PLAN.md lists them the other way.
- Script named `ch01_aft_bands.py` (task naming) instead of `01_aft_bands.py`.
- Problems 1.7 (mass accounting) and 1.8 (GEVS system-level protoflight) added to the six planned.
- Section 1.2.4–1.2.5 added for the worked example and the findings; §1.4.4 holds WE1.2.

Design-review findings (provisional numbers; the last agent renumbers)
- **S2-DR-01** OBC red-high limit +70 °C is 5.0 K above the iOBC +65 °C AFT; yellow-high +60 °C is 5.0 K below. Options:
  lower to red +65 / yellow +55–60 °C (recommended), name a higher-rated OBC, or accept. (Series baseline: S2 owns.)
- **S2-DR-02** Unpowered imager −26.7 °C [Sim] in the cold-season load shed, 1.7 K below its −25 °C survivable AFT and
  11.7 K below the pre-correlation band. Options: survival heater, raise island minimum (low-ε radiator state or more
  bus coupling), operational time limit. Carried to Ch. 8, 10, 12. (Series baseline: S2 owns.)
- Shared mass-accounting finding (series baseline) taught in §1.4.2: 0.77 kg (6.42 %) unmodelled; 7.65 % of body C if Al.

Notes for the editor
- The battery thermostat ON +5 °C meets the GEVS fixed-setpoint cold margin exactly (5.0 K), leaving nothing for sensor
  error; flagged for Chapter 9.
- Unresolved: AFTs for the S-band transceiver, AOCS units and wings remain TBD in X1.
