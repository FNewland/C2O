# Chapter 15 — Operating RF Payloads and Handing Over to Operations

> **Recommended background.** O1, *Spacecraft Mission Operations*, Chapters 2, 4, 8, 12, 15 and 16 (the EOSAT-1 payload position, card format, planning, commissioning and routine operations); Chapters 1, 5, 6 and 14 of this book (the EOSAT-1/AIS extensions, the downlink capacity, the AIS signal and detection model, and the ground verification). This chapter hands the EOSAT-1/AIS payload to the operations team: its operations concept and modes, a day's plan against the power, storage and downlink budgets, its housekeeping and monitoring, its commissioning card, its long-term trending, and the licence and data-policy duties that come with it.

The verification of Chapter 14 ends with a payload that meets its requirements on the ground and a list of measurements that only orbit can make. Operations begin where that list does. An operations team does not fly a payload from its design documents; it flies it from procedures, limits, plans and products, and the payload engineer's last design task is to write those in the form the team uses. For EOSAT-1 that form is fixed by O1: positions on a console, operations cards with entry and exit states, housekeeping parameters with yellow and red limits, a planner that tracks power, storage and downlink, and a commissioning chain that ends with the payload handed to routine operations.

EOSAT-1/AIS is a paper variant, and nothing in this chapter changes the simulator configuration. Every command, parameter and card that the chapter proposes is marked as a proposal for the editor and the simulator maintainers, in the same way that the extensions E1–E7 are.

## Learning objectives

By the end of this chapter, you will be able to:

1. Write the operations concept, modes and procedures for an RF payload in the card format of O1.
2. Schedule payload operations against power, storage and downlink budgets, and compute the data latency a plan achieves.
3. Define payload housekeeping for health and performance, with limits derived from the design analyses, and the on-board monitoring and FDIR that use them.
4. Plan commissioning, in-orbit calibration and long-term performance trending for an RF payload.
5. Manage licences, data policies and user products during operations.

---

## 15.1 Payload operations in the O1 framework

### 15.1.1 The payload position

EOSAT-1's operations team has a payload position, call-sign PAY, which owns the imager's procedures, plans its captures and watches its housekeeping (O1, Chapter 4). A second payload does not need a second position on a small mission; it needs a second set of procedures, a second housekeeping structure and a share of the planning. The payload engineer's task is to make the AIS payload as cheap to operate as possible: modes that mirror the imager's, so the procedures read the same way; housekeeping that answers the operator's questions without interpretation; and a routine that runs from the on-board schedule without real-time commanding.

The operations concept for EOSAT-1/AIS has four elements:

1. **Routine reception by time-tagged commands.** The ground plans regions of interest a day or more ahead; the on-board schedule switches the payload between STANDBY and RECEIVE at the region boundaries.
2. **Playback by the same downlink plan as the imager.** Decoded records in memory segment 7 (E4) are played back on HIGH passes, with priority over imagery for the most recent records, so that latency stays short.
3. **Monitoring by limits and events.** The housekeeping structure of WE15.2 carries health and performance parameters with limits; out-of-limit conditions raise events and, for a few, trigger on-board actions.
4. **Calibration and trending on a schedule.** A CALIBRATE mode run once a week and statistics of the decoded records give a long-term record of sensitivity and noise.

### 15.1.2 Modes

E7 defines five modes. Figure 15.1 shows them with the transitions the operations concept uses.

![Figure 15.1](figures/out/fig_P2_15_1_modes.png)

**Figure 15.1** — EOSAT-1/AIS payload modes and transitions. OFF is the `rf_payload` line switched off; every other mode has the SDR booted. RECEIVE and STANDBY alternate on time-tagged commands at the region boundaries; CAPTURE and CALIBRATE return automatically to the mode that started them.
*[Source: EOSAT1_EXTENSIONS E1 and E7; power values from Chapter 5]*

Two design choices in the mode set affect operations. STANDBY keeps the SDR booted at about 0.94 W (Chapter 5), so entering RECEIVE takes seconds and does not depend on a boot completing during a short region; switching the line off between regions would save more power and cost a boot cycle, and the boot is the moment at which a configuration-memory fault is most likely to show. CAPTURE and CALIBRATE end themselves after a commanded duration, so a lost contact never leaves the payload filling the store with IQ or running its noise source.

### 15.1.3 Commands

The payload is commanded through the payload application of the OBC (IR-CMD-01). The proposed commands follow the pattern of the imager's (`PAYLOAD_SET_MODE`, `PAYLOAD_SET_COMPRESSION` and so on in `commands/tc_catalog.yaml`) under a new prefix, and their function identifiers are left to the editor:

