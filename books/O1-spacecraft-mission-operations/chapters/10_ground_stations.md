# Chapter 10 — Ground Stations and Networks

> **Recommended background.** ECSS-E-ST-70C (Ground systems and operations), clause 5.6.2 (ground-station readiness and data-flow tests); NASA, *State-of-the-Art of Small Spacecraft Technology*, Chapter 11, §11.3–§11.4 (frequency licensing; ground networks and ground station as a service). This chapter builds on the ground-station components, contact geometry and network sizing of *Concurrent Spacecraft Design* Chapter 17 and on the pass predictions of Chapter 9. It treats the radio link only at operations level: what to choose, what to read on a display, and what to do when the link fails. The physics of the link, the receiver and the modulation belongs to the companion volume *Signals from Space*.

The ground station is where the spacecraft's radio meets the operations team's computers, and on most missions it is the part of the system the operations team controls least. Stations are often owned by someone else, shared with other missions, and run by automation at the far end of a network. This chapter covers how passes are booked, how a station is configured for each pass, how a team works with several stations and with commercial and volunteer networks, and how to decide, when a pass goes silent, whether the fault is on the ground or in space.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the EOSAT-1 ground network and explain how station priorities and set-up times shape the booking of passes
2. List the items of a per-pass station configuration and explain how each depends on the spacecraft's mode and the pass geometry
3. Compare operator-owned, commercial and volunteer ground networks for a small mission, including their licensing and data terms
4. Coordinate a pass that involves more than one station, keeping a single command authority
5. Apply a structured triage to a silent or failing pass to decide whether the fault is in the ground segment or the spacecraft
6. Read the operational link indicators (lock states, signal strength, Eb/N0, link margin, bit error rate) and act on them

Vendor products and services are named in this chapter as representative examples; no endorsement is implied.

---

## 10.1 The station from the operator's view

For each pass a ground station must point its antenna along the predicted track, receive and demodulate the downlink, decode the frames and pass the packets to the mission control system, and, if the pass carries an uplink, modulate and transmit the telecommands. It must also record what it received, report its own health, and measure range and Doppler if the mission uses them for orbit determination.

The operations team sees the station through two channels: the telemetry and telecommand data that flow through it, and the station's monitor-and-control status, which reports whether its antenna, receivers, amplifiers and reference oscillator are healthy. A good control room shows both side by side, because a fault in either looks the same on a telemetry display: nothing arrives.

### 10.1.1 The EOSAT-1 network

EOSAT-1 uses five high-latitude S-band stations (Table 10.1). All five are real facilities, used here by their public locations; the antenna sizes and figures of merit are the simulator's configuration values for EOSAT-1 and are not taken from the operators' published specifications. The spacecraft's routine link is S-band, with the uplink at 2025 MHz and the downlink at 2200 MHz; it also carries a separate UHF beacon transmitter at 437.5 MHz.

**Table 10.1** — The EOSAT-1 ground network (simulator configuration at the baseline commit; contact statistics from Chapter 8, Table 8.1).

| Station | Latitude | Antenna (m) | G/T (dB/K) | Elevation mask (°) | Planning priority | Passes per day |
|---|---|---|---|---|---|---|
| Svalbard | 78.2° N | 11.3 | 21.5 | 5 | 100 (highest) | 13.0 |
| Troll | 72.0° S | 7.3 | 18.5 | 5 | 90 | 11.0 |
| Inuvik | 68.3° N | 13.0 | 22.0 | 5 | 80 | 10.5 |
| O'Higgins | 63.3° S | 9.0 | 20.0 | 5 | 60 | 8.0 |
| Iqaluit | 63.7° N | 9.0 | 20.0 | 5 | 50 | 9.0 |

<!-- FIG: Station network map. Polar projections (north and south hemispheres side by side) showing the five EOSAT-1 stations with their 5° visibility footprints for a 513 km orbit, labelled with passes/day. Overlay one day of ground track (thin line). Mark the LEOP/commissioning pair (Iqaluit, Troll) distinctly. Data source: orbit.yaml station list and TLE; footprint radius from 5° mask at 513 km; pass counts from scripts/D3_calc.py. House style, greyscale-safe. -->

