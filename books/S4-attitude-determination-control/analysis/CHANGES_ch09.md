# S4 Chapter 9 — Changes

## 2026-12-01 — First draft (chapters 9–12 agent)

- Wrote `chapters/09_magnetic_control.md` (about 7 150 words): B-dot law and energy proof, what B-dot cannot damp (field-aligned rate), closed-form and simulated detumble (WE9.1), gain choice with the planar locking analysis, noise and sampling (WE9.2), rods-only sun acquisition (WE9.3), cross-product dumping with the planar closed form and the 3-D model (WE9.4), bang-bang, operations, thruster note; 9 problems with answers.
- Scripts: `ch09_bdot.py`, `ch09_bdot_gain.py`, `ch09_desat_gain.py`, `ch09_sim_bdot_sweep.py`, `ch09_sim_dump.py`, `ch09_sim_coarse_sun_mag.py`, shared `sim_harness.py`, shared `ch09_10_11_problems.py`. Outputs in `analysis/out/`. Numbers in `NUMBERS_ch09.md`.
- Figures: `fig_S4_09_1_detumble`, `_2_gain_sweep`, `_3_desat_gain`, `_4_dump` (scripts in `figures/scripts/`, shared helper `_s4style.py` using `c2o_core.plotting`).
- Plan deviations: script names follow the task's `chNN_<topic>.py` form instead of PLAN.md's `09_desat_gain.py`/`sim_*.py`; the Basilisk `mtbMomentumManagement` cross-check of WE9.4 was not run (Basilisk is not installed and no web budget remained) and is replaced by the planar closed form and an independent 3-D model; `tools/adcs_sizing` (T1/T8) does not exist, so own scripts were used.
- Design-review findings (provisional numbers, for renumbering by the last agent):
  - **S4-DR-31** B-dot gain: ensemble minimum near 1 × 10⁶ (mean 1916 s vs 3113 s at the configured 5 × 10⁵); the aocs.yaml comment attributes the high-gain penalty to noise, but the penalty appears without noise and is caused by the rate locking to the field direction; at 513 km the simulator found 1.5 × 10⁶ faster on average than 5 × 10⁵.
  - **S4-DR-32** DESAT exit on envelope percentage leaves 38 % of the momentum (7.53 of 19.84 mN m s at 991 s); DESAT holds the entry attitude inertially, so the return to NOMINAL starts 62–167° from nadir and the re-acquisition (up to 360 s) approaches the 420 s FDIR persistence.
  - **S4-DR-33** Desaturation gain 0.002 s⁻¹ is 0.91 × 2n, about half the planar optimum 4n; 3-D model optimum 0.003–0.0044 s⁻¹ (to 1 mN m s: 1730 s vs 2531 s). The aocs.yaml comment's claim that 0.002 is the optimum is not supported.
- Observations for the author: the manual's COARSE_SUN guard (10°) differs from the configuration (15°); the manual's 5–15 min dump time (B4) is confirmed wrong by three methods.
