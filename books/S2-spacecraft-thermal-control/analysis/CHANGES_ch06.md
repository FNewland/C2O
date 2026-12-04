# CHANGES — Chapter 6, Thermal mathematical models

## 2026-12-01 — Drafting pass 1 (chapters 5–8 agent)

- Wrote `chapters/06_thermal_models.md` (≈ 6 200 words): sections 6.1–6.8 as PLAN.md; WE6.1 (from NUMBERS H4), WE6.2,
  WE6.3; 7 problems with answers.
- Scripts: `ch06_network.py` (the book's reference network solver: tcs.yaml loader, orbit fluxes, Newton steady state,
  backward-Euler transient with thermostats, Radau check, drive of the simulator's own solver), `ch06_stiffness.py`,
  `ch06_slab_benchmark.py`, `ch06_problems.py`. Numbers: `NUMBERS_ch06.md`.
- Figures: `fig_S2_06_1_node`, `fig_S2_06_2_stability`, `fig_S2_06_3_slab`, `fig_S2_06_4_vs_sim`.
- Results: book solver vs simulator solver with identical inputs within 0.26 K on every node (target 0.5 K met); vs the
  engine's `network_summary.json` within ≈ 1 K (body) with independently built loads; residuals attributed (AOCS load,
  battery self-heating absent from the book's loads, shadow/wing geometry).
- Plan deviations: `tools/thermnet` does not exist, so WE6.3 uses `analysis/ch06_network.py` written to the TOOLS.md spec
  (stated in §6.6); script name `ch06_network.py` replaces the plan's `06_network_vs_sim.py`. The comparison uses the
  simulator's `thermal_network.py` module directly (imported by file path, read only) rather than re-running the engine.
- Load assumption: the transmitter at 5 W in the nominal and hot engine cases, inferred from the engine's P_int and the ttc
  node's rise (labelled in NUMBERS_ch06 N3).
- Problem 6.7's run times are machine dependent; the text gives the step counts and accuracies (deterministic) and the
  timing only as a qualitative ratio.
- No design-review finding.
