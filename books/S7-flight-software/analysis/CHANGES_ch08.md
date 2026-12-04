# S7 Chapter 8 — changes log

## 2026-12-01 — first draft

Written: `chapters/08_autonomy.md` (about 5994 words); `analysis/ch08_autonomy.py` (flies the simulator engine for
WE8.1 and WE8.2) and its JSON; `analysis/NUMBERS_ch08.md`; figures `fig_s7_08_1_chain`, `fig_s7_08_2_rulegraph`,
`fig_s7_08_3_obcp`.

Worked examples: WE8.1 battery-critical chain (rules 1001, 1002, 1003, 8006 fire in the cycle that first sees SoC < 10 %;
latency 0 cycles); WE8.2 OBCP 4 timing (1349 s; arm 10 s after set-burn, 88 s disarm margin) and engine runs showing
refused steps do not raise OBCP_STEP_FAILED; WE8.3 rule graph (edges 3003→8005, 5004→8005; no cycle; two rules bound
to multi-monitor parameters). Also the repetition-number false-alarm formula and table.

Design-review findings (provisional):
- **S7-DR-81** OBCP step outcome after the acceptance pre-check is not returned to the interpreter; refused steps
  neither fail nor abort the procedure, which reports COMPLETED. The comments of obcp/02 and obcp/04 claim the opposite.
- **S7-DR-82** S19 parameter triggers bind to a parameter (event 0x9000|param), not to a monitoring definition: 3001
  fires on the FPA warning at 14 °C; 8002 aborts a burn on any of three tank-pressure monitors, either side.
- **S7-DR-83** S19 actions bypass acceptance and S1 reporting and run synchronously without a depth bound; rules
  sharing a trigger run in file order.
Minor (in text, not numbered): duplicate battery under/over-temperature monitors on 0x0102 both trip below −5 °C;
momentum-envelope monitor low limit −1 on a non-negative quantity.

Plan deviations: one script `ch08_autonomy.py` replaces `08_obcp_timing.py` and `08_rule_graph.py`. The rule graph's
action→event table is from reading the simulator source (listed in the script), not generated. WE8.2's plan check
"interlock behaviour if bed cold" became an engine run of the shipped OBCP 4, in which PROP_ARM was refused for the
AOCS-mode interlock (0x0B04); the conclusion (procedure continues and reports success) holds for any interlock.
