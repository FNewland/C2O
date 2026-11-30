# EOL-002: Final Transmitter Shut-Down
**Subsystem:** TT&C
**Phase:** END OF LIFE
**Revision:** 0.1 --- 2026-11-28 (from Book 2 card EOL-002 (author ruling 13, 2026-11-28); PUS numbers per ECSS-E-ST-70-41C)
**Approved:** Flight Operations Director

## Purpose
End every emission from EOSAT-1 for good, verifying each step until the last command.

## Entry State
EOL-001 end state: automation and the radio event-actions disabled; payload, cooler and wheels off; battery charge path open, state of charge falling.

## Prerequisites
- [ ] EOL-001 complete in this pass or the previous one; `eps.actual_charge_current_a` = 0
- [ ] `eps.bat_soc` > 40 % (above the 27.2 V transmitter shed level)
- [ ] A UHF beacon receiver in view for this pass; S-band and UHF booked for the next two passes
- [ ] FD and Mission Manager agree that nothing is sent after Step 4

## Required Telemetry
| Parameter | ID | Expected Value |
|---|---|---|
| ttc.pa_on | 0x0516 | 1, then 0 after Step 2 |
| ttc.beacon_tx_on | 0x0526 | 1 until Step 4 |
| eps.bat_soc | 0x0101 | > 40 %, falling |

## Procedure Steps

### Step 1 --- Final record
**Position:** TT&C
**TC:** `HK_REQUEST(sid=1)` (Service 3, Subtype 27)
**TC:** `HK_REQUEST(sid=6)` (Service 3, Subtype 27)
**TC:** `HK_REQUEST(sid=4)` (Service 3, Subtype 27)
**Verify:** All three reports received and archived; values logged for the disposal report
**GO/NO-GO:** FD GO for shut-down

### Step 2 --- S-band power amplifier off
**Position:** TT&C
**TC:** `TTC_PA_OFF` (Service 8, Subtype 1, func_id 67) — S-band downlink stops [CAUTION]
**Verify:** S-band carrier lost at the station within 10 s
**Verify:** Next beacon report (≤ 30 s) — `ttc.pa_on` = 0
**IF NOT:** Repeat once; if the carrier persists, HOLD and investigate before Step 3.

### Step 3 --- S-band transmitter off
**Position:** TT&C
**TC:** `EPS_TRANSPONDER_TX(on=0)` (Service 8, Subtype 1, func_id 18) — second, independent inhibit
**Verify:** No S-band carrier for the rest of the pass; time sent logged
**Verify:** Beacon still received; `ttc.pa_on` = 0

### Step 4 --- UHF beacon off — last command
**Position:** FDIR / Systems
**TC:** `TTC_BEACON_TX_OFF` (Service 8, Subtype 1, func_id 98) — the last emission ends [CRITICAL]
**Verify:** No beacon packet within 60 s (two beacon periods)
**CAUTION:** Nothing is sent to EOSAT-1 after this step.
**GO/NO-GO:** FD declares the spacecraft silent; log the time (UTC)

### Step 5 --- Listening passes
**Position:** TT&C
**Action:** Listen on S-band and UHF at the next two scheduled passes. Send nothing.
**Verify:** No carrier on either band at both passes
**IF NOT:** Do not command; log the reception; FD and Mission Manager decide; report it in EOL-003.
**GO/NO-GO:** Loss of signal confirmed — go EOL-003

## Abort, Hold and Branches
- **ABORT:** Any of Steps 1–3 not verified — do not send Step 4; the beacon is the only way left to see the spacecraft.
- **HOLD:** No beacon receiver in view — stop after Step 1; resume at a pass with one.

## Post-Conditions
- [ ] S-band power amplifier and transmitter off; UHF beacon off
- [ ] Loss of signal confirmed at two passes; no command sent after Step 4
- [ ] Final housekeeping and time of last emission recorded

**NEXT:** EOL-003 (Disposal Reporting and Close-Out) --- Ground only
