# CTG-007: Reaction Wheel Anomaly
**Subsystem:** AOCS
**Phase:** CONTINGENCY
**Revision:** 1.1 --- 2026-11-28 (Book 2 baseline: CTG-026 Actuator Stuck merged into this card; wheel index N-1; 5500 rpm limit; desaturation up to 60 min)
**Approved:** Flight Operations Director

## Purpose
Recover from an individual reaction wheel anomaly characterised by speed oscillation
(jitter > +/-500 rpm over 10s), unexpected speed divergence, or wheel bearing overtemperature
(> 60 deg-C), or a stuck wheel (speed frozen over two samples 30 s apart while its
temperature or current rises; formerly CTG-026, merged here 2026-11-28). EOSAT-1 carries four reaction wheels in a pyramid configuration; nominal
operations require a minimum of three. This procedure isolates the failed wheel, transitions
to three-wheel control mode, performs desaturation of remaining wheels, and establishes a
plan for potential wheel recovery.

## Prerequisites
- [ ] AOCS telemetry (SID 2) is being received at >= 1 Hz
- [ ] At least three reaction wheels are confirmed functional prior to anomaly
- [ ] Flight Dynamics has current momentum state estimate
- [ ] Procedure CTG-002 (AOCS Anomaly Recovery) has been reviewed for escalation paths

## Procedure Steps

### Step 1 — Identify the Affected Reaction Wheel
**TC:** `HK_REQUEST(sid=2)` (Service 3, Subtype 27)
**Verify:** `aocs.rw1_speed` (0x0207) — record value and rate of change
**Verify:** `aocs.rw2_speed` (0x0208) — record value and rate of change
**Verify:** `aocs.rw3_speed` (0x0209) — record value and rate of change
**Verify:** `aocs.rw4_speed` (0x020A) — record value and rate of change
**Verify:** `aocs.rw1_temp` (0x0218), `aocs.rw2_temp` (0x0219), `aocs.rw3_temp` (0x021A), `aocs.rw4_temp` (0x021B)
**Action:** Flag any wheel with: speed oscillation > +/-500 rpm/10s, speed > 5500 rpm, or temp > 60 deg-C
**GO/NO-GO:** Exactly one wheel is anomalous — proceed. If multiple wheels anomalous, escalate to CTG-002 Step 7.

### Step 2 — Disable the Anomalous Wheel
**TC:** `AOCS_DISABLE_WHEEL(wheel_idx=N-1)` (Service 8, Subtype 1, func_id 2)
**Verify:** Affected wheel speed (0x0207-0x020A) begins to decay within 10s
**Verify:** `aocs.att_error` (0x0217) — monitor for transient increase (acceptable up to 5 deg during transition)
**Verify:** `aocs.rate_roll` (0x0204), `aocs.rate_pitch` (0x0205), `aocs.rate_yaw` (0x0206) — rates remain < 1.0 deg/s
**GO/NO-GO:** Wheel disabled and spacecraft rates bounded — proceed

### Step 3 — Command Three-Wheel Control Mode
**Note:** There is no separate three-wheel mode command and no `aocs.wheel_config` parameter:
`AOCS_DISABLE_WHEEL` in Step 2 is the whole 3-of-4 reconfiguration (CTG-026, now merged into this card, did the same).
**Verify:** AOCS control loop reconfigures within 15s (internal mode flag update)
**Verify:** `aocs.att_error` (0x0217) begins converging back below 2.0 deg within 60s
**Verify:** Three remaining wheel speeds are redistributing momentum appropriately
**GO/NO-GO:** Three-wheel mode active and attitude converging — proceed

### Step 4 — Desaturate Remaining Wheels
**TC:** `AOCS_DESATURATE` (Service 8, Subtype 1, func_id 1)
**Verify:** Active wheel speeds (three remaining) trending toward the bias speed; DESATURATION_COMPLETE within 60 min (magnetorquer dump, `aocs.yaml` timeout 3600 s)
**Verify:** `aocs.rate_roll` (0x0204), `aocs.rate_pitch` (0x0205), `aocs.rate_yaw` (0x0206) — all < 0.5 deg/s during manoeuvre
**Verify:** No wheel exceeds 5000 rpm during redistribution
**GO/NO-GO:** Momentum dumped successfully — all active wheels < 2000 rpm and rates < 0.2 deg/s