- `RFP_SET_MODE(mode)` with 0 OFF-request, 1 STANDBY, 2 RECEIVE, 3 CAPTURE, 4 CALIBRATE;
- `RFP_SET_CHANNELS(mask)` to enable AIS 1, AIS 2 and the long-range channels 75 and 76 (finding P2-DR-08 recommends the long-range channels in the baseline);
- `RFP_CAPTURE(duration_s)` and `RFP_CALIBRATE(duration_s)`;
- `RFP_ANT_RELEASE(antenna)` for the burn-wire release of monopole X or Z, with an arm–fire pair as the existing deployment commands use;
- `RFP_RESET_COUNTERS` for the message, CRC and SEU counters.

The power line itself is switched by the existing `EPS_POWER_ON` and `EPS_POWER_OFF` commands with a new line index for `rf_payload` (the configuration uses indices 0–8 today), and its load-shed level is the one E1 proposes: `rf_payload` first, at a level above the 28.4 V at which `payload` is shed now (`simulation.yaml` eps.load_shed).

---

## 15.2 Modes and commanding for EOSAT-1/AIS

### 15.2.1 Mode rules

The operations rules for the payload are short, and each comes from an analysis in an earlier chapter.

- **No reception before both monopoles are deployed and verified.** A stowed monopole is a short, poorly matched stub; the payload can be switched on for a self-test, but its noise floor and message rate are meaningless until deployment (Chapter 14).
- **RECEIVE is allowed while the UHF beacon and S-band transmit.** The pre-LNA low-pass filter of P2-DR-04 keeps the LNA 27 dB below compression with the beacon keying and 52 dB with the S-band at 5 W (Chapter 4). Without the filter, the rule would be to blank reception while the beacon keys, losing 0.75 % of slots.
- **CAPTURE only on demand and only when a HIGH pass will follow before the segment fills.** IQ snapshots at 384 kB/s (E5) would fill the whole 2500 MB segment in under two hours (Chapter 5); a capture is a diagnostic tool with a commanded duration of seconds to minutes.
- **CALIBRATE away from busy seas.** The noise source raises the floor by 5.19 dB (Chapter 14), which hides weak messages; calibrations are scheduled over land or empty ocean.
- **The payload is the first load shed.** It is the lowest-value load during a power emergency, and its line is shed before the imager's (E1).

### 15.2.2 Time-tagged operations

The regions of interest are defined on the ground as polygons, or more simply as latitude bands, and converted by the planner into time-tagged `RFP_SET_MODE` commands from the predicted orbit. A one-day schedule for EOSAT-1/AIS contains about thirty mode commands (one entry and one exit per region per orbit). The on-board schedule must hold them with their absolute times, and its capacity must allow for the imager's commands and for a margin of a few days in case the uplink is missed.

The orbit prediction error over a day at 513 km moves the region boundaries by a few seconds to tens of seconds, which matters little for AIS because the footprint is 2475 km in radius (NUMBERS H2): a region entered ten seconds late loses ten seconds of reception at the far edge of the footprint, while the region itself is still seen from the rest of it. This tolerance is one of the reasons a receiver of opportunity is cheap to operate.

---

## 15.3 Planning: regions of interest, duty cycle, data budget

### 15.3.1 What the planner tracks

O1's planner tracks three budgets for each planned activity: energy, onboard storage and downlink (O1, Chapter 8). An AIS plan adds one line to each. Energy: the payload's power in RECEIVE (3.5 W, E1) and STANDBY (0.94 W, Chapter 5) for the time in each mode. Storage: decoded records at 48 bytes each (E5) at the message rate the region produces. Downlink: the records' volume against the payload capacity of the HIGH passes after the imager's share, which Chapter 5 computed as 196.4 MB per day above 10° elevation.

The message rate is the uncertain input. The volume's assumption A4, 10⁶ messages a day for continuous reception, is of the order NorSat-1 reported with two antennas and four channels (Chapter 5) [ERIKSEN2019]; the rate in a given region depends on its traffic and on collisions (Chapter 6). For planning the assumption is used as a rate per unit receive time, which overestimates quiet Arctic regions and underestimates busy ones. A mission in operation replaces it with the rates it measures, region by region, after commissioning.

### 15.3.2 Worked example WE15.1: a day of EOSAT-1/AIS operations

**Inputs.**

