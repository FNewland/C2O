# S4 Chapter 3 — change log

## 2026-12-01 — First draft (agent pass S4a)

- Wrote `chapters/03_kinematics_dynamics.md` (about 5 600 words): transport theorem, quaternion kinematics and norm drift, inertia tensor and parallel-axis theorem, EOSAT-1 stowed/deployed/one-wing tensors, mass-properties measurement, Euler's equations, polhodes, spin stability and the major-axis rule, gyrostat equations with the pyramid, linearised LVLH dynamics, Lagrange and DeBra–Delp regions, flexible appendages; WE3.1–WE3.3; eight problems with answers.
- Scripts: `analysis/ch03_rigid_body.py` (new; analytic gravity-gradient roots checked against a numerical Jacobian of the nonlinear model). Numbers in `analysis/NUMBERS_ch03.md`.
- Figures: `fig_S4_03_2_polhode`, `fig_S4_03_3_tennis_racket`, `fig_S4_03_4_gg_stability`, `fig_S4_03_1_norm_drift`.
- **Design-review finding S4-DR-02 (provisional number; already in the series register as "missing deployed-wing inertia", S4 owns E1).** The configured tensor is within 4 % of a uniform box of the stowed envelope; deployed estimate 0.4259, 0.1391, 0.3032 kg m² (I_zz ×5.05). Consequences presented: PD gains from the stowed tensor give √5 lower yaw bandwidth when deployed; gravity-gradient regime changes; B-dot time constant changes. Options: simulator switches tensor on the wing-status bits, or keep E1 book-only.
- Result recorded (not a defect): EOSAT-1's nominal attitude is gravity-gradient unstable in roll–yaw in all three configurations (e-fold 0.22–0.48 orbit); pitch stable.
- Plan deviations: Problem 3.4 given a numerical part (gyroscopic torque of an all-positive bias, 14.42 µN m); Problem 3.8 added (tumble momentum versus wheel capacity).
