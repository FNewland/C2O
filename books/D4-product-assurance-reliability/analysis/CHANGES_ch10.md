# D4 — Changes, Chapter 10 drafting pass (2026-12-01)

- Wrote `chapters/10_derating_wca.md` (Chapter 10, Derating, part stress and worst-case analysis), about 6 400 words: §10.1–10.6, worked examples (a) bus ceramic capacitor (H5 reproduced, ECSS comparison), (b) GR712RC junction temperature, (c) battery heater circuit, plus all nine lines against their trips and (d) WCA of the bus-voltage telemetry by EVA, RSS and Monte Carlo; 3 figures, 2 tables, 8 problems with answers.
- Scripts: `analysis/ch10_derating.py`, `analysis/ch10_wca.py` (writes `analysis/data/ch10_wca_samples.npy` for Fig 10.3). Figures: `fig_d4_10_1_derating_curves.py`, `fig_d4_10_2_bus_envelope.py`, `fig_d4_10_3_wca.py`.
- The C2O derating checker proposed in TOOLS.md (`tools/c2o-derate`) does not exist (`tools/TOOL_MAP.md` lists no built tool), so the checks are computed by the chapter scripts.
- **Design-review finding D4-DR-91 (provisional):** `aocs_safe_v` 26.1 V and `cascade_v` 25.9 V are 0.2 V apart while a realistic bus-voltage telemetry chain has ±0.25 V worst-case error (±2.6 % SoC). Options and recommendation in §10.4.3. Owner S3 with D4.
- Observation for Chapter 13 / S3: `obc`, `ttc_rx` and `payload` overcurrent trips are 9.3, 5.6 and 12.7 times nominal at 28 V, not the ~150 % stated in the `simulation.yaml` comment (Table 10.2). Chapter 13 owns the wire-protection consequence; Chapter 11 uses it in D4-DR-93.
- Overlap note: Chapter 13's `ch13_harness.py` (another agent) also computes line currents; Chapter 10's Table 10.2 uses shed levels as the worst-case voltage for constant-power loads. The editor should check that the two tables agree in method.
- House-style pass done.
