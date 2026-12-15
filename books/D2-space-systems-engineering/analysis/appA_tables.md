**Table A.1** — EOSAT-1 requirement baseline by level (X-04), with allocation, method coverage and open TBD/TBC items at PDR.

| Level | Count |
|---|---|
| Mission (MR) | 10 |
| System (SR) | 50 |
| Subsystem (SSR) | 100 |
| Interface (IR) | 25 |
| Operations (OR) | 20 |
| **Total** | **205** |
| System requirements allocated to subsystems | 88.0 % |
| Requirements with a verification method | 95.6 % |
| Open TBD / TBC | 11 / 7 (8.8 %) |

*[Source: analysis/ch09_reviews.py (9A); appA_datapack.py]*

Chapter 2 works with a seed set of 47 of these requirements (6 mission, 15 system, 16 subsystem, 6 interface and 4 operations); its open TBD/TBC items fall from 9 at SRR to 5 at PDR and 2 at CDR, and its upward trace coverage is 97.6 %. Table A.1 counts the full baseline that Chapter 9 reviews at PDR.

*[Source: analysis/ch02_requirements_metrics.py (2A); appA_datapack.py]*

**Table A.2** — EOSAT-1 internal interface register (30 interfaces): identifier, from, to, type and controlled parameter.

| ID | From | To | Type | Parameter | Source |
|---|---|---|---|---|---|
| IF-EPS-OBC-01 | EPS | OBDH | E | obc line, non-switchable, 6.0 W | eps.yaml obc_power_w |
| IF-EPS-TTC-01 | EPS | TT&C | E | ttc_rx 1.5 W always on; ttc_tx 5/11 W; bus 24.0-33.6 V against 11-28 V stated for the reference transceiver (D2-DR-22) | eps.yaml |
| IF-EPS-PL-01 | EPS | PL | E | 5.0 V rail, 5.5 W imaging / 2.4 W standby | eps.yaml |
| IF-EPS-PL-02 | EPS | PL | E | fpa_cooler line 15.0 W | eps.yaml, payload.yaml |
| IF-EPS-AOCS-01 | EPS | AOCS | E | aocs_wheels line, 4-15 W by mode | simulation.yaml, aocs.yaml |
| IF-EPS-TCS-01 | EPS | TCS | E | htr_bat 8 W, htr_obc 4 W | tcs.yaml, simulation.yaml |
| IF-EPS-PROP-01 | EPS | PROP | E | prop line: firing 60 W + reservoir heater 20 W + PPU 2 W; rating 82 W, trip 4.0 A; bus 24.0-33.6 V against 12-28 V stated for the unit (D2-DR-21) | prop.yaml; simulation.yaml |
| IF-OBC-EPS-01 | OBDH | EPS | D | line switching TCs; HK 0x0100-0x010A | eps.yaml param_ids |
| IF-OBC-AOCS-01 | OBDH | AOCS | D | mode TCs; HK 0x02xx | aocs.yaml |
| IF-OBC-TTC-01 | OBDH | TT&C | D | TC frames 4 kbit/s in, TM 1/16/128 kbit/s out | ttc.yaml |
| IF-OBC-PL-01 | OBDH | PL | D | capture TCs; image store 20 000 MB; HK 0x06xx | payload.yaml |
| IF-OBC-TCS-01 | OBDH | TCS | D | heater TCs; HK 0x04xx | tcs.yaml |
| IF-OBC-PROP-01 | OBDH | PROP | D | two-step arm 0xA5C3 within 300 s; HK 0x0Bxx | prop.yaml |
| IF-AOCS-EPS-01 | AOCS | EPS | D | Sun vector for SADA tracking (0x02B3-B5) | eps.yaml, aocs |
| IF-AOCS-PL-01 | AOCS | PL | D | FINE_POINT required for capture | power_budget.py profile |
| IF-AOCS-PROP-01 | AOCS | PROP | D | arm interlock modes 4/5/9, att. error <= 2 deg | prop.yaml interlocks |
| IF-PROP-AOCS-01 | PROP | AOCS | M | thrust offset 5 mm -> 4.0 uN m torque | prop.yaml |
| IF-TCS-PL-01 | TCS | PL | T | FPA target -15 C; payload-panel_mz 1.5 W/K | payload.yaml, tcs.yaml |
| IF-TCS-EPS-01 | TCS | EPS | T | battery-panel_py 0.25 W/K; 0-45 C red limits | tcs.yaml, limits.yaml |
| IF-TCS-OBC-01 | TCS | OBDH | T | obc-structure 0.6 W/K (assumed, not measured; D2-DR-23) | tcs.yaml |
| IF-TCS-PROP-01 | TCS | PROP | T | iodine reservoir 80-110 C to arm | prop.yaml interlocks |
| IF-STR-EPS-01 | STR | EPS | M | wings on +/-Y, 1.07 kg each, hinge 0.05 W/K | eps.yaml, tcs.yaml |
| IF-STR-PL-01 | STR | PL | M | −Z face aperture, no cells on -Z | eps.yaml, tcs.yaml |
| IF-STR-PROP-01 | STR | PROP | M | thruster on -X, thrust +X body | prop.yaml |
| IF-STR-TTC-01 | STR | TT&C | R | S-band patches on +Z and -Z, 3 dBi | ttc.yaml |
| IF-STR-AOCS-01 | STR | AOCS | M | 4-wheel pyramid, inertia 0.18/0.15/0.06 kg m2 | aocs.yaml |
| IF-STR-OBC-01 | STR | OBDH | M | avionics stack mount | tcs.yaml node |
| IF-STR-TCS-01 | STR | TCS | T | panel-structure conductors 0.04-1.5 W/K | tcs.yaml |
| IF-PL-OBC-01 | PL | OBDH | D | 4 MiB raw frame per capture; readout 96 Mbit/s | payload.yaml |
| IF-TTC-OBC-01 | TT&C | OBDH | D | decoded TCs; 24 h command-loss switch | ttc.yaml |

