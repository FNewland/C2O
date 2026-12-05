# EOSAT-1 Electrical Power Subsystem (EPS) {#eosat-1-electrical-power-subsystem-eps}

**Document ID:** EOSAT1-UM-EPS-002
**Issue:** 2.0
**Date:** 2026-03-13
**Classification:** UNCLASSIFIED — Mission Operations

---

## 1. Overview {#1-overview}

The Electrical Power Subsystem (EPS) generates, stores, regulates, and distributes electrical
power to all spacecraft subsystems. It comprises five body-mounted GaAs solar panels (every
spacecraft face except -Z), two deployable solar wings on the +/-Y faces, a lithium-ion battery, a
cold-redundant Power Distribution Module (PDM) with switchable and unswitchable lines, and
associated harness.

## 2. Architecture {#2-architecture}

### 2.1 Solar Panels — Body-Mounted Panels and Deployable Wings {#21-solar-panels--body-mounted-panels-and-deployable-wings}

| Parameter            | Value                      |
|----------------------|----------------------------|
| Configuration        | 5 body-mounted panels + 2 deployable wings (+/-Y) on a single-axis solar array drive |
| Cell Technology      | Triple-junction GaAs (29.5 % cell efficiency) |
| Body-mounted area    | 0.198 m2 total (stowed configuration) |
| Deployed total area  | 0.438 m2 (body panels + both wings) |
| Wing area            | 0.12 m2 of cells per wing (+Y and -Y, 2 folding panels of 209 x 342 mm) |
| Wing assembly mass   | ~1.07 kg per wing incl. hinges and HDRM |
| Peak Power (BOL)     | ~89 W instantaneous, wings sun-tracking at beta = 0, fully deployed (wings alone 70 W, matching the MMA eHaWK 6U class rating) |
| Orbit-average (BOL, nadir) | ~51 W at beta = −21 deg (longest eclipse), ~49 W at beta = −31 deg (incl. eclipse) |
| EOL performance      | K = 267.2 W/m2 of projected area (full loss stack, 3-year EOL, sa_age_factor 0.9175) |
| Operating Voltage    | 28.8 V nominal — unregulated battery bus, 24.0–33.4 V |
| Wing deploy time     | ~30 s per wing (burn wire release) |

Five spacecraft faces carry body-mounted solar panels (the -Z face carries the
imager aperture and radiator and has no cells). Deployable solar wings are
mounted on the +Y and -Y faces on a shared single-axis solar array drive
(SADA) whose rotation axis is body Y — the orbit normal in the nominal
nadir-pointing attitude (z = zenith, y = +orbit normal, x ~ velocity; the -Z face looks at nadir). When stowed, the
total solar collection area is 0.198 m2 (body panels only). After wing
deployment the total area is 0.438 m2 (0.12 m2 per wing added). Power
generation per body panel depends on the cosine projection of the Sun vector
onto the panel normal; the wing pair, when the SADA is tracking, follows the
Sun's projection perpendicular to the drive axis continuously (a cos-beta
law, independent of orbit phase):

| Panel Face | Orientation (nadir-pointing frame) | Notes                              |
|------------|------------------------------------|-------------------------------------|
| +X         | Ram (orbit plane)                  | Swept through the sun line each orbit |
| -X         | Wake (orbit plane)                 | Swept through the sun line each orbit |
| +Y         | Orbit normal (wing on SADA)        | Wing tracks the sun when SADA enabled; body panel dark at EOSAT-1's negative beta |
| -Y         | Anti orbit-normal (wing on SADA)   | Wing tracks the sun when SADA enabled; body panel sees continuous sin-beta illumination |
| +Z         | Zenith (orbit plane)               | Sunlit around orbit noon             |
| -Z         | Nadir (orbit plane)                | Imager aperture + radiator, no cells |

The per-panel power output is computed as:

```
P_panel = A_panel * K * max(0, cos(angle_to_sun)) * degradation_factor
```

