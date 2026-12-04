# Changes — Chapter 11 (2026-12-01, drafting pass)

- Wrote `chapters/11_cost_schedule_evm.md` (≈ 6 700 words): WBS from product tree (ECSS, NASA standard Level 2), CPM with hand-checked solver, schedule margin (NASA SCHED §5.7), CER failure at CubeSat mass line by line, S-curve with correlation (Gaussian copula), JCL policy, EVM indicators and earned schedule; worked examples 11A–11D; 9 problems.
- Script `analysis/ch11_cpm.py` (+ `ch11_results.json`; `cpm()` and `eosat_network()` reused by ch12); figures `fig_d2_11_1_wbs`, `fig_d2_11_2_cpm`, `fig_d2_11_3_scurve`, `fig_d2_11_4_evm`.
- Plan deviations: the planned name `11_cpm.py` became `ch11_cpm.py` (volume convention); earned schedule added as second forecasting method (not in NASA-EVM core set; labelled as such); correlation run added to 11C.
- Design-review finding **D2-DR-34** (provisional): at month 15 the EVM forecast slip (3.1 months by earned schedule, 4.5 by SPI$) exceeds the 1.8-month schedule margin to the launch delivery date (2026-07-06, assumed); TCPI 1.182 (38 % above CPI) is not credible. Options: add effort on the imager/integration critical path from reserve; compress test or post-test functional testing (not recommended, Genesis); re-manifest to a later launch (~92 kCAD, Ch 10 assumption); descope.
- `tools/review_pack` / EVM tool (T2) does not exist yet; all EVM computed in the chapter script.
- House-style pass done.
