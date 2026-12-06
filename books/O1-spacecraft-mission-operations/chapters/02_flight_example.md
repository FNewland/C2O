# Chapter 2 — The Flight Example: EOSAT-1 and Its Ground Segment

> **Recommended background.** ECSS-E-ST-70C (Ground systems and operations), Annex E (contents of the space segment user manual); ECSS-E-ST-70-11C Rev.1 (Space segment operability), its requirements on modes and clause 5.7.5 (on-board fault management). This chapter assumes the subsystem design chapters of *Concurrent Spacecraft Design* (power and thermal, attitude control, communications, structures, propulsion and data handling) and its ground-segment chapter; it does not repeat how a subsystem is sized, only how it is flown. Chapter 1 explains why this book flies EOSAT-1. Every number in this chapter comes from the EOSAT-1 simulator configuration recorded in the book's number log, or is computed from it.

Before a controller can fly a spacecraft, they must know it the way a pilot knows an aircraft: every system they can see, every switch they can throw and every way the machine can turn against them, though not every bolt. This chapter introduces EOSAT-1 in that way. It describes the spacecraft as a whole, then takes each subsystem in turn and answers three questions: what does the operator monitor, what does the operator command, and what goes wrong. It then describes the modes of the spacecraft and the transitions between them, the orbit and the passes it gives, the five ground stations and the rest of the ground segment, and the telemetry rate ladder that decides how much the team can see and download on each pass. By the end, the reader should be able to sit at any EOSAT-1 console and know what the numbers on it mean.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe EOSAT-1's mission, orbit, configuration and redundancy, and locate each unit an operator commands
2. For each subsystem, list the key telemetry an operator monitors, the main commands they send and the failures they must be ready for, with the card that handles each
3. Trace the spacecraft through its mission phases, its spacecraft mode and its subsystem modes, and state which transitions are autonomous and which need a ground command
4. Calculate the eclipse, pass and gap statistics that shape a day of EOSAT-1 operations, and explain how they depend on the station set
5. Select the correct rung of the telemetry rate ladder for a given pass and activity, and explain the gates that govern each rung

---

## 2.1 EOSAT-1 at a glance

EOSAT-1 is a 6U CubeSat that monitors ocean currents and coastal waters along the Canadian coastlines. Its multispectral imager observes the sea surface in four bands chosen for ocean colour: blue at 443 nm, green at 560 nm, red at 665 nm and near-infrared at 865 nm. Ocean currents show up as boundaries in ocean colour, in chlorophyll and in surface temperature; by imaging the same regions every few days, the mission tracks how those boundaries move.

The spacecraft flies in a sun-synchronous orbit at a mean altitude of 513 km, crossing the equator northbound at about 10:00 local solar time. It is a three-axis-stabilised bus with deployable solar wings, a cold-redundant on-board computer, an S-band radio for commanding and telemetry, a separate ultra-high-frequency (UHF) beacon and a small propulsion module for collision avoidance, orbit maintenance and the end-of-life disposal burn. Table 2.1 gathers the facts an operator needs most often.

