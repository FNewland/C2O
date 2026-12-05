# Propulsion (propulsion) -- Role Analysis

**Position ID:** `propulsion`
**Display Name:** Propulsion
**Subsystems:** prop
**Allowed Subsystems:** prop, tcs (the iodine reservoir heater is TCS circuit 2)
**Allowed PUS Services:** 1, 3, 5, 8, 11, 17, 20
**Allowed func_ids:** 42 (HEATER_THRUSTER), 108-118 (PROP_*)
**Visible Tabs:** overview, prop, tcs, commanding, procedures, trends, manual
**Manual Sections:** 07_orbit_ops

Source of truth for this card: `mcs/positions.yaml` (the console), `subsystems/prop.yaml`
(the thruster), `commands/tc_catalog.yaml` (func 108-118), `mcs/displays.yaml` (the PROP tab),
`mcs/limits.yaml` and `monitoring/s19_rules.yaml` (ea 8001-8006). Added 2026-10-30 (author
ruling Q25) so that the MCS round-robin has a propulsion score card like the other six desks.

## 0. What the Propulsion System Is For

EOSAT-1 carries an NPT30-I2-class iodine gridded-ion thruster (2026-12; it replaced an
LMP-103S monopropellant module that would have been a controlled good if built): one thruster
on the -X face thrusting along +X body, 0.378 kg of solid iodine, 0.80 mN at 60 W in N1
(0.35 mN at 50 W in LOW), design Isp 1165 s, about 354 m/s of total delta-V. Iodine is
plentiful; the scarce items are firing hours (rated about 1500 h), firing cycles and daylight
power (60 W of firing against about 45 W of orbit-average generation at end of life).

Its job is **limited orbit maintenance, collision avoidance and the end-of-life disposal**
(ruling Q3 as amended, 2026-10-30), all flown as 20-min arcs of 0.078 m/s:

| Use | Budget (m/s) | Notes |
|---|---|---|
| Drag make-up | 15.1 | Keeps the 513 km orbit against decay over the 2-year active phase (about two arcs a week) |
| SMA / LTAN biasing | 3.0 | Semi-major-axis and LTAN biasing |
| Collision avoidance (CAM, 6 events) | 0.6 | One 26-min arc each, committed at least one orbit before TCA |
| Commissioning / calibration arcs | 1.0 | |
| Eccentricity control | 1.6 | 1.5 impulsive, divided by the arc efficiency 0.928 |
| End-of-life disposal (513 -> 390 km perigee) | 35.6 | NOM-014, about 460 retrograde arcs over 30 days |
| Margins (5 % + 10 %) | 8.8 | |
| **Required vs capability** | **65.8 vs 354** | Propellant no longer limits; firing cycles (about 850 against 109 in the published ground qualification) do |

Natural decay from 513 km (ballistic coefficient 77.9 kg/m2) takes about 5 years at mean
solar activity and about 14 years at solar minimum, which breaks the 5-year disposal rule.
The disposal lowers the perigee to 390 km, for re-entry in about 1.5 years (mean) and
4.2 years (solar minimum). The desk keeps at least 40 m/s of `prop.dv_remaining` (0x0B0C),
170 h of firing life and 500 cycles in reserve for it from mid-mission. There are no plane
changes, no orbit raising and no autonomous orbit control: every arc is planned on the ground
by Flight Dynamics and executed by this desk.

## 1. Mission Lifecycle Phases and Applicable Procedures

### LEOP and Commissioning

No LEOP or commissioning card requires this position. LEOP-007 deliberately leaves the
`prop` power line OFF; it is first powered by NOM-004/NOM-013. Arming also requires mission
phase >= 6 (NOMINAL), so no burn is possible before COM-013 closes commissioning.

### Nominal Operations

| Procedure | ID | propulsion Role |
|---|---|---|
| Orbit Maintenance Manoeuvre Planning | NOM-004 | Verify propulsion health, load S11 sequence |
| Orbit Maintenance Manoeuvre Execution | NOM-013 | Reservoir warm-up, arm, execute, monitor the beam, post-burn OD |
| End-of-Life Disposal | NOM-014 | About 460 retrograde arcs over 30 days, iodine record, safing |

### Contingency

| Procedure | ID | propulsion Role |
|---|---|---|
| Propulsion Anomaly | CTG-028 | Make safe (heater off, neutraliser), bound remaining delta-V and life, ticket |

### Emergency

No emergency card requires this position. On safe-mode entry the spacecraft disarms the
propulsion itself (S19 ea 8005), and the desk confirms `prop.state` (0x0B00) left ARMED/IGNITION/FIRING.

## 2. Available Commands and Telemetry

### Commands

#### Propulsion Commands (S8, func_ids 108-118)

