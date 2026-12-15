# Chapter 14 — RF Verification: From Unit Test to Compatibility Test

> **Recommended background.** ECSS-E-ST-10-02C Rev.1, *Verification* [ECSS_E10_02], and ECSS-E-ST-10-03C Rev.1, *Testing* [ECSS_E10_03], with the testing guidelines ECSS-E-HB-10-03A [ECSS_HB10_03]; GSFC-STD-7000B (GEVS) [GEVS] for the place of RF testing in a NASA environmental programme. This chapter verifies the requirements written in Chapter 1, using the receiver of Chapter 6, the antennas of Chapters 8 to 11, the feed chain of Chapter 12 and the EMC analysis of Chapter 13.

Every number in the first thirteen chapters of this book is a prediction. The margin of 26.0 dB on the worst downlink, the 649 K receiver, the 58.6° cone inside which a patch gives at least 3.0 dBi, the 62.5 dB of transmit-arm rejection the diplexer must provide: each came from a model, and each model rests on inputs that a supplier quoted or that this book assumed. Verification is the work of replacing those predictions with evidence before the spacecraft flies. For the radio that means a campaign that starts with conducted measurements on a single unit, moves to antenna patterns in a chamber, then to the integrated spacecraft radiating, in vacuum and at temperature, with its flight software running, and ends by connecting the spacecraft to the ground station modem that will receive it in orbit. This chapter plans that campaign for EOSAT-1, works the measurement uncertainty of its key tests, and shows how a sensitivity claim, a pattern claim and a compatibility claim are each closed.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Plan an RF verification campaign across unit, subsystem and system levels, with conducted and radiated tests, and assign a verification method and level to each RF requirement.
2. Specify antenna pattern measurements (anechoic far-field range, compact range, near-field scanning) and estimate their uncertainty and the range size they need.
3. Define the functional and performance RF tests in thermal vacuum and the end-to-end test with flight software.
4. Plan the RF compatibility test with the ground station and the network, using recorded and live signals.

---

## 14.1 Verification philosophy for the RF chain

### 14.1.1 Methods and levels

ECSS-E-ST-10-02 recognises four verification methods: test, analysis, review of design and inspection [ECSS_E10_02]. NASA practice uses test, analysis, inspection and demonstration; the two vocabularies map onto each other except that ECSS folds demonstration into test and adds review of design, which covers requirements closed by showing that a drawing or a document says the right thing. For a radio the split is usually clear:

- **Test** for anything a measurement can show directly: output power, frequency, spectrum, sensitivity, bit error rate, pattern, return loss.
- **Analysis** for what cannot be tested in a representative environment on the ground, or only at disproportionate cost: link margin over a pass, attitude-dependent coverage, interference from terrestrial emitters, radiation effects, end-of-life drift.
- **Review of design** for configuration requirements: that the frequency plan in the licence matches the hardware, that the RF inhibits are wired as the launch provider requires.
- **Inspection** for physical features: connector torque, cable routing, the presence of a gasket, the label on a deployable.

Verification is also assigned a level: unit (the transceiver, the antenna), subsystem (radio, feed and antennas together), and system (the integrated spacecraft). A requirement is verified at the lowest level at which the evidence is representative. Receiver sensitivity is a unit-level test, because nothing outside the transceiver changes it, apart from the feed loss ahead of it, which is measured separately. Coverage cannot be verified below system level, because it depends on the body.

*[Source: ECSS-E-ST-10-02C Rev.1, verification methods and levels]*

### 14.1.2 Model philosophy and test levels

The series baseline sets EOSAT-1's model philosophy: a protoflight model (PFM) and an engineering model (EM) for the avionics, with no separate qualification model (EOSAT1_SERIES_BASELINE.md, "Model philosophy"). For the radio, the EM is a second transceiver of the same type, used for interface and software testing and for any test that might damage a unit, such as susceptibility at high levels. The PFM is the flight unit, tested once at protoflight levels and durations (qualification levels with acceptance durations, in the ECSS sense) and then flown [ECSS_E10_03]. The PFM carries the whole test history, so every anomaly in its campaign is a flight concern and every test is planned so that it cannot overstress the unit; the RF tests sit before and after each environmental test as the functional and performance checks that show nothing has changed.

ECSS-E-ST-10-03 distinguishes the functional test, which shows that a unit works (it locks, decodes, transmits), from the performance test, which measures it against its specification (sensitivity to the decibel, frequency to the hertz) [ECSS_E10_03]. A full performance test of a radio takes a day of bench time; a functional test takes minutes. The usual pattern is a full performance test at the start and end of the campaign, and functional tests after each environmental exposure, with a reduced performance set (output power, frequency, sensitivity at one level) where a parameter could drift.

### 14.1.3 What the RF requirements are

Chapter 1 reconstructed EOSAT-1's RF requirement set from `ttc.yaml`, `eps.yaml`, `rfsim.yaml` and the manual. Section 14.7 assigns a method and level to each of them; the next three sections describe the tests they call for.

---

## 14.2 Unit tests: conducted measurements

Conducted tests connect the transceiver's antenna ports to the test equipment through cables and attenuators. They are repeatable to a fraction of a decibel, need no chamber, and measure the radio alone, without the antenna or the body. They are where most of the radio's requirements are closed.

### 14.2.1 Power, spectrum, spurious, frequency

**Output power.** The transmitter's RF output is measured with a calibrated thermal or diode power meter through a calibrated attenuator, at each commanded PA level (1.0, 2.0 and 5.0 W in `ttc.yaml`; Chapter 7 discusses why the 5.0 W level is doubtful for the reference part), at each rung, and across the temperature range in thermal vacuum. The requirement that matters for the link is the 2.0 W NOMINAL level, which sets the 3.0 dBW at the antenna port behind `eirp_dbw`. A power meter measures the average power of the modulated signal; for the constant-envelope BPSK rungs that equals the carrier power, while for the filtered QPSK of the HIGH rung the peak-to-average ratio of Chapter 4 matters for the meter's linearity.

