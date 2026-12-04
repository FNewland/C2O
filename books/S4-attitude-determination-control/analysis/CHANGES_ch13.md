# CHANGES — Chapter 13 (AOCS software and simulation-based verification)

## 2026-12-01 — first drafting pass

- Wrote `chapters/13_software_simulation_vv.md` (about 6 500 words): functional chain and rates of the EOSAT-1 AOCS software from `aocs_basic.tick`; PUS S8 function table from `tc_catalog.yaml`; ECSS-E-ST-40C / ECSS-E-HB-60A verification vs validation; MIL/SIL/PIL/HIL; model validation; Monte Carlo statistics; Basilisk, 42 and the EOSAT-1 model; verification matrix (Table 13.3). 8 problems with answers.
- Scripts: `ch13_sim_harness.py` (shared with Ch 14–15; imports the unmodified simulator model as a library), `ch13_model_verification.py`, `ch13_sim_fine_montecarlo.py` (299 runs, 22 min), `ch13_cross_check_detumble.py --spread`, `ch13_numbers.py`. Numbers in `NUMBERS_ch13.md`. Simulator test suite `test_aocs_dynamics.py` run: 44 passed.
- Figures: `fig_S4_13_1_sw_chain`, `fig_S4_13_2_xil`, `fig_S4_13_3_mc`, `fig_S4_13_4_cross_check` (scripts in `figures/scripts/`, style from `tools/c2o_core` `apply_style`).
- Plan deviations: (1) WE numbering differs from PLAN (WE13.2 is the Monte Carlo, WE13.3 the cross-check); (2) the Basilisk cross-check (plan WE13.2, `13_cross_check_basilisk.py`) was replaced by an independent rigid-body model, because Basilisk is not installed here (the PyPI package named "Basilisk" is unrelated); the text says so and points to tool T8 `adcsbud`; (3) the Monte Carlo varies seeds and initial conditions only, not model parameters (stated in the text; Problem 13.2 extends it).
- Minor configuration observation (not a DR): COM-003 Step 1 says SID 2 is generated every 8 s; `telemetry/hk_structures.yaml` gives 4.0 s. The chapter uses 4 s.

### Design-review findings (provisional IDs; the volume register renumbers them)

| Provisional ID | Finding | Options | Recommendation |
|---|---|---|---|
| S4-DR-13a (final S4-DR-22) | `test_gravity_gradient_at_45deg` accepts 0.3×–5× of the expected term with other torques on; a factor-2 error (the B2 comment error class) would pass. Isolated check reproduces the closed form exactly, so the code is right. | (1) add isolated 1 % check; (2) relabel test as order-of-magnitude guard; (3) fix comment only | (1) plus correcting the comment |
| S4-DR-13b (final S4-DR-23) | DETUMBLE exit guard reads the bias-corrected estimated rate; bias unobservable on the TRIAD path; true rate at exit 0.446–0.835 ° s⁻¹ in nine runs vs 0.5 guard. | (1) raw gyro magnitude; (2) freeze bias state on TRIAD path; (3) magnetometer rate proxy; (4) accept | (2) with (1) as guard input |
| S4-DR-13c (final S4-DR-24) | SECULAR fast-forward path draws pointing error from configured σ and detumbles with a 150 s constant (500 s vs 3439–4322 s full model); not usable as verification evidence. | (1) exclude secular runs (check 0x02C6); (2) set detumble constant ≈ 600 s; (3) both | (3) |
| S4-DR-13d (final S4-DR-25) | Scripted disposal burn (WE13.5, `ch13_sim_burn.py`, requested by Chapter 4 for S4-DR-05): attitude lost in 3–4 s, DETUMBLE at 5 s; saturated PD authority 73.3 µN m (NOMINAL) / 157.1 µN m (FINE) vs 1.65 mN m. | (1) burn-hold mode with feed-forward; (2) raise saturation while firing; (3) both with S4-DR-05 | (3) |

## 2026-12-01 — second pass (last agent of the volume)

- Added WE13.5 (scripted burn) and finding S4-DR-25; renumbered all findings in Chapters 13–15 to final IDs (Appendix F).
- Cross-chapter consistency: cited Chapter 10's effective-bandwidth finding (S4-DR-16) in §13.1.1; added S4-DR-03, -04, -12, -16 to the model-scope paragraph §13.3.3; RPE row of Table 13.3 marked under revision (S4-DR-01, -18); AKE row cites S4-DR-19.
- House-style pass: removed "A, not B" emphasis constructions and one "lesson" sentence; headings changed to "Learning objectives" to match Chapters 1–12.