- Orbit and network: the EOSAT-1 TLE and the five stations with their 5° masks (`orbit.yaml`), propagated with SGP4 for 24 h at 10 s steps as in Chapters 5–8; HIGH used only above 10° elevation (`subsystems/ttc.yaml`).
- Downlink: payload user rate on HIGH 109.7 kbit/s and on LOW 12.5 kbit/s after framing and real-time housekeeping (Chapter 5).
- Payload: 3.5 W in RECEIVE (E1), 0.94 W in STANDBY (Chapter 5); 48-byte records (E5) in segment 7 of 2500 MB (E4).
- Assumed for the plan: reception whenever the sub-satellite point is north of 45° N, the mission's high-latitude rationale (the footprint then reaches south to about 23° N and covers the Arctic, the North Atlantic and the North Pacific); STANDBY elsewhere; records produced at the A4 rate while receiving; the imager taking 20 images a day at 4 MB raw (`subsystems/payload.yaml` image_size_mb); on each HIGH pass AIS records are played back first, oldest first, then images.
- Power: nominal worst-beta surplus 22.2 W (O1 number log).

**Method.** The script `analysis/ch15_day_plan.py` reimplements the parts of the simulator planner's budget tracker that the example needs (the planner itself is GPL code and is not imported). It marks each 10 s step as receiving or not, adds the records to a first-in, first-out queue in segment 7, and drains the queue at the HIGH user rate whenever a station is above 10°, passing any remaining capacity to the imager's backlog. Each record's latency is the time from reception to the end of its playback. A second run allows playback at the LOW rate when a station is above 5° but none above 10°.

**Results.** Figure 15.2 shows the day and Table 15.1 the budgets.

![Figure 15.2](figures/out/fig_P2_15_2_day_plan.png)

**Figure 15.2** — One day of EOSAT-1/AIS operations. Top: receive periods (sub-satellite point north of 45° N), contact above 5° and contact above 10° with the five-station network. Bottom: AIS records waiting in memory segment 7. The northern stations see the spacecraft during most receive periods, so the store rarely holds more than one region's records.
*[Source: `analysis/ch15_day_plan.py`; TLE and stations from `orbit.yaml`; rates from Chapter 5]*

**Table 15.1** — Budgets of the WE15.1 day plan.

| Quantity | Value |
|---|---|
| Fraction of the day in RECEIVE | 25.0 % |
| Decoded AIS produced | 12.0 MB/day |
| Imagery (20 images of 4 MB) | 83.9 MB/day |
| HIGH payload capacity on this day (14 300 s above 10°) | 196.2 MB |
| AIS share of HIGH / AIS and imagery together | 6.1 % / 48.9 % |
| Same with continuous reception (48.0 MB/day) | 67.2 % together |
| AIS downlinked / left in the store at the end of the day | 11.97 / 0.02 MB |
| Peak AIS volume in segment 7 | 0.43 MB (0.02 % of the segment) |
| Fraction of receive time with a station above 5° / above 10° | 57 % / 42 % |
| Latency, HIGH playback only: median / 95th percentile / maximum | 1.5 / 43.5 / 81.2 min |
| Latency, LOW playback allowed: median / 95th percentile | 0.2 / 39.7 min |
| Orbit-average payload power (RECEIVE 25 %, STANDBY 75 %) | 1.58 W |
| Orbit-average margin with the plan / with continuous RECEIVE | 20.6 / 18.7 W |

**Sanity checks.** (a) Data closure: the AIS produced (11.99 MB) equals the AIS downlinked plus the AIS left in the store to within 10⁻⁶ MB. (b) The day's HIGH capacity (196.2 MB) agrees with the 48 h average of Chapter 5 (196.4 MB/day) to 0.1 %, which checks the contact computation against an independent run. (c) The power lies between the two limits: always STANDBY would cost 0.94 W and always RECEIVE 3.5 W, and the plan's 1.58 W is the duty-weighted mean. (d) The maximum latency (81.2 min) is close to the longest gap between contacts in the O1 number log (79.3 min), as it must be when every record leaves on the first HIGH pass after it is made.

**Interpretation.** The high-latitude plan is easy on every budget. Decoded AIS takes 6 % of the HIGH capacity; with the imager it is under half. The store never holds more than half a megabyte of AIS, because the northern stations (Inuvik, Iqaluit, Svalbard) are in view for more than half of the receive time, so most records are played back within the pass in which they are made. As a result the median latency is a minute and a half; the 95th percentile, about three-quarters of an hour, comes from receive periods over the North Pacific and the northern Atlantic that no station sees.

Continuous reception, which a mission would use to sell a global product, raises the combined share to two-thirds of HIGH. It still fits, but it leaves a third of the HIGH capacity for everything else the imager mission wants (more images, playback of stored housekeeping), and it turns the receive duty into the planner's main lever, as findings P2-DR-02 and P2-DR-06 anticipated. Allowing LOW playback when no station is above 10° shortens the 95th-percentile latency by about four minutes, a small gain because the LOW rate is low and the passes it adds are short.

---

## 15.4 Telemetry, monitoring and FDIR for the payload

### 15.4.1 What housekeeping must answer