**Occupied bandwidth and spectrum.** A spectrum analyser measures the occupied bandwidth (the band containing 99 % of the power) of each rung and compares it with the predictions of Chapter 4: 3.11 kHz for SAFE, 49.76 kHz for LOW and 99.51 kHz for HIGH (NUMBERS S1). The same measurement checks the out-of-band roll-off against the mask of ITU-R SM.1541 [ITU_SM1541] and the spectral limits of CCSDS 401 [CCSDS401], and looks for the converter sidebands at 2200 ± 0.5 MHz that Chapter 13 predicted.

**Spurious emissions.** The analyser sweeps from well below the lowest internal frequency to beyond the fifth harmonic of the carrier, with the carrier notched out if necessary so that the analyser's own distortion does not create false spurs. Harmonics of the S-band transmitter (4400, 6600 MHz) and of the UHF beacon (875, 1312.5, 1750, 2187.5 MHz) are recorded with their levels relative to the carrier; the beacon's fifth harmonic is the one Chapter 13 tied to a requirement.

**Frequency.** A frequency counter or the analyser's marker, locked to a reference better than 0.1 ppm, measures the carrier frequency. The specification is the reference oscillator's ±2 ppm `[EXTENSION]` E5, which is ±4.40 kHz at 2200 MHz and ±4.05 kHz at 2025 MHz. In thermal vacuum the frequency is logged against temperature, because a TCXO's residual temperature curve is the largest contributor to its error over a mission.

### 14.2.2 Receiver sensitivity and bit error rate

The sensitivity test applies a known, low signal level to the receiver input and measures whether the receiver meets its error-rate requirement at that level. The difficulty is the level: −124.9 dBm is far below the range in which a signal generator's output is accurate, and far below anything a power meter can measure. The answer is to generate the signal at a level where it can be measured, calibrate the path there, and reduce it by a chain of calibrated attenuators. Worked example 14.2 below builds the chain and its uncertainty budget.

The error-rate measurement itself needs enough bits. To claim a bit error rate no worse than $p$ with confidence $CL$ after observing $k$ errors in $n$ bits, the Poisson model gives the condition that a true rate of $p$ would produce $k$ or fewer errors with probability $1 - CL$:

$$\sum_{j=0}^{k} \frac{(np)^j e^{-np}}{j!} = 1 - CL$$

For $k = 0$ this has the closed form $n = -\ln(1 - CL)/p$. For $p = 10^{-6}$ at 90 % confidence that is $2.30 \times 10^6$ error-free bits, which takes 576 s at the 4 kbit/s telecommand rate. Allowing one error raises the requirement to $3.89 \times 10^6$ bits (972 s), and allowing three errors to $6.68 \times 10^6$ bits (1670 s). A sensitivity test at one level and one temperature therefore takes ten to thirty minutes at the uplink rate, and a test plan that calls for sensitivity at three levels, three temperatures and two receivers has to budget for it. On the uplink the receiver's output is the sequence of telecommand frames it accepts or rejects, so the practical measurement is a frame error rate, counted by the computer or the EGSE, and converted to an equivalent bit error rate through the code structure of Chapter 5.

*[Source: `analysis/ch14_test_uncertainty.py`]*

The downlink counterpart is the transmitter's modulation quality, measured with a test receiver, and the bit error rate through a calibrated noise source: the test set adds white noise to the transmitted signal at a known $E_b/N_0$ and the demodulator's error rate is compared with theory. Section 14.6 uses the same method to check the test set itself.

### 14.2.3 Modulation quality

A vector signal analyser demodulates the transmitter's output and reports the error vector magnitude (EVM), the carrier suppression, the I/Q amplitude and phase imbalance, and the symbol-rate accuracy. Chapter 4 related each impairment to the limits of CCSDS 401 [CCSDS401] and worked the example of 0.5 dB and 2° of imbalance. The measurement is made at each rung, because the SAFE and LOW rungs are BPSK and the HIGH rung QPSK, and a modulator can meet its specification in one mode and not the other. For the receiver, the corresponding tests are the acquisition range (a signal swept across ±60 kHz, E5, must be acquired), the acquisition time and the tracking of a Doppler ramp at the rate Chapter 2 computed for an overhead pass.

---

## 14.3 Antenna measurements

### 14.3.1 Anechoic and compact ranges

An antenna pattern is defined in the far field, where the radiated field has a $1/r$ amplitude dependence and a phase front that is locally plane. A measurement at finite distance $r$ sees a spherical wave across the aperture of the antenna under test, with a path difference between centre and edge of

$$\Delta = \sqrt{r^2 + (D/2)^2} - r \approx \frac{D^2}{8r}$$

for an aperture of largest dimension $D$. Requiring $\Delta \le \lambda/16$, a phase error of 22.5° or $\pi/8$, gives the Fraunhofer distance $r \ge 2D^2/\lambda$. Two further conditions keep the measurement clear of reactive coupling between the two antennas and keep the amplitude taper across the antenna under test small. Chapter 8 combines the three into the test rule this book uses, $r \ge \max(2D^2/\lambda, 10\lambda, 10D)$ `[ASSUMPTION: the 10λ and 10D terms are range rules of thumb, as stated in Chapter 8]`, and this chapter applies the same rule.

In a far-field anechoic chamber the source antenna and the antenna under test face each other across the required distance, and the walls are lined with absorber so that reflections arrive at the antenna under test at a level well below the direct wave. The region in which the incident field is uniform enough for the measurement (amplitude and phase ripple below stated values) is the quiet zone. Its size limits the largest object that can be measured, and its ripple is one of the main uncertainty terms.

A compact range replaces the long distance with a reflector: a feed illuminates a parabolic reflector whose collimated output is a plane wave over a quiet zone of a fraction of the reflector's size. A compact range measures a large antenna at high frequency in a small room, at the cost of a precise reflector and edge treatment. For EOSAT-1 at S-band a conventional far-field chamber is large enough (Worked example 14.3); compact ranges become attractive at X- and Ka-band, where $2D^2/\lambda$ for a whole spacecraft runs to tens of metres.

### 14.3.2 Near-field scanning

A near-field scanner measures amplitude and phase over a surface close to the antenna (a plane, a cylinder or a sphere) and computes the far-field pattern by a modal transformation. The sampling must be dense enough to capture the field, at spacing no wider than $\lambda/2$ for a planar scan, and the probe's own pattern must be corrected for. A spherical near-field scan of a whole small spacecraft is the most complete pattern measurement available: it captures the full sphere, including the back lobes and the region behind the ground plane where the patch pattern of `[EXTENSION]` E2 has its −10 dBi floor. Its cost is acquisition time and the need for a phase-stable cable to the probe, or a phase reference for a radiating spacecraft whose transmitter is not phase-locked to the scanner.