*[Source: analysis/ch05_interfaces.py (N² register); appA_datapack.py]*

**Table A.3** — EOSAT-1 mass budget by phase (D1 Table 8.4 policy, X-03 categories) against the CDS 6U typical maximum of 12.00 kg.

| Phase (review) | Dry MEV (kg) | System margin | Wet total (kg) | Margin against 12.00 kg |
|---|---|---|---|---|
| A (SRR) | 13.25 | 20 % | 16.29 | −35.7 % |
| B (PDR) | 13.25 | 10 % | 14.96 | −24.7 % |
| C (CDR) | 13.05 | 5 % | 14.09 | −17.4 % |
| D (AR, measured) | 12.00 | 0 % | 12.39 | −3.2 % |

Node masses sum to 10.90 kg against 12.0 kg dry; unallocated 1.10 kg (X-01). Equipment maturity allowance at Phase A/B: 10.4 %.

**Table A.4** — EOSAT-1 power and ΔV budgets.

| Budget | Value |
|---|---|
| EOL orbit-average generation, worst beta | 45.1 W |
| Orbit-average load, nominal imaging | 26.5 W |
| Power margin against capability / over load | 41.2 % / 70.2 % |
| ΔV capability (iodine thruster, Isp 1165 s) | 354.3 m/s |
| ΔV required, EOSAT-1 rule / ESA rule | 65.75 / 75.67 m/s |
| ΔV margin, EOSAT-1 rule / ESA rule | +288.6 / +278.7 m/s |
| Thruster starts / firing time for the budget | 848 (109 qualified) / 283 h (1500 h rated) |
| Power ratio, one arc per orbit, EOL worst beta | 1.15 (≥ 1.10 required) |
| ΔV remaining at ELR (design drag) / reserve | 333.0 / 40 m/s |
| Starts remaining at ELR (design drag) / reserve | 575 / 500 |

*[Source: analysis/00_baseline_check.py (H1–H3); analysis/ch14_operations_eol.py; appA_datapack.py]*

**Table A.5** — EOSAT-1 risk register at PDR (X-09; 5 × 5 scales of D1 §15.2).

| ID | Risk | L | C | Score | Band |
|---|---|---|---|---|---|
| R-01 | Wet mass exceeds launch allocation | 5 | 4 | 20 | critical |
| R-02 | Start reserve eroded by drag above design case | 3 | 4 | 12 | high |
| R-03 | Disposal lifetime > 5 yr under low solar activity | 3 | 3 | 9 | medium |
| R-04 | Imager TRL 5 at PDR delays CDR | 3 | 4 | 12 | high |
| R-05 | Single-string magnetometer, gyros and propulsion | 2 | 4 | 8 | medium |
| R-06 | Continuous imaging drains battery (operator error) | 2 | 3 | 6 | medium |
| R-07 | Unverified on-board parameter change (Hitomi pattern) | 2 | 5 | 10 | high |

*[Source: X-09; analysis/ch10_risk_reserve.py (10A); appA_datapack.py]*

**Table A.6** — EOSAT-1 project schedule (X-07, back-planned from orbit.yaml `t0_epoch`).

| Milestone | Date | Months from Phase B kick-off |
|---|---|---|
| Phase B kick-off | 2024-01-08 | 0.0 |
| SRR | 2024-03-18 | 2.3 |
| PDR | 2024-07-15 | 6.2 |
| CDR | 2025-03-17 | 14.3 |
| QR | 2026-01-19 | 24.4 |
| AR | 2026-05-11 | 28.1 |
| ORR | 2026-06-22 | 29.4 |
| FRR | 2026-07-27 | 30.6 |
| LRR | 2026-08-18 | 31.3 |
| T0 | 2026-08-20 | 31.4 |
| CRR | 2026-09-17 | 32.3 |
| ELR | 2028-08-21 | 55.4 |
| MCR | 2028-10-16 | 57.3 |

*[Source: analysis/d2_extensions.yaml milestones; appA_datapack.py]*

**Table A.7** — EOSAT-1 cost baseline and earned-value status (X-06, X-11; kCAD 2025; all lines assumptions).

| Quantity | Value |
|---|---|
| Bottom-up hardware / total to end of operations | 944 / 2108 kCAD |
| Monte Carlo P50 / P70 / P80 | 2126 / 2209 / 2261 kCAD |
| D1 mass-CER total for the same 7 lines / bottom-up | 6573 / 924 kCAD (ratio 7.1) |
| EVM at month 15: CPI / SPI / EAC (BAC/CPI) | 0.857 / 0.873 / 1465 kCAD |

*[Source: analysis/00_baseline_check.py (H4, H5); appA_datapack.py]*

**Table A.8** — EOSAT-1 VCD sample (30 lines) at the acceptance review.

| Quantity | Value |
|---|---|
| Lines due by AR / closed | 20 / 14 (70.0 %) |
| Closed with RFD / by operating rule | SR-MASS-001 / SR-PWR-002 |
| Open (nonconformance or finding) | SR-THM-001, SR-WDG-001, SR-CLK-001, SR-ITU-001, SR-CDS-001, SR-DRAG-001 |
| Planned for in-orbit verification | MR-001, SR-AOCS-001, SR-PL-001 |

*[Source: analysis/ch13_verification.py (13A); appA_datapack.py]*