An operator looking at a payload's housekeeping asks four questions: is it on and in the commanded mode; is it healthy (temperatures, currents); is it working (is it decoding messages, at a sensible noise floor); and is it filling its store faster than the plan expects? Each parameter in the housekeeping structure should answer one of them, and each limit should come from an analysis the operator could look up.

### 15.4.2 Worked example WE15.2: the EOSAT-1/AIS housekeeping list and its limits

**Inputs.** E7's parameter range 0x0D00–0x0D0F and its list of contents; the operating range of IR-THM-01; the PSA4-5043+ LNA current of 56 mA [MC-PSA4]; the noise floor of the filtered front end (Chapter 4, Chapter 14); the payload power from E1 and Chapter 5; the configuration's convention that overcurrent thresholds sit at about 150 % of nominal (`simulation.yaml` eps.overcurrent); the SEU estimate of Chapter 5; the TCXO stability assumed in Chapter 4. The O1 housekeeping structures use one structure identifier (SID) per subsystem; SIDs 1–9, 11 and 12 are in use and SID 10 has been removed (`telemetry/hk_structures.yaml`).

**Method.** Assign each parameter its ID, unit and nominal value; derive yellow and red limits from the analysis that predicts the nominal value; mark limits that rest on an assumption.

**Result.** Table 15.2 is the proposed list, in a new structure SID 13 at 8 s, the period of the imager's structure.

**Table 15.2** — Proposed EOSAT-1/AIS housekeeping (SID 13, 8 s) and limits. Values in square brackets rest on assumptions to be replaced by flight-unit measurements.

| ID | Parameter | Unit | Nominal | Yellow | Red | Basis |
|---|---|---|---|---|---|---|
| 0x0D00 | `rfp.mode` | enum | per plan | mismatch with schedule | | E7 |
| 0x0D01 | `rfp.board_temp` | °C | per S2 | −15 to +45 | −20 to +50 | IR-THM-01 operating range |
| 0x0D02 | `rfp.lna_x_current` | mA | 56 | [48–64] | [40–80] | MC-PSA4; ±15 % / ±30 % |
| 0x0D03 | `rfp.lna_z_current` | mA | 56 | [48–64] | [40–80] | as 0x0D02 |
| 0x0D04 | `rfp.msg_rate_ch1` | msg/min | per region | event: zero for 10 min in RECEIVE over sea | | Chapter 6 |
| 0x0D05 | `rfp.msg_rate_ch2` | msg/min | per region | as 0x0D04 | | Chapter 6 |
| 0x0D06 | `rfp.noise_floor_ch1` | dBm in 25 kHz | −128.6 | −131.6 to −125.6 | above −122.6 | $kT_\mathrm{sys}B$, ±3 dB / +6 dB |
| 0x0D07 | `rfp.noise_floor_ch2` | dBm in 25 kHz | −128.6 | −131.6 to −125.6 | above −122.6 | as 0x0D06 |
| 0x0D08 | `rfp.store_fill` | % of segment 7 | < 1 | 70 | 90 | E4; WE15.1 |
| 0x0D09 | `rfp.capture_active` | flag | 0 | 1 outside a planned capture | | E5 |
| 0x0D0A | `rfp.ant_deployed` | bits | 0b11 after LEOP | | not 0b11 after commissioning | E2 |
| 0x0D0B | `rfp.line_current` | A | 0.112 | 0.15 | 0.182 (trip) | E1, Chapter 5; 150 % rule |
| 0x0D0C | `rfp.seu_corrections` | per day | [3] | [> 10] | [> 30] | Chapter 5 SEU estimate |
| 0x0D0D | `rfp.freq_offset_mean` | Hz | 0 | [±324] | [±648] | Chapter 4 TCXO ±2 ppm |
| 0x0D0E | `rfp.crc_fail_ratio` | % | per region | trend only | | Chapter 14 |
| 0x0D0F | `rfp.last_cmd_status` | enum | OK | | rejected | IR-CMD-01 |

*[Source: `analysis/ch15_day_plan.py` (noise-floor limits, line current, overcurrent level); EOSAT1_EXTENSIONS E1, E2, E4, E5, E7; Chapters 4, 5, 6 and 14]*

**Checks.** The noise-floor yellow limit of +3 dB corresponds to an antenna temperature of about 690 K and the red limit of +6 dB to about 1480 K, from $T_\mathrm{ant} = 10^{\Delta/10} T_\mathrm{sys} - (T_\mathrm{sys} - 290)$; both lie well above the 290 K of a quiet Earth view and within the range Chapter 2 identified for man-made noise as a risk, which is what a limit should flag. The line-current nominal (0.112 A) is the Chapter 5 bottom-up estimate of 3.24 W at 28.8 V; E1's allocation of 3.5 W gives 0.122 A, and 150 % of that is 0.182 A, the proposed trip level. The lower noise-floor limit (−3 dB) catches a loss of front-end gain, for example a failed LNA, which the current limits catch from the other side.

