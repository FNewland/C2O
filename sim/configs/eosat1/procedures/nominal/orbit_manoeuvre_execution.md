# NOM-013: Orbit Maintenance Manoeuvre Execution

**Subsystem:** Propulsion
**Phase:** NOMINAL
**Revision:** 1.0
**Approved:** Flight Operations Director

## Purpose
Execute a planned delta-V arc on the iodine thruster (debris avoidance or
drag make-up, from NOM-004): reservoir warm-up, arming, ignition, firing,
live monitoring with abort criteria, and post-burn orbit determination.
Typically flown over a ground station for direct observation. One N1 arc of
0.078 m/s fires for about 20 min (0.80 mN on 12.38 kg) after a 60 s
ignition; a 0.1 m/s collision-avoidance arc fires for about 26 min.

> Note (book reconciliation): the facilitator book numbers this card NOM-005.
> Sim NOM-005 is the shipped HK Configuration procedure, so the execution
> card is NOM-013 here; the book carries an editor's note.

## Prerequisites
- [ ] NOM-004 completed: burn parameters authorised, S11 sequence loaded (or
      manual execution authorised in-pass)
- [ ] AOCS in NOMINAL (4), FINE_POINT (5), or INERTIAL (9) hold for
      retrograde: `aocs.mode` (0x020F)
- [ ] Attitude error < 2.0 deg: `aocs.att_error` (0x0217)
- [ ] Battery SoC > 45 %: `eps.bat_soc` (0x0101)
- [ ] Not in eclipse, and at least 39 min of sunlight left (arm interlock;
      an eclipse entry aborts the firing)
- [ ] Neutraliser selected and healthy: `prop.neut_select` (0x0B1D), 0x0B1E/0x0B1F != 2
- [ ] PROP housekeeping enabled (SID 9)

## Procedure Steps

### Step 1 --- Power and Reservoir Warm-up (T-15 min)
**TC:** `EPS_POWER_ON(line_index=8)` (Service 8, Subtype 1) func_id = 19 --- energise the propulsion line
**Verify:** `eps.pl_prop` (0x014A) = 1
**TC:** `HEATER_THRUSTER(on=1)` (Service 8, Subtype 1) func_id = 42 --- iodine reservoir warm-up, 20 W
**TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (on-demand: no HK SID carries it)
**TC:** `GET_PARAM(param_id=0x041B)` (Service 20, Subtype 1) — `tcs.htr_thruster` (on-demand: no HK SID carries it)
**Verify:** `tcs.htr_thruster` (0x041B) = 1; `tcs.temp_thruster` (0x0409)
rising (~6 C/min initially)
**Note:** Warm-up to the 80 C arm interlock takes ~12 min (4 Wh). Once the
reservoir passes 80 C, hand the heater to its thermostat:
**TC:** `HEATER_AUTO_MODE(circuit=2)` (Service 8, Subtype 1) func_id = 45 --- 85/95 C hold
**Caution:** Left in manual ON, 20 W takes the reservoir past the 110 C
abort limit within the arc (iodine melts at 113.7 C). A warm reservoir also
leaks iodine vapour (up to ~0.07 mg/s), so do not warm up early. An arc is
a POWER activity: warm-up 4 Wh + ignition 0.6 Wh + firing 20 Wh at 60 W must
fit the daylight power budget.

### Step 2 --- Attitude for Burn
**Verify:** `aocs.mode` (0x020F) = 4 (prograde) or 9 with the 180-deg yaw
target quaternion loaded (retrograde)
**Verify:** `aocs.att_error` (0x0217) < 0.5 deg and stable
**Note:** The thrust axis is +X body: nominal nadir attitude gives a prograde
burn. Every degree of attitude error costs cos(theta) of along-track dV and
leaks sin(theta) into a lateral (orbit-normal) component.

### Step 3 --- Load and Arm
**TC:** `PROP_SET_BURN(dv_m_s=DV, direction=DIR, mode=MODE, t_start_cuc=0)` (Service 8, Subtype 1, func_id 110) --- load the manoeuvre
**Verify:** `prop.burn_dv_cmd` (0x0B0E) = planned dV; `prop.burn_time_cmd`
(0x0B10) within 10 % of the FDS prediction — a disagreement means the ground
model and the spacecraft disagree about mass or thrust mode: STOP and resolve.
**TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (on-demand: no HK SID carries it)
**Verify:** `tcs.temp_thruster` (0x0409) >= 80 and <= 110; `prop.arm_inhibit_mask`
(0x0B15) = 0
**TC:** `PROP_ARM(arm_code=0xA5C3)` (Service 8, Subtype 1) func_id = 108 --- arm (within 300 s of SET_BURN)
**Verify:** `prop.state` (0x0B00) = 1 (ARMED); event PROP_ARMED (0x0800)
**Note:** A rejection returns a distinct code per interlock and sets the
blocking bit in 0x0B15 — read the mask before re-trying anything.

