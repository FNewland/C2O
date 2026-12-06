# TR-AIT-EPS-001B-EX: EPS bench functional test, illustrative run

> **[ILLUSTRATIVE AS-RUN DATA] This record was not measured; it shows the report format.** Illustrative values, not measurements: they show the report format. Bus voltage 30.1 V is the example value of V1 Appendix C.2; the step-7 reading under load is set close to the 28.4 V lower bound on purpose so the report shows a near-limit pass and its assessment.


| Field | Value |
|---|---|
| Procedure applied | AIT-EPS-001B v1.0 |
| Run identifier | RUN-EXAMPLE-001 |
| Item under test | name=EOSAT-1 model=PFM serial=001 |
| Execution (UTC) | 2026-12-04T13:00:00Z … 2026-12-04T13:40:00Z |
| Verdict | all steps passed and are recorded; the requirements listed in section 6 can be proposed for close-out |

## 1. Introduction

Report of an illustrative bench run of AIT-EPS-001B, to show the report content (V1 Appendix C.3).

**Assumptions**

- The as-run values are illustrative (synthetic: true in the as-run file)

## 2. Applicable and reference documents

- Test procedure applied: AIT-EPS-001B v1.0 (Derived from COM-001)
- Test specification: TSPE-EPS-01 EOSAT-1 PFM electrical functional tests (V1 Chapter 8)

## 3. Definitions and abbreviations

- Margin: for a range, the distance of the measured value to the nearer bound as a percentage of the band; for a single bound, as a percentage of the limit.
- G: runnable on the bench with the EGSE as it is; S: needs a stimulus (solar-array simulator, RF SCOE, GPS signal simulator, lamp, dummy load); O: orbit only.

## 4. Test results

**Configuration identifiers in force**

| Field | Value |
|---|---|
| database | sim/configs/eosat1 (see procedure section 2) |
| limit_set | AIT (V1-X15) |
| fsw | [TO BE COMPLETED] |
| mcs | sim smo-mcs |

**As-run procedure**

| Step | Class | Action (TC, set-point or manual action) | Expected result and tolerance | Measured value | Result | Margin % | Time (UTC) | By | Notes, redlines |
|---|---|---|---|---|---|---|---|---|---|
| 1.1 | G | TC[3,27] HK_REQUEST(sid=1) | Accepted and executed (TM[1,1], TM[1,7]) | – | pass | – | 13:01:00 | runner |  |
| 1.2 | G | eps.bus_voltage >= 28.4 within 10 s | `eps.bus_voltage` >= 28.4 V within 10 s | 30.1 | pass | 30.36 | 13:01:03 | runner |  |
| 1.3 | G | eps.bus_voltage <= 34.0 within 10 s | `eps.bus_voltage` <= 34.0 V within 10 s | 30.1 | pass | 69.64 | 13:01:03 | runner |  |
| 1.4 | G | Action: Record bus voltage. The bus is not regulated: it follows the battery up to the 33.4V cap. | – | – | done | – | 13:01:30 | TC | 30.1 V recorded |
| 1.5 | G | GO/NO-GO: Bus voltage regulated within specification | GO recorded by the test conductor | – | pass | – | 13:02:00 | TC |  |
| 2.1 | G | TC[20,1] GET_PARAM(param_id=0x0100) — battery voltage | Accepted and executed (TM[1,1], TM[1,7]) | – | pass | – | 13:03:00 | runner |  |
| 2.2 | G | TC[20,1] GET_PARAM(param_id=0x0101) — battery SOC | Accepted and executed (TM[1,1], TM[1,7]) | – | pass | – | 13:03:05 | runner |  |
| 2.3 | G | eps.bat_voltage >= 24.0 within 10 s | `eps.bat_voltage` >= 24.0 V within 10 s | 30 | pass | 62.5 | 13:03:08 | runner |  |
| 2.4 | G | eps.bat_voltage <= 33.6 within 10 s | `eps.bat_voltage` <= 33.6 V within 10 s | 30 | pass | 37.5 | 13:03:08 | runner |  |
| 2.5 | G | eps.bat_soc > 70 within 10 s | `eps.bat_soc` > 70 % within 10 s | 78 | pass | 11.43 | 13:03:08 | runner |  |
| 2.6 | G | Action: Record values. Li-Ion 8S battery (GomSpace BPX 8S-1P, 100 Wh, 3.5 Ah) voltage range is 24.0V (empty) to 33.6V (full), nominal 28.8V. | – | – | done | – | 13:04:00 | TC |  |
| 2.7 | G | GO/NO-GO: Battery voltage and SOC within nominal range | GO recorded by the test conductor | – | pass | – | 13:04:30 | TC |  |
| 7.1 | G | Action: Test bus regulation by commanding a known load change. Do NOT use the payload for this: its line is OFF until COM-009, and a mode command on a dark line silently reverts. The battery-heater line (8 W, `tcs.yaml` heaters) is the transient source, and it is restored to its entry state afterwards. | – | – | done | – | 13:10:00 | TC |  |
| 7.2 | G | Action: Record the entry state of `eps.pl_htr_bat` (0x0115) first. | – | – | done | – | 13:10:20 | TC | eps.pl_htr_bat entry state 0 (OFF) |
| 7.3 | G | TC[8,1] EPS_POWER_ON(line_index=5) — htr_bat (brief test) | Accepted and executed (TM[1,1], TM[1,7]) | – | pass | – | 13:11:00 | runner |  |
| 7.4 | G | eps.bus_voltage >= 28.4 within 5 s | `eps.bus_voltage` >= 28.4 V within 5 s | 28.6 | pass | 3.571 | 13:11:02 | runner |  |
| 7.5 | G | eps.bus_voltage <= 34.0 within 5 s | `eps.bus_voltage` <= 34.0 V within 5 s | 28.6 | pass | 96.43 | 13:11:02 | runner |  |
| 7.6 | G | TC[8,1] EPS_POWER_OFF(line_index=5) — restore, ONLY if the line was off at entry | Accepted and executed (TM[1,1], TM[1,7]) | – | pass | – | 13:11:10 | runner |  |
| 7.7 | G | GO/NO-GO: VERIFY (operator): `eps.pl_htr_bat` (0x0115) back to its entry value within 5s | Operator confirms and records the value | – | pass | – | 13:11:20 | TC | eps.pl_htr_bat back to 0 |
| 7.8 | G | GO/NO-GO: VERIFY (operator): `eps.bus_voltage` (0x0105) returns to [28.8V, 34.0V] within 10s | Operator confirms and records the value | – | pass | – | 13:11:30 | TC | 30.0 V; criterion 'returns to [28.8 V, 34.0 V]' is prose |
| 7.9 | G | GO/NO-GO: Bus regulation stable under transient load, line state restored | GO recorded by the test conductor | – | pass | – | 13:12:00 | TC |  |

