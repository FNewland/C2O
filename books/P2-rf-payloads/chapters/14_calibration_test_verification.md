# Chapter 14 — Calibration, Test and Verification of RF Payloads

> **Recommended background.** Chapter 1 of this book (the EOSAT-1/AIS interface requirements of Table 1.5), Chapters 2 and 4 (the front-end cascade and its filtering), Chapter 6 (the AIS signal) and Chapter 9 (radiometer calibration). D1, *Concurrent Spacecraft Design*, Chapter 14 (verification vocabulary); V1, *Assembly, Integration and Test*, for facilities and the AIT flow. This chapter turns the EOSAT-1/AIS requirements into a verification matrix, works the bench measurements that close the RF requirements, and plans the in-orbit measurements that continue them.

A receiver becomes an instrument when someone has measured what it does. The analyses of the earlier chapters predict a system noise temperature, a sensitivity, a compression point and a pattern; verification shows that the hardware achieves them, under the environments it will meet, with enough margin that the prediction can be trusted in orbit. For an RF payload this has three parts that a structural or thermal engineer would recognise, and one that is particular to radio. The familiar parts are the verification plan, the environmental tests and the in-orbit commissioning. The particular part is that an RF payload's performance depends on its surroundings: the antenna's pattern on the real spacecraft body, the coupling from the spacecraft's own transmitters, and the electromagnetic noise of every other unit. Those can only be verified on the integrated spacecraft, and some only in orbit.

This chapter follows the requirement from the matrix to the bench, the antenna range, the EMC chamber and the thermal-vacuum chamber, and then to orbit. It works three EOSAT-1/AIS examples: the verification matrix, a Y-factor noise-figure measurement, and a packet-error-rate test with synthesised AIS signals.

## Learning objectives

By the end of this chapter, you will be able to:

1. Write a verification plan for an RF payload, assign test, analysis, review-of-design and inspection methods to each requirement, and place each verification at a level and stage in the sense of ECSS-E-ST-10-02C and ECSS-E-ST-10-03C.
2. Plan and analyse receiver calibrations on the bench: noise figure by the Y-factor method with its uncertainty, sensitivity from a packet-error-rate curve, and linearity and blocking.
3. Plan antenna measurements and deployment tests for a payload antenna at VHF and above.
4. Plan EMC and self-compatibility tests for a receive-only payload against ECSS-E-ST-20-07C and the MIL-STD-461 methods.
5. Define end-to-end tests with synthesised signals and their pass criteria, and plan the in-orbit calibration that continues the ground verification.

---

## 14.1 The verification plan

### 14.1.1 Methods, levels and stages

ECSS-E-ST-10-02C defines four verification methods: test, analysis, review of design and inspection [ECSS-E-10-02]. NASA practice uses test, analysis, demonstration and inspection, and its demonstration (operation without quantitative measurement) corresponds to a functional test in ECSS terms. Each requirement in the payload's specification receives one or more methods, a level at which it is verified (unit, subsystem, spacecraft, or in orbit) and a stage (qualification, acceptance, pre-launch, in-orbit). The verification matrix records all three, and the verification control document tracks each line to its evidence: a test report, an analysis report, a review record, an inspection record.

For a small spacecraft with a protoflight model philosophy, as the series baseline gives for EOSAT-1 (one flight model tested to protoflight levels plus an engineering model for avionics), qualification and acceptance collapse into one campaign on the flight hardware. ECSS-E-ST-10-03C sets the test levels and durations for each model philosophy [ECSS-E-10-03]; GEVS gives the NASA equivalents [GEVS]. Protoflight levels lie between qualification and acceptance: high enough to show the design has margin, low enough not to use up the flight unit's life.

*[Source: series baseline (EOSAT1_SERIES_BASELINE.md, model philosophy); ECSS-E-10-02; ECSS-E-10-03; GEVS]*

Figure 14.1 shows the flow from requirements to evidence that the rest of this chapter follows for EOSAT-1/AIS.

![Figure 14.1](figures/out/fig_P2_14_1_verification_flow.png)

**Figure 14.1** — Verification flow for an RF payload: interface and performance requirements (Table 1.5) are allocated methods, levels and stages in the verification matrix, carried out as analysis, bench, antenna and spacecraft tests, closed in the verification control document, and completed in orbit (Chapter 15).

### 14.1.2 What is particular to RF payloads

RF payloads have properties that shape their verification plans.

The first is that performance requirements are statistical. A sensitivity requirement is stated at a packet-error rate, a noise-figure requirement holds within a measurement uncertainty, and an in-orbit detection requirement depends on traffic. Each test must therefore specify how many trials, what confidence and what uncertainty budget make the result a pass.

The second is that the antenna and its environment are part of the instrument. A front end can be measured on the bench with a signal generator in place of the antenna, but the system noise temperature includes the antenna temperature, the gain includes the body's effect on the pattern, and the interference includes the coupling from the bus's own transmitters through its own antennas. These terms are verified by analysis supported by antenna-range measurements and by a self-compatibility test on the integrated spacecraft.

The third is that the verification continues in orbit. The in-orbit noise floor, message rate and sensitivity are the only direct measurements of the payload in its operational environment. They are planned as part of the verification, with ground baselines and pass criteria, and they close requirements that the ground could only verify by analysis.

### 14.1.3 Worked example WE14.1: verification matrix for EOSAT-1/AIS

**Inputs.** The sixteen interface requirements of Table 1.5 (Chapter 1); the design-review findings that change them: the pre-LNA low-pass filter of P2-DR-04 (Chapter 4), the radiated-emission limit of P2-DR-05 (Chapter 4), the zenith-monopole tilt of P2-DR-03 (Chapter 3); the model philosophy of the series baseline (protoflight model, engineering model for avionics); and the analyses of Chapters 2–6.