where `K` is the effective plane-of-array constant including the full loss
stack (inherent degradation/packing 0.85, temperature at 65 C, MPPT 0.97,
harness 0.95, and aging), and `degradation_factor` accounts for panel damage.
Two distinct SADA fault cases, both real and both diagnosable:

* **Drive powered OFF** (S2 device 0x0101). The wings stop contributing, but
  the five BODY-mounted panels are bonded to the structure and wired straight
  to the MPPT — they need no drive and keep producing (~15-18 W sunlit).
  Generation collapsing to *exactly zero* would mean a total array loss, not a
  drive fault; the residual body generation is what tells the two apart.
* **Drive STUCK** (mechanism seizure, or drive tracking disabled). The
  shaft freezes where it is, so `solar_array_drive_angle`
  (0x0133) goes flat while the Sun walks away from the frozen normal. The
  wings revert to the fixed-wing |sin(orbit phase)| duty — roughly a 36 %
  orbit-average generation loss, with a characteristic once-per-orbit ripple
  on the per-wing currents 0x0146 / 0x0147.

The drive is rate-limited to `sada_max_rate_deg_s` (1.0 deg/s). Sun tracking
needs one revolution per orbit = 0.064 deg/s, so there is ~15x margin in
nominal ops; a commanded reposition of 90 deg takes ~90 s and is visible as a
ramp on 0x0133.

### 2.1.1 Deployable Solar Wings {#211-deployable-solar-wings}

The spacecraft carries two deployable solar wings, one on each of the +Y and -Y faces.
Each wing adds 0.12 m2 of solar collection area and is held in the stowed position by a
burn wire restraint mechanism. Deployment is commanded via S8 function management:

| Parameter            | Value                      |
|----------------------|----------------------------|
| Wing location        | +Y face and -Y face (shared SADA shaft) |
| Area per wing        | 0.12 m2 of cells (0.143 m2 geometric, ~84 % packing) |
| Deploy mechanism     | Burn wire (resistive heating) |
| Deploy time          | ~30 seconds per wing       |
| Deploy command       | EPS_DEPLOY_WING (func_id 81) |
| Status query         | EPS_WING_STATUS (func_id 82) |
| Status telemetry     | wing_status (0x0144) — bitmask: bit 0 = +Y, bit 1 = -Y |
| Deploy timer TM      | wing_deploy_timer (0x0145) — countdown in seconds |
| Deploy events        | 0x0112 (+Y deployed), 0x0113 (-Y deployed) |

**Deployment procedure:**

1. Verify spacecraft attitude is stable (body rates < 0.5 deg/s).
2. Verify battery SoC > 50% (deployment consumes ~2 A for 30 s per wing).
3. Send `EPS_DEPLOY_WING` with `wing=0` (+Y), `wing=1` (-Y), or `wing=2` (both).
4. Monitor `wing_deploy_timer` (0x0145) counting down from 30 s.
5. Confirm deployment via `wing_status` (0x0144) bitmask and event generation.
6. Verify increased power generation on the corresponding +Y / -Y panel currents.

**Constraints:**
- Wings should be deployed after antenna deployment and initial detumble.
- Deploy one wing at a time when possible to manage attitude disturbance.
- If a wing fails to deploy, a retry can be commanded after 60 s cooldown.

### 2.2 Battery {#22-battery}

| Parameter            | Value                      |
|----------------------|----------------------------|
| Chemistry            | Lithium-Ion (Li-Ion)       |
| Nominal Voltage      | 28.8 V (BPX datasheet = midpoint of the model OCV); range 24.0–33.6 V |
| Capacity             | 100 Wh (3.5 Ah, 8S1P)      |
| Reference part       | GomSpace NanoPower BPX, 8S-1P: 100 Wh, 3.5 Ah, 28.8 V nominal, 24.0–33.6 V, ~500 g, 18650 cells |
| Coulombic efficiency | 0.94 (charge acceptance)   |
| Depth of Discharge   | Max 35% (nominal ops)      |
| Charge Method        | CC/CV taper above 90 % SoC, thermal cutoff |

### 2.3 Power Distribution Module (PDM) {#23-power-distribution-module-pdm}