**Synthesis**

21 of 21 steps recorded: 17 pass, 0 fail, 0 skipped, 4 actions done, 0 not run. Telemetry checks: 7 of 7 passed; smallest margin to a limit 3.571 %.

**Passes within 10 % of a limit (each needs a written assessment)**

| Step | Parameter | Measured value | Limit | Margin % | Assessment |
|---|---|---|---|---|---|
| 7.4 | eps.bus_voltage | 28.6 V | >= 28.4 | 3.571 | Under the 8 W battery-heater load the bus read 28.6 V, 0.2 V above the 28.4 V lower bound of the console band (3.6 % of the band). [ILLUSTRATIVE] An assessment states why this is acceptable, for example the bench supply setting versus the flight battery state of charge.  |

## 5. Anomalies

No deviation from the procedure.

**Nonconformance reports raised**

None.

## 6. Conclusions

| Requirement | Text | Method | Card steps | Verdict | Evidence |
|---|---|---|---|---|---|
| R-EPS-BUS | Bus voltage within the console band in all tested states | T | 1, 7 | verified | TR-AIT-EPS-001B-EX; RUN-EXAMPLE-001 |
| R-EPS-BAT | Battery voltage and SoC telemetry within range | T | 2 | verified | TR-AIT-EPS-001B-EX; RUN-EXAMPLE-001 |

**Verification close-out judgement**

[ILLUSTRATIVE] Bench subset passed; R-EPS-SA stays open until the SAS steps 3 to 6 are run.

**Open issues**

- Steps 3 to 6 need the solar-array simulator (V1 C7.5)

**Separate test analyses**

- None.

| Role | Name | Signature | Date |
|---|---|---|---|
| Test conductor |  |  |  |
| Quality representative |  |  |  |

## Checks

- **PASS** As-run record made with the procedure version reported on: AIT-EPS-001B v1.0 / AIT-EPS-001B v1.0
- **PASS** Every step has a recorded result: 0 steps without a record
- **PASS** No failed step: 0 failed steps
- **PASS** Recorded results agree with the criteria: 0 disagreements or missing values
- **PASS** Every pass within the near-limit band has a written assessment: 1 within 10 % of a limit, 0 without an assessment
- **PASS** Matches the expected value of fail: 0 vs 0 (tolerance 0) 
- **PASS** Matches the expected value of not_run: 0 vs 0 (tolerance 0) 
- **PASS** Matches the expected value of near_limit: 1 vs 1 (tolerance 0) 
