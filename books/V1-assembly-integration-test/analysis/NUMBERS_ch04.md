# V1 Chapter 4 — number log

Scripts: `analysis/ch04_shaker_sizing.py`, `analysis/ch04_ait_schedule.py` (run 2026-12-01).

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C4.1 | Random force at 8.19 grms, m = 25 kg: rms; 3σ | 2.01; 6.02 | kN | V1-X03; `[ASSUMPTION V1-X14: 25 kg moving mass]` | F = m a; matches V1-X14 ≥ 6 kN | calculated |
| C4.2 | Sine peak force at 1.875 g | 0.46 | kN | Ch. 3 | random/sine computed separately; random governs | calculated |
| C4.3 | Random d_rms; 3σ peak-to-peak; v_rms | 0.245 mm; 1.47 mm; 59.2 mm/s | – | ASD/(2πf)^4, ^2 integrals | flat 0.04 g²/Hz case: numerical 0.3207 mm = closed form 0.3207 mm | calculated |
| C4.4 | Share of displacement mean-square below 40 Hz | 83 | % | – | f^−4 weighting | calculated |
| C4.5 | Sine at 5 Hz: displacement; velocity | 18.6 mm 0-pk (37.3 p-p); 0.585 m/s | – | a/ω², a/ω | NUMBERS H2.2 | calculated |
| C4.6 | Crossover for 25.4 mm p-p stroke | 6.06 | Hz | `[ASSUMPTION: stroke]` | d(f_c) = 12.7 mm | calculated |
| C4.7 | Sensitivity: 3σ force at 20 / 25 / 30 kg | 4.82 / 6.02 / 7.23 | kN | – | linear in m | calculated |
| C4.8 | Problem 4.2: 39 kg moving mass: rms; 3σ; sine | 3.13; 9.40; 0.72 | kN | 24 + 9 + 6 kg `[ASSUMPTION: 6 kg fixture]` | – | calculated |
| C4.9 | AIT campaign duration | 85 working days (17.0 weeks) | d | Table 4.3 `[ASSUMPTION: durations]`; TVAC 7 d from 143 h (Ch. 10) | enumerated longest path 85 d, same activities | calculated |
| C4.10 | Critical path | A02 A03 A06–A17 A19 A20 A21 (17 activities) | – | CPM | all zero-float, connected chain | calculated |
| C4.11 | Float: A01, A04, A05; A18 | 11; 6 | d | CPM | LS − ES | calculated |
| C4.12 | Facility days: cleanroom / lab / transport / shaker / TVAC / RF | 57 / 25 / 4 / 5 / 7 / 4 | d | Table 4.3 | sum = 102 activity-days | calculated |
| C4.13 | Environmental block A11–A16 | 22 d (26 %) | d | – | – | calculated |
| C4.14 | Schedule with 20 % / 25 % margin | 102 d (20.4 wk) / 107 d (21.4 wk) | d | `[ASSUMPTION: margin policy]` | – | calculated |
| C4.15 | TVAC slip 10 d; with re-plan | 95 d (+10); 89 d (+4) | d | CPM with availability constraint | slip on zero-float path passes through in full | calculated |
| C4.16 | TVAC shifts | 18 eight-hour shifts; 36 person-shifts; 6.0 per person for 6 people | – | 142.7 h (ch10_tvac.json, rerun 2026-12-04 on the iodine network; was 144.1 h) | ceil(142.7/8) | calculated |
| C4.17 | Problem 4.6: external campaign cost | 98 000 + 50 400 = 148 400 | CAD | `[ASSUMPTION: day rates in problem]` | hand sum | calculated |
| C4.18 | Problem 4.7: A02 = 10 d | duration 80 d; TF(A05) 6 d | d | CPM | – | calculated |
| C4.19 | Problem 4.8: six cycles | 186.1 h; 24 shifts; 48 person-shifts | – | 6 × 21.68 + 56 h (Ch. 10 cycle; review 2026-12-03) | – | calculated |
