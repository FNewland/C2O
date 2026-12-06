# Chapter 11 — EMC, RF Self-Compatibility and Magnetic Cleanliness

> **Recommended background.** GSFC-STD-7000B (GEVS) §2.5 and Appendix B §2.5; ECSS-E-ST-20-07C Rev.2 (Electromagnetic compatibility); MIL-STD-461G for the test-method names; CubeSat Design Specification Rev. 14.1 §2.1.8. This chapter uses the EGSE of Chapter 7, the power-on profile of Chapter 8 and the facility list of Chapter 4. Volume S8, *Spacecraft Communications*, owns the link budget and the receiver specification; S3, *Spacecraft Power Systems*, owns the bus ripple limit; S4, *Attitude Determination and Control*, owns the magnetic dipole allocation. This chapter owns the tests that measure them.

Electromagnetic compatibility (EMC) testing on a large spacecraft is a programme of its own, with dozens of unit-level tests against military-standard limits and a system-level test in an anechoic chamber. On a 6U CubeSat most of that programme has no object: the spacecraft launches unpowered, so it cannot interfere with the launcher, and it carries a single payload, so there is no second instrument for the first to disturb. What remains matters a great deal. A CubeSat that deafens its own receiver with switching noise cannot be commanded, and a CubeSat whose residual magnetic moment fights its magnetorquers cannot detumble or dump momentum on schedule. This chapter sets out which EMC tests EOSAT-1 needs and why, works the receiver desensitisation test against the uplink budget, shows what the measurement chain must achieve to see an emission below the receiver's own noise, and measures the spacecraft's magnetic dipole and turns it into the disturbance torque that S4 budgets for.

## Learning objectives

By the end of this chapter, you will be able to:

1. Select the EMC tests a CubeSat needs (card-level power quality, RF self-compatibility, magnetic) from GEVS Appendix B and ECSS-E-ST-20-07, and explain why most MIL-STD-461 tests apply at card level
2. Plan and evaluate a receiver desensitisation test against the uplink threshold from the link budget, and specify the measurement chain
3. Measure a spacecraft's magnetic dipole and relate it to attitude disturbance torques
4. Interpret conducted and radiated emission measurements against tailored limits

---

## 11.1 EMC for a small spacecraft

Electromagnetic compatibility is the condition in which the equipment of a system works as designed in its common electromagnetic environment without degrading each other or being degraded by it. In practice it is split into *emissions* (what a unit puts out, conducted on its cables or radiated) and *susceptibility* (how it responds to what it receives), and into *intra-system* compatibility (units of the same spacecraft) and *inter-system* compatibility (the spacecraft with its launcher, its ground stations and other systems) [ECSS-E-ST-20-07; ECSS-E-HB-20-07].

GEVS's EMC section is based mainly on MIL-STD-461, which specifies tests at component level before integration: conducted emissions on power leads (CE101, CE102), conducted susceptibility (CS101 and others), radiated emissions of magnetic and electric fields (RE101, RE102) and radiated susceptibility (RS103) [GEVS §2.5; MIL-STD-461G]. GEVS Appendix B explains why most of these do not apply to a CubeSat as written. Because a CubeSat is a small, self-contained enclosure, the equivalent of a component-level programme would apply at card level, where the GEVS tests are generally not applicable; and because CubeSats typically launch unpowered, interference with the launch vehicle is not applicable in most cases [GEVS App. B §2.5]. The concerns that remain are self-compatibility, compatibility with ground-based tracking radars, and compatibility of the platform with its own antennas in orbit [GEVS App. B §2.5].

*[Source: GSFC-STD-7000B Appendix B §2.5]*

Appendix B then gives a minimum set of recommendations in two groups, which EOSAT-1 adopts as V1-X10:

- **Card-level tests**: power quality on every card that supplies power to others, measured as differential voltage ripple in the time domain; current ripple at card level when more than one instrument shares the bus; and, where an instrument is sensitive to magnetic fields, a tailored RE101-type limit on magnetic emissions from other cards.
- **Integrated CubeSat tests**: a demonstration that the spacecraft's radiated emissions do not interfere with the uplink signal at its receive antennas, judged against the minimum signal the receiver can read from the link budget; and a demonstration that the spacecraft tolerates its own transmitters at full power.

EOSAT-1 adds magnetic cleanliness (§11.5), because its attitude control depends on magnetorquers and magnetometers, and it may face a launch-provider EMC question even though it launches unpowered (§11.4).

**Table 11.1** — The EOSAT-1 EMC and magnetic test baseline (V1-X10, V1-X11).