### Step 5 — Verify Stable Pointing in Three-Wheel Mode
**TC:** `HK_REQUEST(sid=2)` (Service 3, Subtype 27) — sample at 60s intervals for 5 minutes
**Verify:** `aocs.att_error` (0x0217) < 1.5 deg (relaxed from nominal 1.0 deg for three-wheel ops)
**Verify:** `aocs.rate_roll` (0x0204) < 0.1 deg/s
**Verify:** `aocs.rate_pitch` (0x0205) < 0.1 deg/s
**Verify:** `aocs.rate_yaw` (0x0206) < 0.1 deg/s
**Verify:** Active wheel temperatures all < 55 deg-C
**GO/NO-GO:** Pointing performance acceptable for mission operations — proceed

### Step 6 — Confirm NOMINAL Mode (Nadir) Compatibility
**TC:** `AOCS_SET_MODE(mode=4)` (Service 8, Subtype 1, func_id 0)
**Verify:** `aocs.mode` (0x020F) = 4 (NOMINAL) within 15s
**Verify:** `aocs.att_error` (0x0217) converges < 1.5 deg within 120s
**GO/NO-GO:** NOMINAL (nadir) achieved in three-wheel mode — proceed to wheel recovery planning

### Step 7 — Assess Wheel Recovery Feasibility
**Action:** If anomaly was overtemperature: monitor `aocs.rw<N>_temp` passively for 2 orbits — if temp drops below 45 deg-C, wheel may be recoverable
**Action:** If anomaly was speed oscillation: flag for bearing degradation analysis — wheel recovery requires ground authorisation
**Action:** If anomaly was speed divergence: suspect driver electronics — do not re-enable without software patch or parameter update from ground
**GO/NO-GO:** Ground has authorised a recovery attempt on the disabled wheel -> GO `STEP-7R` | NO-GO `STEP-END`
**LABEL:** `STEP-7R`
**TC:** `AOCS_ENABLE_WHEEL(wheel_idx=<N-1>)` (Service 8, Subtype 1, func_id 3) — recovery attempt, ground-authorised only
**Verify:** Wheel spins up smoothly to commanded speed within 30s, no oscillation
**GO/NO-GO:** If recovery successful, four-wheel control is restored (`aocs.rw<N>_enabled` = 1; `AOCS_ENABLE_WHEEL` is the whole restore, there is no wheel-configuration parameter). If recovery fails, maintain three-wheel ops.

## Off-Nominal Handling
- If a second wheel fails during this procedure: Command `AOCS_SET_MODE(mode=2)` for DETUMBLE immediately and execute CTG-002 Step 7
- If attitude error exceeds 10 deg during wheel disable: Command `AOCS_SET_MODE(mode=2)` for DETUMBLE until rates stabilise
- If desaturation is ineffective (wheels still > 4000 rpm): Plan extended magnetic torquer desaturation over next 3 orbits
- If three-wheel pointing error exceeds 3 deg: Reduce payload imaging requirements and notify mission planning
- If a disabled wheel's temperature keeps rising above 70 deg-C (last resort, from CTG-026): EPS/TCS opens the wheels line, `EPS_POWER_OFF(line_index=7)` (func_id 20), on an FD GO. All four wheels, the magnetorquers and the AOCS sensors share that line, so continue with EMG-005

## Post-Conditions
**LABEL:** `STEP-END`
- [ ] Anomalous wheel identified and documented (RW1/2/3/4)
- [ ] Three-wheel control mode confirmed stable
- [ ] `aocs.att_error` (0x0217) < 1.5 deg in NOMINAL (nadir)
- [ ] All active wheel temperatures < 55 deg-C and speeds < 4000 rpm
- [ ] Wheel recovery plan established with ground team decision timeline

**NEXT:** NOM-007 (Momentum Management, then the interrupted card)