### 14.3.3 Measuring the antenna on the spacecraft

Chapter 11 showed that EOSAT-1's coverage is a property of the body as much as of the patches: the combined pattern depends on the face panels, the deployed solar wings and the switching or splitting between the two patches. Patterns measured on an isolated patch verify the patch design (E1, E2) but not the coverage requirement. The coverage measurement needs the antenna on a structure representative of the flight body, which leaves two options.

- **A mock-up**: a metal model of the spacecraft's outer surfaces with the flight-type antennas mounted, measured early, before the PFM exists. It is cheap and can be modified to try a different antenna position. Its weakness is fidelity: harness, gaps between panels, the solar cells' cover glass and the exact wing positions are approximated.
- **The PFM**: the real spacecraft on the chamber positioner, radiating through its own transceiver. It is the true configuration, but the measurement comes late, when a bad result can only be accepted or fixed by software (patch switching logic) or by waiver.

The usual compromise is the mock-up for design and the PFM for a reduced verification set: a few pattern cuts through the regions where Chapter 11 predicted nulls or overlap ripple. Problem 14.5 shows what a mock-up result does to the worst-case margin. CASTRO23 describes the range testing of a deployable UHF helix at the antenna level, a useful reference for how a small team organises such a campaign [CASTRO23].

At UHF the chamber problem is harder, because absorber performance falls at low frequency and the required distance grows with wavelength. For the EOSAT-1 dipole, the $10\lambda$ term of Chapter 8's rule is 6.85 m, and the absorber that keeps reflections low at 437.5 MHz is deep. Many small-spacecraft teams measure UHF antennas outdoors on an elevated range, or use near-field scanning, or accept a simulated body pattern (Chapter 9) verified by a few measured points and an impedance measurement on the flight body.

---

## 14.4 System RF tests and thermal vacuum

### 14.4.1 Radiated functional test on the integrated spacecraft

Once the radio is integrated, its antenna ports are no longer accessible without breaking the flight feed chain. System-level RF testing therefore uses either an RF test coupler (a coaxial port on the spacecraft, ahead of the antenna switch, removed or terminated before flight) or a radiated link through a small antenna or an "RF hat" placed over the patch. The radiated functional test checks that the integrated chain transmits and receives at all rungs through each patch, that the patch switching follows the commanded selection (E3), and that the measured levels agree with the predicted coupling. Its acceptance criteria are set on differences: a change of more than a stated amount from the previous measurement in the same configuration is an anomaly, regardless of the absolute value, because the absolute coupling of an RF hat is not known to better than a few decibels.

### 14.4.2 RF in thermal vacuum

The thermal vacuum test is where temperature-dependent RF parameters are measured: PA output power and efficiency, carrier frequency, receiver sensitivity at the extremes, and the PA's dissipation into the `ttc` thermal node (Chapter 7). The radio is operated through the RF test port and a feedthrough in the chamber wall, with the transmit power absorbed in an attenuator outside the chamber. The test sequence follows ECSS-E-ST-10-03: functional and performance checks at ambient before pump-down, functional tests at each hot and cold plateau, performance tests at the extreme plateaus, and a final ambient performance test [ECSS_E10_03]. GEVS gives the NASA view of the same sequence [GEVS].

For EOSAT-1 the TVAC RF checks that carry the most information are the following.

1. **Frequency against temperature.** The TCXO's ±2 ppm specification gives ±4.05 kHz at 2025 MHz. The receiver's acquisition window of ±60 kHz (E5) must cover the uplink Doppler plus this oscillator error. With the closed-form Doppler bound of ±47.4 kHz (NUMBERS N5) the spare is 8.55 kHz; Chapter 2's propagated passes give a slightly larger Doppler and an oscillator budget with 8.1 kHz of spare at the start of life and 2.0 kHz at the end, after three years of assumed ageing. A measured frequency error outside ±2 ppm at any plateau eats into a spare that ageing will consume anyway, and is an anomaly even if the receiver still acquires.
2. **PA output and DC power at the hot plateau.** The PA's efficiency falls as its junction warms. Chapter 7 computed 9.0 W of dissipation at 2.0 W RF; TVAC measures the real figure and the `ttc` node's temperature during a long transmission, which closes the thermal interface with S2, *Spacecraft Thermal Control*.
3. **Sensitivity at the cold plateau.** The low-noise amplifier's gain rises and its noise figure falls in the cold, so sensitivity usually improves; the test confirms that nothing else (an oscillator that fails to start, a connector that opens) changes.
4. **Corona and multipactor.** At 2 W in S-band EOSAT-1 is far below multipactor thresholds (Chapter 12), and the transceiver runs during pump-down only if the supplier's data shows it is safe through the critical pressure region. The test plan states that the transmitter is off during pump-down.

### 14.4.3 End-to-end test with flight software

The end-to-end test sends telecommands from the mission control system, through a station modem or the EGSE, over the RF link into the spacecraft, and receives telemetry the same way. It verifies what no unit test can: that the flight software's handling of the radio (rate-ladder gates, the TX hold-down, the command-loss timer, the patch selection) works with the real hardware. For EOSAT-1 the test script follows the commissioning card COM-006 of O1, *Spacecraft Mission Operations*, which steps the ladder from SAFE to LOW to HIGH and checks the gates: HIGH must be refused while the antenna-deployed flag is clear or DOWNLINK mode is off, and accepted when both are set (`ttc.yaml` `requires_antenna`, `requires_downlink_mode`). The 24 h command-loss switch (`cmd_loss_switch_timeout_s` 86400) is tested with the timer value patched to a shorter figure in a test build, and the flight value checked by review of design, because a 24 h test would occupy the spacecraft for a day.

### 14.4.4 RF inhibit and silence-timer tests

The inhibits and timers of Chapter 1 (§1.3.5) are verified on the integrated spacecraft, because they involve the separation switches, the power system, the computer and both radios together. V2, *Launch Interfaces and Procurement*, owns the tests and V1 places them in the sequence; the radio engineer supplies the RF detection and the pass criteria. The tests are of three kinds.

