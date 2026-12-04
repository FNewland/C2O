# V1 Chapter 10 — changes log

## 2026-12-01 — Draft pass 1 (chapters 9–12 agent)

- Wrote `chapters/10_thermal_vacuum.md` (about 7 830 words): sections 10.1–10.6 per PLAN, two worked examples
  (plateau settings from the 16-node `tcs.yaml` network placed in a chamber, single and two-zone; one full-network cycle
  transient), seven problems with answers.
- Script `analysis/ch10_tvac.py` (about 96 numbers → `NUMBERS_ch10.md`; also `ch10_tvac_profile.json`,
  `ch10_tvac_table.json`). Reads `tcs.yaml` as data, imports no simulator code. Checks: global energy balance residual
  ~1e-14 W; one-node hand balance +28.6 °C against network skin +28.3 °C; time constant reproduces H4.4 (2.15 h); linear vs
  nonlinear settling (Fig. 10.3). Runtime about 8 minutes.
- Figures: `fig_v1_10_1_profile.png` (computed cycle), `fig_v1_10_2_unit_ranges.png`, `fig_v1_10_3_settling.png`.
- Supersedes NUMBERS H4.7/H4.8 (12.2 h cycle, 104.7 h campaign) with 22.0 h per cycle and 144 h (4 cycles) / 320 h
  (12 cycles); supersedes H3.2's assumed OBC +85 °C rating with S2 X1's +65 °C. The editor should update NUMBERS.md and
  V1-X06 accordingly (see EXTENSIONS_ch10.md).
- PLAN worked example 1 quoted "battery −5…+32 °C, OBC −22.6…+43 °C" and "ECSS route gives the same plateaus"; the
  analysis shows the ECSS route gives ±20 K on uncorrelated predictions, not ±10 (finding V1-DR-101). PLAN updated in
  spirit by the chapter (chapter wins, per brief §9); PLAN.md itself not edited (other agents writing).

### Design-review findings (provisional numbers)

- **V1-DR-101 — TVAC plateaus omit the uncertainty allowance.** V1-X06 applies ±10 °C to uncorrelated simulator
  predictions. GEVS Table 2.6-1 note 5 defines system protoflight as ≥ 10 °C beyond margined predictions (5 °C
  uncertainty included), i.e. ±15 °C; ECSS gives ±20 K. Recommended: ±15 °C capped at the unit AFT (S2 X1). OBC cold
  target −25 °C (12.4 K margin, 2.6 K short), hot +48 °C; battery heater-controlled cold, +37 °C hot, −10 °C non-op.
- **V1-DR-102 — Single-zone chamber cannot test the bus; imager governs.** In a single-zone chamber the imager reaches
  +50 °C at +16.6 °C and −25 °C at −29.1 °C, leaving the OBC 14.8 K and 14.9 K short. A second shroud zone or plate at
  the −Z face lets the OBC govern (+32.4/+5.1 °C hot; −45.3/−14.6 °C cold), with battery charging inhibited at the cold
  plateau (both heaters saturate). TT&C and AOCS reach +50.7/+52.5 °C and have no AFT yet (S2 X1 TBD); the propulsion
  tank has no limit band (S5).
- **V1-DR-103 — Four system TVAC cycles meet a third of the GEVS 12-cycle goal.** Options: supplier cycle evidence,
  12 system cycles (13.4 days of chamber time), or 4 cycles plus burn-in (GEVS App. B).
- **V1-DR-104 — FPA cooler cannot regulate at the hot plateau.** With the imager body at +50 °C the extrapolated floor is
  about +15.4 °C (estimate from `tcs.yaml` measured lifts); FPA criteria moved to the hot balance case. Feeds P1/S2.

### Notes for the editor

- The 70 °C battery-out bake also exceeds the TriScape100 +65 °C survival limit by 5 K; Chapter 5 already raised this as
  V1-DR-51 and Chapter 10 cites it (no new finding).
- Proposed simulator feature (TOOLS.md request list): chamber boundary mode for `thermal_network.py`.
