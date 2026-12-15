# Appendix D — Labs with Software-Defined Radios and GNU Radio

These labs let a reader receive, decode and measure the signals of this book with inexpensive hardware and open-source software. They are written for a teaching laboratory with a few low-cost SDR receivers, a computer per group and access to an outdoor antenna, and every lab also has a version that uses only synthesised or recorded files, so a reader without hardware can do it.

The software named here is open source: GNU Radio for signal-processing flowgraphs [GNURADIO], AIS-catcher for AIS decoding [AISCATCHER], pyModeS for Mode S and ADS-B decoding [PYMODES], and the SatNOGS network for recordings of real satellite passes [SATNOGS]. Command-line options and interfaces change between versions; each lab names what to do and leaves the exact options to the program's own documentation for the version installed.

Reception of AIS and ADS-B with a receive-only radio is lawful in many countries, but laws on the use and publication of what is received differ. Before a lab, check the rules of the country where it runs, and treat decoded identities and positions as data covered by the course's data policy (Chapter 15). For a lab in Canada the provisions to read are sections 4 and 9 of the *Radiocommunication Act*, summarised in Chapter 1 §1.4.3. Whether receiving, recording and publishing AIS and ADS-B messages is permitted under them, and which receive-only equipment needs no authorisation, is to be confirmed with ISED or the institution's legal office; the research behind this edition did not cover it, and the notice in the front matter applies.

---

## D.1 Equipment and software

**Receivers.** Any SDR that covers 150–1100 MHz with a few megahertz of bandwidth will do: the widely used RTL2832U-based receivers, or AD9361-class SDRs such as the transceiver family the EOSAT-1/AIS design uses [AD9361]. The low-cost receivers have 8-bit converters and modest dynamic range, which is itself a teaching point (Chapter 5).

**Antennas.** A quarter-wave whip at 162 MHz is 0.463 m (Chapter 3) and at 1090 MHz 0.069 m; a ground plane of a few radials improves either. A filter or a tuned antenna that rejects strong local broadcasting stations helps the low-cost receivers.

**Software.** GNU Radio with its companion graphical editor; Python 3 with `numpy`, `scipy` and `matplotlib`; AIS-catcher; pyModeS; the volume's `analysis/` scripts.

**Files.** The synthesised AIS bursts of Chapter 14 (`analysis/ch14_per_curve.py`) can be written to disk as complex IQ samples at 76.8 kS/s by calling its frame and modulator functions; Chapter 7's script carries a published DF17 frame and its PPM waveform. SatNOGS observations include audio and IQ recordings of amateur and educational satellites, which serve for the Doppler lab.

---

## D.2 Lab 1 — Receiving AIS

**Aim.** Receive and decode AIS from ships, measure the received power and C/N, and compare a terrestrial reception with the satellite budget of Chapter 2.

**Steps.**

1. Tune the SDR between the two AIS channels (162.000 MHz) with a sample rate of at least 96 kS/s complex, enough to capture both 25 kHz channels with Doppler-free margin; a higher rate with digital channelisation follows the design of Chapter 5.
2. Run AIS-catcher on the live stream or on a recording and log the decoded messages with their channel, time and signal level.
3. In a GNU Radio flowgraph, translate each channel to baseband, low-pass filter to 25 kHz, and display the power spectrum and a waterfall. Identify bursts on both channels.
4. Estimate the noise floor in 25 kHz with no burst present and the burst power; compute C/N for a sample of bursts.
5. For ships whose positions are in their messages, compute the distance from the receiver and plot C/N against distance.

**Analysis.** Compare the C/N at the nearest and the farthest ships with the 14.1 dB nadir-to-horizon spread that a satellite sees (NUMBERS H1). Explain why a ground receiver's spread is larger, using the path-loss law and the terrain. Count messages per minute per channel and compare with the 2250 slots per channel per minute: a coastal receiver sees a small fraction of the load that a satellite footprint collects (Chapter 6).

**Without hardware.** Use a recording, or the synthesised bursts of D.4 with C/N values spread over the range of Figure 14.3.

---

## D.3 Lab 2 — Receiving ADS-B

**Aim.** Receive 1090 MHz extended squitters, decode them with pyModeS, and measure the frame success rate against signal level.

**Steps.**

1. Tune to 1090 MHz at 2 MS/s or more. Detect preambles in the magnitude of the samples and slice each frame's 112 bits by comparing the energy in the two halves of each microsecond (Chapter 7).
2. Check the CRC-24 of each candidate frame. Pass frames with a zero remainder to pyModeS to read the downlink format, the ICAO address, the type code and, for identification messages, the call sign.
3. Collect even and odd airborne-position frames of the same aircraft and decode their CPR positions, or decode against the receiver's own position.
4. For each frame record the preamble's signal level; plot the fraction of frames that pass the CRC against signal level.

