# S7 Chapter 6 — changes log

## 2026-12-01 — first draft

Written: `chapters/06_pus_core.md` (about 6595 words); `analysis/ch06_pus_core.py` (flies the simulator engine) and its
JSON; `analysis/NUMBERS_ch06.md`; figures `fig_s7_06_1_s1`, `fig_s7_06_2_sid2`, `fig_s7_06_3_db`.

Worked examples: WE6.1 acceptance pipeline (TTC_SET_DATA_RATE HIGH with antenna stowed → TM[1,1], [1,3], [1,8] code
0x0007 with notice, event 0x030B; plus a corrupted-CRC and a foreign-APID TC, both executed); WE6.2 SID 2 re-pack
153 → 134 octets, 38.0 bit/s (2.16 % of HK), and the S12-limit vs HK-range check; WE6.3 database consistency (220 = 220
commands; all 458 parameters in XTCE; HK containers missing for SIDs 7, 8, 9, 11).

Design-review findings (provisional):
- **S7-DR-61** TC acceptance checks neither the packet CRC nor the destination APID (demonstrated by engine run).
- **S7-DR-62** Secondary-header octet 0: TC 0x20, TM 0x10 (TMBuilder) and 0x12 (SecondaryHeader); against PUS-C the TM value reads as version 1; decoder reads version from the low nibble.
- **S7-DR-63** S1 request identifier: 32-bit (APID≪14)|seq in TM[1,1/2/7/8], 16-bit sequence count in TM[1,3/4/5].
- **S7-DR-64** Gyro-bias S12 limits ±0.5 deg/s outside the SID 2 representable range ±0.32767 deg/s.
- **S7-DR-65** XTCE has no containers for HK SIDs 7, 8, 9, 11 (including the beacon).

Plan deviations: script `ch06_pus_core.py` (plan: `06_hk_packing.py`) covers all three worked examples. WE6.2's plan
check "saturation behaviour for the 0x0217 example" is left to Ch. 14 (`ch14_saturation.py`), which owns field ranges;
Ch. 6 adds the S12-limit range check instead. Sources: no new references.