- **Inhibit function.** With the remove-before-flight pin out, each separation switch is held actuated in turn while the other two are released, and the test shows that neither transmitter can radiate: no RF at the test ports and no current on `ttc_tx` or into the beacon PA. The launch provider asks that the evidence show power held off by the switch itself and not by a software delay, so the test is run with the timers defeated or already expired.
- **Timer.** The separation timer and the beacon start are measured from switch release to first RF, on a test build with the timer shortened for repeated runs and once at the flight value. The test includes a reset during the wait, to show that a reboot neither shortens the wait nor keys a transmitter. For EOSAT-1 as configured, the flight-value run measures the 1900 s of finding V2-DR-16.
- **Day in the life.** The whole sequence is run from switch release through antenna release, first beacon packet, first command and first S-band downlink, with RF detected at the test ports or by a pick-up antenna in the chamber. This run also shows whether anything keys before its time: the detector is recording from switch release, and any emission before the first planned one fails the test.

For the beacon the second and third tests carry more weight than for the S-band transmitter, since after separation only the timer holds it silent (finding S8-DR-25).

---

## 14.5 EMC test campaign

The EMC test campaign implements the matrix of Chapter 13, Figure 13.1. At unit level, conducted emission and susceptibility on the power inputs are measured on the engineering models with a line impedance stabilisation network, current probes and injection probes, using the MIL-STD-461G methods CE102, CS101, CS114 and CS116 or their ECSS equivalents [MIL461G, ECSS_E20_07]. The transceiver's conducted emission on its `ttc_tx` input is the measurement that closes Worked example 13.4: the ripple fundamental at the converter frequency against the bus allocation.

At system level, two tests matter for the radio. The radiated-emission test of the integrated spacecraft, run in a shielded chamber with antennas at a fixed distance, uses the tailored limit of Chapter 13: relaxed in most of the spectrum and tightened around 2025 MHz and 1575.42 MHz, with the spectrum analyser tuned in particular to the in-preselector frequencies 2040 MHz and 2080 MHz that the spur screen found. The self-compatibility test then runs every unit in its operating modes, keys each transmitter in turn, and measures the S-band receiver's sensitivity through the RF test port and the GPS receiver's carrier-to-noise density. The criterion is the one of Chapter 13: the receiver's sensitivity changes by no more than the 0.41 dB that the −144.5 dBm limit allows, within the uncertainty of the sensitivity measurement. Because that uncertainty is about ±0.46 dB (Worked example 14.2), a single measurement cannot resolve a 0.41 dB degradation; the test compares the sensitivity with and without the other units running, in the same set-up, so that the common uncertainty terms cancel and only repeatability remains.

The thruster adds a case to the self-compatibility test. S5's verification matrix assigns to this volume the check that the thruster's RF discharge and grid high voltage are compatible with the S-band and UHF receivers (S5 row PR-19), and that check needs the unit operating. A full firing needs a vacuum chamber, so the test is either combined with the thruster's acceptance firing, with the spacecraft's receivers or representative receivers and antennas in the chamber, or replaced by the supplier's emission data together with a susceptibility test of the receivers at the levels those data give [ASSUMPTION: the choice is agreed with the supplier and V1, as S5 states]. In either form the measurements are the same as for the transmitters: S-band receiver sensitivity, the level at the UHF antenna port, and GPS carrier-to-noise density, with the thruster off and then firing.

The EMC test is usually the last test of the integrated vehicle before the environmental campaign, or the first after it, and its booking is a known schedule risk for small teams who share a facility. V1, *Assembly, Integration and Test*, places it in the EOSAT-1 sequence.

---

## 14.6 RF compatibility with the ground station

### 14.6.1 Why a compatibility test

A radio that meets its own specification can still fail to work with a particular ground station, because the specification and the station's configuration were written by different people from different readings of the same standard. The usual culprits are mundane: the polarity of the pseudo-randomiser, the bit order of the attached sync marker, the convention for the Reed–Solomon dual basis, the sign of the Q channel, the definition of the convolutional code's output order, a frame length that differs by the length of the error-control field. Each is a single setting in a modem and each is enough to make every frame fail. The RF compatibility test connects the spacecraft's radio to the station's own modem (or an identical spare) before launch, and runs every mode the mission will use, at levels and Doppler offsets that span the passes it will fly. The test is a standard part of agency missions; CCSDS has published a test-procedure Green Book on it, which this chapter does not cite because its issue could not be confirmed (SOURCES.md, "Not cited").

### 14.6.2 What is tested

The compatibility test for EOSAT-1 covers, for each of the five stations' modem configurations (Table 14.1 lists the variables):

- downlink acquisition and decoding at each rung: SAFE (1 kbit/s, BPSK, convolutional plus RS, coded symbol rate 2304 sym/s), LOW (16 kbit/s, BPSK, 36 856 sym/s) and HIGH (128 kbit/s, QPSK, RS only, 73 713 sym/s), at levels from the 5° to the zenith case and with a Doppler offset and rate profile from Chapter 2;
- uplink: CLTUs at 4 kbit/s, BCH-coded (Chapter 5), accepted by the on-board decoder, at the station's commanding EIRP reduced through attenuators to the level of a 5° pass;
- rate changes in a pass: the SAFE-to-LOW change of LEOP card LEOP-001 and the LOW-to-HIGH change of COM-006, with the ground modem reconfigured as the cards require;
- the UHF beacon (SID 11) decoded by the receiver a university or amateur station would use.

**Table 14.1** — Variables of the EOSAT-1 compatibility test.

| Variable | Range | Source |
|---|---|---|
| Downlink coded symbol rate | 2304 / 36 856 / 73 713 sym/s | NUMBERS S1; `analysis/ch14_problems.py` |
| Modulation | BPSK (SAFE, LOW), QPSK (HIGH) | `ttc.yaml` `tm_rate_tiers` |
| Doppler offset, downlink | ±51.5 kHz | NUMBERS N5 |
| Level at a 9 m dish LNA input | −86.0 dBm (5°) to −73.8 dBm (zenith) | `analysis/ch15_ops_dataset.py` |
| Attenuation from the 33.0 dBm port | 119.1 dB (5°) to 106.8 dB (zenith) | `analysis/ch14_problems.py` |
| Uplink rate and code | 4 kbit/s CLTU, BCH(63,56) | `ttc.yaml`; `[EXTENSION]` E7 |
| Frame | 1115 bytes, VC0/1/7, FECF present | `rfsim.yaml` `ccsds` |