| Test | Level of assembly | Method | Criterion | Owner of the limit |
|---|---|---|---|---|
| Power ripple, each power-supplying card | Card / EPS | Oscilloscope, differential, 1 MHz bandwidth | 200 mV p-p on 12 V (GEVS starting point), scaled for 28.8 V (§11.2) | S3 |
| Aggregate ripple at the distribution point | EPS with all loads, box open | Same | Same | S3 |
| Magnetic emission of cards near the magnetometer | Card | Tailored RE101-type | Field at the magnetometer location | S4 |
| Receiver desensitisation | Integrated spacecraft | Spectrum analyser at the receive antenna port, most emissive modes | In-band interference ≤ −10 dB re receiver noise (§11.3) | S8 |
| Transmitter-on susceptibility | Integrated spacecraft | Full RF power through each transmit antenna, most susceptible modes | No anomaly, no reset, no telemetry glitch | V1 |
| Magnetic dipole | Integrated spacecraft, after vibration | Rotation in a magnetically quiet facility, multi-point field fit | ≤ 0.02 A·m² (V1-X11 assumption) | S4 |
| RE102-type radiated emission | Integrated spacecraft | Only if the launch provider asks | Provider's limit | V2 |

*[Source: GSFC-STD-7000B App. B §2.5; EOSAT1_EXTENSIONS V1-X10, V1-X11]*

---

## 11.2 Card-level measurements

### 11.2.1 Power quality

On a single-instrument CubeSat there are no hard requirements for conducted emissions, conducted susceptibility or power quality, because those requirements exist to make multiple instruments compatible on a common bus; the issue reduces to compatibility between the instrument and the power subsystem [GEVS App. B §2.5]. Appendix B nevertheless recommends that every card that supplies power to other cards be checked for voltage ripple, with a suggested limit of 200 mV peak-to-peak on a 12 V bus, measured in the time domain with a 1 MHz bandwidth, and that the aggregate ripple at the common distribution point be measured again with all loads operating before the box is closed, with a layout designed to make that measurement possible [GEVS App. B §2.5].

EOSAT-1's bus is the battery bus, nominally 28.8 V and ranging from 24.0 V empty to 33.6 V full (`eps.yaml`). The GEVS figure is 1.67 % of 12 V. Scaled in proportion, it becomes 480 mV peak-to-peak on 28.8 V. Applied unscaled, 200 mV is 0.83 % of the empty-battery voltage and 0.60 % of the full one. Proportional scaling is reasonable for loads whose regulators specify their input tolerance as a percentage; it is not reasonable for a load with an absolute ripple rejection specification, such as a low-dropout regulator feeding a sensitive analogue front end, or a detector whose readout noise budget is set in millivolts. S3 owns the limit; the test sets out to measure it on every power-supplying card and at the distribution point, and to compare it with each load's input specification.

![Figure 11.1](figures/out/fig_v1_11_1_ripple.png)

**Figure 11.1** — A synthetic ripple trace on the 28.8 V bus (converter ripple at 300 kHz, a 4 kHz load step and a short switching burst, labelled synthetic), against the GEVS 200 mV p-p figure and its proportional scaling to 480 mV p-p.

*[Source: GSFC-STD-7000B App. B §2.5; eps.yaml battery voltages; analysis/ch11_emc_magnetic.py section P]*

The measurement is simple and easy to do wrongly. A ground lead of 15 cm on an oscilloscope probe picks up enough switching noise to swamp the ripple it is meant to measure; the probe should use a spring ground tip or a coaxial test point at the distribution point, and the oscilloscope's bandwidth limit must be set to the stated 1 MHz so that results are comparable with the limit. The test is repeated in each power mode, because ripple depends on load: the FPA cooler (15 W), the S-band transmitter (5 W or 11 W DC) and the reaction wheels (9 W in NOMINAL) all have switching drives.

### 11.2.2 Current ripple and multiple loads

On a platform with more than one instrument, Appendix B recommends controlling the ripple each instrument generates, best done by measuring current ripple at card level in the frequency domain with a spectrum analyser, in the manner of CE101; the limit follows from the allowable voltage ripple at the distribution point divided by the source impedance there, which varies with frequency [GEVS App. B §2.5]. EOSAT-1 has one imager, but its cooler is in effect a second large load on the same bus with its own switching frequency, and the reaction wheels are a third. A CE101-style current measurement on the cooler and wheel drive lines, made once on the engineering model (FlatSat, V1-X01), is cheap insurance against an intermodulation product falling in a band where the imager's readout electronics are sensitive.

### 11.2.3 Magnetic emissions at card level

Where an instrument is sensitive to magnetic fields, Appendix B suggests limiting the magnetic emissions of other equipment at card level with a tailored RE101 method, the ultimate check being card-to-card compatibility in the integrated configuration [GEVS App. B §2.5]. EOSAT-1's magnetometer drives its B-dot detumble law and feeds the attitude estimator (`aocs.yaml`), and its magnetorquers can produce 1.6 A·m² each. Any card whose switching currents produce a field at the magnetometer comparable to the magnetometer's noise will appear as attitude-estimation noise, and the B-dot law differentiates the measured field, which amplifies high-frequency noise; `aocs.yaml` records that a higher B-dot gain made detumble slower for exactly that reason. The test therefore measures the AC field of the EPS and the wheel drive electronics at the magnetometer location on the FlatSat, with the magnetorquers off and then cycling.

