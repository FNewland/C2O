# V1 — Changes, Chapter 7 (EGSE and test software)

## 2026-12-01 — First draft (pass 1)

- Wrote `chapters/07_egse_test_software.md` (≈ 6 000 words), sections 7.1–7.7 (7.4 added for the procedure
  conversion; the plan's 7.4 SVF and 7.5 configuration control became 7.5 and 7.6; 7.6 Yamcs/COSMOS became 7.7).
  Two worked examples (COM-001 converted to AIT-EPS-001; AIT limit set for TVAC); 8 problems with answers.
- Analysis: `analysis/ch07_egse.py` → `analysis/NUMBERS_ch07.md`. Uses the MCS's own `markdown_steps` adapter, parses
  the Verify lines and asserts every name–ID pair against `parameters.yaml`; runs `sim/tools/procedure_audit.py`
  with its output directory redirected to `analysis/out_v1b/procedure_audit/`; checks the committed XTCE export
  against the catalogues (220/220 commands; 471 = 458 + 13 header parameters).
- Incident and correction: a first exploratory run of `procedure_audit.py` with its default settings overwrote the
  tracked files `sim/workspace/audit/procedure_audit.{html,json}`; they were restored with `git checkout` at once and
  `git status` showed `sim/` clean afterwards. The analysis script now always redirects the output.
- Figures: `fig_v1_07_1_egse.py`, `fig_v1_07_2_dataflow.py`, `fig_v1_07_3_procedure.py` (rendered from the conversion
  JSON).
- Design-review findings (provisional):
  - **V1-DR-71** — COM-001 step 6 requests 0x0108 (`eps.eclipse_flag`) as "total load power"; should be 0x0106
    (`eps.power_cons`); procedure_audit does not detect semantic mislabels. Owners O1/simulator.
  - **V1-DR-72** — 7 of 14 COM-001 verifications are not machine-convertible and the Markdown adapter converts none;
    conversion loses intra-step order and turns "≈ 0" into "== 0". Recommend a constrained verify-line form and
    adapter support.
- Not run: the procedure on the simulator (needs a running simulator/MCS); the chapter describes the conversion and
  the static checks only and says so. `tm_report.py` and `generate_xtce.py` not run (the latter would write into
  `sim/`).
- House-style pass done.
