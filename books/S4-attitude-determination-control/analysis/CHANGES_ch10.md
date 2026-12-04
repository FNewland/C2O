# S4 Chapter 10 — Changes

## 2026-12-01 — First draft (chapters 9–12 agent)

- Wrote `chapters/10_three_axis_control.md` (about 5 900 words): quaternion PD and Lyapunov proof, gains from bandwidth/damping and the effective loop (WE10.1), integral action and anti-windup, reference generation and feed-forward (WE10.2), eigenaxis slews and the error-saturation acquisition rule (WE10.3), frequency-domain margins with the sampling delay (WE10.4), noise transmission, flexible-mode separation (WE10.5), FINE on three wheels and wheel isolation (WE10.6); 8 problems with answers.
- Scripts: `ch10_loop_design.py`, `ch10_sim_loop.py` (kick test, FF removed at run time, 120° acquisition, 30° slew, FINE 4/3 wheels, wheel lost in FINE), `ch09_10_11_problems.py`. Numbers in `NUMBERS_ch10.md`.
- Figures: `fig_S4_10_3_loop`, `_2_bode`, `_3_slew` (acquisition and slew), `_4_fine_three_wheels`, and an added `_5_kick` (rate-kick response) not in PLAN.md.
- Plan deviations: chapter length about 5 900 words against PLAN.md's 8 000; WE10.4 was run on 1 s model ticks (engine default); Basilisk mrpFeedback cross-check not run.
- Design-review findings (provisional):
  - **S4-DR-34** `_pd_torque` applies K_p = 2Iω_n² (the gain for a q_v error) to `quat_error_vec` = 2q_v: every wheel mode runs at √2 × configured ω_n and ζ/√2 (NOMINAL 0.0566 rad/s, ζ 0.495, overshoot 16.7 % instead of 4.6 %). Confirmed by a simulator rate-kick test (ζ 0.505, ω_n 0.0587). Recommendation: re-document the configuration for this baseline; correct the formula at the next control redesign.
  - **S4-DR-35** Disabling a wheel while in FINE brakes its 6.5 mN m s bias momentum into the body: 12.7° transient, 134 s recovery, mode remains FINE.
- Interface: uses S1 extension E-07 (deployed wing ≥ 1 Hz); separation 56× FINE.
