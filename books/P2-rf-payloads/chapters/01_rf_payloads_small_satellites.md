# Chapter 1 — RF Payloads on Small Satellites

> **Recommended background.** D1, *Concurrent Spacecraft Design*, Chapter 8 (budgets and margins) and Chapter 11 (link budgets); NASA, *State-of-the-Art of Small Spacecraft Technology*, Chapter 9 (Communications) [NASA-SOA2026]. This chapter introduces the payload classes treated in the rest of the book, sets out what a radio-frequency payload asks of the spacecraft that carries it, and defines the flight example used throughout: EOSAT-1 hosting an AIS receiver.

A radio-frequency (RF) payload is an instrument whose measurement arrives as an electromagnetic wave below the infrared, picked up by an antenna and turned into a voltage by a receiver. Small satellites carry more of these than any other kind of instrument apart from cameras. Some listen to signals that ships and aircraft broadcast for their own purposes; some measure the faint thermal noise that the atmosphere and the ocean emit; some send out their own pulses and record the echoes. All of them share one chain of parts (antenna, front end, converter, processor) and one set of demands on the bus: power, a place for the antenna, a quiet electromagnetic environment, storage, downlink and a licence.

This chapter classifies RF payloads by what they observe, looks at what has flown on small satellites, and writes down the contract between a hosted RF payload and its bus. It then introduces EOSAT-1/AIS, the design-study variant that threads through Chapters 1–7 and 14–15.

## Learning objectives

By the end of this chapter, you will be able to:

1. Classify an RF payload as a receiver of opportunity, a passive radiometer, a bistatic radar or a monostatic radar, and name the observable each class measures.
2. List the bus resources an RF payload draws on (mass, power, volume, antenna real estate, pointing, data storage, downlink, electromagnetic environment, frequency licence) and quantify each for EOSAT-1.
3. Write a payload–bus interface requirement set for a hosted RF payload and allocate verification methods to it.
4. Explain how ITU allocations, national licensing and remote-sensing law constrain the choice of payload.

---

## 1.1 What makes a payload "RF"

### 1.1.1 Receivers of opportunity, passive sensors and radars

Every RF payload measures some property of a wave that reaches its antenna. The useful way to sort them is by where that wave came from and what the mission wants to learn from it. Figure 1.1 shows the four classes used in this book.

![Figure 1.1](figures/out/fig_P2_1_1_taxonomy.png)

**Figure 1.1** — Four classes of RF payload, what each measures, and small-satellite examples treated in this book. The first three classes only listen; only the monostatic radar transmits, which changes its licensing and its power budget.

*[Source: examples from PRANAJAYA2009, NARHEIM2011, ERIKSEN2019, ALMINDE2014, DELOVSKI2014, ANTHES2008, BLACKWELL2018, REISING2019, RUF2016, EOP-ICEYE]*

