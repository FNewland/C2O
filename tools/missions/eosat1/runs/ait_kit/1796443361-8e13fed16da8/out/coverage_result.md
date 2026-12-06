# Commissioning cards COM-001 to COM-013 as the comprehensive performance test (CPT)

| Card | Steps | TC | Verify | Steps G / S / O | TC / Verify in G + S steps |
|---|---|---|---|---|---|
| COM-001 | 7 | 10 | 14 | 3 / 4 / 0 | 10 / 14 |
| COM-002 | 8 | 15 | 22 | 6 / 2 / 0 | 15 / 22 |
| COM-003 | 10 | 19 | 30 | 7 / 3 / 0 | 19 / 30 |
| COM-004 | 10 | 24 | 34 | 8 / 2 / 0 | 24 / 34 |
| COM-005 | 8 | 8 | 17 | 1 / 7 / 0 | 8 / 17 |
| COM-006 | 12 | 21 | 36 | 10 / 0 / 2 | 21 / 31 |
| COM-007 | 9 | 14 | 15 | 9 / 0 / 0 | 14 / 15 |
| COM-008 | 5 | 10 | 12 | 5 / 0 / 0 | 10 / 12 |
| COM-009 | 9 | 19 | 17 | 9 / 0 / 0 | 19 / 17 |
| COM-010 | 9 | 21 | 19 | 4 / 4 / 1 | 20 / 17 |
| COM-011 | 11 | 36 | 32 | 7 / 1 / 3 | 28 / 25 |
| COM-012 | 9 | 22 | 26 | 4 / 4 / 1 | 19 / 23 |
| COM-013 | 5 | 8 | 18 | 3 / 1 / 1 | 8 / 18 |
| **Total** | 112 | 227 | 292 | 76 / 28 / 8 | 215 / 275 |

Shares of steps G / S / O: 68 / 25 / 7 %.

Functional test duration 6.88 h for 215 TC and 275 verifications (set-up 60 min, 1 min per TC, 0.5 min per verification). [engineering estimate]

## Checks

- **PASS** Matches the expected value of steps: 112 vs 112 (tolerance 0) V1 C8.11
- **PASS** Matches the expected value of steps_G: 76 vs 76 (tolerance 0) V1 C8.12
- **PASS** Matches the expected value of steps_S: 28 vs 28 (tolerance 0) V1 C8.12
- **PASS** Matches the expected value of steps_O: 8 vs 8 (tolerance 0) V1 C8.12
- **PASS** Matches the expected value of gs_tc: 215 vs 215 (tolerance 0) V1 C8.13
- **PASS** Matches the expected value of gs_verify: 275 vs 275 (tolerance 0) V1 C8.13
- **PASS** Matches the expected value of duration_h: 6.875 vs 6.9 (tolerance 0.05) V1 C8.14 (printed to 0.1 h)
