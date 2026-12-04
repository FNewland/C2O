# CHANGES — Chapter 2 (drafting pass 2026-12-01)

- Wrote `chapters/02_requirements_traceability.md` (about 7 700 words): spec tree (ECSS-E-ST-10C Annex J), TS
  (ECSS-E-ST-10-06C Annex A, §6.2), requirement characteristics and 27 forbidden terms (§8.2–8.3), NASA SEH App. C, allocation
  and derived requirements, budget allocation, RJF (Annex O), RTM (Annex N) with coverage metrics, config traces, TBD/TBC
  register and volatility. Worked examples 2A (audit), 2B (power allocation), 2C (trace to config, failing in a temp copy),
  2D (volatility); 8 problems with answers.
- Scripts: `ch02_requirements_metrics.py` (seed set of 47 requirements, metrics, traces through `c2o_core.eosat1` with
  provenance, volatility, finding, problem answers), `ch02_power_allocation.py` (runs sim/tools/power_budget.py as a
  separate process), `ch02_dv_trace.py` (perturbs a temporary copy of sim/configs/eosat1; asserts sim/ unchanged).
  Numbers in `NUMBERS_ch02.md`. Figures fig_d2_02_1_spec_tree, fig_d2_02_2_rtm, fig_d2_02_3_tbd.
- Extensions: `EXTENSIONS_ch02.md` E2-1 (phase of each X-10 change, adopting Ch 6's ECR dates) and E2-2 (seed set).
- Plan deviations: seed set has 47 requirements instead of ~200 (the metrics scale; X-04's ~200 left for se_trace). The tool
  is called T1 `se_trace` as in tools/TOOL_MAP.md (TOOLS.md says `reqtrace`); not built yet, so the chapter's script does
  the work and says so. Plan's `02_requirements_metrics.py` / `02_dv_trace.py` renamed to the ch02_ convention.
- Design-review finding **D2-DR-21** (provisional): SR-DAT-001/MR-005 rest on `image_size_mb` = 4.0 MB while the focal
  plane gives a 100.7 MB raw frame (25.2×); at HIGH the raw frame needs 6291 s (14.0 mean passes), 1573 s (3.5 passes) at
  compression 4; 24.7 % of a frame fits one pass. Options: define a region-of-interest/binned product as a payload
  requirement (recommended engineering fix); raise downlink capacity (O2); keep the 4 MiB abstraction and mark the trace as
  resting on an assumption. Owner P1 with O2. **Duplicate of Ch 5 D2-DR-52** (same gap on the data ICD): editor to merge.
- Other observations (not findings): SR-MASS-001 trace fails (existing X-02 finding, handled in Ch 6/7); the impact set of
  MR-002 misses SR-EOL-001 and SR-PL-001, used to teach the limit of declared traces.
