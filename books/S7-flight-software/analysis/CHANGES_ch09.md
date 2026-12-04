# S7 Chapter 9 — change log

## 2026-12-01 — first draft (agent S7c)

Written: `chapters/09_fdir.md` (about 8 700 words); `analysis/ch09_fdir_latency.py` (+ json), `NUMBERS_ch09.md`;
figures `fig_s7_09_1_hierarchy`, `fig_s7_09_2_safe`, `fig_s7_09_3_latency` (scripts in `figures/scripts/`).
Depends on `analysis/ch10_contacts.py` (ground-loop gaps). Inputs read: subsystems/fdir.yaml, obdh.yaml,
monitoring/s12_definitions.yaml, s19_rules.yaml, obcp/02_safe_mode_entry.yaml, fdir/fault_propagation.yaml,
fdir/procedures/safe_mode_entry.yaml, manual/04_obdh.md, manual/08_fdir.md; simulator engine.py
(_tick_fdir, _tick_fdir_advanced, boot-loader gate), obcp.py, models/obdh_basic.py.

Plan deviations: WE9.1 also computes the ground-loop alternative because OBCP 2 cannot be started on board;
WE9.2 compares the documented three-reset rule with the model's behaviour; WE9.3 uses the configuration's comment
history as SFMECA field evidence. Section 9.8 (watchdog recovery) added to hold WE9.2 and two findings.

Design-review findings (provisional numbers; last agent renumbers):
- **S7-DR-31** No single on-board path executes the manual's eight-step safe-mode sequence: four partial
  implementations (threshold rules, phase-6-gated cascade procedure, OBCP 2, subsystem logic); no S19 rule can
  start OBCP 2 (actions are S8 function ids only). Options: one safe-mode function (recommended); S19 action as
  any TC incl. TC(18,3); document per trigger.
- **S7-DR-32** The three-consecutive-watchdog-reset rule (OBDH-02) is not implemented in `obdh_basic.py`; the
  model auto-boots after every reset; the only backstop is `reboot_count > 4 -> spacecraft_emergency`, counting
  all reboots. Documented lock-up 110 s vs model's fifth reboot at 190 s, continuing. Options: implement in FPGA
  watchdog with E-7 fallback (recommended); correct manual.
- **S7-DR-33** The software watchdog is held (timer zeroed) in SAFE as well as EMERGENCY in the model; manual says
  only EMERGENCY holds it. Options: keep armed in all application modes (recommended); rely on FPGA watchdog.

Notes for the editor: fdir.yaml holds 17 threshold rules (not 18). The S19 census is a keyword search of comments
and is labelled as such in the text.