**Interpretation.** Half the list is health and half is performance, and the performance half needs context. A message rate of zero over the Sahara is normal; over the North Sea it is an anomaly. Table 15.2 therefore puts the message rates under event logic with a region condition and leaves the trending of the CRC-failure ratio to the ground. The bracketed limits rest on assumptions about parts (LNA current spread, SEU rate, oscillator stability) and should be replaced by the flight unit's acceptance-test values before launch, which is part of the verification hand-over.

### 15.4.3 On-board monitoring and FDIR

On-board action is justified for the conditions below, because they can damage the payload or the bus faster than the ground can react.

- **Overcurrent on the `rf_payload` line**, the signature of a single-event latch-up in the RFIC or FPGA (Chapter 5). The EPS trips the line at the threshold within its 50 ms trip time (`simulation.yaml` eps.overcurrent) and raises an event; the ground power-cycles the payload after reviewing the event (Section 15.6).
- **Board temperature above the red limit.** The payload application commands STANDBY, and if the temperature continues to rise, the line is switched off.
- **Bus undervoltage.** The load-shed function sheds `rf_payload` first (E1); the payload application need do nothing.

Everything else (a noise floor out of limits, a silent channel, a store filling faster than planned) is reported as an event and handled by the ground with a contingency card, because the right response depends on where the spacecraft is and what the plan was.

---

## 15.5 Commissioning and in-orbit calibration

### 15.5.1 Where the payload fits in commissioning

EOSAT-1's commissioning chain brings up power, thermal, attitude, link, computer and fault protection before the imager is switched on (O1, Chapter 15). The AIS payload joins the chain after the link verification and the computer checkout, and before or in parallel with the imager's power-on, because it needs the payload application and the downlink but no fine pointing. Its antennas are deployed in LEOP after the UHF dipole (E2, IR-OPS-01), so commissioning finds them deployed and verifies them.

### 15.5.2 Worked example WE15.3: the AIS payload commissioning card

The card below is written in the format of the EOSAT-1 procedures that O1 prints, with an entry state, prerequisites, steps with telecommands and verifications, GO/NO-GO points and an exit state. Its identifier, command function codes and the line index are proposals.

---

**COM-0xx (proposed): AIS Payload Commissioning**
**Subsystem:** RF payload (EOSAT-1/AIS variant)
**Phase:** COMMISSIONING
**Position:** PAY, with EPS/TCS and TT&C
**Entry state:** COM-007 (OBC checkout) and COM-006 (link verification) completed; `rf_payload` line OFF; both VHF monopoles released in LEOP; AOCS in NOMINAL; downlink LOW.

**Purpose.** Switch on the AIS payload, confirm its health, confirm both antennas are deployed and connected, measure the in-orbit noise floor and the internal calibration, decode the first messages, and record the baselines that routine operations will trend.

**Prerequisites.**
- [ ] `eps.bat_soc` > 70 %
- [ ] Pass remaining ≥ 10 min with Inuvik, Iqaluit or Svalbard, and the spacecraft predicted north of 60° N for at least 10 min of it
- [ ] UHF beacon and S-band transmitter states known and logged
- [ ] Segment 7 empty (read `payload` memory catalogue)
- [ ] Payload engineer on console

**Step 1. Power on to STANDBY.**
TC: `EPS_POWER_ON(line_index = rf_payload)`.
Verify: `rfp.line_current` (0x0D0B) between 0.02 and 0.06 A within 10 s (boot: about 0.94 W in STANDBY, 0.033 A).
Verify: `rfp.mode` (0x0D00) = 1 (STANDBY) within 60 s; `rfp.last_cmd_status` (0x0D0F) = OK.
Verify: `rfp.board_temp` (0x0D01) inside the yellow band.
GO/NO-GO: payload booted and healthy.

**Step 2. Antennas and LNAs.**
TC: `HK_REQUEST(sid = 13)`.
Verify: `rfp.ant_deployed` (0x0D0A) = 0b11.
Verify: `rfp.lna_x_current` (0x0D02) and `rfp.lna_z_current` (0x0D03) inside the yellow band.
IF NOT: an LNA outside its band, go to the contingency card for a failed front end (Section 15.6.2); an antenna flag clear, stop and convene the deployment review.
GO/NO-GO: both front ends powered, both antennas reported deployed.