### 14.6.3 Recorded signals

When the station's modem cannot travel and the spacecraft cannot go to the station, recorded signals are the substitute. The transmitter's output, captured at the RF test port with a calibrated software-defined radio, is stored as complex baseband (IQ) samples with metadata, and the file is played back into the station's receiver at the station's site; in the other direction, the station's uplink is recorded and played into the spacecraft receiver. The EOSAT-1 simulator's RF package already writes IQ recordings in the open SigMF format (`smo_rfsim/recording/iq_recorder.py`, TOOLS.md §1), so the same file format serves the simulator's synthetic signals and the PFM's real ones. A recording verifies the modulation, coding and framing conventions completely; it does not verify acquisition at low level or tracking of a live Doppler profile, which need either the live test or a channel simulator between the recording and the receiver.

The UHF beacon is the easiest case: its signal is decoded by gr-satellites, an open set of GNU Radio decoders for amateur and small-satellite telemetry [GRSAT], or by the O2 tool satlink-rx, and a recording of SID 11 frames from the PFM shared with the amateur community before launch lets volunteer stations configure their decoders in advance.

### 14.6.4 Testing the test set

A compatibility test that fails must point at the spacecraft or the station and never at the test equipment. Before the test, the noise-injection set is checked against theory: a reference BPSK signal is passed through it at several $E_b/N_0$ values and the measured bit error rate is compared with $\frac{1}{2}\mathrm{erfc}\sqrt{E_b/N_0}$. Worked example 14.4 shows the check done in software, the way it would be scripted for the bench.

---

## 14.7 EOSAT-1's RF test plan

### 14.7.1 Worked example 14.1: the RF verification matrix

**Inputs.** The RF requirement set of Chapter 1, the model philosophy of the series baseline (PFM plus EM), the EMC matrix of Chapter 13, and the test methods of Sections 14.2 to 14.6.

**Method.** For each requirement choose the method (T, A, R, I), the lowest representative level (U unit, S subsystem, Y system) and the model (EM, PFM), and state the acceptance criterion in measurable terms (ECSS-E-ST-10-02 [ECSS_E10_02]).

**Result.** Table 14.2.

**Table 14.2** — EOSAT-1 RF verification matrix. RF-01 to RF-16 are the requirements of Chapter 1, Table 1.3; the rows marked with a chapter number are derived requirements added by later chapters. Methods: T test, A analysis, R review of design, I inspection. Levels: U unit, S spacecraft (as Chapter 1).

| ID | Requirement (short form) | Method | Level / model | Acceptance criterion |
|---|---|---|---|---|
| RF-01 | Downlink 2200.0 MHz | T | U / PFM, in TVAC | error within ±4.40 kHz (±2 ppm, E5) at every plateau |
| RF-02 | Uplink receiver 2025.0 MHz | T | U / PFM, in TVAC | reference error within ±4.05 kHz at every plateau |
| RF-03 | Rungs 1 / 16 / 128 kbit/s, modulation and coding of Table 1.1 | T, R | U, S / EM, PFM | each rung decoded by the station modem (Section 14.6); modulation quality within CCSDS 401 limits |
| RF-04 | Telecommand decoding at 4 kbit/s | T | U, S / PFM | CLTUs accepted; frame error rate at RF-08 level per Section 14.2.2 |
| RF-05 | PA output 2.0 W (33 dBm) at nominal level | T | U / PFM, all plateaus | measured power within the licensed tolerance, all rungs |
| RF-06 | EIRP ≥ 6.0 dBW in each patch's coverage cone | A from T | S / mock-up and PFM | analysis from measured port power, feed loss (E4) and pattern; gain ≥ 3.0 dBi within 58.6° of each boresight |
| RF-07 | Each rung closes with the policy margin at 5° | A | S | budget of Chapter 3 recomputed with measured RF-05, RF-06 and coding performance |
| RF-08 | BER ≤ 10⁻⁵ at 4 kbit/s at −120 dBm or lower | T | U / PFM, in TVAC | error-rate target met at −120.5 dBm nominal (−120 dBm less the 0.46 dB uncertainty, Worked example 14.2) |
| RF-09 | Occupied bandwidth 3.11 / 49.76 / 99.51 kHz | T | U, S / PFM | measured 99 % bandwidth not above the licensed value |
| RF-10 | Spurious ≥ 60 dB below carrier | T | U, S / PFM | analyser sweep to the fifth harmonic, both transmitters |
| RF-11 | Receiver on the unswitchable `ttc_rx` line | R, I, T | S / PFM | harness inspection; receiver powered through every EPS load-shed state in test |
| RF-12 | Transmitter off 300 s after last accepted TC | T | S / PFM, flight software | timed in the end-to-end test |
| RF-13 | Transceiver switch after 24 h without TC | T, R | S / EM with patched timer; R for flight value | switch at patched timeout; flight parameter = 86 400 s by review |
| RF-14 | DC power ≤ 1.5 W receiving, ≤ 11 W transmitting | T | U / EM, PFM | measured at nominal bus voltage and at the extremes |
| RF-15 | UHF beacon: SID 11, 437.5 MHz, 1 kbit/s, 1.0 W, independent chain | T, R, I | U, S / PFM | frames decoded by gr-satellites; independence by design review and harness inspection |
| RF-16 | Beacon link closes with the policy margin at 5° | A | S | budget of Chapter 3 with measured beacon power and dipole pattern |
| Ch 6 | Acquisition over ±60 kHz; maximum input −50 dBm | T | U / PFM | acquisition at ±60 kHz with the overhead-pass Doppler rate; no frame errors at −50 dBm |
| Ch 11 | Coverage statistic of Chapter 11 | A, T | S / mock-up, PFM cuts | analysis of combined pattern; PFM cuts agree with mock-up within 2 dB |
| Ch 13 | Self-compatibility: desense ≤ 0.41 dB | T | S / PFM | sensitivity change with all units on, within repeatability |
| Ch 13 | Conducted emission on `ttc_tx` within S3 allocation | T | U / EM | CE measurement below allocation |
| Ch 9 | UHF dipole deploys fully | T, I | S / PFM after vibration | deployment telemetry, visual inspection, impedance within limits |
| Ch 14 | Ground compatibility, all rungs, uplink, beacon | T | S / PFM or EM with station modem | zero frame errors at the zenith level; $E_b/N_0$ at the 5° level as predicted |
| Ch 15 | Licence data match the as-built design; PFD within Table 21-4 | R, A | S | data sheet (Appendix B) against the application; PFD analysis from measured EIRP and pattern |

