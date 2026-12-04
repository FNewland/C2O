# S6 Chapter 10 — drafting log

## 2026-12-01 — first full draft (agent pass S6c)

- Wrote `chapters/10_fpga_technology.md` (about 5 600 words): sections 10.1–10.5 as planned, plus 10.2.4 (power-up and configuration loading), 10.6 (EOSAT-1's payload interface, holding WE10.1) and 10.7 (handover to S7 and O1); Table 10.1 allocates EOSAT-1 functions to software or FPGA; summary; 6 problems with answers.
- Script `ch10_fpga_trade.py`: payload data rates from `payload.yaml`, software feasibility screen, SRAM configuration-upset exposure, weighted trade with one-at-a-time ±20 % sensitivity, break-even weight and two Monte Carlo weight studies, Yosys LUT counts (`hdl_ch10/parity32.v`, `hdl_ch11/tmr_counter.v`).
- Figures: `fig_S6_10_1_fabric.png`, `fig_S6_10_2_config_tech.png`, `fig_S6_10_3_lifecycle.png`.
- Extension refinements in `EXTENSIONS_ch10.md` (E8 interface rate and selection rationale).

### Design-review findings

- **S6-DR-92** — The configuration specifies a 96 Mbit/s focal-plane readout but no element that can receive it; the OBC has 8.1 instructions per pixel free and buses of at most 2 Mbit/s. Options: adopt E8 into the baseline (recommended); treat focal plane, interface and memory as one vendor payload unit; adopt an SRAM FPGA with the Chapter 11 analysis.
- Noted, not re-raised: `payload.yaml` records that the 244 Hz line rate was sized at 450 km (velocity-matched rate about 211 Hz at 513 km). The FPGA is sized at 244 Hz (conservative).

### Deviations from PLAN.md

- The plan's WE10.1 listed "detector readout [ASSUMPTION from P1: pixel rate TBC]"; `payload.yaml` already defines the readout (8 192 px × 4 bands × 12 bit × 244 Hz), so no assumption was needed.
- Software-on-OBC appears as a feasibility screen that fails, not as a scored option; the scored trade is flash vs SRAM FPGA. ASIC excluded on cost and schedule with reason stated.
- The ECSS-E-ST-20-40C review mapping in Figure 10.3 is presented as a common small-mission tailoring because the standard's phase and review names could not be confirmed from the open landing page (see `SOURCES_ch09.md` notes).
- Yosys was run from the YoWASP build, which lacks ABC; all synthesis uses `synth_ice40 -noabc`, stated in the text. The 32-bit parity result (21 LUT4 vs bound 11) is used to make the point that tool settings belong in the design record.
