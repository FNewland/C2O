# S6 Chapter 6 — change log

## 2026-12-01 — First draft
- Wrote `chapters/06_buses_and_interfaces.md` (≈ 6 200 words): bus selection, CAN frames/stuffing/timing/CANopen/redundancy, I²C and SPI, UART/RS-422, SpaceWire and RMAP, discretes, bus ICD; 2 worked examples, 4 figures, 8 problems.
- Scripts: `ch06_can_load.py` (CAN, bit timing, SpaceWire/RMAP, I²C, RS-422 in one file; PLAN listed three), `ch06_problems.py`. Numbers in `NUMBERS_ch06.md`. Figures `fig_S6_06_1_can_frame` … `fig_S6_06_3_i2c_recovery`.
- New source Davis-2007 (`SOURCES_ch06.md`) for the worst-case stuffing bound.
- **Plan deviations.** `tools/obc-budget` does not exist; own script used. §6.6 written without ECSS-E-ST-50-14C (unverified).
- **Design-review finding.** S6-DR-25 A single CAN bus failure leads to EMERGENCY (FDIR `can_bus_status < 1`) with no autonomous switch-over, contrary to manual 04 §3.6; the only autonomous OBC_SELECT_BUS (S19 rule 5002) is triggered by the reboot count.
- **Observation.** 1 Mbit/s (E6) is far above need (0.31 % worst-case load); recommend the author consider 250–500 kbit/s for timing margin.