**Analysis.** Compare the CRC pass rate against level with the ideal PPM detector curve of Chapter 7 (Table 7.2). Count frames per second from all aircraft and estimate the garbling probability with the Poisson model of Chapter 7 for the observed rate.

**Without hardware.** Chapter 7's script contains a published example frame [SUN2021] and generates its PPM waveform with noise at a chosen C/N; decode it with the same code.

---

## D.4 Lab 3 — Synthesised AIS: a packet-error-rate curve

**Aim.** Reproduce WE14.3: generate AIS bursts with known content, add Doppler, oscillator error, IQ imbalance and noise, demodulate, and measure the PER against C/N.

**Steps.**

1. Read `analysis/ch14_per_curve.py`. Identify the frame builder (training sequence, flags, data, CRC), the NRZI encoder, the GMSK modulator with BT = 0.4, the impairment function and the two detectors.
2. Run the script and reproduce Table 14.3. Confirm the three checks: the CRC check value 0x906E, the MSK error rate against $Q(\sqrt{2E_b/N_0})$, and the paired-error PER prediction.
3. Change the pre-detection filter's bandwidth-time product from 0.5 to 0.7 and 1.2 and rerun. Explain the change in the 20 % PER point.
4. Remove the frequency estimator and apply a 3.81 kHz offset. Explain the result in terms of the phase rotation per bit.
5. Write a set of bursts to an IQ file at 76.8 kS/s, play it through AIS-catcher or the lab's GNU Radio decoder, and compare the decode count with the ground truth.

**Analysis.** A noise-only control file (no bursts) must produce zero decoded messages. State the number of packets needed for the PER at the 1 % point to be known to ±25 % (Problem 14.7).

---

## D.5 Lab 4 — Doppler of a satellite pass

**Aim.** Measure the Doppler curve of a real satellite pass and compare it with the prediction from its TLE, as Chapter 2 does for EOSAT-1 and Chapter 8 uses for positioning.

**Steps.**

1. Choose a SatNOGS observation of a satellite with a narrow-band beacon, with its IQ recording or waterfall and the satellite's TLE for the date [SATNOGS].
2. Estimate the carrier frequency in short blocks (a peak in an FFT of a few hundred milliseconds of samples) and form the measured Doppler curve.
3. Predict the curve from the TLE with SGP4 and the station's coordinates, using the method of `analysis/ch02_doppler.py`.
4. Fit the transmitter's frequency offset and the time of closest approach to the measured curve by least squares.

**Analysis.** Compare the maximum Doppler rate with the closed form of Chapter 2 for the satellite's altitude and the pass's maximum elevation. Use the fitted residuals to estimate the frequency-measurement noise, and apply the Chapter 8 Cramér–Rao bound to estimate how well the station's position could be recovered from the same curve if it were unknown.

---

## D.6 Lab 5 — Noise figure by the Y-factor method

**Aim.** Measure the noise figure of an SDR receiver, with and without an external LNA, using a noise source or, if none is available, a matched load at two known temperatures.

**Steps.**

1. Connect the noise source to the SDR input. Record the power in a fixed bandwidth (25 kHz is convenient) with the source off and on, for 1 s each, several times.
2. Compute $Y$, $T_e$ and the noise figure with the formulae of Section 14.2.1, using the source's ENR at the measurement frequency and its measured physical temperature.
3. Repeat with an LNA ahead of the SDR and compare with the Friis prediction from the LNA's datasheet noise figure and gain.
4. Without a noise source, use a 50 Ω load at room temperature and the same load in an ice bath or a refrigerator (a much smaller temperature difference, so a much smaller $Y$).

**Analysis.** Compute the statistical uncertainty of each measurement from $1/\sqrt{B\tau}$ and compare it with the scatter of the repeated measurements. Explain why the hot–cold-load version needs far longer integration than the noise-source version for the same uncertainty, using the sensitivity of $T_e$ to $Y$ near 1 (Problem 14.1).

---

## D.7 Assessment and safety

Each lab produces a short report with the measurement, the prediction from the book's equations or scripts, the comparison, and an uncertainty statement. Good reports state which inputs were measured, which were taken from datasheets and which were assumed, as the book's number logs do.

The labs use receive-only equipment at low power. Laboratory practice still applies: noise sources and LNAs need their stated supply voltages, an SDR's input has a maximum safe level that a nearby transmitter or a signal generator can exceed, and outdoor antennas need lightning protection and safe mounting.