---

## 11.3 Self-compatibility

### 11.3.1 Receiver desensitisation

A receiver is desensitised when unwanted energy in or near its passband raises its noise floor or drives its front end into compression. On a CubeSat the culprits are the spacecraft's own digital clocks, switching regulators and data buses, whose harmonics fill the spectrum and some of which fall inside the 2025.0 MHz uplink channel (`ttc.yaml`). The method in GEVS Appendix B, from MIL-STD-464, is to connect the output of the receive antenna to an EMI receiver or spectrum analyser and measure the received RF power at the uplink frequencies while the platform runs through its normal operations; if a limited set of *most emissive modes* can be defined, testing only those makes the best use of test time [GEVS App. B §2.5]. A link margin analysis gives the minimum signal the on-board receiver can read, and that level is the benchmark for the measurement [GEVS App. B §2.5]. Figure 11.2 shows the set-up.

![Figure 11.2](figures/out/fig_v1_11_2_desense.png)

**Figure 11.2** — The EOSAT-1 receiver desensitisation test: the receive antenna port broken out to a low-noise amplifier and spectrum analyser outside a shielded room, the spacecraft commanded through its modes by the MCS over the umbilical, and a reference run with the port terminated in 50 Ω. Schematic.

The physics of the criterion is the noise-power ratio. A receiver with system noise temperature T_sys has a noise floor in bandwidth B of

$$N = k\,T_{sys}\,B$$

An interference power I added in the same bandwidth raises the floor by

$$\Delta N_{dB} = 10\log_{10}\left(1 + \frac{I}{N}\right)$$

and the link margin falls by the same amount. An interference 10 dB below the noise floor costs 0.41 dB of margin; one 5.87 dB below the floor costs 1.00 dB. S8 sets EOSAT-1's criterion at in-band interference no more than 10 dB below the receiver noise floor (S8 E11), which bounds the desensitisation to 0.41 dB.

**Worked example 11.1.** *EOSAT-1 receiver desensitisation margin.*

*Inputs.* Uplink at 2025.0 MHz, 4000 bit/s, required Eb/N0 9.6 dB, implementation loss 2.0 dB, atmospheric loss 0.5 dB at zenith, scaled by sin 30°/sin ε below 30° as the simulator and Chapter 13 do (2.87 dB at 5°), polarisation loss 0.3 dB, spacecraft antenna gain 3 dBi (`ttc.yaml`); ground station EIRP 53 dBW and spacecraft system noise temperature 800 K (`manual/05_ttc.md` §3.1); 513 km altitude; 5° minimum elevation (`planning/ground_stations.yaml`). Noise bandwidth taken equal to the 4 kHz bit rate `[ASSUMPTION]`. Criterion −10 dB re noise floor (S8 E11).

*Method.* Slant range for a spherical Earth,

$$d = \sqrt{(R_E + h)^2 - R_E^2\cos^2\varepsilon} - R_E\sin\varepsilon$$

free-space loss L = 20 log₁₀(4πd/λ), received power, C/N₀, Eb/N₀ and margin; receiver sensitivity as the received power that gives exactly the required Eb/N₀; noise floor and interference limit in the 4 kHz bandwidth; margin remaining for a measured interference I.

