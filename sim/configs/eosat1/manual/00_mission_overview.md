# EOSAT-1 Mission Overview {#eosat-1-mission-overview}

**Document ID:** EOSAT1-UM-MIS-001
**Issue:** 2.0
**Date:** 2026-03-13
**Classification:** UNCLASSIFIED — Mission Operations

---

## 1. Purpose {#1-purpose}

This document provides a top-level overview of the EOSAT-1 (Earth Observation Satellite 1) mission,
including mission objectives, spacecraft configuration, orbit parameters, ground segment, and
mission phases. It serves as the entry point into the EOSAT-1 spacecraft user manual suite.

## 2. Mission Objectives {#2-mission-objectives}

EOSAT-1 is a 6U multispectral imaging cubesat in low-Earth orbit designed for ocean current
monitoring and coastal zone observation. Primary mission objectives are:

- Monitor ocean currents through systematic multispectral imaging of sea surface colour
  signatures, exploiting ocean colour bands (blue 443 nm, green 560 nm, red 665 nm, NIR 865 nm).
- Acquire medium-resolution multispectral imagery of coastal zones and ocean regions with a
  revisit time of approximately 5 days.
- Demonstrate autonomous onboard data handling and scene-dependent image compression.
- Support ground-based mission planning, pass-based scheduling, and data retrieval exercises.
- Provide imaging data for ocean current velocity estimation, upwelling detection, and
  chlorophyll concentration mapping.

## 3. Orbit Parameters {#3-orbit-parameters}

| Parameter              | Value                        |
|------------------------|------------------------------|
| Orbit Type             | Sun-Synchronous (SSO)        |
| Altitude               | ~513 km mean (503–530 km)    |
| Inclination            | 97.39 deg                    |
| LTAN                   | ~10:00 (mid-morning ascending node) |
| Orbital Period         | ~94.5 min                    |
| Eclipse Duration       | ~33–35 min, every orbit (beta −20.8 to −31.2 deg) |
| Repeat Cycle           | ~5 days                      |
| Ground Track Velocity  | ~7.06 km/s                   |

The ~513 km mean altitude keeps a ground sampling distance in the tens of metres,
while maintaining a sun-synchronous orbit at 97.39 deg inclination, the exact sun-synchronous
value for the TLE mean motion of 15.24 rev/day. The ~10:00 LTAN puts the daylit ascending pass in mid-morning, so ocean
targets are imaged under consistent illumination on every revisit. This is not a dawn-dusk
orbit: the beta angle stays between about −21 and −31 deg, the spacecraft is eclipsed on every
orbit, and the battery goes through one charge-discharge cycle per orbit (about 15 a day).

## 4. Spacecraft Bus Overview {#4-spacecraft-bus-overview}

EOSAT-1 is a 6U cubesat with three-axis stabilised platform and the following primary subsystems:

| Subsystem                          | Abbreviation | Description                                      |
|------------------------------------|--------------|--------------------------------------------------|
| Electrical Power Subsystem         | EPS          | Unregulated battery bus, 28.8 V nominal (24.0–33.4 V), 5 body-mounted GaAs panels + 2 deployable wings, Li-Ion battery, cold-redundant PDM |
| Attitude and Orbit Control System  | AOCS         | 4 reaction wheels, 1 magnetometer (single string), 2 star cameras, 6 CSS heads, gyros |
| On-Board Data Handling             | OBDH         | Cold-redundant OBC (A/B), dual CAN bus, mass memory, TC/TM processing |
| Thermal Control Subsystem          | TCS          | Passive MLI/radiators, battery heaters (active), orientation-based passive thermal |
| Telemetry, Tracking and Command    | TTC          | Cold-redundant S-band transponder, UHF beacon transmitter, dedicated PDM command channel, burn wire antenna |
| Payload                            | PLD          | Multispectral imager (4 ocean colour bands), nadir-mounted |

### 4.1 Spacecraft Coordinate Frame {#41-spacecraft-coordinate-frame}

The spacecraft body frame is defined as:

- **+X**: Along-track (velocity vector in nominal nadir pointing)
- **+Y**: Cross-track, along the orbit normal (completes the right-handed set; solar array drive axis)
- **+Z**: Zenith (away from Earth in nominal attitude); both star cameras (ST2 canted 45 deg towards +Y) and the GPS antenna mounted here
- **-Z**: Nadir (towards Earth in nominal attitude); imager boresight and radiator mounted here