**Step 3. Receive and first decode.**
TC: `RFP_SET_CHANNELS(mask = AIS1 | AIS2)`; `RFP_SET_MODE(mode = 2)`.
Verify: `rfp.mode` = 2 (RECEIVE) within 10 s; `rfp.line_current` between 0.10 and 0.15 A.
Verify: `rfp.msg_rate_ch1` (0x0D04) and `rfp.msg_rate_ch2` (0x0D05) > 0 within 5 min over sea.
Verify: `rfp.store_fill` (0x0D08) increasing.
GO/NO-GO: messages decoded on both channels.

**Step 4. Noise floor with the spacecraft quiet.**
Action: with the S-band transmitter and UHF beacon off for 60 s (TT&C), record `rfp.noise_floor_ch1` and `rfp.noise_floor_ch2` (0x0D06, 0x0D07).
Verify: both within the yellow band about −128.6 dBm; difference between channels < 1 dB.
Action: repeat with the beacon keying and with the S-band transmitting; record the rise. A rise above 1 dB is reported to the payload engineer (IR-RF-02 in-orbit check).
GO/NO-GO: noise floor consistent with the ground baseline.

**Step 5. Internal calibration.**
TC: `RFP_CALIBRATE(duration_s = 60)` over land or empty sea.
Verify: noise floor rises by 5.2 ± 0.5 dB [tolerance to be set from the acceptance test] and returns to the Step 4 value after the mode returns to STANDBY.
Action: record the rise as the in-orbit Y-factor baseline.
GO/NO-GO: calibration path working.

**Step 6. Playback and product check.**
TC: play back segment 7 on the next HIGH pass.
Verify on the ground: records decode, every field present (IR-DAT-01), receive times within 10 ms of the predicted Doppler-corrected arrival for ships with known positions (IR-DAT-02, statistical).
GO/NO-GO: end-to-end chain verified.

**Step 7. Hand-over.**
TC: load the first routine schedule of time-tagged `RFP_SET_MODE` commands; leave the payload in STANDBY.
Action: file the baselines (STANDBY and RECEIVE currents, LNA currents, noise floor per channel with the spacecraft quiet and with each transmitter, calibration rise, message rates per region) in the commissioning report.
**Exit state:** payload in STANDBY on the routine schedule; baselines recorded; long-range channels enabled if P2-DR-08 has been adopted.

---

*[Source: card format of the EOSAT-1 procedures (`procedures/commissioning/first_light.md`) as printed in O1; parameter IDs and modes from EOSAT1_EXTENSIONS E7; limits from Table 15.2]*

The card follows O1's card rules. Each step verifies before the next is sent. The steps that cannot be undone or that change the spacecraft's state for other positions (transmitters off in Step 4) are coordinated with the positions that own them. And the card ends by recording baselines, because the contingency cards for this payload judge a fault by comparison with them.

### 15.5.3 In-orbit calibration after commissioning

The commissioning baselines start three records that routine operations extend: the weekly CALIBRATE rise (front-end noise temperature), the noise floor mapped against position (antenna temperature and interference), and message statistics by region (sensitivity and collision environment). Chapter 14 (Section 14.8) explains what each measures. The schedule matters less than the consistency: the same mode, region type, transmitter state and duration each time, so that a change in the number means a change in the payload.

---

## 15.6 Performance trending and anomaly handling

### 15.6.1 Trending

The trend of a payload is the long-term record of its baselines, and the useful trends for an RF receiver are those that separate the receiver from its environment.

- **Calibration rise** at constant board temperature tracks the front end's own noise temperature. A slow fall means the receiver noise is rising (the rise is $10\log((T_\mathrm{sys} + T_\mathrm{cal})/T_\mathrm{sys})$, so it shrinks as $T_\mathrm{sys}$ grows), for example from radiation damage to the LNA; a step means a part has changed.
- **Noise floor over a reference region** (for example the open Southern Ocean, away from shipping and populated coasts) tracks the antenna temperature and any slow change in the antenna or its connection.
- **Ratio of messages decoded on the two antennas' channels** for the same ships tracks antenna degradation: the two monopoles see the same ships with different patterns (Chapter 3), so a falling ratio points at one antenna or one front end.
- **Fraction of decoded messages from ships near the footprint edge**, using the positions in the messages, tracks sensitivity directly, because those messages arrive at the weakest levels.

A trend is judged against its statistical noise. Weekly calibration rises measured over 60 s in 25 kHz have a statistical spread of a few hundredths of a decibel (Chapter 14), so a change of 0.1 dB over months is detectable; message statistics vary with traffic, so they are compared over the same regions and seasons.

### 15.6.2 Anomalies and contingency cards

O1's method for anomalies (observe, make safe, diagnose, recover, record) applies to a payload as to a subsystem (O1, Chapter 17). The cards the AIS payload needs are few, and each is the response to a limit or event of Table 15.2.