*Result.* At 5° the slant range is 2112 km and the free-space loss 165.1 dB (163.3 dB at 10°, against the manual's 164.0 dB at 10°). The received power is −82.2 dBm, C/N₀ = 87.3 dB-Hz and Eb/N₀ = 49.3 dB after the implementation loss, a margin of 39.7 dB on the 9.6 dB requirement. The receiver's sensitivity is −121.9 dBm. The noise floor in 4 kHz at 800 K is −133.5 dBm (−169.6 dBm/Hz), so the interference limit at −10 dB is −143.5 dBm in the TC bandwidth.

**Table 11.2** — Uplink margin left at 5° elevation for a measured in-band interference I (4 kHz bandwidth, T_sys = 800 K).

| I (dBm in 4 kHz) | I relative to noise floor | Desensitisation | Margin left |
|---|---|---|---|
| none (−200) | −66.5 dB | 0.00 dB | 39.7 dB |
| −143.5 (the S8 limit) | −10.0 dB | 0.42 dB | 39.3 dB |
| −133.5 | 0.0 dB | 3.03 dB | 36.7 dB |
| −120 | +13.5 dB | 13.74 dB | 26.0 dB |
| −100 | +33.5 dB | 33.55 dB | 6.2 dB |

*[Source: analysis/ch11_emc_magnetic.py sections U and D]*

*Sanity check.* With no interference the procedure returns the clear-sky margin of 39.7 dB, and the difference between received power and sensitivity is the same 39.7 dB, which confirms the two calculations are consistent. The interference that would close the link exactly at 5° is −93.8 dBm, 50 dB above the S8 limit. The margin equals S8's figure at 5° (S8 N3) and the manual-based baseline of Chapter 13. The uplink inputs themselves are not settled: the configuration holds no receiver noise temperature or ground EIRP, and the baselines in use differ by 35.5 dB (finding V1-DR-16, Chapter 13). The 800 K used here is the manual's value; the S8 criterion discussed below inherits the same uncertainty.

The uplink margin is so large because a professional ground station transmits tens of watts into a 9 m dish while the spacecraft's receiver needs only 4 kbit/s. The manual's own conservative statement, more than 6 dB at 5°, is a requirement floor, and S8 records that the configured inputs give far more (S8 N3). Why, then, test at all? Because the margin protects the nominal case. The cases that use it up are the ones operations cares about most: commanding through the low-gain patch that faces away from the station during a tumble, at low elevation, with the spacecraft in a mode that runs every switching load at once (LEOP detumble with the magnetorquers at full current, the cooler starting, the transmitter keyed). A self-generated interference of −100 dBm, which a poorly filtered switching regulator next to the receiver can produce, would leave only 6.2 dB in that case, and the margin would vanish if the station ran at reduced power. The desensitisation test finds such a source on the ground, where a ferrite, a filter or a re-routed cable fixes it.

### 11.3.2 What the measurement chain must achieve

A limit 10 dB below the receiver's own noise floor is hard to measure, and the test plan must face the arithmetic before the test. Spread over the 4 kHz bandwidth, the −143.5 dBm limit is −179.6 dBm/Hz, which lies below the thermal noise of any room-temperature measurement system, kT₀ = −174.0 dBm/Hz. Narrowband and broadband emissions need different measurements.

*Narrowband spurs* (clock harmonics, converter switching harmonics) are lines whose power does not depend on the analyser's resolution bandwidth (RBW), while the analyser's noise floor falls with the RBW. With a preamplifier of 1 dB noise figure ahead of the analyser, the measurement floor is −173 dBm/Hz + 10 log₁₀(RBW): −137.0 dBm in a 4 kHz RBW (above the limit, so useless), −153.0 dBm in 100 Hz and −163.0 dBm in 10 Hz, which puts the floor 19.5 dB below the limit. Without the preamplifier, a typical analyser with a displayed average noise level of −150 dBm/Hz `[ASSUMPTION]` reaches only −140.0 dBm in 10 Hz, above the limit. The chain therefore needs a low-noise preamplifier, a narrow RBW and enough sweep time for that RBW across the TC channel.

*Broadband noise* (digital bus activity, wideband switching noise) adds to the floor in proportion to bandwidth, so a narrower RBW does not separate it from the measurement noise. If the spacecraft added broadband noise at exactly the limit, the floor measured through the 1 dB preamplifier chain would rise by 0.86 dB. Detecting a rise of that size needs a reference: the same chain, same settings, with the antenna port terminated in 50 Ω at the same temperature, measured immediately before and after each mode sequence, with enough averaging that the difference is resolved to a few tenths of a decibel. The test procedure records both runs and the difference.

*[Source: analysis/ch11_emc_magnetic.py D.meas_*, D.broadband_*]*

A second route avoids the measurement-floor problem by measuring what matters directly: the receiver's own performance. With the spacecraft in each emissive mode, an RF test set injects an uplink at a calibrated level through a coupler at the antenna port, steps it down towards the sensitivity (−121.9 dBm), and records the command acceptance rate or the receiver's reported lock and signal level. A desensitisation shows up as a higher threshold in the noisy modes than in a quiet reference mode. This needs the RF special check-out equipment of Chapter 7 and the commanding path of the MCS, both of which the end-to-end tests of Chapter 13 use anyway, so the two tests are often combined.

### 11.3.3 Most emissive modes

GEVS allows the test to be limited to the most emissive modes when they can be defined [GEVS App. B §2.5]. For EOSAT-1 the power lines in `eps.yaml` and the mode powers in `aocs.yaml` identify the candidates:

**Table 11.3** — Candidate most emissive modes of EOSAT-1, from its switched loads.

| Mode or activity | Loads switching | Why emissive |
|---|---|---|
| Imaging with cooler on | Payload 5.5 W, FPA cooler 15 W, data handling at 96 Mbit/s | Cooler motor drive; high-rate detector readout and storage |
| Downlink at HIGH rate | Transmitter 11 W DC, QPSK at 128 kbit/s | Power amplifier and its supply; modulator clocks |
| AOCS FINE_POINT | Reaction wheels (15 W mode power), star trackers at 4 Hz | Wheel motor commutation; tracker image readout |
| Detumble and desaturation | Magnetorquers up to 1.6 A·m² each | Pulse-width-modulated coil drives, magnetic and conducted |
| Propulsion warm-up and firing | Reservoir heater 20 W, power unit 2 W idle, 60 W firing | Heater switching; RF discharge and its kilovolt grid supply (firing in vacuum only, so the system test sees the heater and the idle power unit) |
| Software upload and memory dump | OBC at full load, mass memory writes | Processor and memory bus activity |

*[Source: eps.yaml line powers; aocs.yaml mode powers; payload.yaml data rate; prop.yaml]*

The EGSE runs these modes as scripted sequences through the procedure runner of Chapter 7, so each spectrum is time-tagged against the mode that produced it, and the same sequences become regression tests for any later software change.

### 11.3.4 Transmitter-on susceptibility

The second integrated test checks the reverse path. GEVS Appendix B asks that the integrated CubeSat demonstrate compatibility with the RF energy its own transmitters and antennas generate, by transmitting at full power out of each transmit antenna while the platform runs through its normal operations, possibly limited to the most susceptible modes [GEVS App. B §2.5]. For EOSAT-1 that means the S-band transmitter at its highest configured RF level (5 W at PA level 2, `ttc.yaml pa_max_power_w`, with 2 W the nominal reference) through each patch antenna, and the UHF beacon at 1.0 W through its dipole, with the antennas radiating into an anechoic chamber or absorber. A dummy load would hide the effect under test, which is coupling from the real antenna into the spacecraft's own cables. The most susceptible modes are the ones with sensitive analogue chains active: imaging (detector readout), AOCS with the magnetometer and sun sensors in the loop, and the cold restart of the OBC. Pass criteria are the absence of resets, of telemetry discontinuities and of out-of-family sensor readings, judged against the same modes run with the transmitter off.

Testing at full power in the open is not allowed. The radio licence conditions apply from the first radiation (L1, *Space Law, Licensing and Export*), which is one reason both tests are done in a shielded room or anechoic chamber.

---

## 11.4 Launch-provider EMC requirements

Because EOSAT-1 stays powered off from delivery to the launcher until it leaves its dispenser [LSP-317, §6.2.9; CDS-14.1, §2.3.2], its only possible emissions during launch are those of a fault: an inhibit that fails and a transmitter that starts. The launch-provider EMC requirement therefore becomes an inhibit requirement, verified by design, by inspection and by the inhibit tests of Chapters 9 and 12, and LSP-REQ-317.01 asks for at least three independent inhibits against inadvertent RF transmission [LSP-317, §6.2.11].

A provider may still ask for an electromagnetic interference safety margin (EMISM), typically a demonstration that the payload's electro-explosive or other sensitive circuits have a margin of several decibels against the launch site's RF environment, including tracking radars. For a CubeSat that launches unpowered and contains no electro-explosive devices (LSP-REQ-317.01 forbids them in CubeSats [LSP-317, §6.2.7]), the answer is usually an analysis: the spacecraft's circuits are unpowered and their only RF exposure is the field inside the dispenser, which the provider defines. Problem 4 asks for that analysis. GEVS Appendix B names compatibility with ground-based tracking radars as a CubeSat concern [GEVS App. B §2.5]; for EOSAT-1, launching unpowered, it reduces to whether the radar field at the pad could induce enough current in the burn-wire release circuits to cut a wire. Those circuits are open while the deployment switches are depressed, so the analysis checks the switch isolation and the length of exposed wiring.

---

## 11.5 Magnetic cleanliness

### 11.5.1 Sources of spacecraft magnetism

A spacecraft's magnetic moment has three parts. *Permanent* magnetism comes from magnetised materials: motor magnets in reaction wheels, ferromagnetic fasteners and connector shells, relays, and any deliberate permanent magnets. *Induced* magnetism comes from soft magnetic materials magnetised by the Earth's field, and changes with attitude. *Stray-field* magnetism comes from current loops: battery cells and their interconnections, solar array strings, harnesses and power lines. A current I flowing around a loop of area A gives a dipole m = IA, so a 2 A loop of 50 cm² enclosed by a careless harness route makes 0.01 A·m², as much as the whole of EOSAT-1's configured residual dipole.

EOSAT-1's configuration sets its residual dipole to the vector (0.008, −0.005, 0.006) A·m², magnitude 0.0112 A·m² (`aocs.yaml`; NUMBERS H6.4), and the simulator applies the torque m × B to the attitude dynamics. The value is a configuration estimate with no measurement behind it. S4 owns the dipole allocation; V1 proposes an acceptance value of 0.02 A·m² (V1-X11), and the test supplies the measured value that replaces the configured one.

The CubeSat Design Specification limits any passive magnets to a field of 0.5 gauss (50 µT) above the Earth's field outside the CubeSat's static envelope [CDS-14.1, §2.1.8]. A small magnet mounted 5 cm inside the envelope reaches that limit with a dipole of 0.0313 A·m², and one 2 cm inside with only 0.0020 A·m². Any permanent magnet near the surface, such as a magnetic latch or a dipole compensation magnet (Problem 5), must be checked against the CDS limit as well as against the attitude budget.

### 11.5.2 Dipole measurement

GEVS asks that, when magnetic properties need to be controlled, the DC magnetic test be performed after vibration, so that any magnetisation caused by the vibration facility's fields can be corrected [GEVS §2.2.1]. The facility must resolve fields of the order of nanotesla, against an Earth background of tens of microtesla. GEVS lists the tolerances for magnetic measurements: magnetic field strength ±1 nT, short-term repeatability ±5 % or ±2 nT whichever is greater, mapping distance ±1 cm, turntable angular displacement ±3°, and displacement of the assembly's centre of gravity from the rotation axis ±5 cm [GEVS §1.13].

The field of a dipole m at distance r and angle θ from its axis has magnitude

$$B(r, \theta) = \frac{\mu_0 m}{4\pi r^3}\sqrt{1 + 3\cos^2\theta}$$

which is μ₀m/(2πr³) on the axis and half of that in the equatorial plane. For EOSAT-1's 0.0112 A·m² the axial field is 2.24 nT at 1 m, 0.66 nT at 1.5 m and 0.28 nT at 2 m; the equatorial field at 1 m is 1.12 nT. The axial field falls to 1 nT, the GEVS field tolerance, at 1.31 m. A useful measurement needs a signal several times the tolerance; the axial field is 5 nT at 0.76 m. Figure 11.3 shows the field against distance.

![Figure 11.3](figures/out/fig_v1_11_3_dipole.png)

**Figure 11.3** — Field of EOSAT-1's configured residual dipole (0.0112 A·m²) against distance, on the axis and in the equatorial plane, with the field of the 0.02 A·m² acceptance value and the band below the GEVS ±1 nT field tolerance.

*[Source: aocs.yaml disturbances.residual_dipole_am2; GEVS §1.13; analysis/ch11_emc_magnetic.py section M]*

Because the field falls as 1/r³ while the dipole approximation holds only when r is several times the source's size, the measurement distance is a compromise. EOSAT-1 is 366 mm long; at 1 m the higher multipoles from sources near its ends contribute a few percent of the field, and at 0.76 m more. The standard technique handles this by measuring at many points and fitting. The spacecraft sits on a non-magnetic turntable at the centre of a magnetically quiet area (a coil facility that cancels the Earth's field, or a site far from steel and traffic with a background magnetometer to subtract drift); fluxgate magnetometers on non-magnetic stands at a fixed radius record the field as the turntable steps round, at two or three heights; the fit gives the three components of the dipole and, with enough points, the quadrupole terms.