| Command | func_id | Criticality / effect | Fields |
|---|---|---|---|
| PROP_ARM | 108 | ARMED; runs every interlock | arm_code (0xA5C3 = 42435) |
| PROP_DISARM | 109 | ARMED -> SAFED; aborts an ignition or firing | (none) |
| PROP_SET_BURN | 110 | critical; loads the manoeuvre, must precede PROP_ARM by <= 300 s | dv_m_s (0.001-0.5; one 20-min arc is 0.078), direction (0 PROGRADE, 1 RETROGRADE), mode (0 OPEN_LOOP, 1 DV_CUTOFF), t_start_cuc |
| PROP_EXECUTE | 111 | ARMED -> IGNITION (60 s) -> FIRING; normally delivered by the S11 schedule | (none) |
| PROP_ABORT | 112 | IGNITION or FIRING -> SAFED immediately | (none) |
| PROP_NEUT_SELECT | 113 | Neutraliser for the next ignition | branch (0 A, 1 B) |
| PROP_SET_THRUST_MODE | 114 | Operating point for the next arc | mode (0 N1 0.8 mN / 60 W, 1 LOW 0.35 mN / 50 W) |
| PROP_SET_LIMITS | 115 | Reconfigure on-board firing-abort thresholds | att_err_max_deg, reservoir_min_c, reservoir_max_c, t_burn_max_s |
| PROP_INHIBIT_SET | 116 | Ground-latched inhibit | on |
| PROP_INHIBIT_CLR | 117 | Clear ground or FDIR/double-abort inhibit | key (0xA5C3) |
| PROP_GET_STATUS | 118 | On-demand status report, TM(8,2) | (none) |

#### Thermal (S8, func_id 42)

| Command | func_id | Description |
|---|---|---|
| HEATER_THRUSTER | 42 | Iodine reservoir warm-up, 20 W, about 12 min before arming (TCS circuit 2); HEATER_AUTO_MODE circuit 2 (func 45) holds 85/95 C during the arc |

#### General Services

| Service | Use at this desk |
|---|---|
| S3 | HK_ENABLE / HK_REQUEST for SID 9 (propulsion, 8 s). SID 9 is not enabled by default |
| S5 | Propulsion events 0x0800-0x0813 |
| S11 | Time-tagged PROP_EXECUTE for a planned arc (NOM-004); daily arc sequences in the disposal campaign |
| S17 | Connection test |
| S20 | GET_PARAM for on-demand values (e.g. `eps.pl_prop` 0x014A) |

### Burn Sequence and Arm Interlocks

The two-step sequence is PROP_SET_BURN, then PROP_ARM with the arm code within 300 s, then
PROP_EXECUTE (or the S11 time tag). PROP_ARM is refused unless ALL of the following hold,
and each failure sets its bit in `prop.arm_inhibit_mask` (0x0B15):

| Interlock | Value (`subsystems/prop.yaml`) |
|---|---|
| Iodine reservoir `tcs.temp_thruster` (0x0409) | 80-110 C |
| Iodine | > 19 g (the unusable residual) |
| AOCS mode | 4 NOMINAL, 5 FINE_POINT or 9 INERTIAL |
| `aocs.att_error` (0x0217) | <= 2.0 deg |
| `eps.bat_soc` (0x0101) | >= 45 % |
| Mission phase | >= 6 (NOMINAL) |
| Eclipse | no eclipse firing (an eclipse entry also aborts a firing) |
| Neutraliser | the selected one not FAILED |

The thruster fires along +X body, which is prograde in the nominal nadir attitude. A
retrograde burn needs a deliberate 180-degree yaw (INERTIAL hold), which Flight Dynamics
(aocs desk) sets up.

### Telemetry (HK SID 9, 8 s, and on-demand)

| Parameter | ID | Meaning |
|---|---|---|
| prop.state | 0x0B00 | SAFED / ARMED / FIRING / INHIBIT / IGNITION |
| prop.propellant_mass | 0x0B02 | g of iodine |
| prop.propellant_pct | 0x0B03 | % |
| prop.tank_temp | 0x0B04 | Iodine reservoir, C |
| prop.reservoir_vapour | 0x0B1C | kPa |
| prop.neut_select / neut_a_state / neut_b_state | 0x0B1D / 0x0B1E / 0x0B1F | Neutralisers |
| prop.beam_current / grid_voltage | 0x0B20 / 0x0B21 | mA / V |
| prop.thrust_est / isp_est | 0x0B09 / 0x0B0A | mN / s |
| prop.dv_accum / dv_remaining | 0x0B0B / 0x0B0C | m/s |
| prop.burn_status | 0x0B0D | Burn status |
| prop.burn_dv_cmd / burn_dv_achieved | 0x0B0E / 0x0B0F | m/s |
| prop.burn_time_cmd / burn_time_elapsed | 0x0B10 / 0x0B11 | s (predicted duration for the FDS cross-check) |
| prop.burn_count / total_on_time | 0x0B12 / 0x0B13 | Lifetime counters |
| prop.abort_reason | 0x0B14 | Last abort reason |
| prop.arm_inhibit_mask | 0x0B15 | Arm interlock bits |
| prop.leak_rate | 0x0B16 | mg/s of iodine lost outside firing (instructor) |
| prop.sc_mass | 0x0B18 | kg |
| prop.orbit_epoch_version | 0x0B19 | Bumped when a burn re-fits the orbit |
| prop.sma_km | 0x0B1A | Semi-major axis, km |
| prop.power_draw | 0x0B1B | W |

