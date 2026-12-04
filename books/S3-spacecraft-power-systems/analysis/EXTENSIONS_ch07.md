# EOSAT-1 extensions and findings proposed in Chapter 7

No new EOSAT-1 parameter. Assumptions used: 20 % capacity fade at EOL (conventional); battery heater at 50 % duty in the
LEOP case; thermal cold case = simulator nominal boundaries −10 K (pending S2).

## Findings for the editor

| ID | Finding | Evidence | Book's handling |
|---|---|---|---|
| F1 (worked) | With one shorted cell the 7S pack crosses the 28.4 V UV flag at 88.1 % SoC and the 27.7 V EPS-safe level at 79.8 %; a nominal eclipse from 90 % ends at 27.44 V, so the ladder trips every orbit. An open cell loses the 1P battery. | ch07_cell_failure.py | Design-review finding with three options; recommended: cell-count-aware ladder (levels × 7/8: 24.85/24.24/22.84/22.66 V) on detection of a ~3.6 V step; cell bypass for a successor. Carried to Ch. 11. |
| F10 | The simulator's tumbling-generation branch multiplies the Cauchy mean projection by cos β; a randomly tumbling body's mean projection is independent of β. The factor understates LEOP generation by 7–14 % (8.50 vs 9.08 W; 7.97 vs 9.26 W). | ch07_battery_sizing.py | Conservative; reported, no change required. |
| — | LEOP with detumble running and wings stowed has a 2.42 W deficit (6.42 W with heater): 16.6 h (6.2 h) from 90 % to O1's 50 % abort rule. | ch07_battery_sizing.py | Operational constraint for LEOP planning (O1 ch. 14). |
| — | Cycle life with 20 % fade governs battery size: 96.3 Wh against 100 Wh fitted (4 % margin). | ch07_battery_sizing.py | Reported. |
| F5 (unchanged) | Heater 8 W (tcs.yaml) vs 6 W integral (GS-BPX): authority 26.7 K vs 20 K; matters only for sinks colder than −15 °C. | ch07_heater.py | Book uses 8 W. |
