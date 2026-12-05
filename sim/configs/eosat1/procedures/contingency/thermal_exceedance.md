# CTG-004: Thermal Exceedance
**Subsystem:** TCS
**Phase:** CONTINGENCY
**Revision:** 1.1 --- 2026-11-02 (Franz's ruling P1): each cold-case heater
command is preceded by `EPS_POWER_ON` for its line, with a check. With the line
dark the heater ON is refused S1.8 and nothing heats --- so in a contingency
where a zone has gone cold the team can always switch its heater on.
**Approved:** Flight Operations Director

## Purpose
Respond to a thermal limit exceedance in any monitored zone of the EOSAT-1 spacecraft.
Yellow limits indicate the parameter is approaching the operational boundary and corrective
action is required to prevent hardware damage. This procedure identifies the affected zone,
applies appropriate thermal control actions (heater activation for cold cases, load shedding
for hot cases), and monitors the temperature trend until the zone returns within nominal range.

## Prerequisites
- [ ] TCS telemetry (SID 3) is being received at >= 0.5 Hz
- [ ] Thermal limit database is available on console (ref: EOSAT1-TCS-LIM-001)
- [ ] EPS has sufficient power margin for heater activation — `eps.bat_soc` (0x0101) > 25%
- [ ] Current orbit beta angle and eclipse duration are known from Flight Dynamics

### Thermal Yellow Limits Reference
| Zone        | Parameter           | TM ID  | Cold Yellow | Hot Yellow |
|-------------|---------------------|--------|-------------|------------|
| OBC         | `tcs.temp_obc`      | 0x0406 | -10 deg-C   | +55 deg-C  |
| Battery     | `tcs.temp_battery`  | 0x0407 | +2 deg-C    | +42 deg-C  |
| FPA         | `tcs.temp_fpa`      | 0x0408 | -45 deg-C   | -15 deg-C  |

## Procedure Steps

### Step 1 — Identify Affected Thermal Zone
**TC:** `HK_REQUEST(sid=3)` (Service 3, Subtype 27)
**Verify:** `tcs.temp_obc` (0x0406) — record value, check against limits
**Verify:** `tcs.temp_battery` (0x0407) — record value, check against limits
**Verify:** `tcs.temp_fpa` (0x0408) — record value, check against limits
**Action:** Identify which zone(s) are in yellow-limit violation and whether the exceedance is hot or cold
**GO/NO-GO:** At least one zone confirmed in yellow — proceed to appropriate branch

### Step 2A — Cold Case: Enable Heater for Affected Zone
**Condition:** Zone temperature is below cold yellow limit
**BRANCH:** `tcs.temp_battery < 2` -> GO `STEP-2A-BAT` | NO-GO `STEP-2A-OBC` (timeout 10 s)
**LABEL:** `STEP-2A-BAT`
**Note:** Battery cold:
**TC:** `EPS_POWER_ON(line_index=5)` (Service 8, Subtype 1, func_id 19) — the `htr_bat` line first (no-op if already ON)
**Verify:** `eps.pl_htr_bat` (0x0115) = 1 within 5s
**TC:** `HEATER_BATTERY(on=1)` (Service 8, Subtype 1, func_id 40)
**TC:** `GET_PARAM(param_id=0x040A)` (Service 20, Subtype 1) — `tcs.htr_battery`: SID 3 is periodic only every 60 s, so fetch the value this check reads
**Verify:** `tcs.htr_battery` (0x040A) = 1 (ON) within 5s
**LABEL:** `STEP-2A-OBC`
**BRANCH:** `tcs.temp_obc < -10` -> GO `STEP-2A-OBCON` | NO-GO `STEP-2B` (timeout 10 s)
**LABEL:** `STEP-2A-OBCON`
**Note:** OBC cold:
**TC:** `EPS_POWER_ON(line_index=6)` (Service 8, Subtype 1, func_id 19) — the `htr_obc` line first (no-op if already ON)
**Verify:** `eps.pl_htr_obc` (0x0116) = 1 within 5s
**TC:** `HEATER_OBC(on=1)` (Service 8, Subtype 1, func_id 41)
**TC:** `GET_PARAM(param_id=0x040B)` (Service 20, Subtype 1) — `tcs.htr_obc`: SID 3 is periodic only every 60 s, so fetch the value this check reads
**Verify:** `tcs.htr_obc` (0x040B) = 1 (ON) within 5s
**Verify:** `eps.power_cons` (0x0106) increases by expected heater draw (8 / 4 / 20 W: battery / OBC / iodine reservoir)
**GO/NO-GO:** Heater confirmed active and power budget can sustain — proceed to monitoring

### Step 2B — Hot Case: Reduce Thermal Load in Affected Zone
**LABEL:** `STEP-2B`
**Condition:** Zone temperature is above hot yellow limit
**BRANCH:** `tcs.temp_fpa > -15` -> GO `STEP-2B-FPA` | NO-GO `STEP-2B-OBC` (timeout 10 s)
**LABEL:** `STEP-2B-FPA`
**Note:** FPA hot:
**TC:** `PAYLOAD_SET_MODE(mode=0)` (Service 8, Subtype 1, func_id 26) — remove electronics heat load
**Verify:** `payload.mode` (0x0600) = 0 (OFF) within 10s
**LABEL:** `STEP-2B-OBC`
**BRANCH:** `tcs.temp_obc > 55` -> GO `STEP-2B-OBCHOT` | NO-GO `STEP-2B-BATCHK` (timeout 10 s)
**LABEL:** `STEP-2B-OBCHOT`
**Note:** OBC hot: switch the OBC heater off, then put the OBC in SAFE. There is
no task-shedding parameter on board; OBC SAFE is the commanded reduction.
**TC:** `HEATER_OBC(on=0)` (Service 8, Subtype 1, func_id 41) — OBC heater OFF
**TC:** `GET_PARAM(param_id=0x040B)` (Service 20, Subtype 1) — `tcs.htr_obc`: SID 3 is periodic only every 60 s, so fetch the value this check reads
**Verify:** `tcs.htr_obc` (0x040B) = 0 (OFF) within 5s
**TC:** `OBC_SET_MODE(mode=1)` (Service 8, Subtype 1, func_id 50) — OBC SAFE
**Verify:** `obdh.mode == 1` (0x0300, timeout 10 s) — SAFE
**LABEL:** `STEP-2B-BATCHK`
**BRANCH:** `tcs.temp_battery > 42` -> GO `STEP-2B-BAT` | NO-GO `STEP-3` (timeout 10 s)
**LABEL:** `STEP-2B-BAT`
**Note:** Battery hot: verify `tcs.htr_battery` (0x040A) = 0 (OFF); if ON, switch it off:
**BRANCH:** `tcs.htr_battery == 1` -> GO `STEP-2B-BATOFF` | NO-GO `STEP-3` (timeout 10 s)
**LABEL:** `STEP-2B-BATOFF`
**TC:** `HEATER_BATTERY(on=0)` (Service 8, Subtype 1, func_id 40)
**TC:** `GET_PARAM(param_id=0x040A)` (Service 20, Subtype 1) — `tcs.htr_battery`: SID 3 is periodic only every 60 s, so fetch the value this check reads
**Verify:** `tcs.htr_battery` (0x040A) = 0 (OFF) within 5s
**GO/NO-GO:** Load reduction actions confirmed — proceed to monitoring

### Step 3 — Monitor Temperature Trend
**LABEL:** `STEP-3`
**TC:** `HK_REQUEST(sid=3)` (Service 3, Subtype 27) — TCS housekeeping; repeat every 60s for 15 minutes
**TC:** `HK_REQUEST(sid=1)` (Service 3, Subtype 27) — EPS housekeeping (battery SoC)
**Verify:** Affected zone temperature trending toward nominal range at >= 0.2 deg-C/min
**Verify:** No other zones drifting into yellow limits as a secondary effect
**Verify:** `eps.bat_soc` (0x0101) > 20% — heater operation is not depleting battery excessively
**GO/NO-GO:** Temperature trending nominal — continue monitoring. If no improvement after 15 min, proceed to Step 4. -> GO `STEP-5` | NO-GO `STEP-4`

### Step 4 — Adjust Heater Setpoints or Escalate
**LABEL:** `STEP-4`
**GO/NO-GO:** Cold case — raise the heater thermostat -> GO `STEP-4C` | NO-GO `STEP-4H`
**LABEL:** `STEP-4C`
**TC:** `HEATER_SET_SETPOINT(circuit=<0 battery | 1 obc | 2 thruster>, on_temp=<current +5 C>, off_temp=<on_temp +5 C>)` (Service 8, Subtype 1, func_id 44)  
**Wire:** `2C <circuit:uint8> <on_temp:float32> <off_temp:float32>` — e.g. circuit 0, on 5.0 / off 10.0 C = `2C 00 40 A0 00 00 41 20 00 00`
**Note:** There is no `tcs.htr_<zone>_setpoint` parameter — heater thermostats are reconfigured by S8 func 44, not by S20 parameter write.
**Verify:** Heater duty cycle increases (more frequent ON cycles observed in telemetry)
**LABEL:** `STEP-4H`
**GO/NO-GO:** Hot case and temperature still rising — go to COARSE_SUN -> GO `STEP-4HS` | NO-GO `STEP-4E`
**LABEL:** `STEP-4HS`
**TC:** `AOCS_SET_MODE(mode=3)` (Service 8, Subtype 1, func_id 0) — COARSE_SUN, to optimise spacecraft attitude for thermal dissipation
**TC:** `HK_REQUEST(sid=2)` (Service 3, Subtype 27) — AOCS housekeeping (aocs.mode is in SID 2, not in the thermal SID 3)
**Verify:** `aocs.mode` (0x020F) = 3 within 15s
**LABEL:** `STEP-4E`
**GO/NO-GO:** If temperature stabilises within additional 15 min, proceed to Step 5. If red limit approached, escalate. -> GO `STEP-5` | NO-GO `STEP-4X`
**LABEL:** `STEP-4X`
**Note:** Escalation is decided by the affected zone's heater state. A heater
that is ON in a zone above its hot limit is the thermal-runaway signature
(EMG-006); with the heater OFF the heat is coming from elsewhere and the
spacecraft goes to emergency safe mode (EMG-001). The machine-readable arm is
the battery heater; for the OBC zone read `tcs.htr_obc` (0x040B) instead.
**TC:** `HK_REQUEST(sid=3)` (Service 3, Subtype 27) — re-read the heater status
**BRANCH:** `tcs.htr_battery == 1` -> GO `STEP-4X-EMG006` | NO-GO `STEP-4X-EMG001` (timeout 70 s)
**LABEL:** `STEP-4X-EMG006`
**Note:** Heater ON — execute EMG-006 (Thermal Runaway) now.
**GO/NO-GO:** Handed over to EMG-006 -> GO `STEP-END` | NO-GO `STEP-END`
**LABEL:** `STEP-4X-EMG001`
**Note:** Heater OFF — execute EMG-001 (Emergency Safe Mode) now; its Step 1
commands OBC EMERGENCY.
**GO/NO-GO:** Handed over to EMG-001 -> GO `STEP-END` | NO-GO `STEP-END`

### Step 5 — Confirm Recovery and Restore Operations
**LABEL:** `STEP-5`
**TC:** `HK_REQUEST(sid=3)` (Service 3, Subtype 27)
**Verify:** All zone temperatures within nominal (green) range
**Note:** Only if heaters were enabled for the cold case. Circuits: 0 battery,
1 obc, 2 thruster. Wire bytes for the battery circuit are `2D 00`.
**GO/NO-GO:** Heaters were enabled for the cold case -> GO `STEP-5A` | NO-GO `STEP-5B`
**LABEL:** `STEP-5A`
**TC:** `HEATER_AUTO_MODE(circuit=0)` (Service 8, Subtype 1, func_id 45) — battery circuit back to thermostat
**LABEL:** `STEP-5B`
**Action:** If loads were shed for hot case, re-enable them in the LEOP-007 (Sequential Power-On) order, as in the CTG-023 (Progressive Load Shed) restoration steps
**GO/NO-GO:** All temperatures nominal and operations restored — recovery complete

## Off-Nominal Handling
- If battery temperature exceeds +45 deg-C (red limit): escalate on the battery heater state, as in Step 4 — heater ON (`tcs.htr_battery` (0x040A) = 1): execute EMG-006 (Thermal Runaway); heater OFF: execute EMG-001 (Emergency Safe Mode), which commands EMERGENCY
- If OBC temperature exceeds +60 deg-C: Command `OBC_SET_MODE(mode=1)` for SAFE immediately
- If heater circuit fails to activate: Suspect heater hardware failure, log anomaly, adjust attitude for passive thermal control
- If multiple zones simultaneously exceed limits: Suspect orbital geometry change or AOCS anomaly — check `aocs.mode` (0x020F) and execute CTG-002 if attitude is off-nominal

## Post-Conditions
**LABEL:** `STEP-END`
- [ ] All thermal zones within nominal (green) limits
- [ ] Heater states documented (auto/manual/off for each circuit)
- [ ] Power budget re-assessed with any new heater loads
- [ ] Anomaly report filed with thermal trend plots and root cause hypothesis

## Recovery Path — Re-Powering Shed Loads
After this procedure has stabilised the bus and the root cause is understood, **any subsystems whose power lines were de-energised during load shed must be brought back up in the controlled order defined by LEOP-007 (Sequential Power-On)**. Do **not** simply re-enable lines ad-hoc: LEOP-007 enforces the correct subsystem→line→mode sequencing, the inrush spacing, the thermal pre-conditioning of the OBC/battery heaters, and the AOCS/payload set_mode exemptions to the two-stage TC power gate. Cross-reference: `configs/eosat1/procedures/leop/sequential_power_on.md` (PROC-LEOP-007).

**NEXT:** RETURN to the interrupted card (from the Book 2 card)