- **Line overcurrent trip (suspected latch-up).** Confirm the trip event and the line state; leave the payload off for at least one orbit; review the board temperature and the SEU counter before the trip; power on to STANDBY with the line current watched; if the trip recurs, stop and convene an anomaly review. The card's first step does nothing to the payload, because the EPS has already made it safe.
- **Noise floor above red.** Check the spacecraft's transmitter states and the region (a rise over a known interference region is attributed to the environment and raises no fault); compare the two channels and the two antennas; run CALIBRATE to separate front end from antenna; if the front end is normal, record and map the interference.
- **Silent channel.** Check the channel mask and the mode; check the noise floor (a silent channel with a normal floor points at the demodulator or the configuration, with a low floor at the front end); reload the FPGA configuration if the SEU counter shows corrections around the time the channel went silent.
- **Store filling faster than planned.** Compare the message rate with the region's history; if a capture is active outside the plan, stop it; if the traffic is real, the plan underestimated it, and the planner's rate table needs updating.

Each card ends with the payload back on its routine schedule or in a stated safe configuration, and with the event recorded in the anomaly log for the trend review.

---

## 15.7 Data products, latency and users

### 15.7.1 Products

Chapter 6 defined the AIS products: the decoded-record stream, a latest-position product per vessel, tracks and statistics. Operations adds two obligations to them. Each product carries its provenance (the payload configuration, the demodulator software version and the calibration in force at the time of reception), so that a later change can be traced in the data. And each product carries its latency, the time from reception to delivery, so that users can judge its fitness for their purpose.

### 15.7.2 Latency

WE15.1 shows that with HIGH playback of AIS first, the median latency of a decoded record is 1.5 minutes and the 95th percentile 43.5 minutes, because the northern stations see the spacecraft for most of the high-latitude receive time. These numbers are latency to the ground segment; ground processing and distribution add to them before a user sees the record. For a detection in the Beaufort Sea, Chapter 6 found that a station (almost always Inuvik) is in view for 81 % of the time the target is, so most such detections can reach the ground in the pass in which they are made.

Users differ in what they need. Statistics for fisheries management, environmental studies and traffic analysis accept latencies of hours to days. Search and rescue, maritime security and the monitoring of vessels in ice want minutes. A mission that serves the second group keeps AIS first in the playback order and plans its regions so that most reception happens with a station in view, which for EOSAT-1's network is the natural behaviour of a high-latitude plan.

---

## 15.8 Licences and data policy in operations

### 15.8.1 Spectrum

A receive-only AIS payload transmits nothing in the maritime band, so it needs no assignment for the payload itself; the spacecraft's TT&C transmitters carry the assignments that the mission already holds (Chapter 1, L1) [ITU-RR2024]. In operations this has one consequence for the payload team: changes to the downlink plan that the payload drives (more HIGH passes, longer passes) stay within the TT&C assignment's conditions, and a proposal for a dedicated payload downlink (the X-band of Chapter 13, for example) is a new filing.

### 15.8.2 Remote sensing and data handling

Whether a receive-only AIS payload falls under Canada's Remote Sensing Space Systems Act depends on whether receiving and decoding emissions from ships counts as sensing the surface of the Earth by electromagnetic waves, which Chapter 1 left as an argued question for the regulator [RSSSA]. Operations must work to whichever answer the mission receives: if the Act applies, the licence conditions on control of the system and on distribution of raw and processed data become operational procedures, with records that show who received what and when.

AIS messages are broadcast for safety and received by anyone with a VHF receiver, but the aggregated picture from orbit is a different thing: a global record of vessels' movements over time. Some of those vessels are small craft that identify private owners. A data policy therefore states who receives which products, at what latency and resolution, how long raw records are kept, and how requests to withhold or delete data are handled. These are decisions for the mission owner under the applicable law (L1, *Space Law, Licensing and Export*). The payload team's operational duty is to make the policy enforceable: products tagged with their access class, distribution logged, and retention applied by the ground segment, not left to the users.

### 15.8.3 Hand-over

The payload is handed to operations when the operations team holds everything it needs to fly it without the payload engineer in the room: the operations concept and mode rules (Section 15.2), the planner's rate tables and the region definitions (Section 15.3), the housekeeping list with limits and their bases (Table 15.2), the commissioning card and the contingency cards, the ground baselines from Chapter 14 and the in-orbit baselines from commissioning, the trending definitions (Section 15.6), and the product and data-policy rules (Sections 15.7–15.8). The hand-over review checks each item against the verification control document of Chapter 14, so that the last line of verification and the first line of operations are the same document.

---

## Summary

