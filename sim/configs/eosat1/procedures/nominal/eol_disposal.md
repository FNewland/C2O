# NOM-014: End-of-Life Disposal Burns (Perigee Lowering)

**Subsystem:** Propulsion / Flight Dynamics / all subsystems
**Phase:** NOMINAL (end of mission)
**Revision:** 2.0 --- 2026-12-04 (iodine thruster: six chemical burns become about 460 low-thrust arcs; the depletion step becomes an iodine record, since solid iodine is not a stored-energy hazard). 1.1 --- 2026-11-28 (author ruling 13: card ends at Step 9, propulsion safed; passivation and RF silence moved to EOL-001 and EOL-002). 1.0 --- new card (author ruling Q3 as amended, 2026-10-30)
**Approved:** Flight Operations Director

## Purpose
Lower the perigee with the iodine thruster so that EOSAT-1 re-enters within
5 years even at solar minimum, then safe the propulsion. Passivation of the
autonomy, the wheels and the battery is EOL-001; the final transmitter
shut-down is EOL-002; reporting and close-out is EOL-003.

**Why a disposal is needed.** From the 513 km operational orbit (ballistic
coefficient B = 77.9 kg/m2) natural decay takes about 5.0 years at mean solar
activity and about 14 years at solar minimum. The earlier "1.7-4.8 years, no
deorbit capability" was derived at the retired 450 km altitude. Derivation and
budget: `subsystems/prop.yaml`.

| Disposal design | Value |
|-----------------|-------|
| Target orbit | apogee ~513 km, perigee 390 km |
| Disposal delta-V | 34.3 m/s impulsive; 35.6 m/s as 20-min retrograde arcs (arc efficiency 0.964) |
| Arcs | ~460 arcs of 0.078 m/s, one per orbit, ~30 days |
| Residual lifetime | ~1.5 years (mean solar activity), ~4.2 years (solar minimum) |
| Arc location | centred on the current apogee and moved with it (J2 turns the apsides by -3.5 deg/day, ~105 deg over the campaign) |
| Firing | ~153 h of beam-on time, ~460 ignitions |
| Iodine | ~38 g of the 378 g load (the rest stays on board as a solid) |

Each retrograde arc lowers the orbit on the opposite side, so the arc centre
stays the apogee and every arc lowers the same perigee. The arcs must stay in
sunlight (arm interlock, eclipse abort) and inside the 1800 s firing
watchdog. Burning at a fixed point instead of tracking the apogee costs about
2.5 m/s more (38.1 m/s).

## Prerequisites
- [ ] End of mission declared by the Flight Director; imaging campaign closed
      and the last science data downlinked
- [ ] Mission phase 6 (NOMINAL): `eps.spacecraft_phase` (0x0129) = 6 --- the
      propulsion arm interlock needs it
- [ ] `prop.dv_remaining` (0x0B0C) >= 40 m/s (35.6 m/s plus the 10 %
      dispersion reserve); `prop.total_on_time` (0x0B13) leaves >= 170 h of
      the ~1500 h rated life
- [ ] Propulsion health nominal: `prop.state` (0x0B00) = 0, no latched
      inhibit, a healthy neutraliser selected (`prop.neut_select` 0x0B1D)
- [ ] Battery SoC > 55 %: `eps.bat_soc` (0x0101)
- [ ] Flight Dynamics has the current orbit from GPS (`aocs.gps_alt` 0x0212)
      and an arc plan for the campaign (one arc per orbit, daily re-plan)

## Procedure Steps

### Step 1 --- FDS Disposal Plan
**Evaluate:** Choose the first arc centre (argument of latitude) at the
leading side of the sunlit arc, so that the centre can follow the apogee by
-3.5 deg/day for 30 days without leaving sunlight. For each day: arc epochs,
dV per arc (0.078 m/s), predicted firing time and predicted perigee (about
4 km lower per day: 513 -> ~470 after 10 days -> ~430 after 20 -> 390 km).
**Evaluate:** Retrograde attitude: the inertial quaternion that turns the
nominal attitude 180 deg in yaw so that +X body points along the
anti-velocity direction at the arc mid-point. Over a 20-min arc the velocity
direction turns ~76 deg in inertial space; holding the mid-point attitude
loses (1 + sinc)/2 of the arc, already in the 35.6 m/s.
**Record:** Daily arc epochs (CUC), dV per arc, target quaternions.
**GO/NO-GO:** Flight Director authorises the disposal plan