A **receiver of opportunity** picks up a signal that someone else transmits for another purpose. Ships broadcast the Automatic Identification System (AIS) so that nearby ships can avoid them [ITU-M1371]; aircraft broadcast Automatic Dependent Surveillance–Broadcast (ADS-B) on 1090 MHz for air traffic control [ITU-M2413]; GNSS satellites broadcast ranging codes for navigation [ISGPS200]. A satellite that receives these signals can use their content (a ship's identity and position), their arrival time, frequency or angle (to locate an emitter that does not report its position), or the delay and bending they suffer on the way (GNSS radio occultation, which turns a ray through the atmosphere into a profile of refractivity [ANTHES2008]). The transmitter is free and well characterised; the payload has no control over it.

A **passive radiometer** measures noise. Every body above absolute zero emits thermal radiation, and at microwave frequencies the power in a band is proportional to temperature. A radiometer is a calibrated receiver that measures this power and reports it as a brightness temperature, from which retrievals give atmospheric temperature and humidity, sea-surface temperature, soil moisture or rain rate (Chapter 9). TROPICS and TEMPEST-D carried millimetre-wave radiometers on CubeSats [BLACKWELL2018; REISING2019].

A **bistatic radar** receives a signal that another transmitter sent, after it has scattered off the surface. GNSS reflectometry uses the GNSS constellations as free illuminators and measures the reflected signal as a delay-Doppler map; CYGNSS retrieves ocean wind speed this way [RUF2016]. The payload is still receive-only, but the measurement is a scattering coefficient, so it behaves like a radar in its analysis.

A **monostatic radar** sends its own pulses and receives their echoes on the same platform. Synthetic aperture radar (SAR) builds a high-resolution image by combining echoes along the orbit; altimeters and scatterometers are the other members of the family. SAR has flown on small satellites of about 85 kg [EOP-ICEYE], but it needs kilowatts of peak RF power and a large antenna, so its feasibility on a 6U is a question for Chapter 13 and not an assumption here.

### 1.1.2 Observable, signal, noise: the common chain

Whatever the class, the payload engineer works with the same chain of quantities. The **observable** is what the user wants: a list of ships, a temperature profile, a wind field, an image. The **signal** is the physical quantity the instrument measures to infer it: decoded bits, a noise power, a delay, a backscatter coefficient. The **noise** is everything that competes with the signal at the point of measurement: thermal noise of the receiver and of whatever the antenna sees, other emitters in the band, quantisation, the spacecraft's own emissions.

The chain from wave to observable runs through five blocks, and each later chapter deepens one of them:

1. antenna, which turns a field into a voltage with a gain, a pattern and a polarisation (Chapter 3);
2. front end, which amplifies and filters while adding as little noise and distortion as possible (Chapters 2 and 4);
3. conversion, which brings the signal to a frequency and form a digitiser can handle (Chapters 4 and 5);
4. processing, which demodulates, detects or integrates (Chapter 5 and the application chapters);
5. data handling on the bus, which stores and downlinks the result (Section 1.3.3 and Chapter 5).

The performance of the whole is usually expressed as a ratio: carrier-to-noise ratio for a communication receiver, signal-to-noise ratio of a detected pulse for a radar, noise-equivalent temperature difference for a radiometer. Chapter 2 builds all of these from the same starting point, the thermal noise power $kTB$.

---

## 1.2 The small-satellite RF payload family

### 1.2.1 Flown examples by class

Table 1.1 lists the missions this book uses as reference cases. They were chosen because their published descriptions are open, and they span four orders of magnitude in mass and power.

**Table 1.1** — Small-satellite RF payloads used as reference cases in this book. All facts are from the cited open sources.

| Mission | Class | Payload and what the source reports | Source |
|---|---|---|---|
| CanX-6 / NTS | Receiver of opportunity (AIS) | First Canadian AIS nanosatellite, built from concept to launch in seven months | [PRANAJAYA2009] |
| AISSat-1 | Receiver of opportunity (AIS) | AIS nanosatellite for Norwegian high-latitude waters | [NARHEIM2011] |
| NorSat-1 and NorSat-2 | Receiver of opportunity (AIS) | Microsatellites with antenna diversity (two monopoles), four-channel reception and message-27 gains reported in orbit | [ERIKSEN2019] |
| GOMX-1 | Receiver of opportunity (ADS-B) | 2 kg CubeSat with a deployable 1090 MHz helix; more than 3.5 million frames received | [ALMINDE2014] |
| PROBA-V | Receiver of opportunity (ADS-B) | First in-orbit ADS-B receiver demonstration | [DELOVSKI2014] |
| COSMIC/FORMOSAT-3 | Receiver of opportunity (GNSS RO) | Radio-occultation constellation; atmospheric profiles from GNSS signals | [ANTHES2008] |
| TROPICS | Passive radiometer | 12-channel radiometer, 90–206 GHz, scanning reflector, noise-diode and cold-space calibration | [BLACKWELL2018] |
| TEMPEST-D | Passive radiometer | 6U millimetre-wave radiometer, 87–181 GHz, intercalibrated in orbit with larger sensors | [REISING2019] |
| CYGNSS | Bistatic radar (GNSS-R) | Eight observatories at 35° inclination and 510 km, delay-Doppler maps from four specular points | [RUF2016] |
| ICEYE | Monostatic radar (SAR) | About 85 kg, X-band at 9.65 GHz, 3.2 × 0.4 m active array, 4 kW peak RF | [EOP-ICEYE] |

The AIS row is the longest because AIS is the most-flown small-satellite RF payload and its signal and detection problem are documented in open ITU reports [ITU-M2084; ITU-M2169]. That makes it the natural running example for this book.

### 1.2.2 What scales down and what does not

Electronics scale down well. A receiver that once filled a rack now sits in one RF transceiver chip covering 70 MHz to 6 GHz with 12-bit converters [AD9361], and a low-noise amplifier with a noise figure under 1 dB draws 0.28 W [MC-PSA4]. Processing follows the same trend: field-programmable gate arrays and system-on-chip devices bring demodulation and channelisation on board (Chapter 5).

Aperture, transmit power and thermal noise do not scale down, and they decide which RF payloads fit a small satellite.

**Aperture.** The gain of an antenna with physical area $A$ at wavelength $\lambda$ cannot exceed $4\pi A/\lambda^2$ (Chapter 3). The largest face of EOSAT-1 is 0.0827 m². At 162 MHz the wavelength is 1.851 m, so no antenna confined to a face can be directive; the spacecraft's longest dimension is 0.198 wavelengths. At 1575 MHz the same face could hold an aperture with at most 14.6 dBi, and the 100 × 226 mm end face at most 8.9 dBi. At X-band a 1.28 m² SAR panel gives 42.2 dBi (Chapter 3). VHF payloads use wire antennas with almost no gain for this reason, and SAR antennas must deploy.

**Transmit power.** A radar's received echo falls with the fourth power of range, so a SAR at 500 km needs kilowatts of peak RF power from a bus whose orbit-average generation is tens of watts. Receive-only payloads escape this entirely, which is one reason they dominate the small-satellite list.

**Thermal noise.** The noise floor $kT_\mathrm{sys}B$ does not care about the size of the spacecraft. A nadir-pointing antenna sees a warm Earth at about 290 K, and no amount of miniaturisation lowers that. A receiver on a 6U has the same sensitivity per hertz as one on a 1000 kg satellite with the same antenna gain; the small satellite loses only through its smaller antenna.

---

## 1.3 The payload–bus contract

A hosted payload is a guest. It takes resources from a bus that was sized for another purpose, and every resource it takes has an owner who must agree to give it. The contract between them is written as interface requirements and controlled in an interface control document (ICD), following the interface-management process of ECSS-E-ST-10-24C [ECSS-E-10-24]. This section goes through the resources one at a time, with EOSAT-1's values, and Section 1.5 turns them into requirements.

### 1.3.1 Resources: mass, power, volume, accommodation

**Power.** The EOSAT-1 power system was verified against a set of operating profiles at end of life in the worst solar geometry. In the nominal profile at the worst beta angle (day 345, β = −31.2°), the arrays generate 45.1 W orbit-average against a load of 22.9 W, a margin of 22.2 W and a generation-to-load ratio of 1.97 (O1 number log). The imaging profile, which adds the imager and its duty cycle, loads the bus with 26.5 W and has a ratio of 1.70. A hosted payload adds its own line to this budget, and the first question for any RF payload is how its power compares with the 3.6 W increment the power system already carries for imaging.

**Mass.** EOSAT-1's dry mass is 12.0 kg and its wet mass 12.378 kg with 0.378 kg of iodine for its electric thruster (`subsystems/prop.yaml`). The series baseline records that the wet mass already exceeds the 12.00 kg figure of the CubeSat Design Specification for a 6U and is carried as a waiver within the larger 6UXL dispenser slot (EOSAT1_SERIES_BASELINE). Any added mass extends that waiver. The thermal-model node masses sum to 10.90 kg, leaving 1.10 kg outside the thermal model. Of that, 0.77 kg is harness, fasteners and brackets, an accounting entry that a payload cannot draw on; the other 0.33 kg is the mass the iodine thruster saved against the former 1.15 kg monopropellant module, which `prop.yaml` holds as unallocated margin so that the 12.0 kg dry allocation and every drag figure in the series stay as they are.

**Volume and accommodation.** A 6U bus is 100 × 226 × 366 mm. EOSAT-1 fills it with the imager, a propulsion module, reaction wheels, the battery and the avionics stack. A payload board for an RF receiver is typically a PC/104-format card, and finding one free slot in the stack is often harder than finding the watts. A free slot shows mechanical fit only. Boards sold as stack-compatible assign the header's pins differently from one vendor to the next, so the payload card's supply and signal pins are checked against every other board in the stack before first mating (S6, *Onboard Computers and FPGAs*, gives the method; §5.5.1 applies it to a bought SDR). The antenna is the larger problem, treated next.

### 1.3.2 Antenna real estate on a 6U

Antennas need faces, and on a small satellite every face is spoken for. Table 1.2 lists EOSAT-1's faces and what already occupies them.

**Table 1.2** — EOSAT-1 faces and their current occupants (`geometry.yaml`, body frame: +X near velocity, +Y orbit normal, +Z zenith, −Z nadir).

| Face | Area (m²) | Occupants |
|---|---|---|
| +X | 0.0827 | Body-mounted cells (0.060 m²) |
| −X | 0.0827 | Body-mounted cells (0.060 m²); UHF beacon dipole root; thruster |
| +Y, −Y | 0.0366 each | Deployable solar wings with a single-axis drive about Y |
| +Z (zenith) | 0.0226 | Two star trackers (one at zenith, one canted 45° towards +Y); zenith S-band patch; cells (0.018 m²) |
| −Z (nadir) | 0.0226 | Imager aperture and radiator; nadir S-band patch |

*[Source: `sim/configs/eosat1/geometry.yaml`, `subsystems/eps.yaml`]*

The table shows the constraint a payload engineer meets on day one. The two end faces, where a zenith or nadir antenna would go, are the smallest and the most crowded: the nadir face holds the imager and an S-band patch, the zenith face two star trackers and the other patch. The long faces carry body-mounted cells and, on ±Y, the solar wings. An RF payload must either share a face, displace cells, or deploy its antenna away from the body.

At VHF the antenna must deploy whatever the face plan. A quarter-wave element at 161.975 MHz is 0.463 m long, longer than the bus. Figure 1.2 shows the layout this book adopts for EOSAT-1/AIS (Section 1.5): one monopole deployed along +X from near the nadir end of the +X face, one along +Z from the zenith face.

![Figure 1.2](figures/out/fig_P2_1_2_accommodation.png)

**Figure 1.2** — EOSAT-1/AIS accommodation, to scale, from `geometry.yaml` with the two VHF monopoles of extension E2. The star-tracker fields of view (orange) and their 25° baffle cones (gold), the imager field of view (green), the S-band patches and the UHF beacon dipole are drawn as projections onto each view plane.

### 1.3.3 Data: storage, downlink and latency

An RF payload can produce data at any rate from bytes per minute (a list of decoded messages) to tens of megabytes per second (raw samples). The bus decides how much of that reaches the ground.

EOSAT-1's payload mass memory holds 20 000 MB in eight segments of 2500 MB (`subsystems/payload.yaml`). Its S-band downlink has a three-rung ladder: SAFE at 1 kbit/s, LOW at 16 kbit/s for routine operations and HIGH at 128 kbit/s for playback and image dumps, gated on DOWNLINK mode and scheduled by the ground above 10° elevation (`subsystems/ttc.yaml`). With the five-station network, the O1 number log gives 51.5 passes per day with a mean duration of 7.5 min. If every pass were used at one rung and frame overheads are ignored, the daily capacity would be 46.4 MB at LOW and 370.8 MB at HIGH (NUMBERS H5). These are upper bounds; Chapter 5 removes the coding and framing overhead and the low-elevation passes that cannot carry HIGH.

For comparison, the imager's own product is a 4 MB image. The HIGH capacity corresponds to about 93 images a day, which the imager could not fill even if power allowed, so the downlink was sized with headroom that a hosted payload can use.

Latency is the other data resource. A ship-tracking user wants a position within an hour. The five stations give a contact duty of 26.8 % of the day (O1 number log), and the gap between contacts sets the age of the data at delivery (Chapter 6 and Chapter 15).

### 1.3.4 Self-compatibility: the bus as an interferer

A receiver of opportunity on a small satellite sits within half a metre of the spacecraft's own transmitters, switching regulators and digital clocks. EOSAT-1 carries two transmitters: the S-band chain at 2200 MHz with 2.0 W of RF at the nominal operating point (5.0 W at its highest level), and a separate UHF beacon at 437.5 MHz radiating 1.0 W from a tape-spring dipole (`subsystems/ttc.yaml`). The beacon keys a 28-byte housekeeping packet every 30 s, a duty cycle of 0.75 %. Both are strong, broadband enough to matter, and close.

The bus also generates noise of its own. The on-board computer runs at 80 MHz in the series baseline (EOSAT1_SERIES_BASELINE), and its second harmonic falls at 160 MHz, about 2 MHz from the AIS channels (Chapter 4). Electromagnetic compatibility (EMC) of payload and bus is specified and tested under ECSS-E-ST-20-07C [ECSS-E-20-07], with MIL-STD-461 [MIL-STD-461] as the test-method reference much of the CubeSat literature uses. For an RF payload, self-compatibility deserves its own line in the interface requirements because the payload's sensitivity is far below the levels at which bus equipment is normally tested.

---

## 1.4 Spectrum and law

### 1.4.1 ITU allocations for receive-only and passive services

Radio spectrum is allocated by the ITU Radio Regulations [ITU-RR2024], which divide it into bands assigned to services (fixed, mobile, maritime mobile, aeronautical radionavigation, Earth exploration-satellite, radio astronomy and others). A receive-only payload does not transmit, so it needs no transmitting assignment of its own. It still depends on allocations in two ways.

First, the signals it listens to exist only because they are allocated to someone else. AIS uses two channels at 161.975 and 162.025 MHz in the VHF maritime mobile band [ITU-M1371], and ADS-B uses 1090 MHz in an aeronautical band [ITU-M2413]. The payload must not disturb those services and has no say in how they evolve.

Second, a receiver can only expect protection from interference where its service has an allocation. Passive microwave sensing has allocations in the Earth exploration-satellite service (passive), and a few bands carry the footnote RR No. 5.340, which prohibits all emissions there; Recommendation ITU-R RS.515 lists the bands used for passive sensing [ITU-RS515] and ITU-R RS.2017 gives the interference criteria that protect them [ITU-RS2017]. A radiometer designed outside those bands works at the mercy of whatever transmitters share them (Chapter 9).

For satellite AIS, ITU-R studies showed that ships' normal reports could be received from orbit but with heavy message collisions [ITU-M2084], and introduced long-range broadcast on two further channels, 75 and 76, to improve satellite detection [ITU-M2169]. That history shows how a receive-only payload can still drive a change in the regulations, through the users of the band.

### 1.4.2 Licensing a payload that transmits versus one that only listens

Everything changes once a payload transmits. A SAR emits kilowatts of peak power; a scatterometer or altimeter less, but still enough to need a frequency assignment, coordination with other users through the ITU filing process, and a national licence for the space station. The spacecraft already holds such licences for its TT&C (S-band and UHF beacon), and the series baseline records two open findings on them: the S-band power flux-density at the nominal power exceeds the limits of Article 21 of the Radio Regulations, and the UHF beacon sits in an amateur-satellite band (EOSAT1_SERIES_BASELINE; owned by L1 and S8). A transmitting payload would add a third filing on top. Receive-only payloads add nothing to the transmitting licence, although they may be covered by other law, as the next two subsections show.

A receive-only payload does not escape the filings. The spacecraft still has its space station licence and its ITU filing for the TT&C links, and the payload data come down on those links, so their bandwidth and duty cycle are sized with the payload in view. The filing can also describe the receiver. Appendix 4 of the Radio Regulations, which lists the data a filing carries, has items for receiving frequency assignments and for the sensors of the Earth exploration-satellite service (passive), and recording a passive sensor is how an administration asks that it be taken into account [ITU-RR2024, Appendix 4]. The items that apply to a given receiver are to be confirmed against Appendix 4 itself; this book has read them only in summary. Whether ISED expects the bands of a receive-only payload to appear in a Canadian licence application is not stated in the procedure read for L1 and is to be confirmed with ISED in the pre-application contact (L1 Chapter 5). A receiver of opportunity such as an AIS or ADS-B payload listens in bands allocated to other services and can claim no protection there, whatever is filed.

### 1.4.3 Receiving and using other people's signals

Receiving a signal and using what it carries are separate questions in law, and national rules differ. The Radio Regulations leave it to each administration to prevent the unauthorised interception of radiocommunications not intended for the general use of the public (Chapter 8 §8.8). Canada's rule is in the *Radiocommunication Act*, read for this edition on 15 December 2026 in the consolidation current to 12 November 2026. Section 4(1) requires a radio authorisation to install, operate or possess radio apparatus, with exceptions for apparatus exempted by regulation and for apparatus capable only of receiving broadcasting. Section 9(2) prohibits intercepting a radiocommunication and using or divulging it, except as permitted by its originator or the person it was intended for, and section 9(3) lifts that prohibition for broadcasting, which the Act defines as radiocommunication intended for direct reception by the general public [CA-RADIOCOM-ACT, ss. 2, 4, 9].

How those provisions apply to AIS and ADS-B is to be confirmed with ISED, and this book does not answer it. Both systems broadcast for safety to every station in range, which is not the same thing as the general public; whether they count as broadcasting under the Act, whether the safety purpose amounts to the originator's permission for others to use the messages, which receive-only apparatus the regulations exempt from authorisation, and whether reception in orbit by a Canadian-licensed satellite is treated like reception on the ground were not covered by the research behind this edition. Aviation and marine law may add their own rules on the use of the data. A mission whose product is decoded AIS or ADS-B messages puts these questions to ISED in writing before Phase B, and a course that runs the laboratories of Appendix D in Canada asks the same questions of its institution first.

### 1.4.4 Remote-sensing licences: Canada's RSSSA as an example

Some states regulate remote sensing from space separately from radio. In Canada, the *Remote Sensing Space Systems Act* requires a licence to operate a remote sensing space system, and defines a remote sensing satellite by its capability of "sensing the surface of the Earth through the use of electromagnetic waves" [RSSSA]. On that wording a SAR clearly falls inside, and so does EOSAT-1's optical imager. Whether a receiver that decodes ship broadcasts senses "the surface of the Earth" is a question the Act's wording leaves to interpretation: it receives signals emitted by objects on the surface and makes no measurement of the surface itself. Problem 1.6 asks you to argue it. Two other payload classes of this book sit closer to the definition than the AIS receiver does. A microwave radiometer measures the thermal emission of the surface and the atmosphere, and a GNSS reflectometer measures signals scattered from the sea, the soil or ice; both make a measurement of the surface with electromagnetic waves that they did not transmit. On the wording they appear to fall inside, and the decision is Global Affairs Canada's for each system, as it is for the AIS receiver. The Act sets no threshold of size or resolution (L1 Chapter 7).

The point for design is that the payload class determines which regulator the project meets, and the answer has to be known before Phase B, because the licensing periods are of the same order as a CubeSat's build. ISED's service standard for a space station licence is 126 calendar days from a complete application; the remote-sensing decision period is 180 days from the required information; the IARU's coordination panel, where an amateur band is used, meets every two to three weeks. Worked back from launch with the conditions that tie the filings together, L1 places the ISED application between 186 and 547 days before launch, depending on the filing plan (L1 Chapters 1 §1.6, 5, 6 and 7).

---

## 1.5 EOSAT-1 and the EOSAT-1/AIS variant

### 1.5.1 The bus as flown

EOSAT-1 is the series' 6U Earth-observation CubeSat in a 513 km sun-synchronous orbit at 97.39° inclination. It carries a pushbroom ocean-colour imager, S-band TT&C with a UHF beacon, three-axis attitude control with reaction wheels, star trackers and magnetorquers, a propulsion module, and a 28.8 V battery bus (O1 and D1 describe it in full). It carries no RF payload. Everything in this book that is about the flown spacecraft uses the configuration in `sim/configs/eosat1/` unchanged.

### 1.5.2 The variant: what is added and what is not changed

To have one RF payload that a reader can design, budget, verify and operate from end to end, this book defines a design-study variant, **EOSAT-1/AIS** [EXTENSION]: the same bus, orbit, TT&C, power system, ground network and operations, hosting a software-defined AIS receiver. The variant is defined once in the volume's `EOSAT1_EXTENSIONS.md` (E1–E7) and summarised in Table 1.3. Nothing in it changes the simulator configuration; it is a paper design.

**Table 1.3** — The EOSAT-1/AIS extensions [EXTENSION]. Values are estimates with the reasoning given in `EOSAT1_EXTENSIONS.md`.

| ID | Item | Value |
|---|---|---|
| E1 | Payload unit and power line | Two-channel SDR on an AD9361-class transceiver with FPGA/SoC; 3.5 W while receiving; new switchable line `rf_payload`, first in the load-shed order |
| E2 | Antennas | Two deployable quarter-wave tape-spring monopoles, 0.463 m: one along +X from (0.05, 0.0, −0.15) m, one along +Z from (−0.04, 0.09, 0.183) m; 0 dBi in budgets |
| E3 | Front end | PSA4-5043+ class LNA, NF 0.75 dB; SAW preselector 2 dB after the LNA; 25 kHz channel; antenna temperature 290 K |
| E4 | Storage | Payload memory segment 7 (2500 MB) |
| E5 | Data products | 48-byte decoded records; raw IQ snapshots at 384 kB/s |
| E6 | Mass | +0.30 kg (SDR 0.10, two LNA/filter modules 0.05, antennas and deployers 0.10, harness 0.05) |
| E7 | Modes and housekeeping | OFF, STANDBY, RECEIVE, CAPTURE, CALIBRATE; HK parameters 0x0D00–0x0D0F at 8 s |

The mission rationale is maritime awareness at high latitude. EOSAT-1's polar orbit crosses the Canadian Arctic and the Norwegian and Barents Seas on most revolutions, the same waters AISSat-1 was built for [NARHEIM2011], and its ground stations at Inuvik, Iqaluit and Svalbard are close enough to deliver detections with short delay.

### 1.5.3 Worked example WE1.1: resource envelope for the hosted AIS payload

**Inputs.**

- Power profiles at end of life (O1 number log, from `sim/tools/power_budget.py`): nominal at worst beta, generation 45.1 W, load 22.9 W; nominal at maximum eclipse (day 95, β = −20.8°), generation 47.0 W, load 22.9 W; nominal_imaging at worst beta, load 26.5 W.
- Imager power for comparison: 5.5 W imaging, 2.4 W standby (`subsystems/eps.yaml` payload_power_w, payload_standby_power_w).
- AIS payload: 3.5 W continuous [EXTENSION E1]; 0.30 kg [EXTENSION E6]; segment 7 of 8 in 20 000 MB [EXTENSION E4]; 48 B per decoded message [EXTENSION E5] at 10⁶ messages per day (assumed, of the order of NorSat-class receivers, to be replaced by a published count).
- Orbit period 94.49 min from the TLE mean motion of 15.24 rev/day (`orbit.yaml`).
- Downlink capacity 46.4 MB/day at LOW and 370.8 MB/day at HIGH (NUMBERS H5).

**Method.** Add the payload power as a continuous load to each profile and recompute the margin $M = P_\mathrm{gen} - P_\mathrm{load}$ and the ratio $P_\mathrm{gen}/P_\mathrm{load}$. Compare mass, storage and data volume with what the bus has. The script is `analysis/ch01_resource_envelope.py`; its results are in `analysis/NUMBERS_ch01.md`.

**Results.** Table 1.4 gives the envelope.

**Table 1.4** — Resource envelope of EOSAT-1/AIS (WE1.1).

| Resource | Bus value | With AIS payload | Comment |
|---|---|---|---|
| Orbit-average margin, nominal, worst beta | 22.2 W (ratio 1.97) | 18.7 W (ratio 1.71) | Same point as the flown imaging profile (ratio 1.70) |
| Orbit-average margin, nominal, maximum eclipse | 24.1 W (ratio 2.05) | 20.6 W (ratio 1.78) | |
| Margin, imaging profile plus AIS, worst beta | 18.6 W (ratio 1.70) | 15.1 W (ratio 1.50) | Both payloads on together |
| Energy per orbit drawn by AIS | | 5.51 Wh | 3.5 W × 94.49 min |
| Dry / wet mass | 12.0 / 12.378 kg | 12.3 / 12.678 kg | 0.678 kg above the 12.00 kg CDS figure (P2-DR-01) |
| Storage | 2500 MB per segment | 52.1 days of decoded AIS in segment 7 | 3.15 MB per orbit |
| Daily data | 46.4 MB (LOW), 370.8 MB (HIGH) | 48.0 MB decoded per day | 104 % of LOW, 13 % of HIGH (P2-DR-02); 24.4 % of the refined HIGH capacity of Chapter 5 (P2-DR-06) |

**Sanity checks.** The margin with the payload, computed directly as generation minus the new load (45.1 − 26.4 = 18.7 W), equals the old margin minus 3.5 W. The AIS increment (3.5 W) is 0.1 W smaller than the 3.6 W imaging increment the power analysis already flies with no load-shed events, so the ratio of 1.71 lands next to the flown 1.70. The E1 estimate holds up bottom-up: two LNAs at 5 V and 56 mA draw 0.56 W [MC-PSA4], leaving 2.94 W for the transceiver, FPGA and memory, which is the range Chapter 5 derives. As a bound, the nominal profile could take an extra 18.1 W of continuous load before its ratio fell to 1.10.

**Interpretation.** Power is the easy resource. The AIS payload draws less than the imager in imaging mode (3.5 W against 5.5 W, 64 %), and the power system has carried a larger increment in its own verification. The other columns raise the findings below.

> **Design-review finding P2-DR-01 (mass).** EOSAT-1/AIS is 0.30 kg heavier than EOSAT-1, which raises the wet mass to 12.678 kg, 0.678 kg above the 12.00 kg CubeSat Design Specification figure that the baseline already exceeds under a waiver within the 6UXL slot. *Options:* (a) book the 0.30 kg against the dispenser slot limit and extend the waiver (V2 owns the slot figure); (b) offload propellant, which costs Δv (S5 owns the budget); (c) treat the variant as mass-neutral by assumption, which hides the issue and is not recommended; (d) draw the 0.30 kg from the 0.33 kg the iodine thruster saved, which keeps the dry mass at its 12.0 kg allocation and the wet mass at 12.378 kg but spends margin that `prop.yaml` holds for the series (the author's decision). The 0.77 kg of harness and fasteners cannot absorb the payload. *Recommendation:* option (a), recorded as a variant waiver, with the mass replaced by datasheet values at the first design review.

> **Design-review finding P2-DR-02 (downlink).** At the assumed 10⁶ messages per day, decoded AIS (48.0 MB/day) exceeds the daily capacity of the LOW rung (46.4 MB/day) even before frame overhead, so the payload cannot rely on routine-rate passes. *Options:* (a) play AIS records back on HIGH passes, where they take 13 % of the H5 upper bound (24.4 % of the 196.4 MB/day that Chapter 5 finds once framing, housekeeping and the 10° policy are counted, P2-DR-06); (b) compress or thin the records (Chapter 5); (c) reduce the receive duty cycle to the sea areas of interest. *Recommendation:* (a) with (c) as the operational lever, confirmed once a published daily message count replaces the assumption (Chapter 5 and Chapter 15).

### 1.5.4 Worked example WE1.2: interface requirements and their verification

The resources become a contract once they are written as verifiable requirements. Each requirement names the subject, the condition and the measurable criterion, and each is given a verification method. ECSS-E-ST-10-02C defines four methods: test, analysis, review of design and inspection [ECSS-E-10-02]; NASA practice uses test, analysis, demonstration and inspection, the "TADI" set, where demonstration covers functional operation without quantitative measurement. This book uses the ECSS letters T, A, R, I and notes demonstration where it applies.

Figure 1.3 shows the interfaces between the AIS payload, its antennas and the bus elements as an N² diagram, from which the requirement set follows.

![Figure 1.3](figures/out/fig_P2_1_3_n2.png)

**Figure 1.3** — N² interface diagram of the hosted AIS payload. Each element's outputs run along its row and its inputs down its column. RF interfaces include the unintended ones: coupling from the TT&C antennas into the VHF monopoles and emissions from the payload's clocks into the TT&C receivers.

Table 1.5 is the interface requirement set for EOSAT-1/AIS with the verification matrix. The requirement values come from the extensions and from analyses in later chapters, which are referenced.

**Table 1.5** — EOSAT-1/AIS interface requirements and verification methods (T test, A analysis, R review of design, I inspection).

| ID | Requirement | Source | T | A | R | I |
|---|---|---|---|---|---|---|
| IR-PWR-01 | The AIS payload shall draw no more than 3.5 W from the `rf_payload` line in RECEIVE mode at 20 °C, measured as the mean over 60 s. | E1 | ● | | | |
| IR-PWR-02 | The `rf_payload` line shall be switchable by telecommand and shall be the first line shed by the on-board load-shed function. | E1, `simulation.yaml` | ● | | ● | |
| IR-PWR-03 | The payload shall tolerate removal of power in any mode without damage or loss of stored records already transferred to the mass memory. | E7 | ● | | | |
| IR-MEC-01 | The payload mass, including antennas, deployers and harness, shall not exceed 0.30 kg. | E6 | | | | ● |
| IR-MEC-02 | Each VHF monopole shall deploy to within 5° of its nominal direction after release in vacuum at the cold and hot operating limits. | E2 | ● | | | |
| IR-MEC-03 | No part of a stowed or deployed monopole shall enter the field of view of either star tracker or the imager. | E2, Ch. 3 | | ● | | ● |
| IR-DAT-01 | The payload shall write decoded records of 48 bytes, each with channel, receive time, Doppler, RSSI and quality fields, to memory segment 7 only. | E4, E5 | ● | | ● | |
| IR-DAT-02 | Receive time in each record shall be traceable to on-board time with an error below 10 ms. | Ch. 6 | ● | ● | | |
| IR-CMD-01 | The payload shall implement modes OFF, STANDBY, RECEIVE, CAPTURE and CALIBRATE, commanded through the payload application of the OBC, and report its mode in housekeeping. | E7 | ● | | | |
| IR-HK-01 | The payload shall provide the housekeeping parameters 0x0D00–0x0D0F at an 8 s period. | E7 | ● | | ● | |
| IR-RF-01 | With both monopoles deployed, the AIS front end shall achieve a system noise temperature below 400 K referred to the antenna terminal with the antenna replaced by a 290 K matched load. | E3, Ch. 2 | ● | ● | | |
| IR-RF-02 | The payload shall meet its message-error-rate requirement while the UHF beacon transmits at 1.0 W and the S-band transmitter at 5.0 W. | Ch. 4 | ● | ● | | |
| IR-EMC-01 | Radiated emissions of the bus at the VHF monopole terminals in 156–163 MHz shall not exceed the receiver noise floor in 25 kHz less 6 dB. | Ch. 4 | ● | ● | | |
| IR-EMC-02 | The payload's own emissions shall not degrade the S-band and UHF receivers by more than 0.5 dB. | `ttc.yaml` | ● | | | |
| IR-THM-01 | The payload shall operate to specification for board temperatures from −20 °C to +50 °C and survive −30 °C to +60 °C non-operating. | S2 | ● | ● | | |
| IR-OPS-01 | The monopoles shall be released after the UHF dipole during LEOP and not before the dispenser deployment timer has expired. | E2, V2 | | | ● | |

Several entries carry more than one method because no single method closes them. IR-RF-02 is the clearest case: a test with both transmitters keying on the integrated spacecraft verifies the configuration on the day, but the coupling between antennas depends on deployment geometry that a ground test reproduces only approximately, so an analysis (Chapter 4) must show the margin as well. IR-MEC-03 combines analysis of the deployed geometry (Chapter 3) with inspection of the stowed configuration.

The temperature limits in IR-THM-01 are placeholders for S2, *Spacecraft Thermal Control*, to confirm; the 400 K in IR-RF-01 leaves margin over the 371 K that the Chapter 2 cascade predicts. The load-shed position in IR-PWR-02 is the proposal of E1: `simulation.yaml` currently sheds `payload` first at 28.4 V, and the variant would shed `rf_payload` ahead of it at a level the editor sets above that (28.6 V, for example).

---

## Summary

An RF payload is classified by where its wave comes from: someone else's signal (receiver of opportunity), thermal emission (radiometer), someone else's signal after reflection (bistatic radar) or its own pulse (monostatic radar). All four use the same chain of antenna, front end, conversion, processing and data handling, and their performance is set by a signal-to-noise ratio that starts from $kTB$.

On a small satellite, electronics shrink but aperture, transmit power and thermal noise do not. Receive-only payloads dominate the small-satellite list because they need no transmit power and no frequency assignment, and their antennas can be wires. Their demands on the bus are power (3.5 W for EOSAT-1/AIS, a ratio of 1.71 at worst beta), antenna real estate (deployables, because the faces are full and the wavelength is 1.851 m), storage and downlink (decoded AIS exceeds the LOW rung's daily capacity), a quiet electromagnetic environment (the bus's own transmitters and clocks), and the law that applies to the class.

EOSAT-1/AIS adds an SDR, two VHF monopoles and a power line to the flown spacecraft without changing its configuration. Its resource envelope closes on power, raises a mass waiver (P2-DR-01) and a downlink-rung constraint (P2-DR-02), and its interface requirements already point to the analyses that the next three chapters perform: noise and sensitivity (Chapter 2), antennas and fields of view (Chapter 3), and front-end linearity and self-interference (Chapter 4).

---

## Problems

**1.1** Repeat WE1.1 for the nominal profile at maximum eclipse (day 95, β = −20.8°): generation 47.0 W, load 22.9 W. Give the margin and ratio with the 3.5 W AIS payload, and the margin when the imaging profile (load 26.4 W) and the AIS payload run together.

**1.2** Write five verifiable interface requirements for a 1090 MHz ADS-B receiver hosted on EOSAT-1 with a nadir patch antenna (power, accommodation, data, EMC and pointing). Give each a verification method.

**1.3** Which EOSAT-1 face could carry a 2 × 2 array of L-band patches at 1575.42 MHz with half-wavelength spacing, and what would it displace? Use the aperture limit $4\pi A/\lambda^2$ to bound the gain of an aperture filling the +Z face and the +X face.

**1.4** Classify the following payloads by class and observable: an AIS receiver, a GNSS radio-occultation receiver, a 183 GHz humidity sounder, a GNSS-R receiver, an X-band SAR, a spectrum monitor that maps interference at L-band, a radar altimeter, a 1.4 GHz soil-moisture radiometer.

**1.5** Decoded AIS fills one memory segment in a given number of days. At what daily message count would one segment hold exactly one week of data? What fraction of the HIGH daily capacity would that rate use?

**1.6** Does a receive-only AIS payload on EOSAT-1 fall within the RSSSA definition of a remote sensing satellite? Argue both readings from the definition quoted in Section 1.4.4, and state which you would put to the regulator and why.

**1.7** Compute the largest continuous payload load the nominal worst-beta profile can carry with a generation-to-load ratio of at least 1.10. How many AIS payloads of 3.5 W is that?

**1.8** The bus contact duty is 26.8 % of the day. Assuming contacts are spread evenly, estimate the mean delay between a detection and the next contact if contacts lasted 7.5 min and were equally spaced. Compare with the median contact gap of 33.3 min that O1 reports and explain the difference.

### Answers

1.1 Margin 20.6 W, ratio 1.78; with imaging, load 29.9 W, margin 17.1 W, ratio 1.57.
1.2 Open; check each against the requirement pattern of Table 1.5 (subject, condition, measurable criterion, method).
1.3 Half-wavelength spacing is 0.0951 m, so a 2 × 2 array spans about 0.19 m and does not fit the 0.100 m dimension of the ±Z faces; the +Z face aperture is limited to 8.9 dBi and the ±X face to 14.6 dBi. The ±X faces would accept the array at the cost of body-mounted cells.
1.4 Receiver of opportunity: AIS (content), RO (delay and bending), spectrum monitor (signal properties). Radiometer: 183 GHz sounder, 1.4 GHz radiometer (brightness temperature). Bistatic radar: GNSS-R (reflectivity, delay-Doppler map). Monostatic radar: SAR (backscatter image), altimeter (range).
1.5 2500 MB / 7 days = 357 MB/day, which at 48 B per record is 7.44 × 10⁶ messages/day; that is 96 % of the HIGH capacity of 370.8 MB/day.
1.6 Open; the argument turns on whether decoding emissions from ships is "sensing the surface".
1.7 18.1 W; five AIS payloads (17.5 W).
1.8 51.5 equally spaced contacts give a cycle of 28.0 min, so with 7.5 min contacts the gap is 20.5 min and the mean wait for a random detection outside contact is about 10.2 min. The real network has clustered passes (several stations seeing the same revolution), so its median gap of 33.3 min is longer than the equal-spacing estimate.
