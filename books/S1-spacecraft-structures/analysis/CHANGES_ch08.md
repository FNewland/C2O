# S1 Chapter 8 — change log

## 2026-12-01 — First draft (agent S1b)

**Written.** `chapters/08_structural_dynamics.md` (about 5 800 words): §8.1–8.6 per PLAN.md, four worked examples,
three tables, four figures, eight problems with answers.

**Scripts and outputs.** `analysis/ch08_dynamics.py` → `out/ch08_dynamics.json` (reads `out/ch05_beams.json`,
`out/ch06_plates.json`); `NUMBERS_ch08.md`. Figures `fig_s1_08_1_transmissibility`, `_2_lumped_model`, `_3_modes`,
`_4_effmass`.

**Checks run.** Transmissibility peak numerical vs closed form (7 figures); Σ m_eff = free mass (X 11.265 kg + 1.135 kg
at supports = 12.40 kg; Y 10.908 + 1.492); antiphase wing mode at the local frequency with zero m_eff; Rayleigh above
and Dunkerley below each first eigenvalue; rigid-wing limit of the deployed-wing model equals the closed form;
2-DOF hand case sums to total mass.

**Results.** Stowed EOSAT-1 first mode 122.5 Hz (X, wings, m_eff 3.157 kg) and 290.8 Hz (Y, imager): meets RPUG 40 Hz and
E-07 100 Hz with the twelve-point wing. With the E-06 four-point wing the system first mode is 13.97 Hz (confirms
S1-DR-22). Honeycomb wing on six points: 209.7 Hz. Frequency allocation table (S1-X8-02) requires OBC boards with a
centre standoff and an imager bracket ≥ 384.7 Hz. Deployed wing 1.36 Hz with 5 N·m/rad latched hinge lines; 2.71 N·m/rad
gives 1 Hz.

**Plan deviations.** PLAN's "12-DOF lumped model": the Y model has 12 free DOF (7 after condensing massless rotations);
the X model, which needs the wing oscillators, has 14 (9 after condensation). Scripts `08_rayleigh_dunkerley.py` and
`08_deployed_wing.py` are blocks of `ch08_dynamics.py`. `tools/randvib` does not exist; eigen-solution with
`scipy.linalg.eigh` in the script. Problem 8.8 added. The "90 % of mass" retention practice is stated as common project
practice without attributing it to a standard (not verified in ECSS-E-ST-32-11 in this pass).

**Extensions.** S1-X8-01 (latched hinge-line stiffness), S1-X8-02 (frequency allocation).

Nothing outside the named files was changed. No git commit.