An RF payload is operated through the same machinery as the rest of the spacecraft: a position, cards, housekeeping with limits, a planner and a commissioning chain. EOSAT-1/AIS fits O1's framework with five modes that mirror the imager's, a handful of proposed commands under an `RFP_` prefix, a new power line shed first, and a housekeeping structure in the reserved range 0x0D00–0x0D0F, proposed as SID 13 at 8 s.

A day of operations with reception north of 45° N (WE15.1) puts the payload in RECEIVE 25 % of the time, produces 12.0 MB of decoded records, uses 6.1 % of the day's HIGH capacity (48.9 % with 20 images), and costs 1.58 W orbit-average, leaving a 20.6 W margin. Because the northern stations see the spacecraft for more than half of the receive time, the store never holds more than 0.43 MB of AIS and the median latency is 1.5 minutes (95th percentile 43.5 minutes, maximum 81.2 minutes, close to the network's longest gap). Continuous reception raises the combined payload share to 67 % of HIGH, which fits and makes the receive duty the planner's main lever.

Housekeeping limits come from the design analyses: the noise-floor limits at +3 and +6 dB correspond to antenna temperatures of about 690 K and 1480 K; the line-current trip at 0.182 A is 150 % of E1's allocation. Overcurrent, overtemperature and undervoltage are handled on board; everything else goes to the ground with a contingency card. The commissioning card (WE15.3) powers the payload, confirms its antennas and front ends, decodes its first messages, measures the noise floor with the spacecraft quiet and transmitting, runs the internal calibration and records the baselines that trending and the contingency cards use. Licences and data policy become operational duties: products tagged with access class and provenance, distribution logged, retention enforced.

---

## Problems

**15.1** What receive duty cycle keeps decoded AIS at the A4 rate within the payload capacity of LOW alone (30.9 MB/day, Chapter 5)? What does that duty mean for a mission that wants to stop using HIGH passes for AIS?

**15.2** Write a contingency card, in the format of WE15.3, for a suspected single-event latch-up of the AIS receiver: entry condition, immediate actions, diagnosis, recovery and exit state. Which steps must wait for a ground decision, and why?

**15.3** Propose a trending metric that would detect a slow degradation of the +Z monopole (for example a cracked tape spring that shortens its effective length). Which housekeeping parameters and which record fields does it use, and how would you separate it from a change in traffic?

**15.4** Using the WE15.1 plan, estimate the latency of a detection made in the Beaufort Sea when AIS is played back on HIGH passes only. Explain the result with reference to the station network.

**15.5** A government user asks for raw AIS records with 15 min latency; a research user asks for daily statistics; a commercial user asks for all records without restriction. Write the data-policy rules that the ground segment would enforce for each, and say which of them depend on the answer to the RSSSA question of Chapter 1.

**15.6** What energy per orbit does the payload draw under the WE15.1 plan, and how does it compare with continuous RECEIVE (5.51 Wh, NUMBERS H6)?

**15.7** The noise floor on AIS 1 sits 3.5 dB above its baseline over the North Atlantic and at baseline elsewhere; the calibration rise is unchanged. Which limit does it cross, what antenna temperature does it imply for the filtered front end, and what is the most likely explanation?

**15.8** With continuous reception, AIS and imagery take 67 % of the HIGH capacity. How many more 4 MB images per day could the plan accommodate before HIGH is full, assuming the day's capacity of 196.2 MB?

### Answers

15.1 30.9/48.0 = 64.4 %. AIS would then need no HIGH time at all, at the cost of switching the receiver off over a third of the orbit, and the LOW passes would carry little else.
15.2 Open; the card should leave the line off for at least one orbit before any action and wait for a ground decision before power-on, because a repeated latch-up risks permanent damage and the decision depends on the event history.
15.3 Open; for example the ratio of messages decoded per antenna for the same MMSIs, or the RSSI difference between the antennas for ships near nadir, trended over the same regions and seasons.
15.4 The script finds a median and 95th-percentile latency of one 10 s step (0.2 min): Inuvik is in view for almost all of the time the spacecraft is over the Beaufort Sea, so records leave in the same pass.
15.5 Open; the commercial request and the raw-record request are the ones whose conditions depend on whether the Act applies.
15.6 2.49 Wh per orbit, 45 % of the 5.51 Wh of continuous RECEIVE.
15.7 It crosses the yellow limit (+3 dB). $T_\mathrm{ant} = 10^{0.35} \times 397.9 - 107.9 \approx 783$ K. With the calibration rise unchanged the front end is healthy, so the rise is in the antenna's view: man-made noise or in-band interference from the populated coasts and shipping of the North Atlantic.
15.8 196.2 − 48.0 − 83.9 = 64.3 MB, about 15 more images of 4 MB.