### Step 2 --- Propulsion Health Check
**TC:** `HK_ENABLE(sid=9)` (Service 3, Subtype 5) --- PROP housekeeping
**Verify:** `prop.state` (0x0B00) = 0 within 20s
**Verify:** `prop.tank_temp` (0x0B04) in range [-20.0, 60.0] within 20s
**Verify:** `prop.propellant_mass` (0x0B02) reported within 20s --- record
**Verify:** `prop.dv_remaining` (0x0B0C) >= 40 within 20s
**Verify:** `prop.arm_inhibit_mask` (0x0B15) reported within 20s --- record
**GO/NO-GO:** Propulsion able to deliver the disposal delta-V; otherwise run
CTG-028 first

### Step 3 --- Confirm the Firing Watchdog
**TC:** `PROP_SET_LIMITS(att_err_max_deg=2.0, reservoir_min_c=75.0, reservoir_max_c=110.0, t_burn_max_s=1800.0)` (Service 8, Subtype 1, func_id 115) --- the default values, re-asserted
**Note:** A 0.078 m/s arc fires for about 1200 s; the 1800 s watchdog covers
it with margin. Do not raise it: a longer arc runs into eclipse.

### Step 4 --- Power and Reservoir Warm-up (T-15 min, every arc)
**TC:** `EPS_POWER_ON(line_index=8)` (Service 8, Subtype 1) func_id = 19 --- energise the propulsion line
**TC:** `HEATER_THRUSTER(on=1)` (Service 8, Subtype 1) func_id = 42 --- iodine reservoir warm-up, 20 W
**Verify:** `eps.pl_prop` (0x014A) = 1 within 10s
**TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (on-demand: no HK SID carries it)
**Verify:** `tcs.temp_thruster` (0x0409) >= 80 within 1200s
**TC:** `HEATER_AUTO_MODE(circuit=2)` (Service 8, Subtype 1) func_id = 45 --- 85/95 C hold for the arc
**GO/NO-GO:** Reservoir at 80-110 C

### Step 5 --- Retrograde Attitude
**TC:** `AOCS_SET_TARGET_QUAT(q_x=QX, q_y=QY, q_z=QZ, q_w=QW)` (Service 8, Subtype 1, func_id 86) --- the Step 1 retrograde quaternion
**TC:** `AOCS_SET_MODE(mode=9)` (Service 8, Subtype 1) func_id = 0 --- INERTIAL hold
**Verify:** `aocs.mode` (0x020F) = 9 within 120s
**Verify:** `aocs.att_error` (0x0217) < 0.5 within 600s
**Note:** The 180 deg yaw turns the -X thruster face so that the +X thrust
axis points against the velocity. Plan the slew to finish before the arm.

### Step 6 --- Disposal Arc (repeat once per orbit)
**TC:** `PROP_SET_BURN(dv_m_s=0.078, direction=1, mode=1, t_start_cuc=0)` (Service 8, Subtype 1, func_id 110) --- retrograde, closed-loop dV cut-off
**Verify:** `prop.burn_time_cmd` (0x0B10) within 10 % of the FDS prediction
**TC:** `PROP_ARM(arm_code=0xA5C3)` (Service 8, Subtype 1) func_id = 108 --- within 300 s of SET_BURN
**Verify:** `prop.state` (0x0B00) = 1 within 10s
**TC:** `PROP_EXECUTE` (Service 8, Subtype 1) func_id = 111 --- start the arc (or time-tag it with S11 as in NOM-004)
**Verify:** `prop.state` (0x0B00) = 2 within 120s
**Monitor:** `prop.beam_current` (0x0B20), `prop.tank_temp` (0x0B04),
`aocs.att_error` (0x0217), `prop.burn_time_elapsed` (0x0B11). Abort criteria
and the manual abort are NOM-013 Step 5.
**Verify:** event PROP_BURN_COMPLETE (0x0804) received within 1800s
**Verify:** `prop.burn_dv_achieved` (0x0B0F) within 2 % of 0.078
**TC:** `PROP_DISARM` (Service 8, Subtype 1) func_id = 109 --- ARMED -> SAFED; PROP_ARM is refused (0x0B10) unless the system is SAFED
**Verify:** `prop.state` (0x0B00) = 0 within 10s
**TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- reservoir heater off until the next arc (a warm reservoir leaks iodine)
**Note:** After each arc, return to NOMINAL (`AOCS_SET_MODE`, mode 4) for the
eclipse and re-enter the retrograde hold before the next one. The line may
stay on between arcs of a campaign. Ground passes cover only some arcs: load
each day's arcs as S11 sequences (NOM-004 Step 4) and check
`prop.burn_count` (0x0B12), `prop.dv_accum` (0x0B0B) and the GPS perigee
once a day.
**GO/NO-GO:** Arc achieved; continue with the next arc or Step 7

