# CHANGES — Chapter 14 (drafting pass, 2026-12-01, agent S5d)

- Wrote `chapters/14_electric_propulsion.md`: sections 14.1–14.8 as PLAN.md (14.1.1 optimum specific impulse added), two worked
  examples (numerical check of the spiral result; EOSAT-1 with an ENPULSION NANO R3), Tables 14.1–14.3, Figures 14.1–14.2,
  verification note, summary, 8 problems with answers.
- Scripts: `ch14_ep_sizing.py`, `ch14_problems.py`; NUMBERS_ch14.md. Figures `fig_s5_14_1_thrust_power`, `fig_s5_14_2_ep_types`.
- Plan deviations: the EP disposal is computed as a spiral to the circular altitude with the same residual lifetime as
  513 × 390 km (442.8 km, 39.1 m/s), not as the impulsive 34.3 m/s, since a low-thrust system cannot lower only the perigee;
  power duty from the simulator-verified 16.3 W EOL orbit-average surplus (TOOL_MAP §0) instead of NUMBER_LOG battery figures.
- PLAN open question 8 (keep Ch 14 as a full chapter): kept, at about 5 300 words.
- No findings. Handbook values used as labelled assumptions (iodine density, indium melting point, xenon storage density).