**Worked example 11.2.** *Measuring EOSAT-1's dipole and turning it into a torque.*

*Inputs.* Configured residual dipole (0.008, −0.005, 0.006) A·m² (`aocs.yaml`); measurement on a 1 m ring, 12 azimuths at 30° steps and three heights (−0.3, 0, +0.3 m), 36 three-axis readings; measurement error uniform within ±1 nT per axis (GEVS §1.13) `[ASSUMPTION: no drift, no multipole content]`. Geomagnetic field 30 µT and 50 µT (the range used in `aocs.yaml` and V1-X11); wheel torque 2 mN·m and momentum 0.030 N·m·s, magnetorquer 1.6 A·m² (`aocs.yaml`); 513 km circular orbit.

*Method.* (1) Build the linear model B = A m from the dipole field tensor (μ₀/4πr³)(3ûûᵀ − I) at each point; solve for m by least squares in 2000 draws of the measurement noise, and report the mean and standard deviation of |m|. (2) Torque τ = |m|B. (3) For a torque that cycles at orbital rate ω (the field direction in a nadir-pointing body frame rotates about twice per orbit, so orbital rate is the conservative choice), the momentum accumulated before the torque reverses is at most τ/ω.

*Result.* The fit recovers |m| = 0.0112 A·m² with a standard deviation of 0.00079 A·m², 7.1 % of the dipole, from ±1 nT readings at 1 m. The torque is 3.35 × 10⁻⁷ N·m at 30 µT and 5.59 × 10⁻⁷ N·m at 50 µT, 0.028 % of the wheel torque; the dipole is 0.70 % of one magnetorquer's capacity. The orbital period at 513 km is 94.9 min, so the peak momentum the dipole torque can store before it reverses is 5.07 × 10⁻⁴ N·m·s, 1.7 % of one wheel's capacity. At the 0.02 A·m² acceptance value the torque at 50 µT is 1.0 × 10⁻⁶ N·m.

