# S6 Chapter 11 — drafting log

## 2026-12-01 — first full draft (agent pass S6c)

- Wrote `chapters/11_fpga_radiation_design.md` (about 6 300 words): sections 11.1–11.5 as planned, with 11.2.3 (scrub bandwidth) and 11.5.3 (campaign assembly) added; WE11.1 (scrub period for an SRAM alternative) and WE11.2 (TMR overhead from synthesis, place and route); fault-injection campaign on the same netlists; summary; 7 problems with answers.
- Scripts: `ch11_fpga_scrub.py` (scrub model with closed form and Monte Carlo check, bandwidth, injection sample sizes, beam planning, Poisson limits, sensitivity to the Chapter 7 physics rates) and `ch11_tmr_overhead.py` (Yosys + nextpnr on `hdl_ch11/tmr_counter.v`, five seeds; RTL fault-injection model, 4 000 injections per design).
- Figures: `fig_S6_11_1_upset_paths.png`, `fig_S6_11_2_scrub_fpga.png`, `fig_S6_11_3_tmr_overhead.png`, `fig_S6_11_4_fault_injection.png`.
- Extension proposals in `EXTENSIONS_ch11.md` (payload FPGA health telemetry; analysis-only values for the SRAM alternative).

### Design-review findings

- **S6-DR-93** — No telemetry shows the health of the payload FPGA's mitigation (payload `param_ids` stop at 0x0609 `checksum_errors`). Options: add corrected/uncorrectable counts and reset cause with an S5 event (recommended, E11-1); diagnostic packet on request; rely on image checksums.
- Analysis observation for the editor (not a baseline violation): with the Chapter 7 large-cell SRAM rate (4.15e-7 /bit/day) an output-voted TMR design would need a 13.7 ms scrub, below the 31.25 ms readback; any SRAM FPGA proposal must use its own measured configuration cross section.

### Deviations from PLAN.md

- `tools/seu-scrub` and `tools/fpga-lab` do not exist. The per-bit rate comes from the D1 range and the simulator's rate (S6 H3b), with Chapter 7's physics rates as a sensitivity case; synthesis and place-and-route used Yosys and nextpnr directly (YoWASP builds); the fault-injection campaign uses a Python RTL model of the same netlists instead of an fpga-lab cocotb run.
- WE11.1 reports simplex unavailability and TMR defeat probability against scrub period. The plan's metric, probability of a functional interrupt per orbit, does not depend on scrub period for a simplex design; it is given in the text (8.2e-4 per orbit, central case).
- F11.4 is a stacked bar chart, not a pie, for legibility.
- Design life three years (series baseline), not the plan's two-year active phase.
- Added Fmax and logic-cell counts from nextpnr to WE11.2 (not in the plan).