The EPS uses a cold-redundant Power Distribution Module (PDM) carrying **nine** power
lines: two unswitchable and seven switchable. The line set, its ordering and its
power-up defaults are fixed by the PDM harness and recorded in the mission
configuration (`subsystems/eps.yaml`, `power_lines:`). The `line_index` argument of
`EPS_POWER_ON` / `EPS_POWER_OFF` (S8 func 19 / 20) is the index in this table.

| Idx | Line name      | Load                                   | Switchable | Power-up default | Status param | Current param | OC trip |
|-----|----------------|----------------------------------------|------------|------------------|--------------|---------------|---------|
| 0   | `obc`          | OBC computer                           | No         | ON               | `eps.pl_obc` 0x0110 | `eps.line_current_0` 0x0118 | 2.0 A |
| 1   | `ttc_rx`       | TT&C receiver (incl. UHF beacon Rx)    | No         | ON               | `eps.pl_ttc_rx` 0x0111 | `eps.line_current_1` 0x0119 | 0.3 A |
| 2   | `ttc_tx`       | TT&C transmitter + PA                  | Yes        | OFF              | `eps.pl_ttc_tx` 0x0112 | `eps.line_current_2` 0x011A | 1.0 A |
| 3   | `payload`      | Payload imager                         | Yes        | OFF              | `eps.pl_payload` 0x0113 | `eps.line_current_3` 0x011B | 2.5 A |
| 4   | `fpa_cooler`   | FPA cooler                             | Yes        | OFF              | `eps.pl_fpa_cooler` 0x0114 | `eps.line_current_4` 0x011C | 1.0 A |
| 5   | `htr_bat`      | Battery heater                         | Yes        | OFF              | `eps.pl_htr_bat` 0x0115 | `eps.line_current_5` 0x011D | 0.5 A |
| 6   | `htr_obc`      | OBC heater                             | Yes        | OFF              | `eps.pl_htr_obc` 0x0116 | `eps.line_current_6` 0x011E | 0.3 A |
| 7   | `aocs_wheels`  | Reaction wheels                        | Yes        | OFF              | `eps.pl_aocs_wheels` 0x0117 | `eps.line_current_7` 0x011F | 0.8 A |
| 8   | `prop`         | Propulsion (iodine thruster PPU + reservoir heater) | Yes    | OFF              | `eps.pl_prop` 0x014A | `eps.line_current_8` 0x014B | 4.0 A |

#### Unswitchable Lines {#unswitchable-lines}

Lines 0 (`obc`) and 1 (`ttc_rx`) are permanently powered after separation and cannot be
commanded off. These ensure that onboard processing is always available and the
spacecraft is always commandable. After separation switch activation they power on
automatically as part of the POWER_STABILIZE phase, guaranteeing that the OBC and
receiver are operational before any ground contact. Their aggregate status is also
published as the bitmask `eps.pdm_unsw_status` (0x012A).

#### Switchable Lines {#switchable-lines}

Lines 2-8 can be individually commanded on/off with `EPS_POWER_ON(line_index=N)` /
`EPS_POWER_OFF(line_index=N)`. Over-current protection is implemented per outlet at the
trip currents above (150 % of nominal at 28 V, 50 ms trip); a trip sets the
corresponding bit of `eps.oc_trip_flags` (0x010D) and drops the line until reset.

**Every switchable line defaults OFF at power-up.** There is no line that comes up hot
by itself — LEOP-007 (Sequential Power-On) is what energises them, in dependency order.
The one exception in practice is `ttc_tx`, which the platform's auto-TX hold-down turns
on autonomously for 300 s (5 min, on-board parameter `ttc.auto_tx_hold_s`) on any accepted telecommand (see §2.4).

Note there are **no** separate "AOCS sensors" and "AOCS actuators" lines, and no
redundant-OBC or redundant-transponder lines: the whole AOCS suite is on `aocs_wheels`
(line 7), and OBC/transponder redundancy is internal to those units rather than a PDM
line of its own.

#### Load Shed Order {#load-shed-order}