*Checks.* (1) A noise-free fit returns the input dipole to 2.6 × 10⁻¹⁸ A·m², which checks the field model and the solver. (2) The torque at 30 µT is inside the bound that `aocs.yaml` quotes for the residual-dipole disturbance (about 5 × 10⁻⁷ N·m). (3) The equatorial field is half the axial field, as the dipole formula requires.

The measurement sets the test conductor's expectations: with a 1 nT facility, a 1 m ring resolves a dipole of EOSAT-1's size to about 7 %, enough to accept it against 0.02 A·m² with a wide margin and enough for S4 to replace the configured estimate. A dipole of 0.002 A·m², at the level a magnetically careful design achieves, would be close to the resolution of this set-up, and the ring would have to come in to 0.6 m with a multipole fit.

### 11.5.3 From dipole to disturbance torque, and what to do about a large one

The residual dipole is one of four disturbance torques in EOSAT-1's budget, with gravity gradient, aerodynamic drag and solar radiation pressure, all of similar size (a few × 10⁻⁷ N·m, `aocs.yaml`). Two operational effects matter more than its size. First, the dipole torque has a secular component in some attitudes and orbits, which the wheels absorb and the magnetorquers must dump; at 1.7 % of one wheel's capacity per half cycle it is small for EOSAT-1. Second, a large residual dipole biases the desaturation law and B-dot detumble, which assume the magnetorquers are the only commanded dipole; S4 can compensate a measured dipole in software by subtracting it from the commanded magnetorquer dipole, which is the cheapest correction.

