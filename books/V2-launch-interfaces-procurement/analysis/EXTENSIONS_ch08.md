# EOSAT-1 extension proposals from Chapter 8

| ID | Quantity | Proposed value | Reasoning | Source | Consistency with configs |
|---|---|---|---|---|---|
| X5a (amends X5) | State of charge at final charge before dispenser close-out | 93 % (computed 92.8 %) for a 90 % separation SoC after ≤ 60 days | X5's 90 % final charge and simulation.yaml's 90 % separation SoC are inconsistent once storage drain (2.8 % in 60 d under A8-1/A8-2) is counted; finding V2-DR-09 | ch08_battery.py; X5; [SXRPUG] App. D scenario A | Keeps simulation.yaml eps.initial.soc_pct = 90; engine.py 95 % conflict (V2-DR-06) unchanged |
| A8-1 | Self-discharge of BPX cells at 20 °C | 1 %/month | Assumption pending datasheet | — | Inside X5 ≤ 3 %/60 d |
| A8-2 | Protection-circuit quiescent current | 20 µA | Assumption pending datasheet | — | Inside X5 ≤ 3 %/60 d |