Under-voltage load shedding walks `LOAD_SHED_ORDER` from the front, lowest priority
first: `payload` → `fpa_cooler` → `ttc_tx` → `aocs_wheels` → `prop`. Propulsion is
deliberately LAST — losing the line mid-burn triggers the on-board burn abort (reason 4).
`eps.load_shed_stage` (0x0134) reports how far down the list the EPS has gone.

Shedding can also be COMMANDED with `EPS_EMERGENCY_LOAD_SHED` (S8 func 25,
stage 0-3): stage N immediately sheds the first N lines of the order (stage 1
= payload, 2 = + FPA cooler, 3 = + TTC TX — stage 3 silences your own
downlink, deliberately). 2026-08c item 8 semantics: shedding is **monotonic**
— a shed command only ever turns lines OFF (it used to re-energise every line
beyond the commanded stage), stage 0 clears the commanded latch without
re-powering anything, and restoration is the operator's job line by line
(`EPS_POWER_ON`). The commanded stage is latched into 0x0134 and events
`LOAD_SHED_STAGE_1..3` (0x0106-0x0108) fire once per stage crossed.

#### Cold-Redundant PDM Path {#cold-redundant-pdm-path}

A redundant PDM path (PDM-B) provides an alternate power distribution path. PDM-B is
normally unpowered (cold standby) and can be activated by ground command if PDM-A develops
a fault. Both PDM paths share the same unswitchable/switchable line topology.

### 2.4 Dedicated PDM Command Channel {#24-dedicated-pdm-command-channel}

The transponder receiver is powered through a dedicated PDM command channel that is
independent of the main switchable line for the transmitter and power amplifier. This
design ensures that the spacecraft remains commandable even when the transmitter is off
(e.g., during the 30-minute separation timer). The dedicated command channel powers only
the receiver chain; the transmitter and power amplifier are on a separate switchable line
with a 300 s (5 min) auto-off hold after the last accepted telecommand to conserve power.

### 2.5 Separation Timer Circuit {#25-separation-timer-circuit}

The EPS includes a hardware separation timer circuit that enforces the 30-minute no-transmit
period after launcher separation:

1. Separation switches open upon release from the launcher.
2. The timer circuit inhibits all switchable PDM lines for 30 minutes.
3. Only unswitchable lines (OBC + RX) are active during this period.
4. After timer expiry, the OBC commands burn wire antenna deployment.
5. The transmitter switchable line is then enabled for beacon transmissions.

## 3. Power Modes {#3-power-modes}

| Mode       | Loads Powered                                  | Typical Consumption |
|------------|------------------------------------------------|---------------------|
| NOMINAL    | All subsystems, payload standby                | ~29 W orbit-average |
| NOMINAL+IMAGING | As above plus imager and FPA cooler on duty | ~33 W orbit-average |
| SAFE       | OBC, TTC, TCS heaters, AOCS (COARSE_SUN)       | ~20 W               |
| EMERGENCY  | OBC, TTC essential only                        | ~11 W               |
| ECLIPSE    | Battery-only supply, non-essential loads shed  | ~25 W               |

### 3.1 Power Budget Breakdown (Nominal Subsystem Consumption) {#31-power-budget-breakdown-nominal-subsystem-consumption}

Every wattage below is the value `subsystems/eps.yaml` bills and is derived
from a named flight part — see `docs/plan_2026-08b/POWER_SIZING.md` for the
research, citations and the "part class -> flight heritage -> value adopted"
table. Ruling R1: *"a CubeSat would generally not have a 20 W transmitter and
would struggle to generate 114 W peak"* — correct on both counts, and this
table is what was wrong, not the model.

