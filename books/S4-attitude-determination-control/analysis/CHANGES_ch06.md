# S4 Chapter 6 — Changes log

## 2026-12-01 — First drafting pass (agent, chapters 5–8 batch)

- Wrote `chapters/06_actuators.md` (about 6 100 words): sections 6.1–6.5, four worked examples (envelope and 70 % trigger, rod authority, 30° slew on the simulator model, bearing degradation on the simulator model), 5 figures, 4 tables, 8 problems with answers.
- Scripts: `analysis/ch06_actuators.py`, run helper `analysis/ch06_simrun.py` (drives `AOCSBasicModel` configured from aocs.yaml on the `ch05_env.py` orbit); figures `fig_S4_06_{1..5}_*.py`. Numbers in `analysis/NUMBERS_ch06.md`.
- Plan deviations: WE6.2 (three-of-four) is a section with Table 6.2 rather than a numbered worked example; the plan's `06_slew_sizing.py` and `sim_bearing_fault.py` are folded into `ch06_actuators.py`. §6.4 on thrusters became a quantitative note because the analysis exposed S4-DR-62.
- B1 (aocs.yaml 37 mN m s comment) confirmed and reported in the text.

### Design-review findings (provisional numbers)

- **S4-DR-61** Desaturation trigger is per wheel with pinv allocation and the 1200 rpm bias: fires at 18.9 mN m s of body momentum in the worst direction (28.9 along Z); 5.1 orbits at the 3.67 mN m s/orbit bound against H4's 11.4. PLAN headline H4 should be restated. Options in §6.5.4.
- **S4-DR-62** Disposal burns: 70.9 mN m s per mm of thrust-line offset per 5.72 m/s burn; ≤ 0.84 mm to fit the Z envelope, ≤ 0.41 mm for the 70 % trigger; rods give at most 0.57 of the thrust torque at 1 mm. Interfaces S5 (burn plan), S1 (mass properties).
- **S4-DR-63** NOMINAL has no integral action: a degraded bearing's 10 µN m produces a 1.75° offset (analytic 1.78°), above the 1° yellow limit, refusing every capture. Options in §6.5.4; Chapter 10 owns the loop.
- Figures renumbered to order of appearance (6.1 wheel model, 6.2 friction, 6.3 envelope, 6.4 rod authority, 6.5 bearing fault); script WE labels differ from the text's (script WE6.5 rods = text WE6.2).