If the measured dipole exceeds the acceptance value, the investigation looks for the source by measuring with units powered and unpowered (stray fields from current loops disappear when the current stops), by rotating units, and by deperming (demagnetising in a decaying alternating field) the spacecraft or the offending part. A compensating permanent magnet is the last resort: it must be sized to the measured moment, placed where it does not disturb the magnetometer, checked against the CDS 0.5 G limit, and re-measured after vibration, because a magnet that shifts on its bracket can add to the moment it was meant to cancel.

### 11.5.4 Magnetometer and magnetorquer polarity

The magnetic facility is also the place to check the signs. A magnetometer axis mounted backwards, or a magnetorquer wired with reversed polarity, turns the B-dot detumble law into a spin-up law; the spacecraft will tumble faster after separation, and LEOP will discover it at the worst possible time. The test applies a known field along each body axis with the facility coils (or a calibrated hand-held coil) and checks the sign of each magnetometer channel in telemetry, then drives each magnetorquer positive and measures the sign of its field with the facility magnetometers. The procedure runs through the MCS, so the result is recorded in the same archive as the flight telemetry and the database is validated at the same time (Chapter 7). S4 owns the polarity requirements; this test closes them.

---

## Summary

| Topic | Key points |
|---|---|
| Scope | A CubeSat launches unpowered with one payload, so most MIL-STD-461 tests move to card level; the system tests are RF self-compatibility and magnetic cleanliness (GEVS App. B §2.5) |
| Card level | Ripple at each power-supplying card and at the distribution point, 1 MHz bandwidth; GEVS 200 mV on 12 V is 480 mV scaled to 28.8 V, S3 to set the limit; CE101-style current ripple on the cooler and wheel drives; magnetic emission at the magnetometer |
| Uplink | 2112 km at 5°; −82.2 dBm received; Eb/N₀ 49.3 dB; margin 39.7 dB; sensitivity −121.9 dBm |
| Desensitisation | Floor −133.5 dBm in 4 kHz at 800 K; S8 limit −10 dB = −143.5 dBm (0.41 dB desense); the limit is below kT₀ per hertz, so spurs are measured with a 1 dB preamplifier and 10 Hz RBW (floor −163.0 dBm) and broadband noise as a 0.86 dB floor rise against a terminated reference |
| Transmit-on | Full RF power through each antenna into an anechoic environment, most susceptible modes, no resets or glitches |
| Launch | EMC reduces to inhibits and, if asked, an EMISM analysis of unpowered circuits |
| Dipole | 0.0112 A·m²: 2.24 nT at 1 m axial; 1 nT at 1.31 m; a 36-point fit at 1 m resolves it to 7.1 %; torque 5.59 × 10⁻⁷ N·m at 50 µT; momentum 1.7 % of a wheel per half cycle; measured after vibration; polarity checked in the same facility |

---

## Problems

1. **Ripple scaling.** Scale the GEVS 200 mV recommendation to EOSAT-1's 28.8 V bus and argue for or against proportional scaling, giving one load for which it is right and one for which it is wrong. *(Answer: 480 mV p-p; right for a switching regulator with a percentage input tolerance, wrong for a low-dropout regulator feeding the detector's analogue chain, whose rejection is specified in absolute terms.)*