*[Source: requirements from Chapter 1 and `sim/configs/eosat1/`; methods per ECSS-E-ST-10-02C Rev.1]*

**Sanity check.** Every requirement has at least one method; the rows closed without a test of their own (RF-07, RF-16 and the licence row) all rest on tested inputs, which is the condition Chapter 1 set for an analysis. The matrix's test items group into the unit bench tests, the antenna and spacecraft chamber tests and the TVAC campaign of Figure 14.1.

**Verification.** The matrix is reviewed at the critical design review and closed item by item in the verification control document, with the test report or analysis reference against each line.

![Figure 14.1](figures/out/fig_s8_14_1_test_flow.png)

**Figure 14.1** — RF verification flow for EOSAT-1 from unit level to the launch site.

*[Source: schematic, `figures/scripts/fig_s8_14_1_test_flow.py`]*

### 14.7.2 Worked example 14.2: the conducted sensitivity test

**Inputs.** Target level −124.9 dBm at the receiver input (E5, `analysis/ch13_desense.py`); a vector signal generator producing BCH-coded CLTUs at 4 kBd; a power meter; a 2.0 dB cable, two 30 dB fixed pads and a 0–110 dB step attenuator in 1 dB steps; receiver input VSWR 1.5 and pad output VSWR 1.1 `[ASSUMPTION: typical values; replace with measured return losses]`; calibration certificate uncertainties as listed in Table 14.3 `[ASSUMPTION: typical of calibrated laboratory equipment]`.

**Method.** Set the generator at −19.9 dBm, where the power meter can calibrate the generator-plus-cable level directly (−21.9 dBm at the end of the cable). Insert the pads and set the step attenuator to 43 dB. Combine the standard uncertainties of the contributors by root sum of squares, converting each to a standard uncertainty by its distribution (normal at the stated coverage factor, rectangular as half-width over $\sqrt{3}$, U-shaped mismatch as half-width over $\sqrt{2}$), and quote the expanded uncertainty at $k = 2$. The mismatch limit between source reflection $\Gamma_s$ and load reflection $\Gamma_L$ is $\pm 20\log_{10}(1 + |\Gamma_s||\Gamma_L|)$, with $|\Gamma| = (\mathrm{VSWR} - 1)/(\mathrm{VSWR} + 1)$.

**Result.** The chain delivers $-19.9 - 2.0 - 60 - 43 = -124.9$ dBm at the receiver input (Figure 14.2). Table 14.3 gives the budget.

![Figure 14.2](figures/out/fig_s8_14_2_sensitivity_setup.png)

**Figure 14.2** — Conducted sensitivity test set-up for the EOSAT-1 receiver, with the level at each point of the attenuator chain.

*[Source: `analysis/ch14_test_uncertainty.py`; figure `figures/scripts/fig_s8_14_2_sensitivity_setup.py`]*

**Table 14.3** — Uncertainty budget of the level applied in the sensitivity test.

| Contributor | Value (dB) | Distribution | Standard uncertainty (dB) |
|---|---|---|---|
| Generator plus cable calibrated with power meter at −21.9 dBm | ±0.15 (k = 2) | normal | 0.075 |
| Two 30 dB pads, calibration | ±0.20 (k = 2) | normal | 0.100 |
| Step attenuator, 43 dB setting | ±0.30 | rectangular | 0.173 |
| Mismatch, $|\Gamma|$ = 0.200 and 0.048 | ±0.082 | U-shaped | 0.058 |
| Cable flexing and temperature | ±0.05 | rectangular | 0.029 |
| Repeatability (5 readings) | 0.05 | normal | 0.050 |
| **Combined standard uncertainty** | | | **0.229** |
| **Expanded uncertainty (k = 2)** | | | **±0.46** |

*[Source: `analysis/ch14_test_uncertainty.py`]*

The applied level is known to ±0.46 dB at 95 % confidence. The step attenuator dominates; a calibration of the attenuator at the 43 dB setting actually used, rather than reliance on its general specification, would halve its contribution. The pass criterion follows from the uncertainty. To show with confidence that the receiver meets a level $S$, the test must apply a level that is certainly no higher than $S$, so the nominal setting is $S - U$. For requirement RF-08 ($S$ = −120 dBm) the test applies −120.5 dBm nominal and requires the error-rate target there; the same chain with the step attenuator at 43 dB then characterises the design value of E5, and a pass at −125.3 dBm nominal (−124.9 dBm less 0.46 dB) shows that the receiver also meets its design sensitivity, with 4.9 dB in hand against the requirement. Testing exactly at the requirement would accept a receiver up to 0.46 dB worse than specified.

**Sanity check.** The level arithmetic is exact; the mismatch term of 0.082 dB follows from $20\log_{10}(1 + 0.200 \times 0.048)$; and the result (a few tenths of a decibel) is in line with what a calibrated attenuator chain achieves on a laboratory bench. The test also gives a second route to the noise figure: measure the level at which the frame error rate reaches its threshold and invert the sensitivity equation of Chapter 6 for $T_{sys}$. With the 0.46 dB uncertainty that inversion pins the noise figure only to within about half a decibel, which is why the noise figure itself is measured separately with a calibrated noise source.

**Verification.** This is the verification. The test report records the chain calibration, the step setting, the measured frame error rate and its confidence (Section 14.2.2), and the temperature.

### 14.7.3 Worked example 14.3: pattern test of the patch

**Inputs.** Patch dimensions 45.2 × 35.8 mm (`[EXTENSION]` E1); face panel 100 × 226 mm and 6U body 100 × 226 × 366 mm (`geometry.yaml` `bus.size_m`); UHF dipole 2 × 0.170 m = 0.34 m tip to tip (`geometry.yaml` `length_m`, read as arm length per `[EXTENSION]` E8); frequencies 2200 MHz and 437.5 MHz.