![Figure 10.1](figures/out/fig_b2_10_1_station_network.png)

**Figure 10.1** — The EOSAT-1 ground network. Visibility footprints at a 5° mask for the five stations, two in the Arctic and Canadian North, one in Svalbard and two in Antarctica, with one day of ground track. Because the orbit is polar, every high-latitude station sees the spacecraft on most revolutions.

The network is high-latitude by design. A polar orbit crosses both polar regions on every revolution, so a station near a pole sees the spacecraft many times a day, while an equatorial station sees it only a few times. Svalbard, the most northerly, has the most passes and the highest median peak elevation, which is why it has the highest planning priority. The LEOP and commissioning cards name only two of the five, Iqaluit and Troll, which give 40 passes in 48 hours, alternating north and south. Routine operations use all five.

---

## 10.2 Booking and scheduling stations

### 10.2.1 Who owns the antenna

A small mission can obtain station time in three ways.

- **Own stations.** A university or company station dedicated to the mission. Full control and no booking conflicts, but one station gives few passes, and the team must operate and maintain it.
- **Agency or institutional networks.** Stations shared under agreements, often with formal booking procedures and lead times.
- **Commercial networks and ground station as a service.** Antenna time bought per pass or per minute from a provider with stations around the world. NASA's survey of small-spacecraft ground systems lists established commercial networks such as KSAT, SSC and SANSA alongside service models such as AWS Ground Station, Leaf Space and ATLAS Space Operations, which sell antenna time as a managed, pay-as-you-go service.

Most missions mix them: an own station for routine commanding, a commercial network for extra downlink and for LEOP, when every pass matters.

*[Source: NASA, State-of-the-Art of Small Spacecraft Technology, 2026 edition, Chapter 11, §11.4.1–§11.4.2]*
*[URL: https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations]*

### 10.2.2 Onboarding

Before a station can support a pass, the spacecraft must be onboarded to it: the station needs the spacecraft's frequencies, modulation, coding, data rates and polarisation; the regulator must have licensed the station to communicate with the spacecraft on those frequencies; and the end-to-end data path must be tested. AWS's public documentation describes the steps for its service: data collection, technical validation, spectrum licensing, and integration and testing. The same steps apply, under other names, to any network. Spectrum licensing is the slowest step, and it must start early in the project, long before launch.

