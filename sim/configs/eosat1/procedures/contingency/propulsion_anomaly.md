# CTG-028: Propulsion Anomaly

**Subsystem:** Propulsion
**Phase:** CONTINGENCY
**Revision:** 2.0 --- 2026-12-04 (iodine thruster: valve and tank-pressure steps replaced by reservoir, neutraliser and grid steps)
**Approved:** Flight Operations Director

## Purpose
Respond to a propulsion FDIR trigger — low Isp, neutraliser fault, grid
short, ignition failure, iodine loss, or reservoir out of band — by making
the thruster safe, bounding the remaining usable delta-V and firing life,
and protecting the debris-avoidance reserve. On EOSAT-1 the propulsion
system exists FOR collision avoidance and disposal: the recovery objective
is not "fix the thruster", it is "know exactly how much CAM and disposal
capability remains and keep it safe".

> Note (book reconciliation): the facilitator book numbers this card CTG-006
> and its step 1 says "SID 5 / propulsion". Sim CTG-006 is Payload Anomaly
> and SID 5 is Payload; the propulsion card is CTG-028 and the propulsion
> housekeeping structure is SID 9.

## Entry Criteria
Any of:
- S12 alarm on `prop.tank_temp` (0x0B04, iodine reservoir) or warning on
  `prop.isp_est` (0x0B0A, low Isp)
- Event PROP_LEAK_DETECTED (0x080B), PROP_NEUTRALISER_FAULT (0x080A),
  PROP_GRID_SHORT (0x0809), PROP_IGNITION_FAILED (0x0808),
  PROP_UNDERPERFORMANCE (0x080C), PROP_RESERVOIR_HOT (0x0807)
- Post-burn OD shows achieved dV < 90 % of plan (from NOM-013 step 6)

## Procedure Steps

### Step 1 --- Read Full Propulsion Telemetry
**TC:** `HK_ENABLE(sid=9)` (Service 3, Subtype 5) --- ensure the PROP structure is live
**TC:** `PROP_GET_STATUS` (Service 8, Subtype 1, func_id 118) --- one-shot propulsion status report
**TC:** `GET_PARAM(param_id=0x041B)` (Service 20, Subtype 1) — `tcs.htr_thruster` (on-demand: no HK SID carries it)
**Verify:** Capture and record ALL of: `prop.state` (0x0B00),
`prop.propellant_mass` (0x0B02) + trend, `prop.tank_temp` (0x0B04),
`prop.reservoir_vapour` (0x0B1C), `prop.isp_est` (0x0B0A), neutraliser states
(0x0B1D/0x0B1E/0x0B1F), `prop.beam_current` (0x0B20), `prop.abort_reason`
(0x0B14), `tcs.htr_thruster` (0x041B). There is no loss-rate sensor on
board: an iodine loss is seen as a mass trend, so compare 0x0B02 with the
values recorded on the previous passes and with the firing log
(`prop.total_on_time` 0x0B13).
**Evaluate:** Mass falling with no firing and a warm reservoir = vapour
loss (expected, up to ~0.07 mg/s at 90 C: switch the heater off); mass
falling with the reservoir cold = a real loss; reservoir rising with the
heater off = thermal (check the TCS and the heater states).

### Step 2 --- Make Safe
**TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- reservoir heater off: a cold reservoir stops the vapour flow
**TC:** `GET_PARAM(param_id=0x041B)` (Service 20, Subtype 1) — `tcs.htr_thruster` (on-demand: no HK SID carries it)
**Verify:** `tcs.htr_thruster` (0x041B) = 0; `prop.tank_temp` (0x0B04)
falling over the next passes.
**Note:** The on-board rules 8003 (reservoir hot -> heater off) and 8004
(iodine loss -> inhibit) may already have acted; this step verifies and
completes what autonomy started.
**Evaluate:** Neutraliser fault: if the selected neutraliser reads 2
(FAILED), select the other one.
**TC:** `PROP_NEUT_SELECT(branch=1)` (Service 8, Subtype 1) func_id = 113 --- select the healthy neutraliser (branch=0 for A, 1 for B)
**Verify:** `prop.neut_select` (0x0B1D) = the healthy one; `prop.arm_inhibit_mask`
(0x0B15) bit 8 clear. The system is now single-string.
**Evaluate:** Grid short or ignition failure: one more ignition attempt is
allowed after the FD agrees (a restart can clear a flake); a second abort
latches the inhibit by design.

### Step 3 --- Bound the Remaining Usable Delta-V and Life
**Verify:** `prop.dv_remaining` (0x0B0C) — the on-board Tsiolkovsky figure on
the usable iodine.
**Evaluate:** Correct it for the failure mode: for an iodine loss, project
mass at the measured rate to the next credible conjunction epoch and to the
disposal date; for a low Isp, scale the remaining capability and the firing
hours per arc by the measured performance factor; for a lost neutraliser,
note that the remaining arcs depend on one filament. **Record the bounded
CAM and disposal reserve and report it to the Flight Director** — below
~40 m/s or ~170 h of firing life the disposal is at risk and the end-of-life
plan changes.

### Step 4 --- Inhibit and Ticket
**TC:** `PROP_INHIBIT_SET(on=1)` (Service 8, Subtype 1) func_id = 116 --- latch the ground inhibit while the anomaly is open
**Verify:** `prop.arm_inhibit_mask` (0x0B15) bit 9 set.
**Record:** Anomaly ticket: trigger, telemetry capture, safing state,
bounded dV and life. Underperformance (0x080C) with a nominal reservoir
indicates grid erosion or low mass utilisation — future arcs re-planned
with the measured performance factor.

### Step 5 --- Escalation
**Evaluate:** A reservoir that keeps RISING (0x0807) with the heater
commanded off is a stuck heater: iodine melts at 113.7 C and a molten charge
can flow out of the matrix. Switch the propulsion line off
(`EPS_POWER_OFF`, line 8), GO CTG-004 (Thermal Exceedance) and prepare
EMG-001 (Safe Mode) — safe mode disarms propulsion by rule 8005.

## Exit Criteria
- Thruster safe: heater off, healthy neutraliser selected or loss of
  redundancy recorded
- Bounded remaining dV and firing life recorded and briefed to the FD
- Ground inhibit latched; clearing it (PROP_INHIBIT_CLR, func 117) requires a
  closed anomaly ticket and FD authorisation

**NEXT:** NOM-004 (Orbit Maintenance Manoeuvre Planning, with the bounded ΔV)