**Method.** For each requirement, choose the methods that together close it, the level at which each is applied, and a pass criterion that can be judged from the evidence. Where a test can only reproduce flight conditions approximately (antenna coupling, pattern on the body), pair it with an analysis whose model the test validates.

**Result.** Table 14.1 is the matrix. The level column uses U for unit (the AIS payload on the bench), A for the antenna on its own or on a mock-up, S for the integrated spacecraft and O for in orbit.

**Table 14.1** — Verification matrix for the EOSAT-1/AIS interface requirements (methods T test, A analysis, R review of design, I inspection; levels U unit, A antenna, S spacecraft, O in orbit).

| ID | Method and level | Verification activity | Pass criterion |
|---|---|---|---|
| IR-PWR-01 | T (U, S) | Power in each mode at 20 °C and at the TVAC plateaus, 60 s mean | RECEIVE ≤ 3.5 W at 20 °C; trend with temperature recorded |
| IR-PWR-02 | T (S), R | Switch the `rf_payload` line by telecommand; force the bus below the shed level in the power-system test | Line switches; `rf_payload` is the first line shed |
| IR-PWR-03 | T (U) | Remove power in each mode, restore, read the store | No damage; transferred records intact |
| IR-MEC-01 | I | Weigh payload, antennas, deployers and harness | ≤ 0.30 kg |
| IR-MEC-02 | T (A, S) | Deployment in thermal vacuum at the cold and hot operating limits, gravity offloaded; angle measured | Within 5° of nominal at both limits |
| IR-MEC-03 | A, I | Field-of-view analysis of the deployed geometry (Chapter 3); inspection of the stowed configuration | No intrusion in the star-tracker or imager fields of view; baffle exclusion cone respected with the P2-DR-03 tilt |
| IR-DAT-01 | T (U, S), R | Inject synthesised AIS bursts; read records from segment 7 | 48-byte records, all fields present, only segment 7 written |
| IR-DAT-02 | T (S), A | Inject bursts at known on-board times; time budget analysis | Receive-time error < 10 ms |
| IR-CMD-01 | T (U, S) | Command every mode transition; read housekeeping | All five modes reached and reported |
| IR-HK-01 | T (S), R | Read SID 13 (proposed) for 10 min | 0x0D00–0x0D0F present at 8 s |
| IR-RF-01 | T (U), A | Y-factor on the front end (WE14.2); cascade analysis | See WE14.2 and finding P2-DR-09 |
| IR-RF-02 | T (S), A | Self-compatibility test with the UHF beacon at 1.0 W and S-band at 5.0 W while synthesised AIS is injected; coupling analysis (Chapter 4) | PER at the sensitivity level not degraded by more than the allocated 1 dB |
| IR-EMC-01 | T (S), A | Radiated emissions of the integrated spacecraft at the monopole terminals, 156–163 MHz | ≤ receiver noise floor in 25 kHz less 6 dB |
| IR-EMC-02 | T (S) | S-band and UHF receiver sensitivity with the payload in RECEIVE and CAPTURE | Degradation ≤ 0.5 dB |
| IR-THM-01 | T (U, S), A | Functional and RF performance tests at the TVAC plateaus (Section 14.5) | Performance within specification at the operating limits; see P2-DR-10 |
| IR-OPS-01 | R, T (S) | Review of the LEOP sequence; deployment-timer test | Monopoles released after the UHF dipole and after the dispenser timer |

The table shows a pattern common to RF payloads. The requirements on power, data, commanding and mass verify cleanly by test or inspection at unit or spacecraft level. The RF requirements need a test and an analysis together, because the test reproduces the flight configuration only approximately, and two of them (IR-RF-01 and IR-THM-01) raise questions about whether the requirement can be verified at all with the stated margins, which WE14.2 and Section 14.5 take up.

**Sanity check.** Every requirement has at least one method; every T has a level at which the hardware exists (the payload as a unit, the antenna, the integrated spacecraft); and every A names the chapter whose analysis it relies on. The coverage check is a review-of-design activity in its own right and belongs in the test readiness review.

---

## 14.2 Receiver characterisation on the bench

### 14.2.1 Noise figure by the Y-factor method

A noise source is a calibrated diode whose output, when switched on, is equivalent to a resistor at a hot temperature $T_h$. Its excess noise ratio (ENR) is defined relative to $T_0$ = 290 K as $\mathrm{ENR} = (T_h - T_0)/T_0$, quoted in decibels. When switched off it is a matched resistor at its physical temperature $T_c$, nominally $T_0$. Connected to the input of a receiver with effective input noise temperature $T_e$, it produces output noise powers proportional to $T_h + T_e$ and $T_c + T_e$. Their ratio is the Y-factor:

$$Y = \frac{T_h + T_e}{T_c + T_e}$$

and solving for the unknown gives

$$T_e = \frac{T_h - Y T_c}{Y - 1}, \qquad F = 1 + \frac{T_e}{T_0}$$

The receiver's gain cancels in the ratio, which is why the method is the standard one: only the source's ENR, the cold temperature and a power ratio enter.

The result depends on a few corrections and on one dominant uncertainty.

The second-stage correction applies when the power is read by an instrument after the receiver: the measured $T_e$ includes the instrument's noise divided by the receiver's gain (the Friis formula of Chapter 2). A spectrum analyser with a noise figure of 25 dB behind the AIS front end's 23.7 dB of gain adds 390 K, more than three times the front end's own $T_e$. Either a low-noise preamplifier goes between them (with 20 dB more gain the addition falls to 4.6 K) or, better for an SDR payload, the payload's own receiver measures the power: the AD9361-class transceiver, its decimation chain and a power estimate in the 25 kHz channel make the payload its own power meter.