| Subsystem          | Typical Power | Notes                             |
|--------------------|---------------|-----------------------------------|
| OBC (primary)      | 6 W           | OBC 3 W + PDU/EPS housekeeping 3 W |
| TTC receiver (RX)  | 1.5 W         | Always on (unswitchable). Endurosat S-band idle/Rx 1.2 W + ~0.3 W UHF beacon Rx |
| TTC transmitter+PA | 5 W LOW / 11 W HIGH tier | On during contacts only. 2 W RF (33 dBm) at the HIGH tier — Endurosat S-band transceiver, 11 W DC at 33 dBm, 1.2 W idle |
| AOCS suite         | 12 W line rating; 4 / 9 / 15 W billed by mode (COARSE / NOMINAL / FINE) | Billed from the AOCS model's live draw at 0x02C8, not the line rating |
| Payload (imaging)  | 5.5 W         | Simera Sense TriScape100 imaging mode, 1100 mA at 5 V |
| Payload (standby)  | 2.4 W         | TriScape100 idle/readout, 470 mA at 5 V |
| FPA cooler         | 15 W          | Miniature Stirling-class cryocooler (Phase 4 reclassification), own power line. Authority is a *fraction of Carnot* (`fpa_cooler_carnot_fraction` = 0.23), so the achievable lift degrades as dT grows — the 15 W is the input power, not a fixed heat lift |
| Battery heater     | 8 W           | Thermostat ON +5 C / OFF +10 C    |
| OBC heater         | 4 W           | Manual control                    |
| Propulsion         | 2 W PPU, 35 W ignition, 60 W firing, + 20 W reservoir heater | Line OFF outside manoeuvre arcs |

**Standby must be below imaging.** Until 2026-08b this table and eps.yaml
disagreed with each other and with physics: standby was billed at 6 W against
5 W for imaging, i.e. the imager drew *less* while imaging. Both ends are now
a TriScape100 datasheet figure, and
`tests/test_content/test_eps_config_manual_consistency.py` asserts the
ordering as well as the values.

### 3.2 Orbit-Average Budget (worst beta, EOL) {#32-orbit-average-budget-worst-beta-eol}

Produced by `tools/power_budget.py`, which ticks the production EPS and TCS
models over the real propagated orbit — not a spreadsheet.

| Profile | Generation | Load | Margin | Ratio |
|---------|-----------|------|--------|-------|
| quiescent        | 45.1 W | 19.7 W | +25.4 W | 2.29 |
| nominal          | 45.1 W | 22.7 W | +22.4 W | 1.98 |
| nominal + imaging| 45.1 W | 26.4 W | +18.7 W | 1.71 |
| imaging all orbit| 45.1 W | 46.6 W | -1.4 W | 0.97 |
| manoeuvre        | 45.1 W | 25.8 W | +19.4 W | 1.75 |

(Re-run 2026-11-03 with the thermal network and the FPA cooler off in
STANDBY: `nominal` is payload STANDBY without the cooler, which is now what
the spacecraft does.)

The acceptance criterion — orbit-average generation exceeds orbit-average load
with ALL nominal systems on, including ADCS — closes at 1.98x in NOMINAL nadir
pointing at the worst-generation beta angle of the year (−31.2 deg) at 3-year EOL.
Over the year beta stays between −20.8 and −31.2 deg (eclipse fraction 0.351–0.372,
33.2–35.2 min per orbit). With the drive tracking, generation follows cos(beta), so the
largest |beta| is the worst generation case even though its eclipse is the shortest; at
the longest-eclipse beta (−20.8 deg) EOL generation is 47.0 W and nominal closes at
2.05x.

**Imaging is duty-cycled, not continuous.** The budget above assumes three
90-second captures per orbit with the FPA cooler running for ~20 minutes
around them. Holding FINE pointing and the cooler for a whole orbit
(the `worst` profile) is power-NEGATIVE by design: it is the exercise, not a
sizing failure.

**Continuous imaging drains the battery.** The imaging configuration
(payload IMAGING 5.5 W, FPA cooler 15 W, AOCS FINE 15 W instead of 9 W) adds
about 23.8 W to the 22.7 W nominal load. Held for a whole orbit at the worst
beta it needs 46.6 W against 45.1 W generated: -1.4 W orbit-average, about
2.3 Wh (2.3 % of the 100 Wh battery) lost every orbit, so the spacecraft
sheds its loads within a day or so. The sustainable imaging duty cycle is the
share of an orbit that still closes the budget:

