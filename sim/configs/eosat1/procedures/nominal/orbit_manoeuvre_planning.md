# NOM-004: Orbit Maintenance Manoeuvre Planning

**Subsystem:** Propulsion / Flight Dynamics
**Phase:** NOMINAL
**Revision:** 1.0
**Approved:** Flight Operations Director

## Purpose
Plan a delta-V manoeuvre — a **debris-avoidance manoeuvre (CAM)** or a routine
**drag make-up / semi-major-axis maintenance burn** — and load it to the
spacecraft as an S11 time-tagged command sequence. Flight Dynamics (FDS)
produces the manoeuvre vector; the Propulsion Engineer verifies system health;
the Flight Director authorises execution.

EOSAT-1's propulsion is an NPT30-I2-class iodine gridded-ion thruster
(0.80 mN, 60 W, 1165 s design Isp, 378 g of solid iodine) sized for debris
avoidance, limited orbit maintenance and the end-of-life disposal (about
354 m/s on the full load). Iodine is plentiful; the scarce items are firing
hours (rated about 1500 h), firing cycles and daylight power. Natural decay
from this orbit takes about 14 years at solar minimum, so the disposal
(NOM-014: 35.6 m/s as about 460 arcs) is reserved: keep `prop.dv_remaining`
(0x0B0C) at or above 40 m/s, and keep 170 h of firing life and 500 cycles in
reserve from mid-mission. Every arc spends the collision-avoidance and
disposal reserves — the dV budget is a safety budget, not a fuel gauge.

## Prerequisites
- [ ] Spacecraft in NOMINAL phase; no active FDIR safing
- [ ] Propulsion health verified: `prop.state` (0x0B00) = 0 (SAFED),
      `prop.arm_inhibit_mask` (0x0B15) shows no latched inhibit (bit 9 clear)
- [ ] Iodine above the residual: `prop.propellant_mass` (0x0B02) > 19 g; a
      neutraliser healthy (0x0B1E or 0x0B1F != 2)
- [ ] Remaining envelope: `prop.dv_remaining` (0x0B0C) > planned dV + 1.0 m/s
      CAM reserve margin
- [ ] If the propulsion health flag is NOT nominal: defer the manoeuvre and
      run CTG-028 (Propulsion Anomaly) first
- [ ] Battery SoC > 55 %: `eps.bat_soc` (0x0101) — warm-up 4 Wh plus about
      6 Wh drawn from the battery during a sunlit 20-min arc at 60 W; the arm
      interlock needs > 45 %

## Procedure Steps

### Step 1 --- FDS Manoeuvre Design
**Evaluate:** For a conjunction warning: required along-track miss distance at
TCA, lead time, and the resulting dV (a 500 m along-track miss at >= 3 orbits
lead needs ~9.8 mm/s, 14.7 mm/s at 2 orbits; 0.05 m/s carries about 5x
margin). At 0.80 mN a CAM is not an impulse: 0.1 m/s takes about 26 min of
firing after a 12-min warm-up, so commit at least one orbit before TCA, and
centre the arc so it ends in sunlight. For drag make-up: SMA decay since the
last arc (trend `prop.sma_km` 0x0B1A) and the dV to restore the reference
SMA (da = 2a*dv/v: 1.80 km per 1.0 m/s; one 20-min arc is 0.078 m/s, about
0.14 km). Drag make-up is about 7.6 m/s a year, about two arcs a week.
**Note:** Retrograde burns (out-manoeuvre reversal, over-boost trim) require a
180-degree yaw to an INERTIAL hold — coordinate with the AOCS Engineer.
**Record:** dv (m/s, at most 0.5 per PROP_SET_BURN), direction
(prograde/retrograde), arc start epoch (CUC), predicted firing duration and
predicted AOS shift.

### Step 2 --- Propulsion Health Check
**TC:** `HK_ENABLE(sid=9)` (Service 3, Subtype 5) --- enable the PROP housekeeping structure
**Verify:** `prop.state` (0x0B00) = 0, `prop.tank_temp` (0x0B04) near ambient
(a warm reservoir leaks iodine), `prop.propellant_mass` (0x0B02) consistent
with the book-kept load, `prop.dv_remaining` (0x0B0C) covers the plan,
`prop.arm_inhibit_mask` (0x0B15) expected pattern (reservoir cold + no burn
loaded is normal at this point).
**GO/NO-GO:** Both neutralisers failed (0x0B1E and 0x0B1F = 2), or iodine
falling with the reservoir cold -> NO-GO, run CTG-028.

### Step 3 --- Flight Director Authorisation
**Evaluate:** Burn conflicts: imaging, dumps and desaturation are inhibited
around the manoeuvre (planner activity `orbit_manoeuvre` declares the
conflicts). Confirm power: warm-up + ignition + firing (about 33 min)
inside one sunlit arc of about 61 min.
**GO/NO-GO:** FD authorises the manoeuvre vector and the execution pass.

### Step 4 --- S11 Time-Tagged Upload
**TC:** `SCHEDULE_TC(exec_time_cuc=T-300, tc_data=TC)` (Service 11, Subtype 4) --- time-tag `PROP_SET_BURN` at T-5 min
**Note:** `tc_data` is the COMPLETE inner telecommand packet, not a mnemonic: build `PROP_SET_BURN` first and embed its bytes.
**TC:** `SCHEDULE_TC(exec_time_cuc=T-120, tc_data=TC)` (Service 11, Subtype 4) --- time-tag `PROP_ARM` at T-2 min
**Note:** `tc_data` is the COMPLETE inner telecommand packet, not a mnemonic: build `PROP_ARM` first and embed its bytes.
**TC:** `SCHEDULE_TC(exec_time_cuc=T, tc_data=TC)` (Service 11, Subtype 4) --- time-tag `PROP_EXECUTE` at T-0
**Note:** `tc_data` is the COMPLETE inner telecommand packet, not a mnemonic: build `PROP_EXECUTE` first and embed its bytes.
**Note:** PROP_ARM must land within 300 s of PROP_SET_BURN (the arm window)
and after the reservoir warm-up completes — schedule HEATER_THRUSTER ON at
T-15 min and HEATER_AUTO_MODE(circuit=2) at T-3 min via the same S11
sequence, or execute NOM-013 manually in-pass.
**TC:** `LIST_SCHEDULE` (Service 11, Subtype 16) --- request the schedule summary
**Verify:** The summary lists the three commands at the planned CUC times.

### Step 5 --- Handover to Execution
**Note:** Execution, live monitoring, abort criteria and post-burn orbit
determination are NOM-013 (Orbit Maintenance Manoeuvre Execution).

## Deviations
- **Propulsion health flag not nominal** -> defer, run CTG-028.
- **Conjunction lead time < 1 orbit** -> a low-thrust CAM is no longer
  effective; coordinate screening authority for a revised TCA solution
  instead of attempting a late arc.
- **dv_remaining below plan + reserve** -> FD decision: accept reserve
  erosion only for a genuine conjunction threat, never for routine drag
  make-up.

**NEXT:** NOM-013 (Orbit Maintenance Manoeuvre Execution)