### Step 4 --- Execute and Monitor
**TC:** `PROP_EXECUTE` (Service 8, Subtype 1) func_id = 111 --- start the arc (or S11 fires it)
**Verify:** `prop.state` (0x0B00) = 4 (IGNITION); event PROP_BURN_START (0x0803)
**Verify:** after ~60 s `prop.state` (0x0B00) = 2 (FIRING); event PROP_BEAM_ON (0x0813)
**Monitor (continuous, whole arc):**
  - `prop.thrust_est` (0x0B09) = 0.80 mN in N1; `prop.beam_current` (0x0B20) ~ 12 mA;
    `prop.grid_voltage` (0x0B21) ~ 1100 V
  - `prop.tank_temp` (0x0B04) inside 80-110 C
  - `aocs.att_error` (0x0217) — the on-board rule aborts above 1.0 deg
    (S19 rule 8001) and the model aborts at 2.0 deg
  - `prop.burn_time_elapsed` (0x0B11) vs `prop.burn_time_cmd` (0x0B10)
**Caution:** Time acceleration is clamped to 10x during ignition and firing
(PROP_SPEED_CLAMPED 0x0811) — do not fight the clamp.

### Step 5 --- Abort Criteria (standing, no FD call required)
**TC:** `PROP_ABORT` (Service 8, Subtype 1) func_id = 112 --- immediate manual abort
**Evaluate:** Abort NOW if: attitude error > 1.0 deg and growing; beam current
< 60 % of nominal; reservoir temperature leaving 80-110 C; eclipse entry
closer than the remaining firing time; any AOCS mode drop.
**Verify (after any abort):** `prop.burn_status` (0x0B0D) = 4 and
`prop.abort_reason` (0x0B14) identifies the cause. The partial dV already
delivered HAS changed the orbit — post-burn OD (Step 6) is still mandatory.
**Note:** An off-axis burn abort is an AOCS anomaly first: GO CTG-002, then
re-plan the remainder under NOM-004. A second abort latches INHIBIT (0x0810);
only PROP_INHIBIT_CLR (func 117) clears it after investigation.

### Step 6 --- Post-Burn Orbit Determination
**Verify:** event PROP_BURN_COMPLETE (0x0804); `prop.burn_dv_achieved`
(0x0B0F) vs `prop.burn_dv_cmd` (0x0B0E) — within 2 % nominally
**Verify:** the ground orbit determination after the burn: `prop.sma_km`
(0x0B1A, ground OD product) moved by the predicted da (1.80 km per m/s
prograde, so about 0.14 km for one 0.078 m/s arc). Once flight dynamics has
published the new element set, the planner and MCS contact predictions
follow the new orbit
**Evaluate:** Over the next passes, compare observed AOS against the
pre-burn prediction: a 1.0 m/s change shifts pass times ~34 s/day, so a
single arc shows only after several days. Achieved-under-plan by > 5 % =
underperforming thruster: re-plan the remaining arcs under NOM-004 and
raise a ticket (possible grid erosion — see CTG-028).

### Step 7 --- Safing and Closeout
**TC:** `PROP_DISARM` (Service 8, Subtype 1) func_id = 109 --- ARMED -> SAFED
**TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- reservoir heater off (a hot reservoir leaks iodine)
**TC:** `EPS_POWER_OFF(line_index=8)` (Service 8, Subtype 1) func_id = 20 --- de-energise the propulsion line
**Verify:** `prop.state` (0x0B00) = 0; `eps.pl_prop` (0x014A) = 0
**Verify:** `aocs.total_momentum` (0x025B) < 0.018 N m s. The thrust-offset
torque (4 uN m) stores ~5 mN m s in the wheels over a 20-min arc — if
momentum approached the envelope, GO NOM-007 (Momentum Management).
**Note:** For a campaign of consecutive arcs (disposal, NOM-014) the line
may stay on between arcs; the heater must still go off after each arc.
**Record:** Achieved dV, iodine consumed (0x0B02 delta), firing count
(0x0B12), beam-on hours (0x0B13), remaining envelope (0x0B0C) into the dV
budget log.

## Deviations
- **Arc does not start** -> check `prop.arm_inhibit_mask` (0x0B15) and the
  EPS prop line; a shed line disarms the system by design. An ignition that
  ends without PROP_BEAM_ON (PROP_IGNITION_FAILED 0x0808 or PROP_GRID_SHORT
  0x0809) -> GO CTG-028.
- **Arc under-performs** -> complete post-burn OD, then re-plan the
  remaining arcs (NOM-004). Do not extend the arc ad hoc.
- **AOCS off-axis during burn** -> the auto-abort fires; GO CTG-002.

**NEXT:** NOM-001 (Pass Startup)