| Case | Break-even (margin 0) | With the 10 % design margin |
|------|-----------------------|-----------------------------|
| worst beta −31.2 deg (EOL) | 94 % of the orbit | 77 % (73 min of 95) |
| longest eclipse, beta −20.8 deg (EOL) | 100 % | 84 % |

The mission planner warns when the imaging activities planned in one orbit
exceed 77 % of it (`activity_types.yaml` `imaging_pass.power_constraints`).
The thermal limit binds first: 30 minutes of imaging per orbit (32 %), and
continuous imaging in the hot case loses FPA regulation
(`03_tcs.md`, `06_payload.md` §8).

During eclipse transitions, the PCDU autonomously switches from solar array to battery
supply. The `eclipse_flag` telemetry parameter (0x0108) indicates the current illumination
state.

## 4. Telemetry Parameters {#4-telemetry-parameters}

| Param ID | Name            | Unit   | Description                          |
|----------|-----------------|--------|--------------------------------------|
| 0x0100   | bat_voltage     | V      | Battery terminal voltage             |
| 0x0101   | bat_soc         | %      | Battery state of charge              |
| 0x0102   | bat_temp        | deg C  | Battery pack temperature             |
| 0x0103   | sa_a_current    | A      | Solar array wing A current           |
| 0x0104   | sa_b_current    | A      | Solar array wing B current           |
| 0x0105   | bus_voltage     | V      | Main bus voltage (regulated)         |
| 0x0106   | power_cons      | W      | Total power consumption              |
| 0x0107   | power_gen       | W      | Total power generation               |
| 0x0108   | eclipse_flag    | bool   | Eclipse state (1 = in eclipse)       |
| 0x0109   | bat_current     | A      | Battery charge/discharge current     |
| 0x010A   | bat_capacity    | Ah     | Remaining battery capacity           |
| 0x0144   | wing_status     | bitmask| Solar wing deployment status (bit0=+Y, bit1=-Y) |
| 0x0145   | wing_deploy_timer| s     | Wing deployment countdown timer      |
| 0x014C   | sa_a_yield_pct  | %      | String A yield vs a healthy string (FDIR, on demand) |
| 0x014D   | sa_b_yield_pct  | %      | String B yield vs a healthy string (FDIR, on demand) |
| 0x014E   | sa_string_lit   | bitmask| Strings lit enough to judge (bit0=A, bit1=B); validity of the yield monitors |

## 5. Limit Definitions {#5-limit-definitions}

| Parameter     | Yellow Low | Yellow High | Red Low | Red High |
|---------------|------------|-------------|---------|----------|
| bat_soc (%)   | 25         | 100         | 15      | 100      |
| bat_voltage (V)| 25.9      | 33.8        | 24.6    | 34.3     |
| bat_temp (C)  | 2          | 40          | 0       | 45       |
| bus_voltage (V)| 28.4      | 34.0        | 27.7    | 34.6     |

Values from the MCS limit table. The bus-voltage low limits are the named bus-protection
levels: yellow = the under-voltage level, 28.4 V (under-voltage flag, on-board load
shed), red = the EPS safe level, 27.7 V (FDIR EPS safe mode). The high
limits sit above the 33.4 V bus cap so noise at full charge cannot alarm; the SoC
high limits are 100 % because a full battery is normal.

### 5.1 Limit Response {#51-limit-response}

- **Yellow violation**: Operator warning; investigate trend.
- **Red violation (bat_soc < 15%)**: FDIR triggers autonomous load shedding and potential
  safe mode transition (see `08_fdir.md`).
- **Red violation (bat_temp)**: Heater control adjustment; if temperature exceeds 45 deg C,
  battery charging is inhibited.

## 6. Relevant Commands {#6-relevant-commands}

| Command           | Service  | Description                           |
|-------------------|----------|---------------------------------------|
| HEATER_CONTROL    | S8,S1    | Control battery heater circuit        |
| OBC_SET_MODE      | S8,S1    | Transition to SAFE (triggers load shed)|
| HK_REQUEST        | S3,S27   | Request EPS housekeeping (SID=1)      |
| GET_PARAM         | S20,S1   | Read individual EPS parameter         |
| SET_PARAM         | S20,S3   | Modify EPS configuration parameter    |
| EPS_DEPLOY_WING   | S8,S1    | Deploy solar wing (func_id 81)        |
| EPS_WING_STATUS   | S8,S1    | Query wing deployment status (func_id 82) |