#### Limit Monitoring (this position must watch)

| Parameter | Yellow | Red |
|---|---|---|
| prop.tank_temp | -20.0 -- 105.0 C | -30.0 -- 110.0 C |
| prop.propellant_mass | 40.0 -- 379.0 g | 19.0 -- 379.0 g |
| prop.isp_est | 900 -- 3000 s | 600 -- 3000 s |
| prop.dv_remaining | 40.0 -- 400.0 m/s | 10.0 -- 400.0 m/s |

### Display Widgets

**Status & Interlocks:** state, burn status, last abort reason, the arm interlocks as eleven
named indicators, iodine and dV-remaining gauges, EPS prop line.
**Reservoir & Thruster:** reservoir temperature and vapour pressure, iodine, thrust set point
and Isp, beam current, grid voltage, neutraliser A/B, reservoir/iodine trend.
**Burn:** dV commanded and achieved, predicted and elapsed burn time, attitude error against
the abort threshold, thrust vs attitude-error chart.
**dV Budget:** lifetime dV used and remaining (CAM reserve), burn count, thruster on-time,
spacecraft mass, semi-major axis, element-set version, propulsion event log.

## 3. Inter-Position Coordination Needs

| Scenario | Coordinating With | Coordination Details |
|---|---|---|
| Manoeuvre planning (NOM-004) | aocs, flight_director | Flight Dynamics (aocs desk) produces the dV vector and burn time; propulsion checks it against `prop.dv_remaining` and the predicted duration (0x0B10), then loads the S11 sequence |
| Manoeuvre execution (NOM-013) | aocs, eps_tcs, flight_director | aocs holds the burn attitude (yaw for retrograde); eps_tcs confirms SoC >= 45 % and the 20 W reservoir warm-up plus 60 W of firing; FD gives the GO to arm |
| Post-burn orbit determination | aocs | aocs re-determines the orbit; propulsion reports `prop.burn_dv_achieved` and the new `prop.sma_km` |
| Propulsion anomaly (CTG-028) | fdir_systems, flight_director | Heater off, select a healthy neutraliser, bound the remaining dV and life, raise the ticket |
| Safe-mode entry | fdir_systems | Spacecraft disarms on its own (ea 8005); propulsion confirms the state and keeps it SAFED |

### FDIR Rules Relevant to This Position

| FDIR Rule (`s19_rules.yaml`) | Trigger | Action |
|---|---|---|
| prop_burn_abort_on_attitude_error (8001) | `aocs.att_error` (0x0217) S12 monitor | PROP_ABORT |
| prop_abort_on_reservoir_out_of_band (8002) | `prop.tank_temp` (0x0B04) out of band | PROP_ABORT |
| prop_heater_off_on_reservoir_hot (8003) | event 0x0807 PROP_RESERVOIR_HOT | HEATER_THRUSTER off |
| prop_inhibit_on_iodine_loss (8004) | event 0x080B PROP_LEAK_DETECTED | PROP_INHIBIT_SET |
| prop_disarm_on_safe_mode (8005) | event 0x0F0A SAFE_MODE_ENTRY | PROP_DISARM |
| prop_abort_on_soc_critical (8006) | event 0x0102 BATTERY_SOC_CRITICAL | PROP_ABORT |

## 4. GO/NO-GO Responsibilities

The Propulsion position provides GO/NO-GO input to the Flight Director for:

- **Arming:** reservoir 80-110 C, `prop.arm_inhibit_mask` (0x0B15) clear, no iodine loss,
  and enough `prop.dv_remaining` (0x0B0C) for the arc plus the disposal reserve.
- **Arc execution:** predicted duration (0x0B10) agrees with the Flight Dynamics plan; the
  whole arc is in sunlight; the attitude and power interlocks hold.
- **Post-arc:** `prop.burn_dv_achieved` (0x0B0F) within tolerance of the commanded value,
  system back to SAFED, reservoir heater off.

**Critical Decision Points:**
- If `prop.dv_remaining` drops below 40 m/s (yellow), or firing life below 170 h, recommend
  that the remaining capability be held for collision avoidance and disposal only.
- If the iodine mass falls with the reservoir cold, or event PROP_LEAK_DETECTED appears,
  recommend CTG-028 even if the S19 rule has already acted.
- If an arc aborts twice, the system latches INHIBIT; recommend PROP_INHIBIT_CLR only after
  the cause is understood.

---
*AIG --- Artificial Intelligence Generated Content*
*Reference: https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/*
