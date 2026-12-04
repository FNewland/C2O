# CHANGES — Chapter 13 (drafting pass, 2026-12-01, agent S5d)

- Wrote `chapters/13_chemical_propulsion_systems.md`: sections 13.1–13.6 as PLAN.md (13.6.4 trade added), five worked examples
  (blowdown isothermal/adiabatic; preheat time and energy; thrust-offset momentum; tank pressure against temperature; trade for
  64.1 m/s), Tables 13.1–13.4, Figures 13.1–13.3, verification note, summary, 9 problems with answers.
- Scripts: `ch13_blowdown.py`, `ch13_interfaces.py` (preheat, momentum, trade), `ch13_problems.py`; NUMBERS_ch13.md.
  Figures: `fig_s5_13_1_schematic`, `fig_s5_13_2_blowdown`, `fig_s5_13_3_momentum` (PLAN's 13.3 trade figure replaced by
  Table 13.4 and the momentum figure, which teaches more).
- Plan deviations: PLAN script names `13_blowdown.py`, `13_trade.py`, `13_preheat_energy.py` → `ch13_blowdown.py` and
  `ch13_interfaces.py` (preheat and trade together). Preheat example uses the `tcs.yaml` RC node (C 50 J/K, G 0.0417 W/K) instead
  of the flat 12 W × 20 min only. Trade uses the ENPULSION NANO R3 instead of ECAPS 1N alone (ECAPS 1N is a thruster, not a module).
- New extension X8 (diaphragm) and X6 update in `EXTENSIONS_ch13.md`.

## Design-review findings (final numbers; register in Appendix F)
- **S5-DR-10** Thrust offset 5 mm: momentum d·m·Δv exceeds the 36.7 mN m s X/Y wheel authority for burns above 0.59 m/s
  (0.85 m/s planner default 1.43×; 5.72 m/s disposal burn 9.5×; whole disposal 2.08 N m s). Options: offset ≤ 0.53 mm;
  segmented burns with pre-bias and dumps (~29 segments); larger wheels/gimbal. Owner S5 + S4, O1.
- **S5-DR-11** MEOP undefined: with 22.0 bar at 20 °C [A], 24 bar arm interlock reached at 41.9 °C, 24.76 bar at 50 °C.
  Options: MEOP at hot case and interlock above it; load at 21.3 bar; hold tank < 40 °C. Owner S5 + S2.
- Observations: configured 20 min preheat is short of the 21.6 min needed from a −10 °C module; adiabatic thrust sag up to 3 %
  within a long burn lengthens disposal burns beyond the isothermal prediction.