Each of the six body faces (+X, -X, +Y, -Y, +Z, -Z) carries a coarse sun sensor head; five of
them (all but -Z, which carries the imager aperture and the radiator) carry a body-mounted solar panel. Deployable solar wings on the +Y and -Y faces
(0.120 m2 of cells each) extend the total solar collection area from 0.198 m2 (stowed) to
0.438 m2 (deployed).

### 4.2 Mass and Power Budget {#42-mass-and-power-budget}

| Parameter        | Value          |
|------------------|----------------|
| Dry Mass         | ~12 kg (6U)   |
| Peak Power Gen.  | ~89 W (sunlit, wings deployed and sun-tracking, BOL) |
| Avg. Power Cons. | ~22.9 W (NOMINAL, orbit-average) |
| Battery Capacity | 100 Wh, 3.5 Ah (GomSpace BPX 8S1P), 24.0–33.6 V, 28.8 V nominal |
| OBC Power        | 6 W            |

### 4.3 Redundancy Architecture {#43-redundancy-architecture}

EOSAT-1 employs cold redundancy for critical subsystems:

| Component       | Redundancy    | Switchover                                    |
|-----------------|---------------|-----------------------------------------------|
| OBC             | A/B (cold)    | Ground command or FDIR after 3 watchdog resets|
| Transponder     | Primary/Redundant (cold) | Ground command or FDIR after link loss |
| PDM             | A/B path (cold) | Ground command                              |
| Magnetometer    | None (single unit) | Loss ends B-dot detumble and magnetic desaturation |
| Star Camera     | ST1/ST2 (both on +Z) | Automatic selection based on FOV availability |

## 5. Ground Segment {#5-ground-segment}

### 5.1 Ground Stations {#51-ground-stations}

| Station    | Location                    | Min Elevation | Primary Role       |
|------------|-----------------------------|---------------|--------------------|
| Iqaluit    | 63.747 N, 68.518 W          | 5 deg         | TT&C + Data Dump   |
| Troll      | 72.012 S, 2.535 E           | 5 deg         | TT&C + Data Dump   |
| Svalbard   | 78.230 N, 15.398 E          | 5 deg         | TT&C + Data Dump   |
| Inuvik     | 68.320 N, 133.550 W         | 5 deg         | TT&C + Data Dump   |
| O'Higgins  | 63.321 S, 57.901 W          | 5 deg         | TT&C + Data Dump   |

EOSAT-1 uses a five-station ground segment providing polar coverage in both hemispheres
(canonical list in `orbit.yaml`):

- **Northern hemisphere:** Svalbard (KSAT SvalSat, Norway, 78.230 deg N), Inuvik (Northwest
  Territories, Canada, 68.320 deg N) and Iqaluit (Nunavut, Canada, 63.747 deg N). Svalbard sees
  the most passes and the highest elevations and is the planner's first-priority downlink.
- **Southern hemisphere:** Troll (Queen Maud Land, Antarctica, 72.012 deg S) and O'Higgins
  (Antarctic Peninsula, 63.321 deg S), which cover the southern passes.