### 6.1 Battery Heater Control {#61-battery-heater-control}

The battery heater is controlled via the `HEATER_CONTROL` command with `circuit=battery`
and `on=true/false`. The heater maintains battery temperature above 2 deg C during eclipse.
Autonomous heater control is implemented in the TCS FDIR logic and will activate the heater
if `bat_temp` falls below 5 deg C.

## 7. Operational Notes {#7-operational-notes}

1. During LEOP, body-mounted solar array operation is confirmed by monitoring `sa_a_current`
   and `sa_b_current`. Deployable wing deployment is confirmed by monitoring `wing_status`
   (0x0144) and the corresponding panel currents. A current increase on the +Y / -Y panel
   after wing deployment indicates successful extension.
2. Battery reconditioning is not required for Li-Ion cells. The battery management system
   autonomously balances cells.
3. The `power_gen` vs. `power_cons` balance should be monitored each orbit. A sustained
   negative power margin indicates a configuration issue or degraded solar array performance.
4. The PCDU telemetry is sampled at 1 Hz and included in the EPS housekeeping packet
   (SID=1).

## 8. Failure Modes {#8-failure-modes}

| Failure                  | Detection                      | Autonomous Response              |
|--------------------------|--------------------------------|----------------------------------|
| Solar panel loss (single)| Panel current = 0 for >60s     | Load shedding if power margin negative |
| Solar panel degradation  | Reduced panel current vs. model| Operator warning; adjust power budget |
| Multiple panel loss      | Total power_gen < power_cons   | Progressive load shed, safe mode |
| Battery over-temperature | bat_temp > 45 C                | Inhibit charge, alert            |
| Bus under-voltage        | bus_voltage < 28.4 V           | Load shed (payload first); < 27.7 V EPS safe mode |
| PDM outlet trip          | Individual current monitoring  | Auto-retry once, then isolate    |
| PDM-A failure            | Multiple outlet trips          | Ground commands switch to PDM-B  |

### 8.1 Per-Panel Degradation and Loss {#81-per-panel-degradation-and-loss}

EOSAT-1 uses five body-mounted panels plus two deployable wings on the +/-Y faces. The loss
of a single panel or wing reduces total power generation depending on which element is
affected and the current attitude. The impact depends on which face is lost:

| Lost Element       | Impact                                                       |
|--------------------|--------------------------------------------------------------|
| +Y or -Y wing      | High impact: major generation area (sun-tracking on the SADA) |
| +Y or -Y body panel| Moderate-high impact: primary generation faces               |
| +Z (zenith)        | Moderate impact: significant solar exposure face             |
| +X or -X           | Low-moderate impact: secondary generation faces              |

The -Z (nadir) face carries no cells (imager aperture and radiator), so there is no -Z panel to lose.

Operators should monitor per-panel current telemetry and compare against the solar model
prediction for the current attitude. A sustained discrepancy exceeding 20% indicates panel
degradation requiring power budget re-assessment.

### 8.2 Progressive Load Shed Thresholds {#82-progressive-load-shed-thresholds}

When battery state of charge declines, the on-board FDIR sheds load in three stages
(on-board table `eps.load_shed.soc_stage_thresholds_pct`):

| SoC Threshold | Action                                              |
|---------------|-----------------------------------------------------|
| < 30%         | Stage 1: payload to STANDBY, FPA cooler off, heater duty halved |
| < 20%         | Stage 2: payload line off, AOCS to COARSE_SUN       |
| < 10%         | Stage 3 (survival): propulsion off, TX power minimal |

A separate bus-voltage shed opens lines from 28.4 V down (see `08_fdir.md` §8).

See `08_fdir.md` for the complete FDIR response matrix.

---

*End of Document — EOSAT1-UM-EPS-002*