2. **Magnetometer distance.** At what distance does EOSAT-1's configured dipole give 1 nT on its axis, and at what distance 5 nT? Which would you choose for the measurement ring and why? *(Answer: 1.31 m and 0.76 m; about 1 m, balancing signal against multipole error from a 366 mm spacecraft.)*

3. **Most emissive modes.** From the EOSAT-1 power lines, rank the five loads most likely to produce in-band emission at 2025 MHz and design a mode sequence that exercises them in under 30 minutes. *(Answer outline: cooler drive, transmitter PA supply, wheel commutation, magnetorquer PWM, OBC and memory bus; sequence each alone then all together, about 5 min each.)*

4. **EMISM for an unpowered spacecraft.** A launch provider asks for 6 dB EMISM by test. Explain what EMISM means and write the analysis that answers it for EOSAT-1, which launches unpowered with no electro-explosive devices. *(Answer outline: the margin between the RF field a sensitive circuit can tolerate without activation and the field it sees; with all circuits open behind the deployment switches and burn-wire drivers unpowered, show the induced current in the exposed wiring at the dispenser field is at least 6 dB below the burn-wire firing current.)*

5. **Dipole compensation.** The measured dipole is 0.035 A·m² along +X. Design a permanent-magnet compensation: give the magnet's moment and direction, choose a position at least 0.10 m inside the envelope, and check it against CDS §2.1.8. State two risks. *(Answer: 0.035 A·m² along −X; at 0.10 m inside the envelope its axial field at the surface is μ₀m/(2πr³) = 7.0 µT, below 50 µT; risks: shifting under vibration, disturbing the magnetometer.)*

6. **Desensitisation in a degraded case.** The ground station must operate at 10 dB less EIRP during commissioning. With the S8 limit met exactly, what uplink margin remains at 5°, and what interference level would leave only 3 dB? *(Answer: 39.7 − 10 − 0.41 = 29.3 dB; the interference that leaves 3 dB is −106.8 dBm, 37 dB above the limit.)*

7. **Spur detection.** A clock harmonic at 2025.002 MHz has a power of −150 dBm at the antenna port. Can the chain of §11.3.2 detect it with a 100 Hz RBW and with a 10 Hz RBW? Does it pass the S8 criterion? *(Answer: no at 100 Hz, floor −153.0 dBm gives only 3 dB above floor, marginal; yes at 10 Hz, 13 dB above the −163.0 dBm floor; it passes, being 6.5 dB below the −143.5 dBm limit.)*

---

## References

1. NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS)*, GSFC-STD-7000B, 28 April 2021, §1.13, §2.2.1, §2.5, and Appendix B §2.5. [GEVS] https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf
2. ECSS, *Space engineering — Electromagnetic compatibility*, ECSS-E-ST-20-07C Rev.2, 3 January 2022. [ECSS-E-ST-20-07] https://ecss.nl/standard/ecss-e-st-20-07c-rev-2-electromagnetic-compatibility-3-january-2022/
3. ECSS, *Electromagnetic compatibility handbook*, ECSS-E-HB-20-07A, 5 September 2012. [ECSS-E-HB-20-07] https://ecss.nl/hbstms/ecss-e-hb-20-07a-electromagnetic-compatibility-handbook-5-september-2012/
4. ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022. [ECSS-E-ST-20] https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/
5. US Department of Defense, *Requirements for the Control of Electromagnetic Interference Characteristics of Subsystems and Equipment*, MIL-STD-461G, 11 December 2015. [MIL-STD-461G] https://everyspec.com/MIL-STD/MIL-STD-0300-0499/MIL-STD-461G_53571
6. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, 9 February 2022, §2.1.8, §2.3.2. [CDS-14.1] https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf
7. NASA Launch Services Program, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 30 January 2014, §6.2. [LSP-317] https://explorers.larc.nasa.gov/APMIDEX2016/MO/pdf_files/11_LSP-REQ-317_Rev_B_final.pdf
8. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026. [SPX-RPUG] https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf
9. EnduroSat, *S-Band Transceiver* (product page). [ENDUROSAT-SBAND] https://www.endurosat.com/products/s-band-transceiver/
10. Volume S8, *Spacecraft Communications*, EOSAT-1 extensions E5, E11 and NUMBERS N3 (series cross-reference).
11. EOSAT-1 configuration: `sim/configs/eosat1/subsystems/ttc.yaml`, `aocs.yaml`, `eps.yaml`, `manual/05_ttc.md` §3.1, `planning/ground_stations.yaml`; analysis script `analysis/ch11_emc_magnetic.py` and `analysis/NUMBERS_ch11.md`.
