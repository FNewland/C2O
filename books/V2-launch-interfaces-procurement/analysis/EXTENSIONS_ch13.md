# V2 Chapter 13 — proposed EOSAT-1 extension values

| ID | Quantity | Proposed value | Reasoning | Source | Consistency |
|---|---|---|---|---|---|
| X13-1 | LEOP station network | All five configured stations (Iqaluit, Troll, Svalbard, Inuvik, O'Higgins) for the first day, against O1's Iqaluit + Troll | With two stations the worst-case second usable pass is 6.12 h after separation, needing 98.0 % SoC under the battery-only bound; five stations bring it to 2.87 h and 67.8 % (V2-DR-10). | `ch13_separation.py` §C, §F | `orbit.yaml ground_stations` unchanged; affects O1's LEOP plan, not the configuration. |
| X13-2 | Minimum usable first-contact pass | 4 min after transmitter enable [ASSUMPTION] | Enough for LEOP-001's first acquisition and boot steps. | O1 ch. 14 card flow | — |
| X13-3 | Receiver-on time after separation | 30.5 min (timer 1 800 s + 30 s power stabilisation) | Simulator sequence of X9; battery load starts here. | `simulation.yaml`; `manual/09_leop.md` §3.1 | Consistent with H4b (first RF 31.67 min). |