*[Source: AWS Ground Station User Guide, "How AWS Ground Station works"]*
*[URL: https://docs.aws.amazon.com/ground-station/latest/ug/how-it-works.html]*

ECSS-E-ST-70C makes the same point from the operations side: the validation campaign before launch includes mission readiness tests of the ground stations and data-flow tests of every interface. A station that has never received a frame in the spacecraft's real format is not ready, however good its antenna.

### 10.2.3 Booking

Booking turns pass predictions into reservations. The flight dynamics pass predictions (Chapter 9) go to the station or the network's scheduling system, which allocates an antenna for each requested pass. A commercial service may answer within minutes; an agency network may need days or weeks. Either way the booking is a request until confirmed, and the plan must not depend on a pass that is not yet confirmed.

Three planning attributes of each station shape the booking.

- **Priority.** When passes from two stations overlap, the planner prefers the higher-priority station. EOSAT-1's planner ranks the stations by their number of passes and their typical peak elevation (Table 10.1).
- **Set-up and tear-down time.** A station needs time before AOS to configure and point, and time after LOS to release the antenna for the next user. EOSAT-1's planner books 60 s before and 30 s after each pass. Two back-to-back passes on one antenna for two different spacecraft can be impossible even though they do not overlap.
- **Capabilities.** Bands, uplink capability, maximum data rate and the elevation at which the high rate can be held. EOSAT-1's planner allows high-rate dumps only above 10° at every station.

A booking also has a cost, in money or in goodwill. A team that books every pass and uses a third of them will find itself last in the queue when it needs a pass urgently.

### 10.2.4 After the pass

A commercial service reports a status for each completed contact. AWS's documentation, for example, distinguishes a contact completed without error from one that failed through a service error and one that failed through a customer error. The operations team checks every pass against such a report and against its own pass report (Chapter 11), and records the station's share of any data loss. Station performance over months is a trend like any other.

---

## 10.3 Configuring a station for a pass

### 10.3.1 The configuration items

**Table 10.2** — Items of a per-pass station configuration and what they depend on.

| Item | Depends on | EOSAT-1 example |
|---|---|---|
| Antenna pointing (programme track from predictions, or autotrack on the signal) | Orbit prediction; station capability | Programme track from a prediction less than a few hours old |
| Downlink frequency and Doppler correction | Spacecraft frequency; range rate over the pass | 2200 MHz, Doppler up to about ±52 kHz on a high pass |
| Uplink frequency and Doppler pre-compensation | Spacecraft receiver; range rate | 2025 MHz, about ±48 kHz |
| Polarisation | Spacecraft antenna | As onboarded |
| Modulation, coding and data rate | Spacecraft mode and rate tier | 1 kbit/s safe rung; 16 kbit/s routine rung; 128 kbit/s high rung during dumps |
| Uplink rate and transmit power | Spacecraft receiver; link budget | 4 kbit/s telecommand uplink |
| Recording | Mission policy | Record every pass, including passes with no expected data |
| Ranging (if used) | Orbit determination plan | — |

The configuration is usually stored as a profile per spacecraft mode: a LEOP profile, a safe-mode profile, a routine profile and a dump profile. AWS calls its equivalent a mission profile and notes that one spacecraft can use several for different operating postures. The profile chosen for a pass must match the mode the spacecraft will be in, which is not always the mode it was in at the last pass.

### 10.3.2 Following the rate ladder

EOSAT-1's downlink rate changes during a pass. The spacecraft normally transmits at the routine 16 kbit/s rung; a dump raises it to 128 kbit/s, and the end of the dump lowers it again. In safe or boot-loader states the spacecraft may be at the 1 kbit/s rung. The station's receiver must follow each change, either because the station detects the new rate or because the pass plan tells the station to switch at a planned time. A rate change that the spacecraft makes and the station does not follow looks exactly like a link failure.

Each step up the ladder costs link margin, because the energy per bit falls as the rate rises: about 12 dB from 1 to 16 kbit/s and about 10.5 dB from 16 to 128 kbit/s (9 dB of the second step is the rate; 1.5 dB is the high rung's weaker coding). The high rung is therefore reserved for the part of the pass above 10°, where the range is shorter and the margin larger.

### 10.3.3 The transmitter hold

EOSAT-1's S-band transmitter is held on for 300 s after every telecommand the spacecraft accepts, and the hold is re-armed by each new command. One operational consequence is that a pass that starts with no signal may only need a command to wake the transmitter; the card for no telemetry at pass start (CTG-019) is built around this, so that its early blind housekeeping request also keys the transmitter. Another is that a long activity in a pass, such as a 330 s dump, must keep commanding at intervals shorter than 300 s. EOSAT-1's dump sequence includes a mid-dump link check for exactly this reason. The hold also means that the transmitter is not energised for most of the orbit, which saves power and spectrum.

### 10.3.4 Station ready

Before AOS, whoever holds the ground-station duty (Chapter 4 maps it onto the seven consoles) confirms on the loop that the station is configured, pointed and recording, and that its monitor-and-control status shows no fault. "Station ready" is a precondition of the pass start-up card (NOM-001), and a pass should not start without it. If the station is not ready, the Flight Director decides whether to wait, to move the pass to another station, or to give it up.

---

## 10.4 Working with several stations and networks

### 10.4.1 Overlapping passes and handover

With five high-latitude stations, EOSAT-1's passes sometimes overlap: two stations see the spacecraft at once. Overlap lengthens the effective contact and lets a second station check whether a problem seen at the first is local. It also raises two questions the team must answer before the pass.

- **Who uplinks?** Only one station transmits telecommands at a time, and only one command source in the control room is active. The pass plan names the uplink station; the other station receives only. Two uplinks at once can garble both, and two command sources can send conflicting commands.
- **When does the handover happen?** If the pass moves from one station to the other, the plan states the handover time, normally when the second station is well above its mask and locked, and the TT&C console confirms lock on the new station before the old one stops.

### 10.4.2 Merging data from several stations

When two stations receive the same downlink, the control system receives the same packets twice; when a pass moves between them, packets near the handover may be missing from both. The ground system must merge the streams, remove duplicates by packet sequence count and time, and record which packets came from which station. Chapter 11 discusses how the archive handles this; on the station side, the station identity must be kept with every packet.

### 10.4.3 Cross-support standards

Agencies support each other's missions through cross-support standards. The CCSDS Space Link Extension (SLE) services let a mission control system connect to another organisation's station over a network and receive or send data as if the station were its own, without changing either side's internal systems. The reference model for these services is published as ISO 15396. Larger commercial networks and agency networks offer SLE; many small-satellite services offer their own interfaces instead. A mission that may need agency support in an emergency should check, before launch, whether its ground system can speak to the agency's stations.

*[Source: ISO 15396:2007, Space data and information transfer systems — Cross support reference model — Space link extension services]*

### 10.4.4 Volunteer networks: SatNOGS

SatNOGS is an open-source, volunteer network of ground stations coordinated by the Libre Space Foundation. Station owners around the world run small receiving stations, and anyone with an operational station in the network can schedule observations on the others. Observations are public, and the data are distributed under the Creative Commons Attribution-ShareAlike licence (CC BY-SA 4.0).

For a small mission, a volunteer network offers something no single station can: reception from many places, including over oceans and regions where the mission has no station, and independent confirmation that the spacecraft is transmitting. In LEOP, a volunteer station's recording of the beacon can be the first evidence that the spacecraft is alive.

The network's terms set its limits.

- **Licensing.** SatNOGS's own guide for satellite operators notes that it is best suited to educational, research, non-profit, experimental and amateur missions. A mission that uses amateur frequencies needs frequency coordination through the International Amateur Radio Union, normally requested through the national amateur body, which the guide says usually takes six months to a year. A mission on non-amateur frequencies needs a space service licence from its national regulator, finalised through the ITU.
- **Openness.** Observations are public and openly licensed. A mission whose downlink must not be public cannot use the network for that downlink, and should assume that anything it transmits on a frequency the network listens to will be recorded and published.
- **Integration.** For the network to decode a spacecraft's signal, the operator adds the satellite and its transmitters to the SatNOGS database and supplies a decoder for its frame format.

EOSAT-1's S-band link is a non-amateur link received by its own five stations. Whether volunteer stations could usefully listen to its UHF beacon depends on how that beacon is licensed and documented. Any mission should decide before launch whether volunteer reception is wanted, and license and document the beacon accordingly.

*[Source: SatNOGS Network, "About"; SatNOGS Wiki, "Satellite Operator Guide"]*
*[URL: https://network.satnogs.org/about]*

**Table 10.3** — Comparison of station options for a small mission.

| | Own station | Commercial network or service | Volunteer network (SatNOGS) |
|---|---|---|---|
| Control over scheduling | Full | By booking; usually good | Shared; scheduling rights tied to owning a station |
| Passes per day | Few (one location) | Many (global) | Many, variable quality |
| Uplink | Yes | Usually, if licensed | Do not plan on it; use the network for reception |
| Data terms | Own | Contractual | Public, CC BY-SA 4.0 |
| Licensing burden on the mission | Station and space licences | Space licence; provider holds station licences | Amateur coordination or space licence; open documentation |
| Typical use | Routine commanding and downlink | Extra downlink, LEOP support, redundancy | Beacon monitoring, LEOP confirmation, independent check |

---

## 10.5 Ground or spacecraft?

When a pass goes silent, the first question to ask is whether anything is wrong with the spacecraft at all. Experience across agencies says that a silent spacecraft is more often a ground problem: wrong pointing, wrong frequency, wrong rate, a stale prediction, a failed amplifier at the station. *Concurrent Spacecraft Design* Chapter 18 states the rule as "rule out the ground first". This section turns the rule into a method.

### 10.5.1 The evidence

Each symptom points more strongly one way or the other (Table 10.4). The decision rests on the pattern of symptoms rather than on any single one.

**Table 10.4** — Symptoms of a failing pass and the side they point to.

| Symptom | Points to | Why |
|---|---|---|
| No carrier at the predicted AOS at one station, but another station or a volunteer station hears the spacecraft | Ground (first station) | The spacecraft is transmitting |
| No carrier anywhere at the predicted time; carrier appears later | Ground (orbit prediction) | A stale or wrong prediction moves AOS |
| Carrier visible on the spectrum but no lock | Ground configuration | Frequency, Doppler correction or rate mismatch |
| Lock achieved but frames fail decoding | Ground configuration or low margin | Coding or rate mismatch; or the link is near its limit |
| Sudden drop to the noise floor in mid-pass after nominal telemetry | Ground equipment | Antenna, receiver or cabling failure; spacecraft faults rarely end a strong signal instantly |
| Gradual fade over a minute or more | Pointing, atmosphere, or spacecraft | Tracking error, weather at the station, spacecraft attitude or transmitter |
| Station status shows an equipment fault | Ground | The station is reporting it |
| The last telemetry received showed a transmitter or power-line fault, a low bus voltage or a safe-mode entry | Spacecraft | The spacecraft told you before it went quiet |
| Signal present, telemetry nominal, but telecommands are not acknowledged | Uplink: ground transmitter, uplink frequency, or spacecraft receiver | Downlink proves the spacecraft is alive; the uplink path is the question |

### 10.5.2 The method

<!-- FIG: Ground-versus-spacecraft triage tree for a silent or failing pass. Start: no lock at predicted AOS (or loss of signal mid-pass). Q1: station M&C healthy, pointing on current prediction (age within limit), configuration matches expected spacecraft mode? No → fix ground / switch station (CTG-020). Yes → Q2: does any other station or volunteer receiver hear the spacecraft? Yes → ground fault at first station. No → Q3: was the last telemetry nominal (bus voltage, TX line, PA, mode)? Not nominal → spacecraft contingency (CTG-019 spacecraft branch; EPS/safe mode cards). Nominal → Q4: blind command to key the transmitter (EOSAT-1 300 s hold) and connection test; response? Yes → recovered, investigate. No → continue CTG-019 walk (PA, antenna, redundant transponder); at the end of the pass, escalate (EMG-004 timeline if no contact persists). Data source: CTG-019 and CTG-020 card logic; Table 10.4. House style. -->

![Figure 10.2](figures/out/fig_b2_10_2_silent_pass_triage.png)

**Figure 10.2** — Ground-versus-spacecraft triage for a silent pass. The ground segment is checked first; a second receiver separates a station fault from a spacecraft fault; the last telemetry received says whether the spacecraft was healthy; only then are commands sent to the spacecraft, beginning with the least intrusive.

EOSAT-1's two cards for this situation follow the method in Figure 10.2.

The card for no telemetry at pass start (CTG-019) begins with the ground: is the station tracking with valid pointing, is the uplink transmitter on the right frequency and polarisation, is the Doppler pre-compensation applied, is there local interference or bad weather? Its preconditions require an orbit prediction propagated within the last 6 hours and at least 8 minutes of pass remaining, because a triage that cannot finish within the pass should not start. Only after the ground is confirmed does it send anything to the spacecraft. It starts with a blind housekeeping request, which also keys the transmitter for 300 s, then a connection test, and only then works along the spacecraft's radio chain: transmitter power line, power amplifier, antenna deployment, and finally a switch to the redundant transponder.

The card for a ground-station antenna failure (CTG-020) covers the other case: a link that was nominal and dropped suddenly and completely. Its first step reviews the last telemetry before the drop: signal strength, link margin, amplifier state and temperature. It uses the shape of the loss: a sudden drop to the noise floor suggests station equipment; a gradual decline suggests the atmosphere, pointing or the spacecraft. It then coordinates with the Flight Director to move to an alternate station and to replan the lost contact.

### 10.5.3 The commands you do not send

The most damaging response to a silent pass is to command the spacecraft into a different configuration because the ground could not hear it. A redundancy switch, a rate change or a reset sent "to see if it helps" changes the spacecraft's state without any telemetry to confirm what happened, and the next pass then starts from an unknown state. Every command sent during triage must be one whose effect can be seen at the next contact and that leaves the spacecraft no worse off if the cause was on the ground. The CTG-019 order, least intrusive first, follows this rule.

### 10.5.4 When the spacecraft stays silent

If no station hears the spacecraft for longer than the triage can explain, the event becomes an emergency. EOSAT-1's loss-of-communication card (EMG-004) sets out an escalating campaign over hours and days: focused attempts on polar passes, blind emergency commands timed to the spacecraft's own communication-loss timer, and a passive listening campaign of at least 30 days. Chapter 19 treats it. For the ground stations, the campaign needs every receiver the team can reach, which is one more reason to arrange commercial and volunteer support before launch rather than during an emergency.

---

## 10.6 The radio link at operations level

The link is designed before launch; the operator reads it, chooses among the configurations it allows, and recognises when it is failing. Table 10.5 lists what is read, in this book's terms; *Signals from Space* explains each quantity.

**Table 10.5** — Link indicators the operator reads, and EOSAT-1 card values.

| Indicator | What it says | EOSAT-1 card values |
|---|---|---|
| Carrier lock | The receiver has found and is tracking the carrier | Required for any further step |
| Bit synchronisation | The receiver has recovered the symbol timing | Required for decoding |
| Frame synchronisation | Frames are being found in the bit stream | Loss mid-pass is a pass-report item |
| Received signal strength (RSSI) | Power at the receiver | Follows the pass geometry, about −118 dBm overhead, −123 dBm at 30° and −130 dBm at the 5° mask; judged against the predicted profile, not a fixed floor |
| Eb/N0 | Energy per bit relative to noise | Above 10 dB when the link is active |
| Link margin | How far above the minimum the link is | Above 3 dB to start a downlink; above 2 dB to continue a dump |
| Bit error rate (BER) | Fraction of bits received in error | Below 10⁻⁵ when the link is active |
| Frame error rate at the station | Frames failing their checks | Below 10⁻⁶ during a dump |

These values interact with the pass geometry. Near AOS and LOS the range is long and the elevation low, and the margin is at its smallest; near closest approach it is at its largest. A margin that falls steadily through a pass where it should be rising points to a pointing error rather than to the spacecraft. A margin that falls by about 10.5 dB at a known time is the spacecraft stepping up the rate ladder, and the plan should have said so.

The operator's choices are limited and deliberate: which rate rung to use and when, which station and profile, whether to switch the spacecraft to its redundant transponder, and, on some spacecraft, the transmit power. Each choice is made from a card, and each is verified in telemetry. The data downlink card (NOM-003), for example, holds the dump if the margin is 3 dB or less at the start, waits 30 s for it to improve, tries the redundant transponder if it does not, and defers the dump if it still does not. During the dump it stops requesting data if the margin falls below 2 dB. Both numbers follow from the judgement that a downlink that might fail half way is worth less than a downlink postponed to a better pass, because a half-dumped product must be resumed later and the pass time spent on it is lost.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Station role | Point, receive, decode, transmit, record, report health; the team sees both data and station status |
| EOSAT-1 network | Five high-latitude S-band stations (Svalbard, Troll, Inuvik, O'Higgins, Iqaluit); 5° masks; priorities by pass count and elevation; LEOP uses Iqaluit and Troll |
| Booking | Own, institutional and commercial options; onboarding includes spectrum licensing; priority, set-up and tear-down, capabilities; a booking is a request until confirmed |
| Configuration | Profile per spacecraft mode: pointing, frequencies with Doppler (about ±52 kHz down, ±48 kHz up), modulation, rate, recording; the station must follow the rate ladder |
| Transmitter hold | EOSAT-1 holds its transmitter on 300 s after each accepted command; a silent pass may need a wake-up command; long activities keep commanding |
| Several stations | One uplink station and one command source; planned handover; merge and de-duplicate data; SLE for cross-support |
| SatNOGS | Volunteer, open-source network; public data under CC BY-SA 4.0; suited to educational and amateur missions; licensing and coordination needed |
| Ground or spacecraft | Rule out the ground first; use a second receiver; read the last telemetry; least intrusive commands first; never reconfigure blind |
| Link indicators | Lock states, RSSI (against the predicted profile), Eb/N0 (above 10 dB), margin (3 dB to start, 2 dB to continue), BER |

---

## Problems

1. **Network value.** Using Table 10.1 and the contact statistics of Chapter 8, estimate how many passes per day EOSAT-1 would have with only Svalbard, with Svalbard and Troll, and with all five stations. Explain why adding a southern station adds more than adding another northern one.

2. **Set-up time.** Two of EOSAT-1's Svalbard passes are separated by a pass of another spacecraft on the same antenna, which ends 50 s before EOSAT-1's AOS. With the planner's 60 s set-up and 30 s tear-down, can the antenna support both? What can the planner do?

3. **Profiles.** Define the station configuration profiles EOSAT-1 needs (at least LEOP, safe mode, routine and dump) and, for each, the rate rung, the uplink use and the recording policy. Which profile would you load for the first pass after an unexplained safe-mode entry, and why?

4. **Doppler.** Using the range rate of Chapter 9 §9.3.1, compute the downlink Doppler shift at closest approach and at the 5° mask for a high pass. Explain why the shift is zero at closest approach and what happens to a receiver that does not correct for it.

5. **Overlap.** Inuvik and Svalbard overlap for 2 minutes in the middle of a pass in which a dump is planned. Write the pass-plan entries for uplink station, handover time and data merging, and state what the TT&C console must confirm before the handover.

6. **Volunteer network.** A university 3U mission plans to use SatNOGS for all its downlink and an own station for commanding. List the licensing and coordination steps it must take, with their typical durations, and the data-openness consequences. Would the same plan work for a mission carrying commercially sensitive imagery?

7. **Triage.** At the predicted AOS at Troll, no carrier is seen. The prediction is 9 hours old. The last telemetry, 80 minutes earlier at Inuvik, was nominal. Write the triage steps in order, using Figure 10.2, and state at which step you would first send a command to the spacecraft and which command.

8. **Sudden loss.** In the middle of a dump at Svalbard, the signal drops from −118 dBm to the noise floor within one second. The station reports its antenna status as healthy. List the hypotheses in order of likelihood, the evidence that would separate them, and the decision the Flight Director must take about the remaining pass time.

9. **Margin decision.** At the start of a planned dump the link margin reads 2.6 dB and rising slowly; the pass has 6 minutes left above 10°. Using the downlink card's rules (§10.6), decide what to do at 0 s, 30 s and 60 s for the cases where the margin reaches 3.4 dB at 25 s, and where it stays at 2.8 dB.

---

## References

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clause 5.6.2. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 11, "Ground Data Systems and Mission Operations", NASA Ames Research Center, 2026 edition, §11.3–§11.4. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations)
3. Amazon Web Services, *AWS Ground Station User Guide*, "How AWS Ground Station works" (web documentation, accessed November 2026). [https://docs.aws.amazon.com/ground-station/latest/ug/how-it-works.html](https://docs.aws.amazon.com/ground-station/latest/ug/how-it-works.html)
4. ISO, *Space data and information transfer systems — Cross support reference model — Space link extension services* (ISO 15396:2007), ISO, 2007 (published by BSI as BS ISO 15396:2007). [https://knowledge.bsigroup.com/products/space-data-and-information-transfer-systems-cross-support-reference-model-space-link-extension-services](https://knowledge.bsigroup.com/products/space-data-and-information-transfer-systems-cross-support-reference-model-space-link-extension-services)
5. Libre Space Foundation, *SatNOGS Network*, "About" (web page, accessed November 2026). [https://network.satnogs.org/about](https://network.satnogs.org/about)
6. Libre Space Foundation, *SatNOGS Wiki*, "Satellite Operator Guide" (web page, accessed November 2026). [https://wiki.satnogs.org/Satellite_Mission_Guide](https://wiki.satnogs.org/Satellite_Mission_Guide)
7. International Amateur Radio Union, "Amateur Radio Satellite Frequency Coordination" (web page, accessed November 2026). [https://www.iaru.org/wp-content/uploads/2020/02/Amateur-Radio-Satellite-Frequency-Coordination.html](https://www.iaru.org/wp-content/uploads/2020/02/Amateur-Radio-Satellite-Frequency-Coordination.html)
8. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 17 and 18.
