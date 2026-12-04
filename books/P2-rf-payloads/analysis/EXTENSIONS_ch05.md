# P2 Chapters 5–8 — proposed extension amendments (no new extension numbers)

| Ext | Proposal | Basis |
|---|---|---|
| E1 | Keep 3.5 W. Bottom-up estimate 3.24 W (Ch. 5 WE5.3); FPGA may draw up to 1.72 W before E1 is exceeded. Add STANDBY power 0.94 W [estimated]. | `ch05_adc_sdr.py` G |
| E1 | Make channels 75/76 (message 27) baseline, not option: four more DDC chains, no hardware (P2-DR-62). | `ch06_ais.py` G2 |
| E2 | Correct the reasoning: NorSat-1's second antenna raised messages ×1.83 and ships ×1.51 in the Mediterranean, ships ×1.01 in the N. Atlantic; not "roughly doubled ship count" (P2-DR-61). Design unchanged. | ERIKSEN2019 Table 4 |
| E5 | Note: downlink share of decoded AIS is 24.4 % of the refined HIGH capacity (196.4 MB/day), not 13 % (P2-DR-51). Optional 32-byte routine record (16 %). | `ch05_adc_sdr.py` A |