### Step 7 --- Confirm the Disposal Orbit
**TC:** `HK_REQUEST(sid=12)` (Service 3, Subtype 27) --- GPS navigation, sample over one full orbit
**Verify:** `aocs.gps_alt` (0x0212) minimum over the orbit in range [380, 400]
**Evaluate:** FDS fits the orbit (expected semi-major axis ~6830 km) and computes the residual lifetime at mean
activity and at solar minimum. If the solar-minimum lifetime exceeds 5 years,
plan more arcs (Step 6 again) before passivation.
**GO/NO-GO:** Perigee at ~390 km; residual lifetime < 5 years at solar minimum

### Step 8 --- Iodine Left On Board
**Verify:** `prop.propellant_mass` (0x0B02) reported within 20s --- record
**Note:** About 300 g of iodine remains. Expelling it would take more than
1000 h of firing, far beyond the thruster's remaining life, and is not
needed: solid iodine in an unheated reservoir holds no pressure and no
stored energy (the reservoir sits near the spacecraft temperature, where its
vapour pressure is below 0.1 kPa). Use any spare arcs to lower the perigee
further, which only shortens the decay. Record the residue in the disposal
report.

### Step 9 --- Propulsion Safing
**TC:** `PROP_DISARM` (Service 8, Subtype 1) func_id = 109 --- ARMED -> SAFED
**TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- reservoir heater off
**TC:** `PROP_INHIBIT_SET(on=1)` (Service 8, Subtype 1, func_id 116) --- latch the ground inhibit so nothing can fire again
**Verify:** `prop.state` (0x0B00) = 0 within 10s
**Verify:** `prop.arm_inhibit_mask` (0x0B15) bit 9 set within 10s --- inhibit latched
**TC:** `EPS_POWER_OFF(line_index=8)` (Service 8, Subtype 1) func_id = 20 --- de-energise the propulsion line
**Verify:** `eps.pl_prop` (0x014A) = 0 within 10s
**Note:** With the line off the reservoir heater cannot be powered, so the
iodine cannot be warmed into vapour again. There is no pressurised vessel to
vent.

## Deviations
- **An arc aborts.** Follow NOM-013 Step 5 and CTG-028. The partial dV is already
  in the orbit; FDS re-plans the remaining arcs from the new orbit.
- **A neutraliser fails mid-campaign.** Select the other one (CTG-028) and
  continue; the campaign is then single-string.
- **Firing life or cycles running out.** Lower the perigee as far as the
  thruster allows and report the achieved residual lifetime. Every 1 m/s of
  retrograde dV lowers the perigee by about 3.6 km (about 0.28 km per arc).
- **Propulsion unusable at end of life.** The spacecraft decays naturally in
  about 5 years at mean solar activity, 14 at solar minimum. Safe the
  propulsion (Step 9), passivate with EOL-001 and report the non-compliance.
- **Mission phase.** There is no DISPOSAL phase in `SYS_SET_MISSION_PHASE`
  (phases 3-6 only). The spacecraft stays in phase 6 throughout; the propulsion
  interlock needs it.

## Post-Conditions
- [ ] Perigee ~390 km confirmed by GPS and FDS orbit fit
- [ ] Residual lifetime < 5 years at solar minimum
- [ ] Propulsion inhibited, reservoir heater off; `eps.pl_prop` (0x014A) = 0
- [ ] Disposal data recorded for EOL-003 (orbit, dV used, arcs flown, beam-on hours, iodine left on board)

**NEXT:** EOL-001 (Passivation of On-Board Autonomy and Stored Energy)