**Method.** Far-field distance $r = \max(2D^2/\lambda, 10\lambda, 10D)$ (Chapter 8) for each configuration, with $D$ the largest dimension of the radiating structure; check the phase error at $r = 2D^2/\lambda$ with the exact path-difference formula, and check agreement with Chapter 8's script (`analysis/ch08_far_field.py`).

**Result.** Table 14.4.

**Table 14.4** — Far-field distances for EOSAT-1 antenna measurements, rule of Chapter 8.

| Configuration | $D$ (m) | $\lambda$ (m) | $2D^2/\lambda$ (m) | $10\lambda$ (m) | $10D$ (m) | Required $r$ (m) | Governing term |
|---|---|---|---|---|---|---|---|
| S-band patch alone | 0.058 | 0.136 | 0.05 | 1.36 | 0.58 | 1.36 | $10\lambda$ |
| Patch on its ±Z face panel | 0.247 | 0.136 | 0.90 | 1.36 | 2.47 | 2.47 | $10D$ |
| Patch on the whole 6U body | 0.442 | 0.136 | 2.86 | 1.36 | 4.42 | 4.42 | $10D$ |
| UHF dipole alone | 0.340 | 0.685 | 0.34 | 6.85 | 3.40 | 6.85 | $10\lambda$ |
| UHF dipole on the whole 6U body | 0.442 | 0.685 | 0.57 | 6.85 | 4.42 | 6.85 | $10\lambda$ |

*[Source: `analysis/ch14_chamber_size.py`, which reproduces `analysis/ch08_far_field.py` to 1 mm]*

An isolated patch can be measured in a small chamber, but its pattern is not the one that flies: the face panel is the patch's ground plane, and the body shapes the pattern below the horizon of the panel. The configuration that verifies coverage is the whole body. At 2200 MHz the phase criterion alone would allow 2.86 m, and the amplitude-taper term $10D$ raises the distance to 4.42 m. With a metre behind the source horn and a metre behind the positioner for absorber and clearance, the chamber's inside length is about 6.4 m (Figure 14.3), within the range of the larger university and industrial chambers. For the UHF dipole the wavelength governs: $10\lambda$ is 6.85 m whatever the antenna's size, the inside length would be about 8.9 m, and the absorber that performs at 437.5 MHz is deep. That combination is why UHF antennas on small spacecraft are so often measured outdoors or by near-field scanning, or verified by a simulated body pattern (Chapter 9) checked at a few measured points.

![Figure 14.3](figures/out/fig_s8_14_3_chamber.png)

**Figure 14.3** — Far-field chamber geometry for the whole-spacecraft S-band pattern test. The 6U body sits in the quiet zone 4.42 m from the source horn.

*[Source: `analysis/ch14_chamber_size.py`; figure `figures/scripts/fig_s8_14_3_chamber.py`]*

**Sanity check.** The exact phase error at $r = 2D^2/\lambda$ comes out between 20.8° and 22.5° across the cases, at or just under the 22.5° design value, as it should; the paraxial approximation slightly overstates the path difference for small $r/D$, which is why the patch-alone case gives the lowest figure. The distances agree with Chapter 8's independent script to 1 mm.

**Verification.** The range's quiet-zone ripple is measured before the campaign by a field probe scan, and the uncertainty budget for gain includes it (Problem 14.1 uses 0.25 dB).

### 14.7.4 Worked example 14.4: the compatibility test

**Inputs.** Rungs, symbol rates, Doppler and levels of Table 14.1; uncoded BPSK as the reference waveform for the test-set check; $E_b/N_0$ of 2, 4, 6 and 8 dB; $2 \times 10^6$ bits per point.

**Method.** First, check the noise-injection test set by passing a reference BPSK signal through it and comparing the measured error rate with theory. Here the check is simulated with numpy (antipodal symbols plus Gaussian noise of variance $1/(2E_b/N_0)$, hard decisions), the same calculation a bench script performs on the analyser's captured data. Second, set the attenuators to reproduce the station levels from the transmitter's 33.0 dBm port. Third, decode each rung through the station modem with the Doppler profile applied, and the UHF beacon through gr-satellites [GRSAT]. The tool satlink-rx of O2 is not present in this checkout (TOOLS.md §1), so its use is described rather than run.

**Result.** Table 14.5 gives the test-set check. The measured error rates agree with theory within the statistical scatter expected from the number of errors counted (the relative standard deviation of a Poisson count of $k$ errors is $1/\sqrt{k}$, about 5 % at 398 errors).

**Table 14.5** — Test-set check: BPSK bit error rate measured through simulated noise injection against theory.

| $E_b/N_0$ (dB) | Errors in $2 \times 10^6$ bits | Measured BER | Theory | Ratio |
|---|---|---|---|---|
| 2.0 | 74 851 | 3.74 × 10⁻² | 3.75 × 10⁻² | 0.998 |
| 4.0 | 24 791 | 1.24 × 10⁻² | 1.25 × 10⁻² | 0.992 |
| 6.0 | 4 860 | 2.43 × 10⁻³ | 2.39 × 10⁻³ | 1.017 |
| 8.0 | 398 | 1.99 × 10⁻⁴ | 1.91 × 10⁻⁴ | 1.042 |

*[Source: `analysis/ch14_test_uncertainty.py`]*

The attenuator settings follow from the station levels. At a 9 m dish the downlink delivers −86.0 dBm to the LNA input at 5° and −73.8 dBm at zenith (Chapter 15, `analysis/ch15_ops_dataset.py`); from the transmitter's 33.0 dBm port that is 119.1 dB and 106.8 dB of attenuation. The compatibility test runs each rung at both levels and at intermediate points, with the Doppler profile, and records frame errors. The pass criterion at the zenith level is zero frame errors over the test duration; at the 5° level, the measured $E_b/N_0$ reported by the modem must agree with the link budget's prediction to within the budget's own uncertainty.

Figure 14.4 shows the configuration.

![Figure 14.4](figures/out/fig_s8_14_4_compat.png)

**Figure 14.4** — RF compatibility test configuration: the spacecraft's radio, a level and Doppler simulator, the station's modem and the mission control system, with recorded IQ files and an SDR decoder for the UHF beacon as the alternative path.

*[Source: schematic, `figures/scripts/fig_s8_14_4_compat.py`]*