The cold-temperature correction applies when the source's physical temperature differs from 290 K. Using 290 K in the formula for a source actually at 296 K overstates the noise figure by 0.07 dB on the EOSAT-1/AIS front end; the correction is to measure the source's temperature and use it.

Mismatch matters when the source's impedance changes between its on and off states and the receiver's noise depends on source impedance, as an LNA's does. Sources designed for low-noise measurement keep the change small; the residual belongs in the uncertainty budget.

The ENR uncertainty propagates almost one to one into the noise figure when $Y$ is large: if the source's true ENR is 0.2 dB lower than its label, the measured noise figure is 0.2 dB too high. This is usually the largest term.

### 14.2.2 Worked example WE14.2: Y-factor measurement of the EOSAT-1/AIS front end

**Inputs.**

- Front end: the Chapter 2 cascade (0.3 dB cable, PSA4-5043+ LNA, SAW filter, AD9361-class RFIC), $T_\mathrm{sys}$ = 371.3 K with a 290 K antenna; with the pre-LNA low-pass filter recommended in P2-DR-04 (0.3 dB passband loss), $T_\mathrm{sys}$ = 397.9 K (Chapter 4). The receiver noise temperature referred to the antenna terminal is $T_e = T_\mathrm{sys} - T_\mathrm{ant}$.
- Requirement IR-RF-01: $T_\mathrm{sys}$ below 400 K with a 290 K matched load in place of the antenna (Table 1.5).
- Noise source: ENR 15 dB [assumed for the example]; calibration uncertainty ±0.2 dB [assumed]; cold state at 290 K, and a 296 K case for the correction.
- Power measured by the payload's own channel power estimate in 25 kHz over 1 s per state [assumed].

**Method.** Compute $Y$ for both configurations, invert it to $T_e$ as a check, and propagate the ENR uncertainty, the cold-temperature error and the statistical uncertainty of the power estimates into the noise figure and $T_\mathrm{sys}$. The statistical term follows from the radiometer equation of Chapter 9: a noise power measured in bandwidth $B$ over time $\tau$ has a relative standard deviation $1/\sqrt{B\tau}$, so the ratio of two such measurements has $\sqrt{2/(B\tau)}$. The script is `analysis/ch14_yfactor.py`.

Figure 14.2 shows the set-up and the two noise levels.

![Figure 14.2](figures/out/fig_P2_14_2_yfactor.png)

**Figure 14.2** — Y-factor measurement of the EOSAT-1/AIS front end with the pre-LNA low-pass filter of P2-DR-04. The noise source replaces the antenna; the payload's SDR measures the channel power in each state, so no external instrument's noise enters the result.
*[Source: `analysis/ch14_yfactor.py`; cascade from Chapters 2 and 4]*

**Results.** Table 14.2 gives the expected readings and their sensitivities.

**Table 14.2** — Expected Y-factor results for the EOSAT-1/AIS front end with a 15 dB ENR source (WE14.2).

| Quantity | E3 baseline | With pre-LNA low-pass (P2-DR-04) |
|---|---|---|
| Receiver noise temperature $T_e$ | 81.3 K | 107.9 K |
| Noise figure | 1.07 dB | 1.37 dB |
| Expected Y-factor | 25.70 (14.10 dB) | 24.05 (13.81 dB) |
| $T_e$ recovered from $Y$ by the inverse formula | 81.3 K | 107.9 K |
| Noise figure if the ENR is 0.2 dB below / above its label | | 1.57 / 1.17 dB |
| $T_\mathrm{sys}$ range for ENR uncertainty ±0.2 dB / ±0.1 dB | | 380–417 K / 389–407 K |
| Noise figure with the source at 296 K treated as 290 K | | 1.44 dB (+0.07 dB) |
| Standard deviation of NF from 1 s per state in 25 kHz | | 0.040 dB (Monte Carlo and linear propagation agree) |

**Sanity checks.** (a) Round trip: inverting the predicted $Y$ returns the cascade's $T_e$ to the last digit. (b) Limiting case: as the ENR grows, $Y \to T_h/(T_c + T_e)$ and the sensitivity of the noise figure to the ENR tends to one decibel per decibel, which the 1.00 dB/dB slope in the script confirms at 15 dB. With a 6 dB source the expected Y-factor falls to 5.9 dB and the measurement becomes more sensitive to the power-ratio noise; with 25 dB it rises to 23.6 dB and the receiver must stay linear over a wider range. (c) The statistical uncertainty computed by linear propagation (0.0405 dB) agrees with a 200 000-sample Monte Carlo (0.0405 dB).

**Interpretation.** The measurement is straightforward and the statistics are not the problem: a second of integration per state gives 0.04 dB. The ENR uncertainty is. The low-pass filter of P2-DR-04 leaves the predicted $T_\mathrm{sys}$ only 2.1 K below the 400 K of IR-RF-01, and each 0.1 dB of ENR uncertainty moves the measured $T_\mathrm{sys}$ by 9.2 K. A test with a ±0.2 dB source can report anything from 380 K to 417 K for a front end that meets its prediction exactly. To show compliance with a 2.1 K margin the ENR would need to be known to 0.023 dB, which no field-calibrated noise source offers.

