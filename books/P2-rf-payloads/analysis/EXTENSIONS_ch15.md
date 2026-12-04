# P2 Chapters 13–15 — proposed EOSAT-1/AIS additions (no new extension numbers)

All are proposals for the editor and the simulator maintainers; none changes `sim/configs/eosat1/`.

| Ext | Proposal | Basis |
|---|---|---|
| E7 | HK structure **SID 13** at 8 s for 0x0D00–0x0D0F (SIDs 1–9, 11, 12 in use; 10 removed per `telemetry/hk_structures.yaml`). Parameter list and limits: Ch. 15 Table 15.2 (0x0D0B line current, 0x0D0C SEU corrections, 0x0D0D mean frequency offset, 0x0D0E CRC-fail ratio, 0x0D0F last command status added to E7's list). | `ch15_day_plan.py` |
| E7 | Commands under prefix `RFP_` (SET_MODE, SET_CHANNELS, CAPTURE, CALIBRATE, ANT_RELEASE arm/fire, RESET_COUNTERS); function IDs for the editor. Mode codes 1 STANDBY, 2 RECEIVE, 3 CAPTURE, 4 CALIBRATE. | Ch. 15 §15.1.3 |
| E1 | `rf_payload` as a new EPS line index (configuration uses 0–8); overcurrent threshold 0.18 A (150 % of 3.5 W at 28.8 V). | `simulation.yaml` convention |
| E7 | CALIBRATE: internal noise source ENR ≈ 5 dB at the LNA input (floor rise 5.19 dB). | `ch14_yfactor.py` |
| — | Commissioning card COM-0xx (draft in Ch. 15 WE15.3), after COM-006/COM-007. | O1 card format |
| IR | IR-RF-01 relaxed to 420 K plus a sensitivity requirement (−118.8 dBm at 20 % PER) — P2-DR-09; IR-THM-01 values to S2 — P2-DR-10. | Ch. 14 |
