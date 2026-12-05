# COM-002: TCS Verification
**Subsystem:** TCS
**Phase:** COMMISSIONING
**Revision:** 2.0 --- 2026-08c item on the heater flow: the old card
power-cycled heaters whose EPS LINES had never been turned on (the heater
switch obeyed, nothing warmed, and the "verify heating" steps read ambient
drift). Each heater test now ESTABLISHES ITS STATE FIRST --- power the line,
then cycle the heater, then restore the line to its entry state. The old
Steps 4/5 also commanded the WRONG functions (func 41 HEATER_OBC labelled
"battery", func 42 HEATER_THRUSTER labelled "OBC"); the funcs now match the
circuits: 40 = battery, 41 = OBC.
**Revision:** 2.1 --- 2026-11-02 (finding P1, Franz's ruling): the card no
longer switches the heater lines back OFF. With lines 5/6 dark for the whole
nominal phase the battery drifted from +17 C to the red (-0.3 C) in eclipse,
and every emergency card's heater command was refused. A smallsat leaves its
battery and OBC heater lines powered under thermostat control after
commissioning; so does EOSAT-1 now. Each test ends with `HEATER_AUTO_MODE`,
which hands the circuit back to its thermostat.
**Approved:** Flight Operations Director

**Entry state:** COM-001 exit state --- COARSE_SUN hold, phase 5. Heater lines
`htr_bat` (5) / `htr_obc` (6) are OFF unless LEOP-007 Step 2 energised one for
cause; read the LEOP log and `eps.pl_htr_bat` (0x0115) / `eps.pl_htr_obc`
(0x0116) before starting, and record both. This card leaves both lines ON
with the heaters under thermostat control, whatever the entry state was.

## Purpose
Verify the Thermal Control System by checking all monitored thermal zones against
predicted temperature ranges. Validate heater circuit operation for battery and
propulsion (if applicable). Establish baseline thermal profiles over a full orbit
(sunlit and eclipse) and verify FPA cooler interface before payload activation.

## Prerequisites
- [ ] COM-001 (EPS Checkout) completed — power budget verified
- [ ] Spacecraft in COARSE_SUN mode with stable sun-pointing
- [ ] Minimum one full orbit of thermal telemetry archived
- [ ] Bidirectional S-band link active
- [ ] `eps.bat_soc` (0x0101) > 60%

## Procedure Steps

### Step 1 — Request Thermal Housekeeping
**TC:** `HK_REQUEST(sid=3)` (Service 3, Subtype 27)
**Verify:** `tcs.temp_obc` (0x0406) in range [-10C, +50C] within 10s
**Verify:** `tcs.temp_battery` (0x0407) in range [+5C, +35C] within 10s
**Verify:** `tcs.temp_fpa` (0x0408) reported (payload off, uncooled: expect about -5C to +7C, rising in sunlight and falling in eclipse) within 10s
**GO/NO-GO:** All thermal zones within operational limits

### Step 2 — Monitor Thermal Profile Through Sunlit Phase
**Action:** Collect thermal telemetry samples every 2 minutes for 30 minutes during sunlit phase. Record temperature trends for all zones.
**TC:** `HK_REQUEST(sid=3)` (Service 3, Subtype 27) — repeat every 120s
**Verify:** `tcs.temp_obc` (0x0406) stable or slowly increasing (< 1C/min) within 10s
**Verify:** `tcs.temp_battery` (0x0407) stable within 10s
**GO/NO-GO:** Thermal trends nominal during sunlit phase

### Step 3 — Monitor Thermal Profile Through Eclipse
**Action:** Continue thermal monitoring through eclipse entry and eclipse period.
**TC:** `HK_REQUEST(sid=3)` (Service 3, Subtype 27) — at eclipse entry, mid-eclipse, eclipse exit
**Verify:** `tcs.temp_obc` (0x0406) > -10C throughout eclipse within 10s
**Verify:** `tcs.temp_battery` (0x0407) > +5C throughout eclipse within 10s
**Action:** Record temperature drop rates. OBC expected to cool ~0.5C/min; battery should be thermally buffered.
**GO/NO-GO:** All zones above minimum operational limits during eclipse

### Step 4 — Test Battery Heater Circuit (establish state FIRST)
**Action:** Record the entry state of `eps.pl_htr_bat` (0x0115). A heater
whose LINE is dark obeys the switch command and heats nothing — the exact
trap the old card fell into.
**TC:** `EPS_POWER_ON(line_index=5)` (Service 8, Subtype 1, func_id 19) — energise the htr_bat line
**Verify:** `eps.pl_htr_bat` (0x0115) = 1 within 5s
**TC:** `HEATER_BATTERY(on=1)` (Service 8, Subtype 1, func_id 40) — the battery circuit (func 40, not 41)
**Verify:** Battery heater ON acknowledged within 5s
**Action:** Monitor `tcs.temp_battery` (0x0407) for 3 minutes to confirm heating effect.
**Verify:** `tcs.temp_battery` (0x0407) rising or stable (heater counteracting cooling) within 180s
**TC:** `HEATER_BATTERY(on=0)` (Service 8, Subtype 1, func_id 40)
**Verify:** Battery heater OFF acknowledged within 5s
**TC:** `HEATER_AUTO_MODE(circuit=0)` (Service 8, Subtype 1, func_id 45) — hand the battery circuit back to its thermostat (ON below +5 C, OFF above +10 C)
**Verify:** `eps.pl_htr_bat` (0x0115) = 1 --- the line STAYS ON: this is the nominal configuration from now on
**GO/NO-GO:** Battery heater circuit operational, line ON under thermostat control

### Step 5 — Test OBC Heater Circuit (establish state FIRST)
**Action:** Record the entry state of `eps.pl_htr_obc` (0x0116).
**TC:** `EPS_POWER_ON(line_index=6)` (Service 8, Subtype 1, func_id 19) — energise the htr_obc line
**Verify:** `eps.pl_htr_obc` (0x0116) = 1 within 5s
**TC:** `HEATER_OBC(on=1)` (Service 8, Subtype 1, func_id 41) — the OBC circuit (func 41, not 42 — 42 is the iodine reservoir heater and stays untouched outside manoeuvre prep)
**Verify:** OBC heater ON acknowledged within 5s
**Verify:** `tcs.temp_obc` (0x0406) stable or increasing within 120s
**TC:** `HEATER_OBC(on=0)` (Service 8, Subtype 1, func_id 41)
**Verify:** OBC heater OFF acknowledged within 5s
**TC:** `HEATER_AUTO_MODE(circuit=1)` (Service 8, Subtype 1, func_id 45) — hand the OBC circuit back to its thermostat (ON below -10 C, OFF above -5 C)
**Verify:** `eps.pl_htr_obc` (0x0116) = 1 --- the line STAYS ON: this is the nominal configuration from now on
**GO/NO-GO:** OBC heater circuit operational, line ON under thermostat control

### Step 6 — Verify Autonomous Heater Thermostat Settings
**TC:** `GET_PARAM(param_id=0x0330)` (Service 20, Subtype 1) — `tcs.setpoint_bat`, the battery heater ON threshold
**TC:** `GET_PARAM(param_id=0x0331)` (Service 20, Subtype 1) — `tcs.setpoint_obc`, the OBC heater ON threshold
**Verify:** `tcs.setpoint_bat` (0x0330) = +5C within 10s (the circuit switches OFF again at +10C: a fixed 5 K hysteresis, not telemetered)
**Verify:** `tcs.setpoint_obc` (0x0331) = -10C within 10s (OFF at -5C)
**Note:** Revision 2.2 (2026-11-06): this step used to read 0x0410 and 0x0411, which are `tcs.htr_duty_thruster` and `tcs.htr_total_power`, not thresholds.
**Action:** Confirm autonomous thermostat will maintain battery within [+5C, +35C] range without ground intervention.
**GO/NO-GO:** Autonomous heater thresholds correctly configured

### Step 7 — FPA Cooler Interface Check (Pre-activation)
**Action:** Verify FPA cooler power interface and thermistor readback before payload commissioning.
**TC:** `GET_PARAM(param_id=0x040C)` (Service 20, Subtype 1) — `tcs.cooler_fpa`, the effective cooler state
**Verify:** `tcs.cooler_fpa` (0x040C) = 0 (cooler OFF) within 10s
**TC:** `GET_PARAM(param_id=0x0114)` (Service 20, Subtype 1) — `eps.pl_fpa_cooler`, the EPS supply to the cooler
**Verify:** `eps.pl_fpa_cooler` (0x0114) = 0 (line unpowered) within 10s
**Verify:** `tcs.temp_fpa` (0x0408) consistent with the uncooled range (about -5C to +7C, Step 1) within 10s
**Action:** Record baseline FPA temperature for comparison during cooler activation (COM-010).
**GO/NO-GO:** FPA thermal interface healthy, baseline temperature recorded

### Step 8 — Compile Thermal Baseline Report
**Action:** Generate orbit thermal profile showing min/max/average temperatures for each zone over one complete orbit. Compare with thermal model predictions. Document any deviations.
**GO/NO-GO:** Thermal performance within model predictions (+/- 5C tolerance)

## Off-Nominal Handling
- If `tcs.temp_battery` < +5C and heater does not respond: There is NO redundant battery heater circuit: `subsystems/tcs.yaml` declares three
  circuits only — 0 battery, 1 obc, 2 thruster. Consider an attitude adjustment to
  increase solar heating, and shed loads to protect the cell. Alert thermal engineer.
- If `tcs.temp_obc` > +45C: Verify sun-pointing attitude is not causing excessive solar heating on OBC panel. Consider temporary attitude offset. Check if the OBC heater is stuck ON via `GET_PARAM(param_id=0x040B)` (`tcs.htr_obc`).
- If eclipse temperatures drop faster than predicted: Thermal model may need updating. Check for MLI damage indicators. Increase heater duty cycle if approaching survival limits.
- If FPA temperature reading invalid (outside the -25.5C to +17.5C S12 alarm band with the cooler off): cross-check `payload.fpa_temp` (0x0601), which reads the same physical chain 0.5 K colder. Agreement means the FPA really is out of band; disagreement points at one of the two sensors. If the TCS thermistor has failed, payload commissioning can proceed on 0x0601 with the loss of redundancy logged.
- If thermal zones show unexpected asymmetry: May indicate partial MLI blanket detachment or view factor change. Document and monitor trend over multiple orbits.

## Post-Conditions
- [ ] All thermal zones verified within operational limits
- [ ] Full orbit thermal profile recorded and archived
- [ ] Battery heater circuit verified operational
- [ ] OBC heater circuit verified operational
- [ ] Autonomous heater thresholds confirmed correct
- [ ] FPA cooler interface checked, baseline temperature recorded
- [ ] Thermal Baseline Report generated

## Exit state
- Heater lines `htr_bat` (5) and `htr_obc` (6) ON, both circuits in AUTO
  (thermostat): the nominal configuration for the rest of the mission. A
  heater command in any later card finds its line already powered
- No mode, tier or latch changed by this card

**NEXT:** COM-004 (AOCS Actuator Checkout --- enables the wheels and commands NOMINAL; COM-003 follows it, ruling Q16)
