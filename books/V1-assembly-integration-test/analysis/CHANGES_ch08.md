# V1 — Changes, Chapter 8 (Electrical integration and functional tests)

## 2026-12-01 — First draft (pass 1)

- Wrote `chapters/08_electrical_integration_functional_tests.md` (≈ 6 800 words), sections 8.1–8.7 as planned; two
  worked examples (sequential power-on current profile; ground coverage of COM-001…COM-013 as the CPT); 7 problems
  with answers.
- Analysis: `analysis/ch08_electrical.py` → `analysis/NUMBERS_ch08.md`. Power-on profile from `eps.yaml` and
  `aocs.yaml control.modes`, checked against `sim/tools/power_budget.py --profile nominal` (22.6 W orbit average;
  run read-only, output not saved inside `sim/`); line currents against `mcs/limits.yaml`; AWG 24 resistance from
  first principles; CPT coverage parsed from the 13 commissioning files with an assertion on step counts; operating
  hours against GEVS §2.3.4 (clauses read this pass).
- Figures: `fig_v1_08_1_safe_to_mate.py`, `fig_v1_08_2_power_on.py`, `fig_v1_08_3_cpt.py`.
- Plan deviation: the plan's power-on check "sum against power_budget.py nominal load 28.8 W" was changed: 28.8 W is
  the `eps.yaml` sizing load; the tool's nominal orbit-average is 22.6 W, which the ground steady state (23.9 W with
  continuous TX) reproduces once the TX duty is applied. Table 8.2 uses a notional connector pin-out (no supplier
  pin-out verified).
- Design-review findings (provisional):
  - **V1-DR-81** — AOCS suite line yellow-high 0.7 A leaves 12 % at 24.0 V (29 % at 27.7 V) above FINE_POINT average
    current; transients not covered. Recommend measurement on FlatSat and a persistence filter. Owners S4/S3.
  - **V1-DR-82** — planned campaign 302 powered hours vs GEVS 1000 h / 350 h failure-free / 200 h in vacuum; no
    tailoring rationale recorded. Recommend class D tailoring with final 100 h failure-free plus 500 h burn-in for
    category C units. Owner D4 / project PA.
- New extension proposed: V1-X81 (provisional) bonding and isolation criteria (`EXTENSIONS_ch08.md`).
- House-style pass done.
