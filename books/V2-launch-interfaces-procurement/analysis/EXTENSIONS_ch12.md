# V2 Chapter 12 — proposed EOSAT-1 extension values

| ID | Quantity | Proposed value | Reasoning | Source | Consistency |
|---|---|---|---|---|---|
| X5 (clarification) | Time and means of the final charge | Through an EXOpod Nova access window at dispenser close-out, L-30 d in X7; storage counted from close-out | EXOpod Nova has no standard charging umbilical; its access windows allow charging by a person [EXONOVA 4.2.5, 5.4]. X5's "L-14 d or the dispenser close-out, whichever is later" reduces to close-out when the team leaves at L-30. | [EXONOVA]; X5, X7 | No config equivalent. The final-charge value itself follows V2-DR-09 (93 %, pending ruling). |
| X12-1 | Separation state-of-charge floor (planning) | 84 % | Battery-only survival (no Sun, 9.3 W beacon load from receiver-on at 30.5 min) to the worst-case first usable Iqaluit/Troll pass over all separation times; 83.3 % rounded up. | `ch13_separation.py` §F | Uses `eps.yaml` battery, `simulation.yaml` uv_v (45.8 %), `orbit.yaml` stations. |
| X12-2 | GSE charge current for an access-window recharge | 1 A [ASSUMPTION] | Below C/3 for the 3.47 Ah pack; a conservative campaign-charger limit. | — | `eps.yaml` charge_efficiency 0.94 used in the recharge time. |
| X12-3 | Slip recharge rule | Storage ≤ 60 d: no action; > 60 d: waive if the ×2-drain prediction ≥ 84 %, else recharge through an access window | Protects against a drain known to a factor of two (Ch 12 Table 12.5). | Ch 12 §12.6.3 | Uses the Chapter 8 drain model (A8-1, A8-2). |