**Table 2.1** — EOSAT-1 key facts (simulator configuration at the book's baseline).

| Item | Value |
|---|---|
| Form factor and mass | 6U; 12.0 kg dry; 0.378 kg iodine; 12.378 kg at beginning of life |
| Orbit | Sun-synchronous, 513 km mean geodetic altitude, inclination 97.39°, near-circular |
| Period | 94.5 min; 15.24 orbits per day |
| Local time of ascending node | About 10:00 (10:01 at epoch) |
| Eclipse | Every orbit, 33.2–35.2 min, all year |
| Power | 0.438 m² of cells (body panels and two wings on a single-axis drive); 100 Wh lithium-ion battery, 28.8 V nominal; unregulated bus |
| Attitude | Four reaction wheels, three magnetorquers; two star trackers, one magnetometer, three gyros, six coarse Sun sensors, GPS receiver |
| Propulsion | Iodine gridded-ion thruster, 0.80 mN; about 354 m/s ideal velocity change on the full iodine load |
| Data handling | Cold-redundant on-board computer pair; dual data bus; mass memory with packet stores; 20 000 MB image store |
| Radio | Cold-redundant S-band transponder: uplink 2025 MHz at 4 kbit/s; downlink 2200 MHz at 1, 16 or 128 kbit/s. UHF beacon: 437.5 MHz, 1 kbit/s, 1 W |
| Payload | Four-band pushbroom imager with a cryocooled focal plane; about 33 m ground sampling distance and 273 km swath at 513 km |
| Ground segment | Five S-band stations: Svalbard, Inuvik and Iqaluit in the Arctic; Troll and O'Higgins in the Antarctic |
| Operations | Seven console positions; 73 operations procedures |

*[Source: number log (Orbit, Mass and propulsion, Battery and bus, Unit powers, TM rate ladder and link, Positions, Procedures); mission.yaml (payload bands); manual/06_payload.md §2 (ground sampling distance and swath)]*

### 2.1.1 Configuration and axes

The operator's frame of reference is the spacecraft body frame. In the nominal attitude the spacecraft points its −Z face at the Earth (nadir) and its +Z face at the zenith; +X lies along the velocity vector and +Y along the orbit normal, completing a right-handed set.

The units an operator thinks about sit on particular faces, and that placement explains a good deal of operational behaviour.

- The **imager** and its radiator are on the nadir (−Z) face. It is the only face without solar cells.
- Both **star trackers** are on the zenith (+Z) face, so that neither looks at the Earth in nominal pointing. The second is canted 45° towards +Y, the side that stays out of the Sun in this orbit.
- **Body-mounted solar panels** cover the other five faces. The two **deployable wings** are on the +Y and −Y faces, on a shared drive that rotates them about the Y axis to follow the Sun.
- The **S-band antennas** are two hemispherical patches, one on +Z and one on −Z; together they are close to omnidirectional, so the link survives a tumble.
- The **GPS antenna** is on +Z; the magnetometer is at the tip of a short boom; a **coarse Sun sensor** head sits on each of the six faces.

<!-- FIG: Isometric line drawing of the EOSAT-1 6U body with both solar wings deployed, body axes drawn (+X velocity, +Y orbit normal and wing drive axis, +Z zenith, -Z nadir) and labels: imager aperture and radiator (-Z), two star trackers (+Z, ST2 canted 45 deg towards +Y), GPS antenna (+Z), S-band patches (+Z and -Z), UHF beacon whip, magnetometer boom, coarse Sun sensor heads (one per face), solar array drive, propulsion module with thrust axis along +X. Arrows to Earth (nadir) and Sun (on the -Y side, beta -21 to -31 deg). Data source: sim/configs/eosat1/manual/00_mission_overview.md §4.1, manual/02_aocs.md §2.1, subsystems/ttc.yaml sband_antennas, subsystems/prop.yaml thrust_axis. House style. -->

![Figure 2.1](figures/out/fig_b2_02_1_eosat1_axes.png)

**Figure 2.1** — EOSAT-1 in its nominal attitude, with the body axes and the units an operator commands. The Sun stays on the −Y side all year, which is why the +Y face is the cold face and why the second star tracker is canted towards it.

### 2.1.2 Redundancy

EOSAT-1 is cold-redundant where a single failure would end the mission and the unit is affordable to duplicate. The on-board computer, the S-band transponder and the power distribution path each have a spare that is unpowered until the ground (or, for the transponder, the command-loss timer) selects it. The four reaction wheels are arranged so that any three can control all three axes. Two star trackers share the attitude reference.

Three items have no spare, and the operator must know which: the magnetometer, the gyro set and the propulsion module. Losing the magnetometer blinds the detumble law and magnetic momentum dumping, with no switch to fall back on; the only response is to continue in a degraded attitude mode. This kind of knowledge, which units are single points of failure and what their loss means, belongs on the first page of an operator's notes.

*[Source: manual/00_mission_overview.md §4.3; manual/02_aocs.md §2.1.1 and §2.2; number log (reaction wheels)]*

---

## 2.2 How to read the subsystem sections

Each subsystem section answers the same questions in the same order: what it is (just enough design to make sense of the telemetry), what you monitor, what you command, and what goes wrong, with the card that handles each failure. Parameter names such as eps.bat_soc and command names such as EPS_POWER_ON are EOSAT-1's own identifiers, used on the cards and displays. Limits are given as yellow (warn) and red (act) bands; Chapter 6 explains how the ground processes them and Appendix B gives the full reference. Why each subsystem is designed as it is belongs to *Concurrent Spacecraft Design* and, for the radio, *Signals from Orbit*.

---

## 2.3 Power

### 2.3.1 What it is

Five body-mounted panels give 0.198 m² of cells with the wings stowed; the two wings, on a single-axis drive that turns them to follow the Sun, bring the total to 0.438 m². A 100 Wh lithium-ion battery of eight cells in series stores the energy; its open-circuit voltage runs from 24.0 V empty to 33.6 V full, 28.8 V nominal. The bus is unregulated: it follows the battery, capped at 33.4 V. A power distribution module switches the loads through nine lines. The computer and receiver lines are unswitchable, so the spacecraft can always think and listen; the other seven (transmitter, payload, cooler, two heaters, wheels, propulsion) are switched by command and are all off at power-up.

At the worst season and end of life the arrays generate 45.1 W averaged over an orbit and the nominal configuration draws 22.9 W, which leaves a comfortable margin for duty-cycled imaging. Continuous imaging draws 46.1 W and runs the battery down within a day.

*[Source: number log (Battery and bus; Unit powers; Power profiles, worst-beta case); manual/01_eps.md §2.1–§2.3]*

### 2.3.2 What you monitor

The power operator watches four things: the battery, the bus, the balance of generation and load, and the lines.

**Table 2.2** — Key power telemetry and its mission control system limits.

| Parameter | What it tells you | Yellow band | Red band |
|---|---|---|---|
| Battery state of charge (eps.bat_soc) | Energy in the battery, as a percentage | 25–100 % | 15–100 % |
| Battery voltage (eps.bat_voltage) | Terminal voltage; follows state of charge and load | 25.9–33.8 V | 24.6–34.3 V |
| Bus voltage (eps.bus_voltage) | The voltage every load sees; the low limits are the on-board protection levels | 28.4–34.0 V | 27.7–34.6 V |
| Battery temperature (eps.bat_temp) | Cell temperature; charging is inhibited if too hot or too cold | 2–40 °C | 0–45 °C |
| Depth of discharge (eps.bat_dod) | How deep each eclipse takes the battery | 0–60 % | 0–80 % |
| Power generated and consumed (eps.power_gen, eps.power_cons) | The balance over the orbit; a sustained deficit is a configuration or array problem | — | — |
| Eclipse flag | Whether the spacecraft is in shadow | — | — |
| Load-shed stage and line states | How far down the shedding order the spacecraft has gone; which lines are on | — | — |

*[Source: number log (Key limits, MCS); mcs/limits.yaml; manual/01_eps.md §4]*

The bus-voltage limits were set to coincide with the protection levels the spacecraft itself acts on, so that the alarm the operator sees and the action the spacecraft takes happen together. Table 2.3 lists those levels.

**Table 2.3** — EOSAT-1 bus protection and on-board load shedding.

| Bus voltage | Equivalent state of charge (linear open-circuit curve) | On-board response |
|---|---|---|
| 28.4 V | 45.8 % | Under-voltage flag; payload line shed |
| 27.8 V | — | Focal-plane cooler shed |
| 27.7 V | 38.5 % | Power-subsystem safe mode |
| 27.2 V | — | Transmitter line shed |
| 26.5 V | — | Reaction-wheel line shed |
| 26.1 V | 21.9 % | Attitude safe mode; propulsion line shed |
| 25.9 V | 19.8 % | Under-voltage cascade |
| 34.0 V | — | Over-voltage flag |

*[Source: number log (Bus level rows; On-board load-shed order and levels); simulation.yaml eps.bus_protection and eps.load_shed]*

The shedding order runs from the least to the most essential load: payload, cooler, transmitter, wheels, propulsion. Propulsion is shed last on purpose, because losing its line in the middle of a burn triggers an on-board burn abort. The transmitter is shed before the wheels, so a spacecraft deep in an under-voltage loses its S-band downlink while it is still pointing. The UHF beacon, on the unswitchable receiver line, keeps transmitting, which is how the team knows the computer is still alive.

### 2.3.3 What you command

- **Power lines on and off** (EPS_POWER_ON, EPS_POWER_OFF), by line number. LEOP's sequential power-on card (LEOP-007) is the first time each switchable line is energised.
- **Emergency load shed** (EPS_EMERGENCY_LOAD_SHED) in stages: stage 1 sheds the payload, stage 2 adds the cooler, stage 3 adds the transmitter and therefore silences the spacecraft's own S-band downlink. Shedding only ever switches lines off; restoring them is the operator's job, line by line.
- **Wing deployment** (EPS_DEPLOY_WING), once per wing, in LEOP. Deployment takes about 30 s per wing and is confirmed by a status flag and a rise in the corresponding panel current.
- **Heaters** (through the thermal commands of §2.6).

### 2.3.4 What goes wrong

**Table 2.4** — Power failures and the cards that handle them.

| Failure | First indication | Card |
|---|---|---|
| Bus under-voltage | Bus voltage below 28.4 V; payload line shed | CTG-001 Under-voltage load shed |
| Progressive load shed | Shed stage rising; several lines off | CTG-023 Progressive load shed |
| Power-subsystem safe mode | Bus below 27.7 V; safe-mode event | CTG-005 EPS safe mode |
| Solar array degradation or drive fault | Generation below prediction; drive angle frozen, or wing currents with a once-per-orbit ripple | CTG-009 Solar array degradation |
| Loss of a panel or wing | One panel current at zero in sunlight | CTG-024 Solar panel loss response |
| Line over-current | Over-current trip flag; line dropped | CTG-012 Overcurrent response |
| Battery cell failure | Voltage steps inconsistent with state of charge | CTG-013 Battery cell failure |
| Total power failure | Loss of S-band; beacon only, or nothing | EMG-002 Total power failure |

Two array faults look alike. With the drive switched off, the body panels still produce 15–18 W in sunlight (exactly zero would mean a total array loss); with the drive stuck, its angle freezes and the wings lose roughly a third of their orbit-average output, with a once-per-orbit ripple. The responses differ, so the diagnosis matters.

*[Source: procedures/procedure_index.yaml; manual/01_eps.md §2.1 (drive fault cases) and §8]*

---

## 2.4 Attitude

### 2.4.1 What it is

The attitude and orbit control subsystem (AOCS) senses with two star trackers, three gyros, one magnetometer, six coarse Sun sensors and a GPS receiver, and acts with four reaction wheels in a pyramid and three magnetorquers, which damp rates after separation and dump wheel momentum against the Earth's field. The wheels run at a bias of 1200 rpm, two in each direction for zero net momentum, and are limited to 5500 rpm; as environmental torques build momentum, they are desaturated on command or automatically when the momentum envelope passes its threshold.

### 2.4.2 Modes

The AOCS has ten modes. Table 2.5 lists them with the power the suite draws in each and, where defined, the pointing it achieves.

**Table 2.5** — EOSAT-1 attitude modes.

| Code | Mode | What it does | Suite power | Pointing (1σ) |
|---|---|---|---|---|
| 0 | OFF | No control; sensors and actuators unpowered | 1 W | — |
| 1 | SAFE_BOOT | Stabilisation after a computer boot; no actuation | 2.5 W | — |
| 2 | DETUMBLE | Rate damping with the magnetorquers | 4 W | — |
| 3 | COARSE_SUN | Sun pointing with Sun sensors, magnetometer and magnetorquers; the safe attitude | 4 W | 1.5° |
| 4 | NOMINAL | Nadir tracking on star trackers and wheels | 9 W | 0.02° |
| 5 | FINE_POINT | High-precision pointing for imaging; entered only when its preconditions are met | 15 W | 0.007° |
| 6 | SLEW | Rate-limited manoeuvre to a commanded attitude | 12 W | 0.1° |
| 7 | DESAT | Momentum dump with magnetorquers, attitude held | 6 W | 0.05° |
| 8 | ECLIPSE | Nadir hold on gyros only, without star-tracker updates | 7 W | 0.05° |
| 9 | INERTIAL | Hold a fixed inertial attitude (calibration, manoeuvres) | 9 W | 0.02° |

*[Source: number log (AOCS suite power and pointing per mode; AOCS mode codes); aocs/aocs_mode_codes.yaml; manual/02_aocs.md §3]*

Some transitions are autonomous and some need a ground command, and the operator must know which. After a computer boot, the AOCS moves from SAFE_BOOT to DETUMBLE by itself. It leaves DETUMBLE for COARSE_SUN on its own once the body rate has stayed below 0.5°/s for 30 s, and leaves COARSE_SUN once the Sun error has stayed below 15° for 60 s with valid Sun sensors and a star tracker in use. It enters ECLIPSE automatically a few seconds after entering shadow and returns at eclipse exit. Fine pointing is entered only by command, and the command is refused unless a readiness check passes. A safe-mode entry from anywhere returns the AOCS to COARSE_SUN.

*[Source: subsystems/aocs.yaml control.transitions; manual/02_aocs.md §3.1]*

### 2.4.3 What you monitor

The attitude operator watches the mode, the pointing error, the body rates, the wheel speeds and temperatures, the momentum envelope and the health of each sensor. The pointing error (aocs.att_error) has a yellow band of ±1° and a red band of ±2°; the payload needs much better than that, so imaging has its own tighter precondition (§2.8). Wheel speeds have a yellow band of ±5000 rpm and a red band at the ±5500 rpm limit. Wheel temperatures run yellow from 0 to 60 °C and red from −5 to 70 °C.

### 2.4.4 What you command

Mode changes (AOCS_SET_MODE); desaturation (AOCS_DESATURATE); enabling and disabling individual wheels; selecting the star tracker; the fine-pointing readiness check; gyro calibration; and slews to a target attitude. During commissioning the AOCS is brought up unit by unit, sensors before actuators, and each step is a GO/NO-GO decision (Chapter 15).

### 2.4.5 What goes wrong

**Table 2.6** — Attitude failures and the cards that handle them.

| Failure | First indication | Card |
|---|---|---|
| General AOCS anomaly; unexpected mode change | Mode not as commanded; pointing error rising | CTG-002 AOCS anomaly recovery |
| Reaction wheel anomaly | Speed, current or temperature out of family; overspeed | CTG-007 Reaction wheel anomaly |
| Star tracker failure | Tracker not tracking; fall-back to the other tracker | CTG-008 Star tracker failure |
| Loss of several sensors | Sensor validity flags dropping | CTG-025 AOCS sensor loss recovery |
| Actuator stuck | Wheel speed constant despite commands | CTG-007 reaction wheel anomaly (stuck-wheel trigger) |
| Gyro failure | Rates inconsistent with the star trackers | CTG-029 Gyro failure recovery |
| Large clock step after a GPS synchronisation | AOCS drops to SAFE_BOOT | CTG-027 GPS time synchronisation and AOCS recovery |
| Loss of attitude | Rates above limits; tumbling | EMG-005 Loss of attitude |

The clock-step case shows how subsystems couple: the attitude solution depends on time, so a GPS synchronisation that moves the clock by more than 5 s drops the AOCS to SAFE_BOOT. The operator who synchronised the clock caused an attitude event (Chapter 3).

*[Source: procedures/procedure_index.yaml; manual/12_time_and_clocks.md §7]*

---

## 2.5 Propulsion

### 2.5.1 What it is

An NPT30-I2-class gridded-ion thruster stores 0.378 kg of iodine as a solid in a heated reservoir; nothing on board is pressurised. Warmed to 80–100 °C, the iodine gives a vapour of a few kilopascals that a radio-frequency discharge ionises, and two grids accelerate the ions; one of two filament neutralisers keeps the spacecraft from charging. Thrust is 0.80 mN along +X at 60 W, with a design specific impulse of 1165 s, and the ideal velocity change on the full load is about 354 m/s. The thruster serves collision avoidance, limited drag make-up and disposal: natural decay from 513 km is too slow for the disposal rule, so the mission ends with about 460 arcs of 20 minutes, flown over about 30 days, that lower the perigee from 513 km to 390 km (35.6 m/s), and from mid-mission at least 40 m/s, 170 h of firing life and 500 firings stay reserved for it (Chapters 9 and 19). At this thrust a manoeuvre is a long arc, and the scarce items are firing time, firing cycles and daylight power, more than iodine.

*[Source: subsystems/prop.yaml (iodine load, thrust, specific impulse, firing power, thrust axis; disposal and reserve figures in the file's velocity-change budget notes); docs/compliance/EOSAT1_IODINE_BASELINE.md]*

### 2.5.2 What you monitor and command

The propulsion operator watches the reservoir temperature (yellow band −20 to 105 °C, red −30 to 110 °C), the iodine remaining, the neutraliser states, the beam current and grid voltage while firing, the velocity change accumulated in an arc, and the arming state with its list of inhibits.

An arc is deliberately hard to start. The iodine reservoir must first be warmed to at least 80 °C, which takes about 12 minutes on the 20 W heater, and the heater is then handed to its 85/95 °C thermostat. The arc is then loaded (PROP_SET_BURN), the propulsion system is armed with an arming code (PROP_ARM), and only then can the arc be executed; a 60 s ignition precedes the thrust. The arming must follow the loading within 300 s, or it is refused and the arc must be loaded again. Arming is refused unless every interlock is satisfied: the reservoir between 80 and 110 °C, at least 19 g of iodine, a healthy neutraliser selected, the attitude in NOMINAL, FINE_POINT or INERTIAL with an error below 2°, a state of charge of at least 45 %, the routine phase declared, and the spacecraft in sunlight. Once firing, the arc aborts by itself if the attitude error exceeds 2°, the reservoir falls below 75 °C or exceeds 110 °C, the spacecraft enters eclipse, the selected neutraliser fails, or the arc runs longer than 1800 s. A safe-mode entry always disarms the propulsion.

This is two-step commanding as the operability standard intends it: no single command, sent at the wrong time, can fire the thruster. Loading a burn and arming are two of the five commands EOSAT-1's database classes as critical (Chapter 6).

*[Source: subsystems/prop.yaml (interlocks, arm window, abort limits); monitoring/s19_rules.yaml (arc aborts and disarm on safe mode); mcs/limits.yaml (prop.tank_temp limits); commands/tc_catalog.yaml (criticality)]*

### 2.5.3 What goes wrong

Propulsion anomalies (an iodine loss, a failed neutraliser, a grid short or failed ignition, an overheated reservoir, an aborted arc) are handled by CTG-028. The spacecraft responds on board first: a reservoir out of band or a large attitude error during an arc aborts it, an overheated reservoir switches its heater off, and a detected iodine loss sets the propulsion inhibit. The operator's job is to understand why the spacecraft acted and to decide whether the thruster can be used again.

---

## 2.6 Thermal

### 2.6.1 What it is

EOSAT-1's thermal control is mostly passive: surface finishes, the placement of each unit, and the fact that every unit's temperature follows the power it dissipates. A spacecraft that sheds loads cools down. Three heaters, each under thermostat control, protect the units that cannot be allowed to get cold.

**Table 2.7** — EOSAT-1 heaters.

| Heater | Power | Thermostat on / off | Purpose |
|---|---|---|---|
| Battery | 8 W | 5 °C / 10 °C | Keep the cells above their charging limit, especially at eclipse exit |
| On-board computer | 4 W | −10 °C / −5 °C | Survival heater for long load sheds and cold seasons |
| Thruster iodine reservoir | 20 W | 85 °C / 95 °C | Warm-up before an arc |

*[Source: number log (Unit powers: heaters); subsystems/tcs.yaml]*

The 15 W focal-plane cooler belongs to the payload (§2.8) but is watched by the power and thermal console as the largest single load. Because the beta angle stays between −20.8° and −31.2° all year, the Sun is always on the −Y side and the +Y face never sees it; the battery sits on that cold wall.

### 2.6.2 What you monitor and command

Battery temperature (yellow 2–40 °C, red 0–45 °C), computer temperature (yellow −10 to 60 °C, red −20 to 70 °C), the focal-plane temperature, the panel temperatures and the heater states. Panel temperatures are informative but not subject to on-board action; they are used to correlate the thermal model during commissioning and to anticipate what the internal units will do after an attitude change.

The operator commands the heaters on and off (overriding the thermostats where a procedure requires it) and, in a contingency, can choose an attitude that warms or cools a face. In safe mode the Sun-pointing attitude itself provides some passive heating.

### 2.6.3 What goes wrong

A heater stuck on raises the battery temperature and wastes power; a heater open-circuited lets the battery cool below its limit in eclipse. Both are handled by CTG-004 (thermal exceedance), whose first step is to switch the heater off and, if that fails, to switch off its power line. A temperature rising without a known cause is handled as thermal runaway, EMG-006. A long load shed is the slow thermal danger: with only the computer and receiver powered the whole spacecraft cools by 15–25 K, and in the cold season the computer approaches its heater set point. The rule is to keep the heater lines powered whenever the power budget allows.

*[Source: manual/03_tcs.md §3.3, §4 and §9; procedures/procedure_index.yaml]*

---

## 2.7 Data handling and the radio

### 2.7.1 The on-board computer

EOSAT-1 has two identical on-board computers, one powered and one in cold standby, both fed from the unswitchable computer line and connected to every subsystem by a dual data bus. Every start-up begins in a **boot loader**, a small protected program that accepts a restricted set of telecommands and emits only the beacon report; the flight software, the **application**, is started from it. At the first power-on after separation the boot loader waits for the ground to command the application boot; after a later reboot it tries by itself after a short delay unless inhibited. A hardware watchdog resets the computer if the application stops responding, and after three consecutive resets the computer stays in the boot loader and waits for the ground.

The operator must distinguish which software is running from what mode it is in. The software image indicator (obdh.sw_image) reads 0 for the boot loader and 1 for the application; the computer mode (NOMINAL, SAFE or EMERGENCY) is not a boot indicator and reads SAFE after a reboot. In the boot loader only a short list of commands is accepted (application boot, reboot, computer or bus switch, a few first-contact power and transmitter commands, the connection test, parameter access and the mission-phase declaration); everything else is refused with a failure code that says so.

*[Source: manual/04_obdh.md §2.1, §2.2, §3; manual/00_mission_overview.md §6.0]*

The computer records housekeeping, events, science packets and alarms in four packet stores for playback (Chapter 3), keeps images in a separate 20 000 MB store, and keeps the on-board clock, which restarts from its epoch after every boot-loader reset, so a reboot must be followed by a time synchronisation before any time-tagged command can be trusted.

**What you monitor:** the software image and boot state, the computer mode, the reboot count and uptime, the CPU load (yellow above 85 %, red above 98 %), the store fill levels, the bus error counters and the telecommand counters, which count commands received, executed and rejected. A mismatch between received and executed-plus-rejected means a command went missing on board.

**What goes wrong:** a watchdog reset (CTG-010); a switch to the redundant computer (CTG-011); a computer stuck in the boot loader (CTG-021); a data-bus failure (CTG-017); a failed memory segment (CTG-016); an unplanned reboot during a pass (EMG-003).

### 2.7.2 The S-band radio

The cold-redundant S-band transponder carries everything except the beacon. The power arrangement keeps the spacecraft commandable: the receiver is on the unswitchable line and always on, while the transmitter and amplifier are on a switchable line that the spacecraft energises for 300 s after every accepted telecommand. Switching the amplifier off or shedding its line stops all S-band telemetry, but the spacecraft still listens. The two patch antennas are released by a burn wire in LEOP, once and irreversibly, and deployment is one of the gates on the highest telemetry rate (§2.12). After 24 hours without an accepted telecommand the spacecraft switches to the other transponder by itself, and repeats the switch every 24 hours until a command gets through.

*[Source: simulation.yaml ttc.auto_tx_hold_s; subsystems/ttc.yaml (transmitters, antennas); manual/05_ttc.md §2.1–§2.3; monitoring/s19_rules.yaml (command-loss timer rule)]*

### 2.7.3 The UHF beacon

The beacon is a separate, second radio: 437.5 MHz in the amateur-satellite band, 1 kbit/s, 1 W, through an omnidirectional whip, carrying one short health report every 30 s and nothing else. It is fed from the unswitchable receiver line, so no power-line command can silence it by mistake. It answers the key question of a bad day, whether the computer is alive, even when the S-band transmitter is off or failed, and a simple university or amateur UHF station can hear it.

*[Source: subsystems/ttc.yaml beacon block; number log (UHF beacon)]*

**What you monitor on the radio:** link status, received signal strength, link margin, the active and the commanded telemetry rate (§2.12), the transponder and amplifier temperatures (amplifier yellow 0–55 °C, red −10 to 65 °C), whether the transmitter is on, and the beacon state.

**What you command:** transmitter and amplifier on and off; transponder selection; telemetry rate; downlink mode; antenna deployment; transmitter power; beacon on and off.

**What goes wrong:** no telemetry at the start of a pass (CTG-019); loss of link during a pass (CTG-003); a high bit-error rate (CTG-014); a ground-station antenna failure (CTG-020, a ground-side card); loss of communication over several passes (EMG-004). The first question in every one of them is whether the fault is on the ground or on the spacecraft. Chapter 10 develops the triage.

---

## 2.8 Payload

### 2.8.1 What it is, and its modes

The imager is a pushbroom instrument on the nadir face, giving about 33 m ground sampling distance and a 273 km swath at 513 km. Images are compressed on board by between about 2:1 (land) and 8:1 (open ocean); each raw frame is 4 MB. A Stirling-cycle cooler drawing 15 W brings the detector from its uncooled resting temperature of about +10 °C to imaging range in about 6.5 minutes and to its −15 °C set point in about 10; because 15 W is too much to leave on, it runs only to prepare for and during imaging.

The payload has four modes: OFF, STANDBY, IMAGING and CALIBRATION. An imaging session runs: STANDBY; cooler on at least ten minutes before the window; wait for the readiness flag; IMAGING at the window; STANDBY at the end, which also switches the cooler off. Imaging is permitted only with the attitude in NOMINAL or FINE_POINT and a pointing error below 0.5°, a state of charge of at least 40 %, room in the image store and the focal plane ready. Above 1° of pointing error the image is unusable, and the on-board monitoring reports the excursion as a warning.

*[Source: manual/06_payload.md §2, §3, §3.2; number log (Unit powers: payload and cooler; image size; payload mass memory)]*

### 2.8.2 Limits are not readiness

The payload teaches a distinction that runs through all of operations. A **limit** answers the question "is the hardware healthy?"; a **readiness condition** answers "can I use it now?". The focal plane's limits bracket both of its legitimate resting states, cooled and uncooled, so that an uncooled detector at +11 °C raises no alarm. Whether the detector is cold enough to image is a separate flag (payload.fpa_ready) that is set only when the cooling loop has settled near the active set point and the detector is at or below −3 °C. A controller who keys imaging on a remembered temperature instead of on the flag will be wrong whenever the set point has been changed.

**What you monitor:** payload mode, focal-plane temperature and the readiness flag, cooler power, image count, image store fill, checksum errors.

**What you command:** payload mode; cooler on and off; cooler set point; capture; image deletion; calibration.

**What goes wrong:** a payload that does not respond or behaves out of family (CTG-006); a corrupted image, shown by a checksum error (CTG-015); a focal plane that warms while imaging, which an on-board rule answers by switching the payload off or to standby.

---

## 2.9 Modes and transitions

A spacecraft has modes at several levels, and an operator has to hold all of them in mind at once. EOSAT-1 has three levels that matter: the mission phase, the spacecraft mode and the subsystem modes.

### 2.9.1 The mission phase

The mission phase is a number the spacecraft keeps on board and telemeters. It records how far the mission has progressed, and it gates what the spacecraft will do.

**Table 2.8** — EOSAT-1 mission phases.

| Phase | Name | Meaning | How it is entered |
|---|---|---|---|
| 0 | PRE_SEPARATION | On the launcher; everything off | At power-up |
| 1 | SEPARATION_TIMER | Separated; regulatory hold running; everything still off | Separation switches |
| 2 | INITIAL_POWER_ON | Hold expired; computer and receiver powered | Automatically, after 30 minutes |
| 3 | BOOTLOADER_OPS | Computer in the boot loader; beacon report only | Automatically |
| 4 | LEOP | Application running; sequential check-out | Automatically, at application boot |
| 5 | COMMISSIONING | Units being checked out | Ground declaration (end of LEOP-003) |
| 6 | NOMINAL | Declared operational | Ground declaration (end of COM-013) |

*[Source: manual/00_mission_overview.md §6.0; simulation.yaml phases.separation_timer_s; procedures/procedure_index.yaml]*

The spacecraft advances itself to phase 4 and falls back to phase 3 after any reboot; phases 5 and 6 are declared by the ground, and a backward declaration needs an explicit force flag. Below phase 4 only the boot-loader command set is accepted. Below phase 6 the spacecraft mode word reads SAFE whatever the spacecraft's health, the system-level fault-propagation model and two attitude rules whose triggers are the normal state of an uncommissioned spacecraft are disarmed, and propulsion cannot be armed. Every hardware protection (battery, bus, temperatures, reboots, data bus) stays armed in every phase: LEOP is precisely when a mishandled spacecraft flattens its battery.

One point follows from Table 2.8. The 30-minute timer meets the CubeSat Design Specification's minimum delay before deploying antennas and panels, but the same specification forbids any transmission earlier than 45 minutes after deployment. EOSAT-1's first beacon, about 31 minutes after separation, is therefore a deviation from CubeSat Design Specification Rev. 14.1. The book keeps the simulator's timing and states the deviation openly; a real mission would have to meet the rule, which moves its LEOP timeline by about 15 minutes, or obtain a waiver from its launch provider.

*[Source: manual/00_mission_overview.md §6.0–§6.1; manual/08_fdir.md §10.1; CubeSat Design Specification Rev. 14.1, requirements 2.4.4 and 2.4.5]*

### 2.9.2 The spacecraft mode

The spacecraft mode word (sat.mode) summarises the state of the whole vehicle in one value, and it is what the header of every console shows.

**Table 2.9** — EOSAT-1 spacecraft mode word.

| Value | Mode | Meaning |
|---|---|---|
| 0 | SAFE | A safe-level fault response is latched, or the phase is below 6 |
| 1 | NOMINAL | Commissioned, no contingency, not imaging |
| 2 | SCIENCE | Commissioned, no contingency, payload imaging |
| 3 | EMERGENCY | An emergency-level fault response is latched |

*[Source: manual/08_fdir.md §10.2]*

No command sets the spacecraft mode. It is derived from the mission phase, the fault-management latches and the payload state, so it can only be changed by changing one of those.

### 2.9.3 Subsystem modes

Beneath the spacecraft mode each subsystem has its own modes. Table 2.10 brings them together.

**Table 2.10** — Subsystem modes and states an operator tracks.

| Subsystem | Modes or states | Commanded or autonomous |
|---|---|---|
| On-board computer | Software image: boot loader or application. Mode: NOMINAL, SAFE, EMERGENCY | Application boot by command (first time) or automatically after a reboot; mode by command or fault management |
| Attitude | Ten modes (Table 2.5) | Mixed (§2.4.2) |
| Payload | OFF, STANDBY, IMAGING, CALIBRATION | Command; on-board rules can force OFF or STANDBY |
| Radio | Active transponder; telemetry rung (SAFE, LOW, HIGH); downlink mode; beacon mode; transmitter on or off | Command; automatic transmitter hold after each command; command-loss switch-over |
| Power | Lines on or off; load-shed stage; power-subsystem mode | Command; on-board shedding |
| Propulsion | SAFED, ARMED, FIRING, INHIBIT | Command, with interlocks; on-board abort and disarm |

### 2.9.4 Safe mode

Safe mode is the state the spacecraft falls back to when something is wrong and the ground is not there. It must be power-positive in any attitude the spacecraft can reach, thermally safe and commandable, and it must be sustainable for as long as it takes the ground to respond.

On EOSAT-1 a safe-mode entry sets the computer to SAFE, commands the AOCS to COARSE_SUN, switches the payload and its cooler off, sheds non-essential loads and keeps the essential heaters under thermostat. Telemetry continues at the routine 16 kbit/s rung; safe mode does not cost the team its housekeeping. Fault management acts only to make the spacecraft safe; returning to nominal operations is always a ground decision, taken after the cause has been understood (Chapter 17 and the cards of Chapter 18).

*[Source: manual/08_fdir.md §2.2 and §3; obcp/02_safe_mode_entry.yaml; subsystems/ttc.yaml safe_tier]*

### 2.9.5 The fault-management levels

EOSAT-1's fault detection, isolation and recovery (FDIR) works at four levels of increasing scope and decreasing speed. Unit-level protection, such as a power line tripping on over-current, acts in under a second in hardware. Subsystem-level responses, such as a heater thermostat, act in seconds. System-level responses run in the computer's fault-management software: on-board monitoring of parameters against limits, event-triggered actions, mode changes and load shedding, in tens of seconds. The fourth level is the ground: the flight control team, acting in minutes to hours through procedures. Chapter 3 describes the on-board monitoring and event-action services that implement the system level, and Chapter 17 treats the levels from the operator's side.

*[Source: manual/08_fdir.md §2.1]*

<!-- FIG: Layered state diagram of EOSAT-1 modes. Top band: mission phase 0 -> 1 -> 2 -> 3 -> 4 (autonomous, solid arrows) -> 5 -> 6 (ground declaration, dashed arrows), with "reboot" arrow from 4/5/6 back to 3. Middle band: spacecraft mode word SAFE / NOMINAL / SCIENCE / EMERGENCY with the conditions that select each (phase < 6 or safe latch; commissioned; imaging; emergency latch). Bottom band: AOCS modes OFF -> SAFE_BOOT -> DETUMBLE -> COARSE_SUN -> NOMINAL <-> ECLIPSE, with SLEW, DESAT, FINE_POINT, INERTIAL branching from NOMINAL; autonomous transitions solid with their thresholds (0.5 deg/s for 30 s; Sun error < 15 deg for 60 s; eclipse entry), commanded transitions dashed; "safe-mode entry" arrow from any AOCS mode to COARSE_SUN. Data source: manual/00_mission_overview.md §6.0, manual/08_fdir.md §10.2, subsystems/aocs.yaml control.transitions. House style. -->

![Figure 2.2](figures/out/fig_b2_02_2_mode_levels.png)

**Figure 2.2** — The three levels of EOSAT-1 modes. The mission phase advances by itself to LEOP and by ground declaration beyond; the spacecraft mode word is derived from the phase, the fault latches and the payload state; the AOCS modes change autonomously on rates, Sun error and eclipse, and by command for pointing, slewing and momentum management.

---

## 2.10 Orbit, eclipses and passes

### 2.10.1 The orbit

EOSAT-1's orbit is defined by a two-line element set with an epoch of 20 August 2026 at 12:00 UTC. Its mean motion of 15.24 revolutions per day gives a period of 94.49 minutes; its inclination of 97.39° is the exact sun-synchronous value for that mean motion, so the orbit plane turns with the Sun and the local time of the ascending node stays near 10:00 through the mission. The orbit is near-circular, and the geodetic altitude ranges between about 503 and 530 km around its mean of 513 km because the Earth is not a sphere.

*[Source: number log (Orbit: TLE mean motion, inclination, eccentricity, mean geodetic altitude, period, T-0, LTAN)]*

Beware of altitudes computed from the semi-major axis: about 6872 km is 494 km above the equatorial radius, but for a polar orbit around an oblate Earth the mean height above the surface is 513 km. Use 513 km.

### 2.10.2 Eclipses

Because the orbit is not dawn–dusk, EOSAT-1 passes through the Earth's shadow on every orbit, all year. Over a year the solar beta angle stays between −20.8° and −31.2°, giving an eclipse fraction of 0.351 to 0.372: an eclipse of 33.2 minutes at the largest beta and 35.2 minutes at the smallest. There is no eclipse-free season.

The consequences are the same in every season: one battery cycle every orbit, about fifteen a day; ECLIPSE mode entered and left every orbit, with brief star-tracker blinding possible at eclipse exit; wings cooling by up to about 2 °C per minute in shadow while the battery heater cycles; and only dark frames from imaging in eclipse. The season changes which case is worst: at the largest beta the arrays, tracking the Sun only to within the cosine of beta, generate least, although the eclipse is shortest; at the smallest beta the eclipse is longest. Power budgets are checked at both.

*[Source: number log (Solar beta angle; Eclipse fraction; Eclipse duration min and max); manual/07_orbit_ops.md §3.3; manual/03_tcs.md §9]*

### 2.10.3 Passes

A pass is the period during which the spacecraft is above a station's elevation mask. It starts at acquisition of signal (AOS), reaches its maximum elevation at the time of closest approach (TCA) and ends at loss of signal (LOS). All five EOSAT-1 stations use a 5° mask. Table 2.11 gives the statistics over the 48 hours following the orbit epoch.

**Table 2.11** — EOSAT-1 contact statistics, all five stations (48 h from the epoch, 5° mask).

| Quantity | Value |
|---|---|
| Passes | 103 in 48 h (51.5 per day) |
| Pass duration | Mean 7.5 min; maximum 9.5 min; minimum 1.8 min |
| Passes reaching at least 10° elevation | 42.5 per day |
| Gap between contacts | Median 33.3 min; maximum 79.3 min |
| Total pass time per day, summed over the five stations | About 386 min (overlapping passes counted once per station) |
| Iqaluit and Troll only (the LEOP and commissioning network) | 40 passes in 48 h |

*[Source: number log (Contacts), computed with the simulator's own propagator over 48 h at 10 s steps]*

Pass duration depends on the maximum elevation. A pass that grazes the mask is short and low; a pass that crosses near the zenith lasts nearly ten minutes. Low passes are fine for commanding and for housekeeping at the routine rate, but the high rate is used only above 10° (§2.12), so a low pass carries little or no image data.

The gaps between passes matter as well. With all five stations the spacecraft is never out of contact for more than about 80 minutes, less than one orbit. With the two stations used for LEOP and commissioning, the passes are fewer and the longest gap grows to about two and a half hours. The station set is an operations decision with a direct effect on how quickly the team can react; Chapter 10 discusses network choices.

<!-- FIG: Contact timeline for 24 h from the epoch: five horizontal lanes (Svalbard, Inuvik, Iqaluit, Troll, O'Higgins) with each pass drawn as a bar whose height or shade encodes maximum elevation; a sixth lane showing eclipse intervals; vertical gridlines every orbit (94.5 min). Annotate the longest gap and one high pass with AOS, TCA, LOS. Data source: smo_common OrbitPropagator.contact_windows and eclipse model, 24 h from orbit.yaml t0_epoch, 10 s step (as in number log Contacts). House style; figure script under design/docs/ops_book/figures/. -->

![Figure 2.3](figures/out/fig_b2_02_3_contact_day.png)

**Figure 2.3** — One day of EOSAT-1 contacts and eclipses. Passes over the five stations are spread around every orbit, with Svalbard seeing the most and the highest; an eclipse falls in every orbit; the longest gap between contacts is shorter than one orbit.

---

## 2.11 The ground segment

### 2.11.1 The stations

EOSAT-1's ground segment has five S-band stations, three in the Arctic and two in the Antarctic. A polar, sun-synchronous orbit passes over high latitudes on every revolution, so high-latitude stations see it often. Table 2.12 lists the stations.

**Table 2.12** — EOSAT-1 ground stations (5° mask for all).

| Station | Latitude, longitude | Dish | G/T | Passes per day | Mean pass | Median maximum elevation | Planner priority |
|---|---|---|---|---|---|---|---|
| Svalbard | 78.23° N, 15.40° E | 11.3 m | 21.5 dB/K | 13.0 | 7.8 min | 38.9° | 100 |
| Troll | 72.01° S, 2.54° E | 7.3 m | 18.5 dB/K | 11.0 | 7.8 min | 23.2° | 90 |
| Inuvik | 68.32° N, 133.55° W | 13.0 m | 22.0 dB/K | 10.5 | 7.4 min | 18.8° | 80 |
| O'Higgins | 63.32° S, 57.90° W | 9.0 m | 20.0 dB/K | 8.0 | 7.5 min | 19.8° | 60 |
| Iqaluit | 63.75° N, 68.52° W | 9.0 m | 20.0 dB/K | 9.0 | 6.7 min | 18.6° | 50 |

*[Source: number log (Ground stations; Contacts per station); planning/ground_stations.yaml (dish, G/T); planning/planner.yaml (priority)]*

Every station has the same role: S-band telemetry, tracking and command, and data dump. The priority column is used by the planner only when two contacts overlap and one must be chosen. Svalbard, the highest-latitude station, sees the most passes and the highest elevations and is the first choice for dumps; Troll is its southern counterpart. Iqaluit and Troll together form the smaller network named in the LEOP and commissioning cards.

### 2.11.2 The rest of the ground segment

The stations are one of the five functional blocks of a ground segment described in *Concurrent Spacecraft Design*. EOSAT-1's open software implements the others: the **mission control system**, used from the seven console positions of Chapter 4, which processes and displays telemetry, checks limits, builds, sends and verifies telecommands and runs procedures (Chapter 6); **flight dynamics**, which propagates the orbit from the element set and the on-board GPS solution and predicts passes and eclipses (Chapter 9); the **mission planner**, which builds plans against the power, data and thermal budgets and converts them to time-tagged commands (Chapter 8); the **archive** and trending tools (Chapter 11); and, for validation and training, the **spacecraft simulator** (Chapter 13 and Appendix C). ECSS-E-ST-70C lists the same functions under the mission operations system.

*[Source: *Concurrent Spacecraft Design*, Chapter 17 §17.1; ECSS-E-ST-70C, clause 4.3.2]*

<!-- FIG: Block diagram of the EOSAT-1 ground segment: spacecraft (S-band link to five stations; UHF beacon to any UHF receiver) -> five ground stations (Svalbard, Inuvik, Iqaluit, Troll, O'Higgins) -> ground network -> operations centre containing: mission control system with seven consoles (Flight Director, FDIR/Systems, Power & Thermal, Flight Dynamics (AOCS), TT&C, Payload Operations, Propulsion), flight dynamics, mission planner, archive and trending; external interfaces: orbit element sets, users of image products. Dashed box: spacecraft simulator replacing the spacecraft and stations for validation and training. Data source: orbit.yaml ground_stations, mcs/positions.yaml. House style. -->

![Figure 2.4](figures/out/fig_b2_02_4_ground_segment.png)

**Figure 2.4** — The EOSAT-1 ground segment. Five S-band stations connect the spacecraft to the operations centre, where the mission control system, flight dynamics, planner and archive serve the seven consoles; the beacon can be heard by any UHF station; the simulator replaces spacecraft and stations for validation and training.

---

## 2.12 The telemetry rate ladder

EOSAT-1 has three downlink rates. They form a ladder, and choosing the rung is one of the most frequent decisions an operator makes. This section treats the ladder at operations level. Why the rungs are where they are, in terms of link budget, modulation and coding, is a question for *Signals from Orbit*.

### 2.12.1 The three rungs

**Table 2.13** — The EOSAT-1 telemetry rate ladder.

| Rung | Rate | Modulation and coding | Used for | Gates |
|---|---|---|---|---|
| **SAFE** | 1 kbit/s | Binary phase-shift keying; convolutional and Reed–Solomon coding | The boot loader and beacon mode only | Entered from the boot loader or by the beacon-mode command; cannot be selected by the rate command |
| **LOW** | 16 kbit/s | Binary phase-shift keying; convolutional and Reed–Solomon coding | Routine operations; safe mode; the fall-back after any fault | None; works with the antenna stowed |
| **HIGH** | 128 kbit/s | Quadrature phase-shift keying; Reed–Solomon coding | Playback of stored telemetry and image dumps only | On board: antenna deployed and downlink mode on. On the ground: station elevation at least 10° |

The uplink is separate and fixed at 4 kbit/s; changing the downlink rung never changes the uplink.

*[Source: number log (TM rate ladder and link); subsystems/ttc.yaml tm_rate_tiers, default_tier, safe_tier, beacon_tier, tc_uplink_rate_bps]*

### 2.12.2 Why LOW is the routine rate

EOSAT-1's periodic housekeeping produces about 1380 bit/s of packets, about 1590 bit/s on the channel after framing and coding. SAFE, at 1000 bit/s, cannot keep up: a spacecraft held there builds a real-time backlog that never drains, and the oldest packets are dropped. SAFE is kept as a lifeline for the boot loader. LOW carries the real-time housekeeping at under a tenth of its capacity and can play back most of an orbit's stored housekeeping in a good pass, so routine operations at LOW lose nothing.

*[Source: subsystems/ttc.yaml (tm_rate_tiers notes) and simulation.yaml ttc notes (housekeeping generation 1378.5 bit/s, 1588 bit/s on the channel)]*

### 2.12.3 HIGH is earned

HIGH is for getting stored data and images down. One 4 MB image takes 262 s at 128 kbit/s before protocol overheads, more than half an average pass, so a dump is a scheduled activity planned against the pass geometry (Chapter 8). Three conditions must hold: the **antenna deployed** and **downlink mode on**, both checked on board; and a **station elevation of at least 10°**, a ground rule, since the spacecraft does not know its elevation as seen from a station. The planner schedules HIGH only above 10° and the mission control system warns if it is commanded below; under 10° the link still closes, but with more atmospheric loss, more noise and a higher bit-error rate. When an on-board gate is not met, the spacecraft refuses the command with a failure report naming the gate (Chapter 3).

*[Source: number log (Time to dump one image at HIGH); subsystems/ttc.yaml (HIGH requires_antenna, requires_downlink_mode, min_elevation_deg); manual/05_ttc.md §2.4]*

### 2.12.4 Commanded and active

The operator watches two values: the rung commanded and the rung on air. They diverge when a gate closes, for example if downlink mode is switched off, and converge when it reopens. A display that shows only the commanded rung hides the cause of the problem: the operator commanded HIGH, the command record says HIGH, and the dump runs at an eighth of the expected speed.

### 2.12.5 Link margin and power at operations level

At 513 km to dishes of 7 to 13 m the S-band link is not power-limited: every rung closes with tens of decibels to spare, even at the 5° mask. What separates the rungs is bandwidth, transmitter power and heat, and policy. Each step up costs margin in the ratio of the rates, 12 dB from SAFE to LOW and 9 dB from LOW to HIGH, plus a little for HIGH's weaker coding; the transmitter line draws 5 W at LOW and 11 W at HIGH, so the spacecraft returns to LOW after a dump. A margin that drops by the expected step after a rate change is healthy; one that drops when nothing was commanded is the beginning of an anomaly.

*[Source: subsystems/ttc.yaml (rung steps of 12.04 dB and 9.03 dB; link-budget notes); manual/05_ttc.md §3.2; number log (S-band transmitter LOW/SAFE and HIGH DC power)]*

### 2.12.6 The beacon is not a rung

Three things have "beacon" in their history: the **UHF beacon**, the separate radio of §2.7.3; **beacon mode**, a latched S-band state in which every rung except SAFE is refused; and the **SAFE rung**, once called the beacon rung in older documents. On EOSAT-1, "beacon" always means the UHF radio.

---

## Summary

| Topic | Key takeaway |
|---|---|
| The spacecraft | 6U, 12.0 kg dry; 513 km sun-synchronous orbit, ascending node near 10:00; cold-redundant computer, transponder and power path; magnetometer, gyros and propulsion single-string |
| Power | 100 Wh battery, unregulated 28.8 V bus; bus-voltage limits equal the on-board protection levels; shedding runs payload, cooler, transmitter, wheels, propulsion; duty-cycled imaging only |
| Attitude | Ten modes; detumble and Sun acquisition autonomous on rate and Sun-error thresholds; fine pointing only by command; a large clock step drops the AOCS to SAFE_BOOT |
| Propulsion | 0.80 mN iodine gridded-ion thruster, about 354 m/s ideal; warm, load, arm and execute, with interlocks and on-board aborts; at least 40 m/s, 170 h of firing life and 500 firings reserved for disposal from mid-mission |
| Thermal | Passive, three thermostatic heaters; units cool when loads are shed; the +Y face never sees the Sun |
| Data handling and radio | Boot loader then application; three resets leave the computer in the boot loader; receiver always on, transmitter held on for 300 s after each command; 24 h command-loss switch-over; UHF beacon as the lifeline |
| Payload | Four-band pushbroom imager; cooler on ten minutes before imaging; limits are not readiness |
| Modes | Mission phase (autonomous to LEOP, declared beyond), derived spacecraft mode word, subsystem modes; safe mode keeps housekeeping at LOW; return to nominal is a ground decision |
| Orbit and passes | Eclipse every orbit, 33–35 min; 51.5 passes per day over five stations, mean 7.5 min; median gap 33 min, longest 79 min |
| Rate ladder | SAFE 1 kbit/s is a lifeline; LOW 16 kbit/s is routine; HIGH 128 kbit/s is earned (antenna, downlink mode, 10° by ground rule); watch commanded and active rungs |

---

## Problems

1. **Single points of failure.** List every unit on EOSAT-1 that has no spare. For each, state what the operator loses if it fails, whether any recovery is possible, and which card or cards apply.

2. **Load shed.** EOSAT-1 is in eclipse, imaging, with the cooler on and fine pointing, when the bus voltage starts to fall. Using Tables 2.3 and 2.7 and the unit powers of this chapter, list the lines in the order they will be shed, the bus voltage at which each goes, and the load removed at each step. At which step does the S-band downlink stop, and what will the team still receive?

3. **Imaging duty.** At the worst season, generation is 45.1 W averaged over an orbit and the nominal load is 22.9 W. Imaging adds the payload (5.5 W instead of 2.4 W in standby), the cooler (15 W) and fine pointing (15 W instead of 9 W). Ignoring battery losses, compute the largest fraction of an orbit that can be spent imaging with the energy balance at zero, and compare it with the 95.5 % break-even recorded in the number log. Explain the difference.

4. **Arc interlocks.** An operator warms the iodine reservoir and loads an arc, and is interrupted by a voice-loop call. Seven minutes later they send the arming command. What happens, and why? List every other interlock of §2.5.2 that could refuse the arming, and give the telemetry the operator should check for each before arming.

5. **Mode reasoning.** After an unplanned reboot the console header reads SAFE, the attitude mode reads DETUMBLE and the on-board clock reads a date in the year 2000. Explain each of the three readings from §2.7.1 and §2.9, and list in order the cards you would expect to fly to return to routine operations.

6. **Dump planning.** A Svalbard pass has a maximum elevation of 30° and lasts 9 minutes, of which about 77 % is above 10°. How many 4 MB images can be dumped at HIGH in that pass, allowing 20 % for protocol overheads and 60 s for configuring the link at the start? Repeat for an Iqaluit pass with a maximum elevation of 12°, of which 47 % is above 10°.

7. **Commanded versus active.** During a dump, the commanded rung reads HIGH, the active rung reads LOW and the elevation is 25°. List the possible causes, the telemetry that distinguishes them, and the command that would restore HIGH for each.

8. **Back to EOSat-3U.** EOSat-3U has a single university station and a 1–4 Mbit/s S-band downlink. Using *Concurrent Spacecraft Design* Chapter 17, estimate its daily passes and longest gap, and explain whether EOSat-3U needs a rate ladder at all. What would it need instead to recover from a boot-loader state?

---

## References

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clause 4.3 and Annex E. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 October 2025, clause 5.7.5 (on-board fault management). [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
3. California Polytechnic State University, *CubeSat Design Specification (1U – 12U)*, Rev. 14.1, The CubeSat Program, Cal Poly SLO, 2022, requirements 2.4.4 and 2.4.5. Public domain. [https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf](https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf)
4. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 11 "Ground Data Systems and Mission Operations", NASA Ames Research Center, 2026 edition. US government work. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/)
5. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 9–12 and 17.