> **Design-review finding P2-DR-09 (IR-RF-01 cannot be verified by test with the recommended filter).** With the pre-LNA low-pass filter of P2-DR-04, the predicted system noise temperature is 397.9 K against the 400 K of IR-RF-01. A Y-factor test with a noise source calibrated to ±0.2 dB brackets the result between 380 K and 417 K, so the test cannot show compliance; the ENR would have to be known to 0.023 dB. *Options:* (a) relax IR-RF-01 to 420 K, as Chapter 4 suggested, which leaves 22.1 K of margin, larger than the 18.3 K that a ±0.2 dB ENR uncertainty produces; (b) verify IR-RF-01 by analysis from unit-level measurements (filter loss by vector network analyser, LNA noise figure by the manufacturer's test data) and keep the system-level Y-factor as a check; (c) replace IR-RF-01 by a sensitivity requirement verified end to end (WE14.3), which tests what the mission needs and makes the noise temperature a design value. *Recommendation:* (a) together with (c): state the sensitivity requirement as the verified performance requirement, keep a relaxed noise-temperature requirement at 420 K as a design check, and record the ENR uncertainty in the test specification.

### 14.2.3 Sensitivity and packet-error-rate curves

Noise figure is a design parameter; sensitivity is what the user buys. For a digital payload the sensitivity is the input power at which the packet-error rate (PER) reaches a stated value. It is measured by injecting packets of known content at stepped power levels and counting the packets that pass their checksum. The set-up is a signal generator that plays a modulated waveform, a calibrated step attenuator, and the payload with its decoder running. Several precautions apply. The generator's own noise floor must sit far below the receiver's, or the measured C/N is the generator's. The power level at the payload's input must be known, which means calibrating the cable and attenuator with a power meter at a level the meter can read and stepping down from there. And the number of packets per step must be large enough that the PER is known with the confidence the requirement asks for: with $n$ packets and a true PER $p$, the standard deviation of the measured PER is $\sqrt{p(1-p)/n}$, which for 1500 packets at $p$ = 0.2 is 0.010.

The signal should contain the impairments the payload will meet in orbit: Doppler offset and rate, the transmitter's frequency error, and the receiver's own imperfections. A clean-signal test verifies the demodulator; an impaired-signal test verifies the payload.

### 14.2.4 Worked example WE14.3: PER against input power with synthesised AIS signals

**Inputs.**

- Signal: AIS bursts at 9600 bit/s, GMSK with BT = 0.4 (as Chapter 6), NRZI coding, HDLC framing with the 24-bit training sequence, start flag, 168 data bits, 16-bit frame check sequence (CRC-16 in its X.25 form) and end flag [ITU-M1371]. Bit stuffing is omitted; it changes the burst length by a few bits.
- Impairments: Doppler offset uniform within ±3.81 kHz (NUMBERS H3) with a rate of 56.5 Hz/s (Chapter 2); ship oscillator error within ±324 Hz (2 ppm, Chapter 4); receiver IQ imbalance of 0.2 dB and 1° (Chapter 4).
- Noise: complex white Gaussian noise with C/N defined in the 25 kHz channel (E3); $E_b/N_0$ = C/N + 10 log(25 000/9600) = C/N + 4.16 dB.
- Receivers: (1) the realistic payload demodulator, a one-bit differential detector after a Gaussian pre-detection filter (bandwidth-time product 0.5), with the frequency offset estimated from the known training sequence and start flag and removed before detection; (2) the same detector without impairments; (3) a reference: the same frames sent as minimum-shift keying (MSK, the BT → ∞ limit of GMSK) and detected coherently with perfect carrier and timing.
- 1500 packets per C/N step from 0 to 16 dB.

**Method.** The script `analysis/ch14_per_curve.py` generates the bursts, applies the impairments and noise, demodulates, decodes NRZI, checks each frame's checksum and counts failures. The PER is plotted against C/N and the C/N at 20 % PER, the criterion used in Report ITU-R M.2084 for the capture ratio [ITU-M2084], is interpolated. Three independent checks are run: the CRC implementation against the published check value of the algorithm (the 9-byte ASCII string "123456789" must give 0x906E); the coherent receiver on MSK against the closed-form error probability $Q(\sqrt{2E_b/N_0})$; and the measured PER against the PER predicted from the measured bit-error rate.

The simulation is the software twin of the bench test of Section 14.2.3. On the bench the same waveforms, written as IQ files, would be played by an arbitrary-waveform generator through the calibrated attenuator, and the C/N axis becomes an input-power axis by adding the noise floor in 25 kHz, $kT_\mathrm{sys}B$ = −128.6 dBm for the filtered front end.

**Results.** Figure 14.3 shows the three curves and Table 14.3 the key values.

![Figure 14.3](figures/out/fig_P2_14_3_per.png)

**Figure 14.3** — Simulated packet-error rate of EOSAT-1/AIS against C/N in the 25 kHz channel, 1500 packets per point. The realistic demodulator (orange) reaches 20 % PER at 9.9 dB, against 18.6 dB of C/N at the horizon with the pre-LNA filter. The ideal coherent MSK reference (grey) shows how much a better demodulator could recover.
*[Source: `analysis/ch14_per_curve.py`; signal parameters from ITU-M1371 as summarised in Chapter 6]*

**Table 14.3** — PER results for EOSAT-1/AIS (WE14.3).

| Quantity | Value |
|---|---|
| C/N for 20 % PER, realistic demodulator with impairments | 9.9 dB |
| Same, no impairments | 10.0 dB |
| C/N for 10 % / 1 % PER, realistic demodulator | 10.8 / 12.4 dB |
| C/N for 20 % PER, ideal coherent MSK reference | 2.3 dB |
| RMS error of the training-sequence frequency estimate at C/N 10 dB | 23 Hz |
| Sensitivity at 20 % PER on the filtered front end (−128.6 dBm floor) | −118.8 dBm |
| Same at 1 % PER | −116.2 dBm |
| Received power at the horizon (NUMBERS H1) | −110.0 dBm |
| Margin at the horizon over the 20 % PER point | 8.7 dB |
| Check: CRC-16/X.25 of "123456789" | 0x906E (published value 0x906E) |
| Check: MSK decision errors at $E_b/N_0$ = 4 dB, simulated / $Q(\sqrt{2E_b/N_0})$ | 0.0125 / 0.0125 |
| Check: PER at C/N 10 dB, measured / from measured BER with paired errors | 0.182 / 0.182 |

**Sanity checks.** (a) The coherent MSK receiver matches the closed-form error probability at every point tested (for example 0.0125 simulated against 0.0125 theoretical at 4 dB, and 0.0023 against 0.0024 at 6 dB), which validates the noise scaling and the C/N–$E_b/N_0$ conversion. (b) The PER predicted from the bit-error rate assuming independent errors, $1 - (1 - P_b)^{184}$, is 0.33 at C/N 10 dB against a measured 0.18. The difference is physical: a differential detector's errors come in adjacent pairs, and NRZI decoding pairs them again, so the number of independent error events is about half the number of bit errors. With that correction, $1 - (1 - P_b/2)^{184}$ = 0.182, matching the measurement. (c) The impairments cost almost nothing (9.9 dB against 10.0 dB, within the statistical spread of 1500 packets) because the training-sequence estimate removes the 4 kHz offset to within about 23 Hz, which rotates the phase by less than 1° per bit.

**Interpretation.** The assumption that has carried the volume since Chapter 2, a required C/N of 10 dB at 20 % PER (NUMBERS assumption A3), is confirmed by simulation for a simple differential demodulator: 9.9 dB. The horizon margin of the filtered front end is therefore 8.7 dB, consistent with the 8.6 dB that Chapter 4 obtained with the assumed 10 dB. The sensitivity of −118.8 dBm lies 1.2 dB above the −120 dBm sensitivity used in Report ITU-R M.2084 [ITU-M2084].

The gap of 7.6 dB between the differential detector and the ideal coherent reference is what a better demodulator could recover. Multi-bit differential detection, maximum-likelihood sequence estimation that undoes the Gaussian filter's intersymbol interference, or coherent detection with phase recovered from the training sequence each recover part of it, at a cost in FPGA resources (Chapter 5). Since the payload's capacity in busy areas is set by collisions and not by the link (Chapter 6), the gain from a better demodulator matters most over empty seas and at the edge of the footprint.

### 14.2.5 Linearity and blocking

Chapter 4 derived the compression and intermodulation limits of the front end and showed that the UHF beacon drives the unfiltered LNA 12 dB into compression. Bench tests verify that analysis on the hardware.

The compression test sweeps a single tone at the payload input and records the output power from the SDR's channel estimate; the input power at which the gain has fallen by 1 dB is the input-referred P1dB. The two-tone test applies two tones of equal power spaced so that one third-order product falls in an AIS channel, and plots the product's level against input power; the slope of three and the intercept with the fundamental's line give IIP3, and with the noise floor they give the spurious-free dynamic range of Chapter 4. The blocking test applies a wanted AIS signal 3 dB above sensitivity together with a strong unwanted signal at the frequency of a known interferer (437.5 MHz for the beacon, 2200 MHz for the S-band transmitter) and raises the unwanted level until the PER of the wanted signal doubles; the level reached, compared with the coupled level the Chapter 4 analysis predicts, is the blocking margin.

The blocking test at unit level replaces the coupling between antennas with a cable and an attenuator set to the assumed isolation. The isolation itself is measured on the integrated spacecraft with the antennas deployed (Section 14.4), and the two together close IR-RF-02.

---

## 14.3 Antenna measurements and deployment tests

### 14.3.1 Pattern measurement at VHF

An antenna's pattern is measured in its far field, where the field has the angular distribution it will have at the ships. The usual criterion is a range of at least $2D^2/\lambda$ for an antenna of largest dimension $D$, together with a distance of many wavelengths so that the reactive near field has died away. At 161.975 MHz the wavelength is 1.85 m. For the deployed EOSAT-1/AIS monopole on the 6U body, $D$ is about 0.83 m (0.463 m of monopole plus 0.366 m of body), so $2D^2/\lambda$ is only 0.74 m, and the binding condition is the wavelength: ten wavelengths is 18.5 m. An anechoic chamber whose absorbers work at VHF and that offers that distance is a large facility.

Two alternatives are common for small spacecraft. A scale model built at a fraction of the size and measured at the corresponding multiple of the frequency reproduces the pattern if the conductors scale too: at 1:5, the monopole becomes 92.5 mm and the frequency 810 MHz, where compact chambers are easy to find. A validated numerical model (method of moments for wire antennas on a conducting body, as Chapter 3 recommends for the NEC-class verification of the monopole patterns) computes the pattern, and a limited measurement on the flight model, return loss and a few pattern cuts, validates it. The verification matrix records the model as the evidence and the measurement as its validation.

### 14.3.2 Return loss

The monopole's input impedance depends on its length, its root geometry and the body. A vector network analyser measures the return loss at the antenna port, stowed and deployed, and the deployed value at 161.975 MHz and 162.025 MHz verifies that the matching network transfers the received power to the LNA. A mismatch with return loss $RL$ dB reflects a fraction $10^{-RL/10}$ of the power; 10 dB of return loss loses 0.46 dB of signal, and the mismatch also changes the noise temperature the LNA sees. The stowed measurement matters for a different reason: the payload may be switched on before deployment, and the stowed antenna must not present a short or an open that damages or oscillates the LNA.

### 14.3.3 Deployment tests

Tape-spring monopoles released by a burn wire are a mechanism, and their verification follows the mechanism rules of the series (S1, *Spacecraft Structures*): deployment at the hot and cold limits in vacuum, with gravity offloaded, and the deployed angle measured against IR-MEC-02. The release circuit is tested for its firing current and timing, and the inhibit chain that prevents release before the dispenser timer expires (IR-OPS-01) is tested by review and by functional test (V2, *Launch Interfaces and Procurement*). The number of deployments before flight is limited by the burn-wire design; the plan counts them and reserves the final, flight-configured deployment for the integrated spacecraft or forgoes it on the flight unit in favour of an engineering-model demonstration.

---

## 14.4 EMC and self-compatibility

### 14.4.1 What applies to a receive-only payload

A receive-only payload transmits nothing, yet it radiates and conducts emissions from its clocks, switching regulators and digital buses, and it is susceptible to emissions from everything else. ECSS-E-ST-20-07C sets the system-level requirement (every unit works in the presence of every other) and the unit-level emission and susceptibility limits and tests [ECSS-E-20-07]. Small-spacecraft practice also uses the test methods of MIL-STD-461 (the current revision is H; much of the CubeSat literature cites G, so a test plan states which it uses) [MIL-STD-461]. The methods that apply to EOSAT-1/AIS are the following.

Conducted emissions on the power line (MIL-STD-461 CE102 or its ECSS equivalent) verify that the SDR's switching regulators do not inject noise into the 28.8 V bus that other units must reject. Radiated emissions (RE102) verify that the payload's clocks and harmonics do not reach the S-band and UHF receivers (IR-EMC-02). Conducted and radiated susceptibility (CS114, RS103) verify that the payload survives and keeps working in the fields of the spacecraft's own transmitters; for a sensitive receiver the radiated susceptibility test at its own operating band is replaced by the self-compatibility test, because a susceptibility level that the receiver "survives" may still blind it. The self-compatibility test is the system-level verification: the integrated spacecraft operates in every mode while the payload decodes a known signal.

### 14.4.2 The self-compatibility test for EOSAT-1/AIS

The test runs on the integrated spacecraft with the monopoles deployed, in a chamber or a quiet open area, with a test antenna radiating synthesised AIS at a level 3 dB above the payload's sensitivity. The PER is recorded in each spacecraft configuration: payload alone, imager imaging, reaction wheels at speed, UHF beacon keying at 1.0 W, S-band transmitting at 2.0 W and 5.0 W, and all together. A configuration passes if the PER at that level stays within the allocation (Table 14.1 uses 1 dB of equivalent sensitivity). The same set-up measures the antenna isolations that Chapter 4 assumed (20 dB beacon to VHF monopole, 30 dB S-band to monopole) by transmitting from the bus antenna at low power and reading the level at the payload's SDR, and it measures the OBC clock harmonic at 160.000 MHz of P2-DR-05 in the payload's own spectrum, which is the most direct radiated-emission measurement the spacecraft can make at the monopole terminals (IR-EMC-01).

A self-compatibility test reproduces the deployed geometry only as far as a deployed spacecraft can be supported on the ground, with ground-support equipment and cables nearby that will not fly. It therefore validates the coupling analysis; it does not replace it. The pass criterion is written as agreement with the analysis within a stated tolerance, as well as an absolute PER limit.

---

## 14.5 Environmental tests with RF performance

### 14.5.1 Thermal vacuum

An RF payload's performance changes with temperature: LNA gain and noise figure, filter centre frequency and loss, oscillator frequency and the SDR's gain calibration all drift. The thermal-vacuum (TVAC) test therefore includes RF performance tests at each plateau as well as functional checks: noise floor in 25 kHz (with the internal noise source or an external one), PER at a level 3 dB above sensitivity, frequency offset of the payload's reference against a laboratory standard, and power in each mode.

The test temperatures come from the operating range. The volume's tools include `tools/testlevels`, which encodes the GEVS and ECSS temperature ladders with their clauses, and its output is used here. For the IR-THM-01 operating range of −20 °C to +50 °C, GEVS adds 10 K at each end for a protoflight test, giving −30 °C to +60 °C, with 15 K for qualification and 5 K for acceptance; the ECSS ladder adds 5 K to the design range for acceptance and 5 K more for qualification, and a protoflight test is run at qualification temperatures, also −30 °C to +60 °C [GEVS; ECSS-E-10-03]. GEVS asks for at least four thermal cycles at system level within twelve in total over the programme, with a 24 h dwell at the system-level plateaus; the tool flags the ECSS cycle counts as still to be confirmed against the standard's tables.

*[Source: `analysis/ch14_yfactor.py` calling `tools/testlevels` (GEVS GSFC-STD-7000B §2.6; ECSS-E-ST-10-03C as read in S2)]*

The result exposes a problem with the placeholders in IR-THM-01. Both routes put the protoflight test range exactly on the non-operating limits of −30 °C and +60 °C that IR-THM-01 states, with zero margin. The flight unit would be tested, operating, at the temperatures it is only required to survive switched off.

> **Design-review finding P2-DR-10 (IR-THM-01 test range coincides with the non-operating limits).** For the IR-THM-01 operating range of −20 °C to +50 °C, the protoflight TVAC range by GEVS and by ECSS is −30 °C to +60 °C, which equals the non-operating range of the same requirement, with zero margin. *Options:* (a) set the operating range from S2's predicted payload temperatures, which on a nadir-pointing 6U are likely narrower, and derive the test range from that; (b) widen the qualification and non-operating capability of the payload to at least −35 °C to +65 °C by part selection (COTS RF parts are commonly rated to industrial ranges, to be confirmed for each part); (c) accept the zero margin with a waiver, which is not recommended. *Recommendation:* (a), with the non-operating limits then set at least 5 K outside the protoflight range. The finding belongs to S2, *Spacecraft Thermal Control*, which owns IR-THM-01's values; P2 records the consequence for the RF test.

### 14.5.2 Vibration and the RF baseline

Vibration can change RF performance even though it does not measure it: a connector that loosens, a filter that detunes, a solder joint that cracks. The RF baseline (noise floor, PER at the sensitivity level, return loss of the stowed antenna) is measured before and after each vibration axis and compared. A change larger than the measurement repeatability, established by repeating the baseline measurement before the campaign, is an anomaly to investigate, whether or not the payload still meets its specification.

### 14.5.3 A TVAC profile for the payload

At unit level the payload's TVAC test with RF performance runs from ambient to the hot plateau, holds until the unit is stable, runs the RF performance tests, then goes to the cold plateau and repeats. With the GEVS protoflight range of 90 K span, a transition rate of 1 K/min, a two-hour dwell and a one-hour RF test at each plateau, one cycle takes 9 h; the cycle count and the dwell at system level come from the standard. The plateau tests include a cold start (switch-on at the cold limit after a soak with power off) and a hot start, because a payload that works once warm may not start cold.

---

## 14.6 End-to-end tests with signal simulators

An end-to-end test verifies the payload from antenna port to ground product: a signal simulator radiates or injects the signals the payload will meet, the payload decodes and stores records, the spacecraft downlinks them through its TT&C chain, and the ground segment's software reconstructs the product. The pass criterion compares the product with the simulator's ground truth: every message the simulator sent, with its time, content and level, is logged, and the product must contain the expected fraction of them with correct content and time stamps.

A useful AIS scenario reproduces a pass over a busy sea at the right scale. The simulator generates a population of ships in a footprint, each reporting at its class's rate with its own Doppler curve along the pass, and adds collisions by summing overlapping bursts, the same model as Chapter 6. Its output is an IQ file at the payload's input frequency, played through the generator. Running the same file through the payload and through a reference decoder on the ground, such as the open-source AIS-catcher [AISCATCHER], separates payload faults from scenario features. A control run with noise only must produce zero decoded messages, which checks that the decoder does not invent messages from noise.

The same method applies to every receiver payload in this book. An ADS-B payload is tested with DF17 frames at the PPM timing of Chapter 7 and verified against pyModeS decoding of the same file [PYMODES]; a GNSS-RO or GNSS-R payload with a GNSS constellation simulator. The simulator files, the ground truth and the decoder versions are configuration items: an end-to-end test result is only reproducible if all three are archived with it.

---

## 14.7 Radiometer and radar calibration specifics

### 14.7.1 Radiometers

A radiometer's calibration (Chapter 9) has a ground part and an in-orbit part. On the ground the receiver's gain, offset and linearity are characterised against external calibration targets at known temperatures in thermal vacuum, the internal references (noise diode, warm load) are tied to those targets, and the antenna pattern is measured so that the brightness temperature can be corrected for the fraction of power received outside the main beam. TROPICS calibrates in orbit with a noise diode and views of cold space through its scanning reflector [BLACKWELL2018]. The verification plan follows the calibration budget of Chapter 9 term by term: each contribution to the 0.61 K total at 250 K has a test or analysis that bounds it.

### 14.7.2 Radars

A SAR is calibrated internally and externally. Internal calibration loops route a sample of the transmitted pulse back through the receiver during operation and track the drift of the transmit and receive chains between external calibrations. External calibration uses targets of known radar cross-section on the ground. A trihedral corner reflector with inner edge length $a$ has a peak radar cross-section of $4\pi a^4/(3\lambda^2)$; at 9.65 GHz a reflector with 1 m edges gives 4340 m² (36.4 dBsm) and one with 0.5 m edges 24.3 dBsm, which stands well above the backscatter of a dark resolution cell and calibrates the radiometric scale of the image. Active transponders do the same with a programmable response. Antenna pattern verification for a phased array uses near-field scanning on the ground and, in orbit, imaging of calibration sites and transponders.

---

## 14.8 In-orbit calibration and commissioning

The ground verification leaves three quantities that only orbit can measure directly: the antenna temperature, the in-situ coupling and interference environment, and the sensitivity against real ships. The commissioning plan for EOSAT-1/AIS measures each against a ground baseline (Chapter 15 prints the card).

**Noise floor.** With the payload in RECEIVE and the spacecraft quiet (beacon and S-band off), the payload's channel power estimate on AIS 1 and AIS 2 gives the in-orbit noise floor. With a 290 K Earth in view the filtered front end predicts −128.6 dBm in 25 kHz. A floor 3 dB higher would mean an antenna temperature of about 690 K, and 6 dB about 1480 K, which is the size of rise that man-made VHF noise from populated regions could produce (Chapter 2 records the antenna-temperature sensitivity as an open risk). Mapping the floor around the orbit turns this risk into data.

**Internal Y-factor.** In CALIBRATE mode (E7) the payload switches an internal noise source into the front end. With an excess noise of 5 dB at the LNA input the floor rises by 5.19 dB on the filtered front end; repeated through the mission, the ratio is an in-orbit Y-factor whose trend shows any change in the front end's noise temperature, independent of the antenna's view.

**Sensitivity against ships.** The final check is statistical. The message rate per channel over sea areas whose traffic is known from terrestrial AIS networks, the distribution of received power in the records (the RSSI field of E5) and the fraction of messages decoded at the edge of the footprint together confirm that the payload's sensitivity in orbit matches the PER curve of WE14.3. A transmitting test source on the ground would give a cleaner measurement, but an AIS transmitter needs its own licence and coordination, and the ships provide the signal free.

**Self-compatibility in orbit.** Repeating the noise-floor measurement with the beacon keying and the S-band transmitting confirms the isolations that the ground test measured on a supported spacecraft. A rise in the floor or a drop in the message rate during transmissions, compared with the ground result, is the in-orbit evidence that IR-RF-02 holds.

---

## Summary

Verification turns a payload's predicted performance into evidence. For EOSAT-1/AIS the sixteen interface requirements map to tests, analyses, reviews and inspections at unit, antenna, spacecraft and in-orbit levels (Table 14.1). The requirements on power, data and commanding close by test; the RF requirements need a test paired with an analysis, because ground tests reproduce the antenna and coupling environment only approximately.

The Y-factor method measures noise figure from a power ratio, so gain cancels; the ENR uncertainty propagates almost one to one into the result. For the filtered front end the expected Y-factor is 13.81 dB (NF 1.37 dB, $T_e$ 107.9 K), and a ±0.2 dB source brackets $T_\mathrm{sys}$ between 380 K and 417 K, so the 2.1 K margin to IR-RF-01's 400 K cannot be shown by test (P2-DR-09). A simulated PER test with Doppler, oscillator error and IQ imbalance gives 20 % PER at 9.9 dB C/N for a one-bit differential demodulator, confirming the 10 dB assumed since Chapter 2: the sensitivity is −118.8 dBm and the horizon margin 8.7 dB. Three checks support the result: the CRC check value, the coherent MSK error rate against $Q(\sqrt{2E_b/N_0})$, and the PER predicted from paired bit errors.

VHF antenna patterns need either a large range or a scale model plus a validated numerical model. EMC verification of a receive-only payload rests on emission tests and a system-level self-compatibility test that also measures the antenna isolations and the OBC harmonic. TVAC levels from `tools/testlevels` put the protoflight range at −30 °C to +60 °C, which coincides with IR-THM-01's non-operating limits (P2-DR-10). In orbit, the noise floor, an internal noise-source Y-factor, message statistics and repeated self-compatibility measurements continue the ground verification.

---

## Problems

**14.1** A receiver has a noise figure of 1.5 dB. What Y-factor would a 6 dB ENR source give, with the cold state at 290 K? Compare with the 13.81 dB of WE14.2 and explain why a low-ENR source makes the measurement more sensitive to power-ratio errors.

**14.2** Write an acceptance criterion for the deployment of one EOSAT-1/AIS monopole in thermal vacuum, including the conditions, the measured quantity, the tolerance and the evidence that closes IR-MEC-02.

**14.3** Which EMC tests apply to a receive-only payload? For each of CE102, RE102, CS114 and RS103 say what it protects and whether the self-compatibility test can replace it for EOSAT-1/AIS.

**14.4** Plan a TVAC RF-performance profile for the AIS payload at unit level using the GEVS protoflight range of Section 14.5.1, a 1 K/min ramp, 2 h dwell and 1 h of RF tests at each plateau. How long does one cycle take, and how long do four cycles take including a 6 h ramp from ambient and back?

**14.5** Define the in-orbit test that confirms AIS sensitivity. State the measurements, the comparison with ground data, and the criterion for success.

**14.6** In WE14.2 the noise source's true ENR is 0.1 dB lower than its calibration label. What system noise temperature does the test report for a front end that exactly meets its 397.9 K prediction, and does it pass a 400 K requirement?

**14.7** How many packets per step does a PER test need for the standard deviation of a measured PER of 0.2 to be 0.01? What does it become at a PER of 0.01, and what does this imply for verifying a 1 % PER sensitivity?

**14.8** The noise floor measured in orbit on AIS 1 is −125.0 dBm in 25 kHz over the North Atlantic and −128.5 dBm over the Arctic Ocean. Estimate the antenna temperature in each case for the filtered front end ($T_\mathrm{sys}$ 397.9 K with a 290 K antenna) and suggest a cause for the difference.

**14.9** A trihedral corner reflector is to stand 20 dB above a dark resolution cell with σ⁰ = −20 dB and an area of 3 m × 1.5 m on an X-band image at 9.65 GHz. What edge length is needed?

### Answers

14.1 $T_e$ = 119.6 K; Y = 3.82 (5.82 dB). With low ENR, Y is close to 1 and $T_e = (T_h - YT_c)/(Y-1)$ divides by a small number, so a given relative error in Y gives a larger error in $T_e$.
14.2 Open; for example: at −20 °C and +50 °C in vacuum, after release by the flight burn-wire circuit with gravity offload, the monopole axis lies within 5° of nominal, measured by photogrammetry, with the test report and images as evidence.
14.3 CE102 protects the power bus from the payload's regulators; RE102 protects the S-band and UHF receivers from the payload's emissions; CS114 and RS103 verify immunity. The self-compatibility test replaces RS103 at the payload's own band, where a survivable field still desensitises the receiver, but not the unit-level emission tests.
14.4 2 × 90 K at 1 K/min = 3 h of ramps plus 2 × 3 h of dwell and test = 9 h per cycle; four cycles 36 h, plus 6 h, 42 h.
14.5 Open; measure message rate, RSSI distribution and edge-of-footprint decode fraction over areas of known traffic, and the noise floor; compare with the WE14.3 PER curve and the predicted floor of −128.6 dBm.
14.6 It reports 407.1 K and fails the 400 K requirement although the hardware meets its prediction.
14.7 $n = p(1-p)/\sigma^2$ = 1600 at p = 0.2; at p = 0.01, σ = 0.0025 for 1600 packets, a quarter of the PER itself, so verifying a 1 % PER needs several thousand packets per step.
14.8 $T_\mathrm{ant} = T_\mathrm{sys}' - 107.9$ K, with $T_\mathrm{sys}' = 397.9 \cdot 10^{(P + 128.6)/10}$ K: about 800 K over the North Atlantic and about 300 K over the Arctic. Man-made noise and in-band interference from populated coasts and shipping raise the floor in the North Atlantic.
14.9 Cell area 4.5 m², σ = 0.045 m², target 4.5 m² (6.5 dBsm); $a = (3\lambda^2\sigma/4\pi)^{1/4}$ = 0.18 m.
