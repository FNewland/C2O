# CHANGES — Chapter 1, Getting a small spacecraft to orbit

**2026-12-03, first drafting pass.** Wrote `chapters/01_getting_to_orbit.md` (about 6 350 words) to the PLAN outcomes and sections 1.1–1.7, with two added sections (1.7 injection accuracy and its cost; 1.10 broker questions) and the trade as 1.8–1.9. Script `analysis/ch01_launch_trade.py` (results `ch01_results.json`, numbers `NUMBERS_ch01.md`). Figures 1.1–1.3 (`figures/scripts/fig_v2_01_*.py`).

Plan deviations: the plan names the script `01_launch_trade.py`; it is `ch01_launch_trade.py` per the drafting instructions. Trade has five routes (rideshare, dedicated, ISS, rideshare + OTV, secondary payload) with explicit gates. No prices other than the SOA26 reference are used; dedicated-launcher prices are scored qualitatively.

Design-review findings (provisional numbers; last agent renumbers):
- **V2-DR-02 — Injection accuracy is a launch-contract requirement.** EOSAT-1's Δv margin (1.7 m/s) and SMA/LTAN biasing line (3.0 m/s) cannot absorb a 10 km altitude error (5.52 m/s) or any inclination error (0.1° costs 13.3 m/s; LTAN drift 19.2 min/yr, 57.7 min over 3 yr). Options: injection limits in the contract; accept drift and rerun the power budget; dedicated/OTV route. Analysis: Table 1.2, `prop.yaml` budget.

Notes for the editor: circular-orbit J2 node rate at 513 km gives 0.9776°/day, not 0.9856°/day; the chapter explains this as formula vs TLE Brouwer elements (orbit.yaml ruling). LTAN of the configured TLE computed as 10.078 h (10:05), reproducing O1's beta range 20.8–31.2° to 0.1°.