**Sanity check.** The Monte Carlo reproduces $\frac{1}{2}\mathrm{erfc}\sqrt{E_b/N_0}$ to within 4 %, inside two standard deviations of a 398-error count; at the lower $E_b/N_0$ values, where tens of thousands of errors are counted, the agreement is within 1 %. A real test set that disagreed with theory by more than its counting statistics would have a calibration error in its noise power or its signal level, and would be fixed before the spacecraft is connected.

**Verification.** The test report lists, per station configuration, the rung, level, Doppler, frames sent, frames received and frame errors, and the modem settings used, so that the station configuration file in the operations data set of Chapter 15 is the one that passed.

---

## Summary

RF verification replaces predictions with evidence across three levels. Conducted unit tests close most of the radio's requirements: power, frequency (±2 ppm, ±4.05 kHz at 2025 MHz), spectrum (3.11 / 49.76 / 99.51 kHz), spurious emissions, modulation quality and sensitivity. Sensitivity at −124.9 dBm is applied through a calibrated attenuator chain whose level is known to ±0.46 dB, so the test applies a guard-banded level, and an error-rate claim of 10⁻⁶ at 90 % confidence needs 2.30 × 10⁶ error-free bits, 576 s at the uplink rate. Antenna patterns verify the patch design on the bench, but coverage needs the body: a whole-6U S-band measurement needs 4.42 m of range, and the UHF dipole 6.85 m set by its wavelength. System tests add the radiated functional check, temperature-dependent parameters in thermal vacuum, the end-to-end test with flight software and the EMC campaign of Chapter 13. The compatibility test connects the radio to the station's modem with every rung, level and Doppler the mission will use, after the test set has been shown to reproduce theory.

## Problems

**14.1** An EIRP measurement by gain substitution uses a standard-gain horn calibrated to ±0.30 dB (k = 2), a receiver calibrated to ±0.20 dB (k = 2), a 3.0 m range known to ±0.02 m, alignment uncertainty ±0.20 dB, cable and connector uncertainty ±0.10 dB (both rectangular), mismatch ±0.10 dB (U-shaped) and quiet-zone ripple ±0.25 dB (rectangular). Compute the expanded uncertainty at k = 2.

**14.2** Using the rule $r = \max(2D^2/\lambda, 10\lambda, 10D)$, what distance does the UHF dipole on the EOSAT-1 body ($D$ = 0.442 m) need for a pattern measurement, and what inside chamber length follows with 1 m of clearance at each end? Which term governs?

**14.3** In thermal vacuum the receiver's reference oscillator is measured at +2 ppm at the cold plateau. What is the frequency error at 2025 MHz, and how much of the ±60 kHz acquisition window remains after the ±47.4 kHz uplink Doppler?

**14.4** How many error-free bits are needed to claim a BER of 10⁻⁶ at 90 % confidence, and how long does that take at 4 kbit/s? Repeat allowing one error.

**14.5** A pattern measurement on a mock-up shows that the combined two-patch pattern falls to −8 dBi in the direction of a station at a particular attitude. What is the HIGH-rung margin at Troll at 5° in that attitude, starting from the 26.0 dB worst case computed with 3 dBi?

**14.6** During a radiated test, EOSAT-1 transmits 2.0 W into a 3 dBi patch. What is the power density at 1 m on boresight? At what distance does it reach 10 W/m², if a facility's personnel-exposure rule uses that figure?

**14.7** The compatibility test reproduces the station levels from the transmitter's 33.0 dBm port. Using the 9 m dish levels of Table 14.1, find the attenuation at 5° and at zenith, and list the coded symbol rates the station modem must be configured for.

**14.8** In a compatibility test the modem reports a BER of 10⁻³ on an uncoded BPSK test pattern at a set $E_b/N_0$ of 7.0 dB. What BER does theory give at 7.0 dB, what $E_b/N_0$ does theory need for 10⁻³, and what implementation loss does the measurement imply? Compare with the 0.7 dB modem share of E4.

### Answers

14.1: combined standard uncertainty 0.28 dB; expanded ±0.55 dB.
14.2: 6.85 m, set by $10\lambda$ ($\lambda$ = 0.685 m), against $2D^2/\lambda$ = 0.57 m and $10D$ = 4.42 m; chamber about 8.9 m inside.
14.3: 4.05 kHz; 8.55 kHz of the window remains.
14.4: 2.30 × 10⁶ bits, 576 s; with one error 3.89 × 10⁶ bits, 972 s.
14.5: 15.0 dB.
14.6: 0.32 W/m²; 0.18 m.
14.7: 119.1 dB and 106.8 dB; 2304, 36 856 and 73 713 sym/s.
14.8: theory 7.7 × 10⁻⁴ at 7.0 dB; 6.79 dB needed for 10⁻³; implementation loss 0.21 dB, inside the 0.7 dB modem share.

*[Source: `analysis/ch14_problems.py`]*

## References

[CASTRO23] Castro, A., Sadowski, D., Obukhov, D., Hiser, R., Mozaffar, N. & Hill, B., "Design and Build Process of a Small Satellite Deployable UHF Antenna", 37th Annual Small Satellite Conference, 2023.
[CCSDS401] CCSDS, *Radio Frequency and Modulation Systems — Part 1: Earth Stations and Spacecraft*, CCSDS 401.0-B-32, October 2021.
[ECSS_E10_02] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018.
[ECSS_E10_03] ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022.
[ECSS_E20_07] ECSS, *Space engineering — Electromagnetic compatibility*, ECSS-E-ST-20-07C Rev.2, 3 January 2022.
[ECSS_HB10_03] ECSS, *Space engineering — Testing guidelines*, ECSS-E-HB-10-03A, 31 May 2022.
[GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021.
[GRSAT] Estévez, D., *gr-satellites documentation*, v5.10.0-git.
[ITU_SM1541] ITU-R, *Unwanted emissions in the out-of-band domain*, Recommendation SM.1541-7, 09/2024.
[MIL461G] US Department of Defense, MIL-STD-461G, 11 December 2015.
From this series: V2, *Launch Interfaces and Procurement*, Chapter 10 (inhibit verification, day-in-the-life test); S5, *Orbit Determination, Control and Propulsion*, Chapter 16 (verification row PR-19).
