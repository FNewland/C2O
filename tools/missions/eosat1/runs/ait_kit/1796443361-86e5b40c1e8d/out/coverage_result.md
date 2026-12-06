# LEOP cards validated on the PFM in the system validation test (SVT)

| Card | Steps | TC | Verify | Steps G / S / O | TC / Verify in G + S steps |
|---|---|---|---|---|---|
| LEOP-001 | 9 | 9 | 25 | 7 / 2 / 0 | 9 / 25 |
| LEOP-002 | 6 | 4 | 16 | 6 / 0 / 0 | 4 / 16 |
| LEOP-004 | 8 | 9 | 14 | 2 / 6 / 0 | 9 / 14 |
| LEOP-007 | 6 | 11 | 19 | 5 / 1 / 0 | 11 / 19 |
| LEOP-005 | 6 | 5 | 16 | 1 / 2 / 3 | 1 / 6 |
| LEOP-006 | 8 | 13 | 18 | 7 / 1 / 0 | 13 / 18 |
| LEOP-003 | 7 | 12 | 11 | 2 / 5 / 0 | 12 / 11 |
| **Total** | 50 | 63 | 119 | 30 / 17 / 3 | 59 / 109 |

Shares of steps G / S / O: 60 / 34 / 6 %.

Variant 'no GPS signal simulator': 6 steps moved; steps G / S / O 30 / 11 / 9 (O 18 %).

## Checks

- **PASS** Matches the expected value of steps: 50 vs 50 (tolerance 0) V1 C13.24
- **PASS** Matches the expected value of tc: 63 vs 63 (tolerance 0) V1 C13.24
- **PASS** Matches the expected value of verify: 119 vs 119 (tolerance 0) V1 C13.24
- **PASS** Matches the expected value of steps_G: 30 vs 30 (tolerance 0) V1 C13.25
- **PASS** Matches the expected value of steps_S: 17 vs 17 (tolerance 0) V1 C13.25
- **PASS** Matches the expected value of steps_O: 3 vs 3 (tolerance 0) V1 C13.25
- **PASS** Matches the expected value of variant0_steps_O: 9 vs 9 (tolerance 0) V1 C13.26
