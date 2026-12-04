# S8 Chapter 7 — drafting log

## 2026-12-01 — first full draft (agent S8b)

- Wrote `chapters/07_power_amplifiers.md` (about 5 500 words): sections 7.1–7.8, four worked examples (7.1–7.4 per PLAN), 8 problems with answers.
- Scripts: `ch07_pa_operating_point.py` (own QPSK/OQPSK generator + Rapp/AM-PM model), `ch07_pa_thermal.py`, `ch07_tx_energy.py` (runs sim/tools/power_budget.py; output kept in `ch07_power_budget_run.json`), `ch07_problems.py`.
- Figures: `fig_s8_07_1_amam.py`, `fig_s8_07_2_regrowth.py` (added), `fig_s8_07_3_efficiency.py`, `fig_s8_07_4_thermal_transient.py` (transient plot replaces the PLAN schematic thermal-path drawing); numbered by order of first reference.
- No new references; the ITU-R SM.329 space-service limit remains [RECHECK] and is not quoted; −60 dBc used as a stated project requirement.
- Proposed extensions in EXTENSIONS_ch07.md (E9a–E9d).

### Design-review findings
- **S8-DR-70 (provisional)** — 5.0 W PA level (`pa_max_power_w`): implies 45.5 % chain efficiency, exceeds the reference part's 33 dBm; a real 25 %-final stage needs ~23 W DC, 18 W into the node (40.6 °C after a 600 s pass from 20 °C structure; reaches 55 °C in 295 s with a 40 °C structure), 15 W final dissipation vs 10.6 W limit. Options: (a) E9 ladder 0.25/1/2 W (recommended); (b) higher-power PA with eps/tcs updates; (c) cap at 2 W in hardware. = PLAN Q7.
- **S8-DR-71 (provisional)** — eps_basic bills ttc_tx by data rate (11 W only above 32 kbit/s, else 5 W) while RF power follows PA level: LOW at NOMINAL 2 W implies 40 % efficiency vs 18.2 % at HIGH; under-billing 6.0 W while transmitting, up to 1.99 W orbit average. Sizing tool already bills ~10.84 W (nominal profile), so EOL sizing safe; running-simulator SoC optimistic. Options: (a) DC by PA level 4/7/11/23 W (recommended); (b) LOW = 11 W. **Flag S3, simulator owner.**

### Notes
- Simulation result worth keeping: filtered OQPSK gives no ACPR benefit over QPSK through a backed-off smooth SSPA (needs 0.14 dB more back-off), but 2.7 dB better ACPR through a hard limiter.
