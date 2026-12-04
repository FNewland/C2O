# EOSAT-1 extension values proposed in Chapters 13–15 (refines X7; for the editor)

**X7 (refined) — protoflight thermal campaign.** No configured value changes.

| Item | Value | Basis |
|---|---|---|
| Thermal-balance cases | hot operational, cold operational, survival, plus a designed cold case with an extra 3 W test heater on the −Z face | Ch. 13 §13.7.3; Ch. 14 §14.3.3 (separates the imager-island conductance from internal radiation) |
| Balance configuration | wings stowed (1.0 W/K contact), black LN2 shroud ≈ 100 K, absorbed-flux heaters on each body face at the orbit-average absorbed power of Table 13.3, zero-Q guard on the harness | Ch. 13 §13.3 |
| Stabilisation | < 0.1 °C/h for 4 h (GEVS §2.6.4.2.5); expected ≈ 8 h + 4 h per case (slowest mode τ₁ = 2.50 h) | `ch13_stabilisation.py` |
| TVAC plateaus (structure reference) | +45.4 / −12.8 °C, limited at both ends by the imager | `ch13_test_levels.py`; cf. S2-DR-02, S2-DR-11 |
| TVAC cycles and dwells | 4 cycles, tailored dwells (stabilisation + 2 h functional) per GEVS App. B; 12 cycles and 100 h hot/cold recorded as the GEVS goal and argued as a deviation | Ch. 13 §13.5.3 |
| Thermocouples | 28 (14 nodes, 6 face extras, 3 heater pairs, 2 guards) | Ch. 13 §13.4 |
| Chamber time | 137 h (tailored, 4 cycles) | `ch13_stabilisation.py` [ASSUMPTION: pump-down 8 h, bakeout 24 h, return 6 h, plate 1.0 W/K] |

Consistency: depends on the X1 ruling (S2-DR-13); if the AFTs are re-based inside the datasheet ratings, the unit levels
of Table 13.6 change, the system plateaus do not (they are set by the ratings).

**X5 (use).** Correlation and in-orbit fitting take the ±0.5 K sensor accuracy as 2σ (σ = 0.25 K).

**Operations (for O1, not an extension value).** Proposed limit rule (Ch. 15 §15.1.2): red = allowable inset 5 K,
yellow = red inset 5 K or the stuck-heater rise in the response time; OBC red −20/+60, yellow −10/+55 °C (S2-DR-01).