All ground stations communicate in S-band (2025 MHz uplink / 2200 MHz downlink). At the
~513 km altitude and the 5 deg mask a contact lasts at most about 10 minutes and about
7–8 minutes on average, depending on pass geometry and maximum elevation angle. The
five-station network provides about 51 contacts per day (Svalbard ~13, Troll ~11, Inuvik ~10.5,
Iqaluit ~9, O'Higgins ~8) with a median gap of about 33 minutes and a maximum gap of about
80 minutes between contacts (48 h measurement, `tools/pass_gap_analysis.py`).

### 5.2 Mission Control System {#52-mission-control-system}

The Mission Control System (MCS) provides:

- Real-time telemetry monitoring and limit checking via 7 operator positions.
- Telecommand generation, validation, and uplink with PUS command builder.
- Flight dynamics support (orbit determination via onboard GPS).
- Pass-based mission planning and payload scheduling with power/data budget tracking.
- Alarm journal with S5 event and S12 monitoring violation tracking.
- Stored TM playback and orbit-level trending.
- GO/NO-GO coordination workflow for critical operations.
- Contact window timeline with per-station visibility display.

### 5.3 Operator Positions {#53-operator-positions}

The MCS supports 7 operator positions (`configs/eosat1/mcs/positions.yaml`) with role-based access control:

| Position          | Abbreviation | Responsibility                              |
|-------------------|--------------|---------------------------------------------|
| Flight Director   | FD           | Overall mission authority, GO/NO-GO polls   |
| Power & Thermal   | EPS/TCS      | EPS and TCS monitoring and commanding       |
| Flight Dynamics   | FDYN         | Attitude determination and control, orbit   |
| TT&C              | TTC          | Communications link management               |
| Payload Operations | PLD         | Imaging operations and data management       |
| FDIR / Systems    | FDIR         | OBC health, on-board monitoring, data handling, software |
| Propulsion        | PROP         | Propulsion system and manoeuvres             |

## 6. Mission Phases {#6-mission-phases}

| Phase                | Duration       | Description                                          |
|----------------------|----------------|------------------------------------------------------|
| Separation           | T+0 to T+30min| Separation from launcher, 30-min timer, unswitchable line power-on |
| LEOP                 | 0–3 days       | Launch and Early Orbit Phase: first contact, bootloader ops, detumble |
| Commissioning        | 3–30 days      | Subsystem checkout, ADCS calibration, payload activation |
| Nominal Operations   | 30 days–EOM    | Routine ocean imaging, data downlink, orbit monitoring |
| Extended Operations  | EOM+           | Reduced operations if mission is extended            |
| Decommissioning      | Final phase    | Perigee-lowering burn to 390 km (34.3 m/s, NOM-014), then passivation; re-entry within 5 years |

### 6.0 The On-Board Mission Phase — and What It Gates {#60-the-on-board-mission-phase--and-what-it-gates}

The spacecraft carries the mission phase as live state, in `eps.spacecraft_phase`
(0x0129):

| Value | Name | Meaning |
|---|---|---|
| 0 | PRE_SEPARATION   | Everything OFF, no subsystem ticks |
| 1 | SEPARATION_TIMER | 30-minute regulatory hold running, everything still OFF |
| 2 | INITIAL_POWER_ON | Timer expired, unswitchable lines (OBC + RX) enabled |
| 3 | BOOTLOADER_OPS   | OBC running the bootloader, beacon HK only |
| 4 | LEOP             | Application software booted, sequential checkout |
| 5 | COMMISSIONING    | All subsystems being checked out |
| 6 | NOMINAL          | Declared operational |

The phase is **not a label**. It is an interlock on six mechanisms, and an
operator who does not advance it will find the spacecraft quietly refusing to
work:

1. **Subsystem ticking** — nothing runs at phases 0–1.
2. **Telecommand acceptance** — at phase ≤ 3 the OBC is in the bootloader and
   only the bootloader command subset is accepted (S17.1, S9.128, S3 beacon HK,
   S20.1/3, and S8.1 funcs 19/20, 52–57, 61, 66/67, 69, 120). Everything else
   is refused at acceptance with failure code 0x0006. S9.128 (`SET_TIME`) passes
   this gate but fails at execution until `OBC_BOOT_APP` has run.
3. **The derived spacecraft mode** — `sc_mode`, and its telemetered copy
   `sat.mode` (0x0001), is forced to SAFE at any phase below 6 regardless of
   spacecraft health. The console header cannot read NOMINAL until NOMINAL has
   been declared.
4. **Advanced FDIR arming** — the fault-propagation and recovery model is
   disarmed below phase 6, because during LEOP the reaction wheels are
   legitimately unpowered and the cascade rules would declare a double wheel
   failure on the first tick.
5. **Phase-gated legacy FDIR rules** — the two rules in
   `subsystems/fdir.yaml` that carry a `min_phase` (`aocs.wheels_enabled` and
   `aocs.att_error`) arm only at phase 6. The rest, all hardware protection,
   stay armed in every phase.
6. **The propulsion interlock** — `subsystems/prop.yaml` declares
   `min_phase: 6`, so **no burn can be armed** until NOMINAL is declared.

The state machine advances **1 → 2 → 3 → 4 by itself** (separation timer, OBC
power-up, application boot) and reverts to 3 on an OBC reboot. It never sets 5
or 6: **COMMISSIONING and NOMINAL are ground declarations**, made with the
telecommand `SYS_SET_MISSION_PHASE` (S8.1, func_id 120, criticality
`critical`):

```
SYS_SET_MISSION_PHASE(phase = 3..6, flags)
    flags bit 0 = FORCE (permit a backwards transition)
```

* Phase 5 is declared at the end of **LEOP-007** (Sequential Power-On), Step 8.
* Phase 6 is declared at the end of **COM-013** (ADCS Full Commissioning),
  Step 14, after the pre-transition checklist in `09_leop.md` §9.1.

Guards, each with its own failure code so the console names the refusal:

| Code | Refusal |
|---|---|
| 0x0C01 | Target phase outside 0–6 |
| 0x0C02 | Phases 0–2 are pre-separation states and are never ground-commandable, forced or not — commanding phase 0 or 1 would stop the ticks that carry the uplink |
| 0x0C03 | Cannot enter an application phase (≥ 4) while the OBC is in the bootloader; send `OBC_BOOT_APP` (func 55) and the state machine advances on its own |
| 0x0C04 | Backwards transition without the FORCE flag |

**Backwards transitions are permitted, but only deliberately.** A real mission
does not casually return from NOMINAL to LEOP, so an unflagged attempt is
rejected with a reason that names the flag; an operator unwinding a premature
declaration re-sends with `flags = 1` and the event log records the transition
as FORCED. Refusing outright would leave a premature declaration with no
remedy.

Every accepted change raises the S5 event `MISSION_PHASE_CHANGED` (0x0055)
carrying the from-phase and the to-phase.

### 6.1 Separation Sequence {#61-separation-sequence}

The separation sequence from the launcher follows a 7-phase state machine:

| Phase             | Duration   | Description                                       |
|-------------------|------------|---------------------------------------------------|
| PRE_SEPARATION    | —          | Awaiting separation signal from launcher          |
| SEP_DETECTED      | Instant    | Separation switches open, timer starts            |
| POWER_STABILIZE   | ~30 s      | EPS initialises, unswitchable lines power OBC+RX  |
| TIMER_WAIT        | ~30 min    | Regulatory hold: no transmissions for 30 minutes  |
| ANTENNA_DEPLOY    | ~60 s      | Burn wire antenna deployment                      |
| BEACON_START      | ~10 s      | Begin beacon transmissions (SID 11, SAFE tier 1 kbps) |
| NOMINAL           | —          | Transition to LEOP operations                     |

During the 30-minute timer wait, only the OBC (via unswitchable PDM line) and receiver
(via dedicated PDM command channel) are powered. No RF transmissions occur.

### 6.2 LEOP Concept {#62-leop-concept}

During LEOP, the OBC initially runs the bootloader (`sw_image` = 0) with a restricted command
set and beacon-only telemetry (SID 11). The LEOP sequence proceeds as follows:

1. **First Contact**: Ground acquires RF signal from beacon packet. Verify spacecraft health
   from beacon HK parameters.
2. **Application Boot**: Ground commands the transition from the bootloader to the application software (`sw_image` 0 → 1).
   Verify successful boot via full housekeeping telemetry.
3. **Detumble**: AOCS operates in DETUMBLE mode using magnetorquers. Monitor body rates
   converging to below 0.5 deg/s.
4. **Sun Acquisition**: AOCS transitions to COARSE_SUN mode (3) using CSS and magnetorquers
   for sun-pointing.
5. **Sequential Power-On**: Enable subsystems one at a time, verifying health at each step.
6. **ADCS Commissioning**: Commission attitude sensors and actuators in sequence (see
   `09_leop.md` for detailed procedure).
7. **Transition to Nominal**: After all GO/NO-GO checkpoints pass, command transition to
   AOCS NOMINAL mode (4) and begin nominal operations.

### 6.3 Nominal Operations Concept {#63-nominal-operations-concept}

In nominal operations the spacecraft maintains nadir-pointing attitude (AOCS mode NOMINAL, 4)
for ocean current monitoring. Imaging targets are planned based on ocean current regions
of interest and scheduled on a pass-by-pass basis accounting for power and data budgets.
The payload is activated approximately 60 seconds before the imaging window and returned
to STANDBY afterwards. Stored image data is downlinked during Iqaluit and Troll ground
station passes.

Typical daily operations include:

- About 20 ground contacts across Iqaluit and Troll stations
- 2-6 imaging opportunities over target ocean regions
- Continuous housekeeping telemetry storage for playback during contacts
- Power and data budget monitoring for next-orbit planning

## 7. Related Documents {#7-related-documents}

| Document                          | Reference              |
|-----------------------------------|------------------------|
| EPS Operations Manual             | `01_eps.md`            |
| AOCS Operations Manual            | `02_aocs.md`           |
| TCS Operations Manual             | `03_tcs.md`            |
| OBDH Operations Manual            | `04_obdh.md`           |
| TTC Operations Manual             | `05_ttc.md`            |
| Payload Operations Manual         | `06_payload.md`        |
| Orbit Operations                  | `07_orbit_ops.md`      |
| FDIR Reference                    | `08_fdir.md`           |
| LEOP Operations Guide             | `09_leop.md`           |
| Command and Telemetry Reference   | `09_command_reference.md` |

---

*End of Document — EOSAT1-UM-MIS-001*
