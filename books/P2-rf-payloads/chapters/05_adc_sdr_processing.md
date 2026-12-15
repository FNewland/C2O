# Chapter 5 — ADCs, Software-Defined Radio and On-Board Processing

> **Recommended background.** Chapter 2 (noise, sensitivity and the AIS budget H1), Chapter 4 (front ends and blocking), and the downlink rate ladder of D1 Chapter 11. Analog Devices tutorial MT-003 [KESTER-MT003] covers the ADC metrics used here. S6, *On-board Computers and FPGAs*, treats FPGA design and radiation mitigation in depth; S8, *Spacecraft Communications*, owns the TT&C chain that carries payload data to the ground.

The front end of Chapter 4 delivers a filtered, amplified copy of the antenna signal. Everything after that point is digital in a modern payload: an analogue-to-digital converter (ADC) turns voltage into numbers, a field-programmable gate array (FPGA) or system-on-chip (SoC) turns the numbers into channels, demodulators turn channels into bits, and software decides which bits are worth keeping. The decisions taken in this part of the receiver fix how much of the radio environment the payload can hear at once, how much power it draws, how much data it makes, and how much of that data the spacecraft can ever bring down.

This chapter treats sampling, quantisation, transceiver ICs, digital down-conversion, processing platforms, the on-board-versus-ground processing decision, reconfiguration in orbit and radiation effects, in that order. The running example is the EOSAT-1/AIS receiver: two antennas, two AIS channels, an AD9361-class transceiver and a small FPGA [EXTENSION E1]. Three worked examples size its data products against the EOSAT-1 downlink, its ADC against the dynamic range of the footprint, and its DC power against the 3.5 W allocation.

## Learning objectives

By the end of this chapter you will be able to:

1. Size an ADC for a payload by sample rate, effective number of bits, spurious-free dynamic range and full-scale level, using $\mathrm{SNR} = 6.02N + 1.76$ dB and the processing gain of decimation.
2. Choose a bandpass sampling rate and design a digital down-converter and channeliser (NCO, CIC, half-band and channel filters) for a multichannel payload.
3. Budget FPGA or SoC arithmetic, DC power and heat for on-board demodulation, and compare it with raw IQ capture.
4. Decide what to process on board and what to downlink, from data volume per product and the real payload capacity of the downlink.
5. Plan configuration scrubbing, watchdogs and redundancy for COTS software-defined radio hardware.

---

## 5.1 Sampling: Nyquist, bandpass sampling and aliasing

### 5.1.1 The sampling theorem in the form a payload engineer uses

A signal whose spectrum lies entirely inside a band of width $B$ can be reconstructed from samples taken at a rate of at least $2B$ real samples per second, or $B$ complex (IQ) samples per second. The familiar form, $f_s \geq 2 f_{max}$, is the special case in which the band starts at zero frequency. A receiver designer rarely wants that case. The AIS channels sit at 161.975 and 162.025 MHz [ITU-M1371]; sampling them as a lowpass signal would need more than 324 MS/s, while the information occupies two 25 kHz channels.

The receiver therefore reduces the rate in one of three ways. A superheterodyne or zero-IF front end mixes the band down before the ADC (Chapter 4, §4.1), so the ADC sees a narrow band near zero or near a low intermediate frequency. A direct-sampling receiver places the ADC at RF and exploits aliasing deliberately (§5.1.2). An integrated transceiver such as the AD9361 does the first in silicon: its quadrature mixers bring the tuned band to baseband and its ADCs sample the I and Q branches [AD9361].

For EOSAT-1/AIS the information bandwidth after down-conversion is set by the two channels, their 25 kHz channel width and the Doppler shift. With AIS 1 and AIS 2 50 kHz apart, each 25 kHz wide, and the largest Doppler at 513 km equal to ±3.81 kHz (Chapter 2, NUMBERS H3), the band to be captured runs from 12.5 + 3.81 kHz below AIS 1 to 12.5 + 3.81 kHz above AIS 2, a span of 82.6 kHz. A complex baseband stream therefore needs at least 82.6 kS/s, and a real stream 165.2 kS/s. These are lower bounds with brick-wall filters; practical anti-alias filters need a transition band, so a designer works at two to several times the bound.

### 5.1.2 Bandpass sampling

A real signal confined to $[f_L, f_H]$ with $B = f_H - f_L$ can be sampled at a rate far below $2 f_H$ provided that no alias of the band overlaps another. The condition is that the band sits wholly inside one Nyquist zone of width $f_s/2$, which gives the valid windows

$$\frac{2 f_H}{n} \leq f_s \leq \frac{2 f_L}{n-1}, \qquad n = 1, 2, \dots, \left\lfloor \frac{f_H}{B} \right\rfloor$$

where $n$ is the number of the Nyquist zone that holds the band. The derivation is two inequalities: the lower band edge must lie above the boundary $(n-1) f_s / 2$ and the upper edge below $n f_s / 2$. Odd $n$ keeps the spectrum upright; even $n$ inverts it, which the digital mixer corrects by conjugating the samples.

Applied to the whole maritime VHF band of interest, 156.0 to 163.0 MHz (channels 75 and 76 at 156.775 and 156.825 MHz plus AIS 1 and 2 with Doppler margin), $B$ = 7 MHz and $n$ runs to 23. Table 5.1 lists a few windows. The lowest valid rates (n = 21 to 23, near 14.2 to 15.6 MHz) are impractical: the n = 23 window is 7.9 kHz wide, so the sampling clock would have to be held within ±0.028 % of its centre across temperature and life, and the anti-alias filter would need almost no transition band. A practical direct-sampling design picks a window wide enough to absorb clock tolerance and leaves guard bands on both sides of the signal for the filter roll-off.

**Table 5.1** — Valid bandpass sampling windows for the 156.0–163.0 MHz band (script `ch05_adc_sdr.py`, section C).

| Nyquist zone $n$ | Lowest $f_s$ (MHz) | Highest $f_s$ (MHz) | Spectrum |
|---|---|---|---|
| 1 (lowpass) | 326.0 | unbounded | upright |
| 2 | 163.0 | 312.0 | inverted |
| 3 | 108.67 | 156.0 | upright |
| 8 | 40.75 | 44.57 | inverted |
| 21 | 15.52 | 15.60 | upright |
| 23 | 14.17 | 14.18 | upright |

Choosing the middle of the n = 8 window, $f_s$ = 42.66 MS/s, puts AIS 1 at 8.668 MHz and AIS 2 at 8.618 MHz in the first Nyquist zone, with channels 75 and 76 near 13.87 MHz, all inverted (Figure 5.1). The order of AIS 1 and AIS 2 swaps, which is the inversion. Every other Nyquist zone folds onto the same first zone. Signals at 135.6–142.6 MHz (zone 7) and 178.3–185.3 MHz (zone 9) alias exactly onto the 7.6–14.6 MHz occupied by the wanted band, and so do bands in every further zone, unless the analogue filter removes them first. Bandpass sampling moves the anti-alias problem from a lowpass filter to a bandpass filter of the same fractional width as the band, here 7 MHz at 160 MHz.

![Figure 5.1](figures/out/fig_P2_5_1_bandpass.png)

**Figure 5.1** — Bandpass sampling of the 156–163 MHz band at 42.66 MS/s. Top: the band at the antenna sits in the eighth Nyquist zone. Bottom: after sampling, the band appears inverted between 7.6 and 14.6 MHz, with AIS 1 and AIS 2 near 8.6 MHz and channels 75/76 near 13.8 MHz.
*[Source: script `figures/scripts/fig_P2_5_1_bandpass.py`, data `analysis/ch05_adc_sdr.json`.]*

### 5.1.3 Aperture jitter

Direct RF sampling has a cost that baseband sampling does not: clock jitter. A sinusoid of frequency $f$ sampled with RMS timing jitter $\sigma_t$ acquires phase noise whose power relative to the carrier is $(2\pi f \sigma_t)^2$, so the jitter-limited signal-to-noise ratio is

$$\mathrm{SNR}_j = -20 \log_{10}(2 \pi f \sigma_t)$$

which depends on the input frequency and is independent of the sample rate. At 162 MHz a 1 ps RMS clock limits the SNR to 59.8 dB over the full Nyquist band; a 10 ps clock limits it to 39.8 dB. Decimation recovers part of this (§5.2.3), but the jitter requirement remains one of the reasons small-satellite VHF receivers usually down-convert in analogue or in an integrated transceiver rather than sampling at RF.

---

## 5.2 Quantisation: ENOB, SINAD, SFDR, dither and processing gain

### 5.2.1 The ideal quantiser

An $N$-bit converter divides its full-scale range into $2^N$ steps of size $q$. If the input is busy enough that the quantisation error is uniformly distributed over $\pm q/2$ and uncorrelated with the signal, the error power is $q^2/12$. A full-scale sine wave has RMS amplitude $2^N q / (2\sqrt{2})$, and the ratio of the two powers gives the result every ADC data sheet starts from [KESTER-MT003]:

$$\mathrm{SNR}_{ideal} = 6.02 N + 1.76\ \mathrm{dB}$$

For 12 bits this is 74.0 dB. The noise is spread evenly from zero to $f_s/2$.

### 5.2.2 What real converters deliver

A real ADC adds thermal noise, differential non-linearity and harmonic distortion. Data sheets report the result in several ways [KESTER-MT003]. SINAD is the ratio of the signal to all noise and distortion. The effective number of bits inverts the ideal formula, $\mathrm{ENOB} = (\mathrm{SINAD} - 1.76)/6.02$, so a 12-bit converter with 62 dB SINAD has an ENOB of 10.0. Spurious-free dynamic range (SFDR) is the ratio of the signal to the largest single spur, usually a harmonic or an interleaving product. SINAD governs how weak a signal can be detected under broadband noise; SFDR governs whether a strong signal creates a false narrowband signal that a demodulator or a spectrum survey (Chapter 8) would report as real.

All of these are quoted for a single tone near full scale. A payload receiving many signals at once runs with an aggregate whose peak-to-average ratio rises with the number of signals, and the converter's full-scale level must be set so that the peaks do not clip. The headroom this costs makes dynamic range the quantity that sizes an ADC for a signals-of-opportunity payload; resolution follows from it.

### 5.2.3 Processing gain

Quantisation and thermal noise from the ADC are spread across $f_s/2$ (real) or $f_s$ (complex). A channel filter that keeps only bandwidth $B$ rejects the rest, so the SNR measured inside the channel exceeds the full-band SNR by

$$G_p = 10 \log_{10}\left(\frac{f_s}{2B}\right)$$

This is the processing gain of oversampling. Decimating from 61.44 MS/s, the AD9361's maximum CMOS data rate [AD9361], to the 48 kS/s complex rate of an AIS channel stream [EXTENSION E5] gives 31.1 dB. Measured inside a 25 kHz channel, an ideal 12-bit converter at 61.44 MS/s therefore offers 104.9 dB of SNR: 74.0 dB plus 30.9 dB of processing gain. Processing gain applies to noise that is spread evenly. A spur concentrated in one bin is not reduced by filtering if it falls inside the channel, so SFDR does not improve with decimation in the same way.

### 5.2.4 Dither

When the input is quiet or the signal is a slowly varying tone, quantisation error is correlated with the signal and appears as harmonics instead of white noise. Adding a small random signal (dither), either in analogue or by the receiver's own thermal noise, decorrelates the error. A receiver whose analogue gain places the thermal noise floor a few quantisation steps above zero is self-dithered. This becomes one of the gain-distribution rules of §5.2.5.

### 5.2.5 Setting the gain

The gain between the antenna and the ADC has two jobs. It must be high enough that the receiver's own thermal noise, referred to the ADC input, sits above the ADC's noise floor, so the ADC adds little noise. It must be low enough that the strongest expected input, plus headroom, stays below full scale. Writing $P_{max}$ for the strongest in-band signal, $H$ for the headroom and $N_{ch}$ for the receiver noise in the channel, and requiring the ADC's in-channel noise to lie $M$ decibels below the receiver noise, the ADC must provide

$$\mathrm{SNR}_{ADC,ch} \geq (P_{max} + H) - N_{ch} + M$$

with every term measured at the same reference point. With $M$ = 10 dB the ADC raises the total noise by $10\log_{10}(1 + 10^{-1})$ = 0.41 dB, which is the usual design point. Worked Example 5.2 applies this to EOSAT-1/AIS.

---

## 5.3 RF transceiver ICs and direct-RF sampling

### 5.3.1 The integrated transceiver

The AD9361 is representative of the integrated RF transceivers that most small-satellite SDRs are built on [NASA-SOA2026]. Its receiver tunes from 70 MHz to 6.0 GHz, its channel bandwidth is programmable from below 200 kHz to 56 MHz, it has two receive and two transmit chains with 12-bit converters, and its noise figure is 2 dB at an 800 MHz LO at maximum gain [AD9361]. The data sheet's receive gain range is 0 to 74.5 dB at 800 MHz in 1 dB steps, its received signal strength indicator spans 100 dB, and its input third-order intercept at maximum gain is −18 dBm at 800 MHz [AD9361]. In receive-only operation at 800 MHz with both receivers running at 5 MHz bandwidth the data sheet lists 265 mA on the 1.3 V supply [AD9361], about 0.34 W before the interface rails.

For a VHF payload the tuning range and the channel bandwidth decide the architecture. The tuning range starts at 70 MHz, so the AIS band at 162 MHz is inside it with no external mixer. The analogue filters and the converters inside the chip set the minimum channel bandwidth near 200 kHz, so a 25 kHz AIS channel is always extracted by digital filtering after the chip, in the FPGA. The chip's low intercept at maximum gain also means that the LNA gain ahead of it must be chosen with the blocking analysis of Chapter 4 in mind: 18 to 24 dB of LNA gain (MC-PSA4 at VHF) in front of an IIP3 of −18 dBm makes the transceiver the linearity limit of the chain.

### 5.3.2 Direct-RF sampling

Converters that sample at several GS/s now allow an ADC to sit directly behind the LNA and filter at L-band and below. The advantages are a simpler analogue chain, no LO leakage or IQ imbalance, and the ability to watch hundreds of megahertz at once, which suits a spectrum monitor (Chapter 8). The costs are the jitter requirement of §5.1.3, power (multi-GS/s converters draw watts) and the processing load of decimating a very fast stream. For a narrowband payload such as AIS the integrated transceiver is the lower-power route; for a wideband survey the direct-sampling route may be the only one that sees the whole band in one look.

---

## 5.4 Digital front end: DDC, decimation, channelisation and AGC

### 5.4.1 The chain

Figure 5.2 shows the digital down-converter (DDC) chain of EOSAT-1/AIS for one antenna. The AD9361 is tuned to 162.000 MHz, midway between the two AIS channels, and delivers complex samples at a design rate of 1.92 MS/s. For each channel a numerically controlled oscillator (NCO) shifts the channel centre to zero frequency, a cascaded integrator–comb (CIC) filter decimates by 10 to 192 kS/s, two half-band filters decimate by 2 each to 48 kS/s, and a channel filter with automatic gain control (AGC) shapes the 25 kHz channel before the GMSK demodulator (Chapter 6). The second antenna has an identical pair of chains, giving four in all; adding channels 75 and 76 for long-range messages doubles that to eight.

![Figure 5.2](figures/out/fig_P2_5_2_ddc.png)

**Figure 5.2** — Digital down-converter and channeliser of EOSAT-1/AIS for one antenna. Rates are those of the design in Worked Example 5.2.
*[Source: script `figures/scripts/fig_P2_5_2_ddc.py`.]*

### 5.4.2 The NCO and the mixer

The NCO generates $e^{-j 2 \pi f_c n / f_s}$ from a phase accumulator and a sine look-up table. Its frequency resolution is $f_s / 2^{W}$ for a $W$-bit accumulator; 32 bits at 1.92 MS/s give 0.45 mHz, far finer than any Doppler correction needs. Its spurious content is set by the table's phase truncation and amplitude quantisation and must stay below the channel's noise floor by the same 10 dB rule as the ADC. With a complex input, each output sample costs four real multiplications.

### 5.4.3 The CIC decimator

A CIC filter of order $N$ and decimation $R$ consists of $N$ integrators at the input rate, a rate change by $R$, and $N$ comb sections at the output rate. It needs no multipliers, which is why it is used for the first, largest rate change. Its frequency response, normalised to unit DC gain, is

$$|H(f)| = \left| \frac{\sin(\pi R f / f_s)}{R \sin(\pi f / f_s)} \right|^N$$

where $f_s$ is the input rate. Two numbers characterise a CIC for a channeliser. The passband droop at the channel edge, $f = B/2$, must be small or be corrected by the following filter. The attenuation at the frequencies that fold onto the channel after decimation, the bands $k f_s/R \pm B/2$ for $k = 1, 2, \dots$, sets the alias rejection. The worst of these is the first, at $f_s/R - B/2$.

For R = 10 and N = 4 at 1.92 MS/s with a 25 kHz channel, the droop at 12.5 kHz is −0.24 dB and the attenuation of the worst alias band, near 179.5 kHz, is 92.3 dB (Figure 5.3). The droop was checked independently by building the CIC impulse response (the four-fold convolution of a 10-sample boxcar, 37 taps) and evaluating its discrete-time Fourier transform at 12.5 kHz; the two routes agree to 2 × 10⁻¹⁵ dB. The integrators grow the word length by $N \log_2 R$ = 13.3 bits, so a 12-bit input needs 26-bit integrators; modular arithmetic makes the internal overflow harmless provided every register has that width.

![Figure 5.3](figures/out/fig_P2_5_3_cic.png)

**Figure 5.3** — Response of the fourth-order CIC decimator (R = 10) at 1.92 MS/s. The blue band is the 25 kHz channel; orange bands are the alias bands that fold onto it after decimation.
*[Source: script `figures/scripts/fig_P2_5_3_cic.py`, data `analysis/ch05_adc_sdr.json`.]*

### 5.4.4 Half-band and channel filters

A half-band FIR filter has its cut-off at a quarter of the input rate, which makes every second coefficient zero except the centre tap. It halves the arithmetic of a general FIR filter of the same length and is the standard way to decimate by 2. Two half-bands take the stream from 192 to 48 kS/s. The final channel filter at 48 kS/s defines the 25 kHz channel shape, rejects the adjacent AIS channel 50 kHz away, and compensates the CIC droop. With 48 kS/s for a 9600 bit/s signal the demodulator has five samples per bit, enough for timing recovery without interpolation.

### 5.4.5 Channelisers for many channels

Separate DDCs scale linearly with channel count. When a payload needs many equally spaced channels, a polyphase filter bank followed by an FFT computes all of them at once for roughly the cost of one prototype filter plus one FFT per output block. A spectrum monitor or a receiver for a channelised service with dozens of channels uses a filter bank; an AIS receiver with four to eight channels at irregular spacing (AIS 1/2 at 162 MHz, channels 75/76 at 156.8 MHz) is simpler with individual DDCs.

### 5.4.6 Automatic gain control

AIS bursts last 26.7 ms and arrive from ships whose received power differs by up to 16 dB across the footprint (§5.6, Worked Example 5.2). A slow AGC in the AD9361 holds the ADC input in its range; a fast digital AGC on each channel normalises each burst for the demodulator. The fast AGC must settle within the 24-bit training sequence that precedes each AIS frame, 2.5 ms [ITU-M1371]. The two loops are separate on purpose: the analogue loop protects the converter from clipping and the digital loop serves the demodulator, and a gain change in the analogue loop during a burst corrupts it.

---

## 5.5 On-board processing platforms: FPGA, SoC and GPU-class

Three classes of processor appear in small-satellite payloads [NASA-SOA2026]. SRAM-based FPGAs, alone or combined with ARM processor cores in an SoC, are the usual choice for SDR payloads: they run DDCs and demodulators in parallel logic at modest clock rates, and they can be reconfigured in orbit. Flash-based and antifuse FPGAs are less sensitive to configuration upsets (§5.8) but offer fewer resources. GPU-class and AI-accelerator modules appear in Earth-observation payloads that classify images on board; for an RF payload they suit wideband spectrum analysis and machine-learning signal classification, at a power cost of several watts.

The arithmetic load of the EOSAT-1/AIS chain can be counted directly. Per channel: the complex NCO mix at 1.92 MS/s costs 7.68 M multiplications per second, the two half-bands about 3.9 M, a 64-tap complex channel filter at 48 kS/s 6.1 M, and the GMSK demodulator about 1 M. The total is 18.7 M multiply–accumulates per second (MAC/s) per channel, 74.9 M MAC/s for four channels and 149.8 M MAC/s for eight. A single DSP slice in a current FPGA performs one MAC per clock, so the four-channel receiver needs less than one slice at 100 MHz if the arithmetic is time-shared. The binding resources are memory, control logic, the HDLC deframer, the message store interface and static power. Static power drives the power budget of Worked Example 5.3, where the FPGA's static and clock-tree power is the largest and least certain term.

### 5.5.1 A bought SDR as the payload

The EOSAT-1/AIS receiver is designed in this chapter around a transceiver chip and an FPGA, so that every stage can be sized. A team may instead buy an SDR board that already combines the two with a processor. The signal theory of this chapter still applies; what changes is that the numbers come from the vendor, and several of them are not on the catalogue page. Little about these products could be confirmed from public documents for this edition, so the section gives the questions and not the answers.

**Supply and stack pins.** Ask which rails the board takes, on which header pins, and at what current in each mode, and compare them pin by pin with every other board in the stack. A shared header does not make boards compatible. The review of public datasheets behind this edition found a case, read by text extraction and not confirmed against the vendor's current document, in which an SDR board takes a 5 V supply on a user-defined header pin where a computer board from the same vendor expects 3.3 V. The check costs an afternoon with the pin tables side by side, and it is done before the boards are mated for the first time.

**Control and data interfaces.** Ask how the on-board computer commands the board (the bus, the protocol, and whether the command set is published or supplied under agreement), how products leave it (through the same bus, a faster link or the board's own storage), and how time reaches it, since an AIS or ADS-B record is worth little without a time tag (Chapter 6).

**Firmware.** Ask who owns the FPGA design and the software. Some boards are sold as a platform on which the buyer writes the receiver; others come with the vendor's receiver as a closed image. That decides whether the digital front end of §5.4 is the team's work or a specification to be verified. Ask how an image is updated in orbit, where the fallback image lives and what happens if an upload is interrupted (§5.7).

**RF performance as installed.** Ask for noise figure, gain range, intercept point and spurious responses at the payload's frequency, measured at the board's connector. Figures quoted from the transceiver chip's data sheet (§5.3.1) are not the board's. The front end of Chapter 4 is designed around the measured values.

**Radiation and thermal data.** Ask what total dose and single-event testing exists, on which parts and in which configuration, and what scrubbing or watchdog the board implements itself (§5.8). Ask for the power dissipated in each mode and the temperature limits of the hottest part.

**Export status.** Ask the vendor for the board's export classification and country of origin in writing; the answer goes into the compliance register before the order (L1, *Space Law, Licensing and Export Control*, Chapter 8).

Each answer is recorded with its status: read from the vendor's document at a stated revision, read from a public sheet and to be confirmed, or not yet known. A payload interface document with honest gaps is more use at a design review than one filled with catalogue figures, and the gaps tell the team what the purchase agreement must oblige the vendor to supply. This book prints no vendor pin table.

---

## 5.6 Process on board or downlink IQ?

### 5.6.1 Data volume per product

A receiver can deliver its output at any point along the chain, and each point has a different volume. For AIS the natural points are the following.

- **Decoded records.** The 168-bit message payload plus channel, time of arrival, Doppler, received power and quality flags: 48 bytes per message [EXTENSION E5].
- **Soft bits.** The demodulator's 8-bit soft decision for each of the 256 bits of a slot, 256 bytes per burst, which allows decoding on the ground with stronger algorithms.
- **Burst IQ snippets.** The complex samples of the 26.7 ms burst on one channel at 48 kS/s and 16 bits per component: 5120 bytes per burst. These allow on-ground de-collision, the reprocessing that separates overlapping messages (Chapter 6, §6.4.2).
- **Continuous IQ.** Both channels at 48 kS/s, 16-bit I and Q: 384 kB/s [EXTENSION E5].

At the assumed 10⁶ messages per day (NUMBERS A4; NorSat-1 logged 1.47 million messages on 6 August 2017 with two antennas and four channels [ERIKSEN2019], so the assumption is of the right order for a two-channel receiver) these products amount to 48, 256 and 5120 MB/day for the first three, and continuous IQ to 33 178 MB/day regardless of traffic (Figure 5.4).

### 5.6.2 Matching to the EOSAT-1 downlink ladder

The EOSAT-1 S-band ladder has three rungs: SAFE 1 kbit/s, LOW 16 kbit/s for routine operations, and HIGH 128 kbit/s for playback and image dumps, the last scheduled by ground policy only above 10° elevation (`subsystems/ttc.yaml` tm_rate_tiers). Real-time housekeeping takes 1378.5 bit/s of packets, which is 1588 bit/s of channel after RS(255,223) and frame overhead (`subsystems/ttc.yaml`). Both numbers are needed to turn a channel rate into the rate available for payload playback. Worked Example 5.1 does that.

#### Worked Example 5.1 — Decoded AIS versus raw IQ on the EOSAT-1 downlink

*Inputs.* TLE and the five-station network of `orbit.yaml`; TM rungs LOW 16 000 and HIGH 128 000 bit/s and the 10° HIGH policy (`subsystems/ttc.yaml`); housekeeping 1378.5 bit/s user, 1588 bit/s channel (`subsystems/ttc.yaml` comment); payload store 20 000 MB in 8 segments (`subsystems/payload.yaml`); decoded record 48 B and IQ product 384 kB/s [EXTENSION E5]; 10⁶ messages per day [ASSUMPTION A4].

*Method.* The volume's baseline check (NUMBERS H5) multiplied 51.5 passes per day by the 7.5 min mean pass and by the full rung rate. That gives an upper bound, for three reasons. Passes from neighbouring stations overlap in time, so summed pass time exceeds the time during which at least one station is in view. HIGH is used only above 10°, which removes the low-elevation ends of every pass. The channel rate includes framing and coding and carries real-time housekeeping. This example removes all three. The TLE is propagated with SGP4 for 48 h from the epoch at 10 s steps; the elevation of EOSAT-1 is computed from each station; the union of visibility above each station's 5° mask gives the LOW contact time, and the union above 10° gives the HIGH contact time. The frame efficiency is $\eta$ = 1378.5/1588 = 0.868, so the payload user rate on a rung of channel rate $R$ is $\eta R - 1378.5$ bit/s.

*Check of the propagation.* The script reproduces the O1 number log: 51.5 passes per day, the station counts of the log exactly (Inuvik 10.5, Iqaluit 9.0, O'Higgins 8.0, Svalbard 13.0, Troll 11.0), 42.0 passes per day above 10° against the log's 42.5, and a mean pass of 7.38 min against 7.5 min. The small differences come from the 10 s step and the start and end times of the window.

*Result.* Table 5.2 gives the contact times and capacities.

**Table 5.2** — EOSAT-1 contact time and payload downlink capacity per day (script `ch05_adc_sdr.py`, section A).

| Quantity | Value |
|---|---|
| Sum of pass durations, five stations, 5° masks | 22 790 s/day |
| Time with at least one station in view (5°) | 19 775 s/day (22.9 %) |
| Overlap between stations | 3015 s/day |
| Time with at least one station above 10° | 14 320 s/day (16.6 %) |
| Payload user rate on LOW / HIGH | 12.5 / 109.7 kbit/s |
| Payload capacity, LOW on every contact | 30.9 MB/day |
| Payload capacity, HIGH above 10° | 196.4 MB/day |
| Upper bound of NUMBERS H5 (HIGH) | 370.8 MB/day |

Against these capacities the four AIS products of §5.6.1 rank as shown in Figure 5.4. Decoded records take 24.4 % of the HIGH capacity and 155 % of the LOW capacity. Soft bits need 130 % of HIGH, burst snippets 26 times HIGH and continuous IQ 169 times HIGH. Continuous IQ capture fills the whole 20 000 MB store in 9.19 orbits (2177 MB per orbit). One 2500 MB memory segment holds 52.1 days, or 794 orbits, of decoded records [EXTENSION E4].

![Figure 5.4](figures/out/fig_P2_5_4_data_ladder.png)

**Figure 5.4** — Daily volume of four AIS data products at 10⁶ messages per day, against the payload capacity of LOW on every contact and HIGH above 10° elevation.
*[Source: script `figures/scripts/fig_P2_5_4_data_ladder.py`, data `analysis/ch05_adc_sdr.json`.]*

*Sanity checks.* (a) The HIGH capacity computed per pass (128 kbit/s × 450 s ÷ 8 × 51.5 passes) reproduces H5's 370.8 MB, so the difference between H5 and this example lies entirely in the three corrections and not in arithmetic. (b) The union time above 5° (19 775 s) is smaller than the summed pass time (22 790 s) by 3015 s, about 13 %, because Svalbard, Inuvik and Iqaluit often see the spacecraft at the same time on northern passes; H5's check (b), which compared summed pass time with the O1 contact duty of 26.8 %, compared two sums and so could not detect the overlap. (c) Dimensional check of the capacity: s/day × bit/s ÷ 8 bit/B = B/day.

*Interpretation.* The decision is clear at the ends of the ladder and open in the middle. Decoded records fit on HIGH with room for the imager. Continuous IQ never fits and can only be an occasional diagnostic: if 20 % of the HIGH capacity were set aside for IQ, the payload could capture 102 s of IQ per day, a duty of 0.12 %. Between the two, a payload that keeps IQ snippets of only the bursts that failed to decode on board can afford 2.9 % of all bursts after the decoded records are downlinked, which is a useful sample for ground de-collision studies but not a routine product.

The comparison with the imager matters for operations. One EOSAT-1 image of 4 MB (`subsystems/payload.yaml` image_size_mb) takes 262.1 s at 128 kbit/s according to the configuration's own comment, or 306 s at the payload user rate of Table 5.2. Decoded AIS at 48 MB/day uses the HIGH time of about 11 images. The planner of Chapter 15 has to share HIGH contact between the two payloads, and the AIS duty cycle becomes a planning variable instead of a constant.

*Design-review finding P2-DR-06.* The payload downlink capacity in the volume baseline (NUMBERS H5: 370.8 MB/day at HIGH, decoded AIS 13 % of it) is an upper bound about 1.9 times the capacity that the ground policy and framing allow (196.4 MB/day, AIS 24.4 %). EOSAT1_EXTENSIONS E5's statement that decoded AIS "needs HIGH passes or a reduced duty" remains true; the margin is smaller than H5 suggests. Options: (1) keep E5 and plan HIGH time explicitly between imager and AIS (Chapter 15); (2) shrink the decoded record from 48 to about 32 bytes by dropping the Doppler and quality tags from routine records, which cuts AIS to 16 % of HIGH; (3) switch the receiver off over land and low-traffic ocean, which the planner already supports for the imager; (4) accept LOW-only downlink with a 64 % receive duty. Recommendation: option 1 with option 3, and replace H5's HIGH figure with 196.4 MB/day in NUMBERS.md.

---

## 5.7 Reconfigurability and software updates in orbit

An SDR's main attraction for a mission is that its function lives in configuration files and software. The FPGA bitstream, the processor software and the demodulator parameters can all be changed after launch, provided the spacecraft can carry the files up and the payload can switch to them safely.

Three practices make in-orbit updates safe. First, the payload keeps a golden image in write-protected memory that it falls back to after a failed boot, a watchdog timeout or a ground command, so an update can never leave the receiver without a working configuration. Second, new images are uploaded in segments with per-segment checksums, verified in full before activation, and activated by a separate command; the PUS memory-management and file-transfer services (S7, *Flight Software*) provide this pattern. Third, every image carries a version identifier reported in housekeeping, so operations can confirm what is running (Chapter 15).

The uplink sets the pace. EOSAT-1's telecommand rate is 4000 bit/s (`subsystems/ttc.yaml` tc_uplink_rate_bps). A 4 MB FPGA bitstream, a typical size for a small device, needs 8000 s of continuous uplink, about 18 of the 7.4 min passes of the network, before protocol overhead. Bitstream compression, partial reconfiguration of only the demodulator region, and updating software parameters instead of logic shorten this. A payload intended to evolve in orbit is best designed so that the likely changes (new message types, a better demodulator, a new channel) are software or parameter changes.

---

## 5.8 Radiation effects and mitigations for COTS SDRs

### 5.8.1 What radiation does to an SDR

Most small-satellite SDRs use commercial parts, governed in ECSS projects by ECSS-Q-ST-60-13C for selection and screening [ECSS-Q-60-13] and by ECSS-Q-ST-60-15C for radiation hardness assurance [ECSS-Q-60-15]. Total ionising dose degrades transistor parameters slowly; for a three-year mission at 513 km behind the series' 2.5 mm aluminium-equivalent minimum (series baseline, D3) it is usually within the tolerance of modern CMOS, but D3 and D4 own that assessment. Single-event latch-up can destroy a part by a parasitic short circuit unless current limiting removes power within milliseconds; the payload's power line (E1) needs a latching current limiter with fast trip. Single-event upsets flip memory bits, and in an SRAM FPGA the most damaging upsets are those in configuration memory, because they change the circuit until the configuration is rewritten.

### 5.8.2 Scrubbing

Configuration scrubbing reads the configuration memory continuously, compares it with a stored copy or checks per-frame error-correcting codes, and rewrites any frame found in error. An upset in an essential bit (one that changes the function of the circuit) corrupts the receiver from the moment it occurs until the scrubber repairs it, on average half a scrub period later. If $\lambda_e$ is the rate of essential upsets and $T_s$ the scrub period, the fraction of time the receiver is corrupted is approximately $\lambda_e T_s / 2$ when $\lambda_e T_s \ll 1$.

The upset rate itself depends on the part and the orbit and is D3's to compute; the series baseline treats the simulator's SEU rate as a training acceleration. For a parametric illustration take 30 Mbit of configuration memory, 10 % of it essential, and 10⁻⁷ upsets per bit per day, all three stated as assumptions in NUMBERS_ch05. That gives 3 upsets per day, 0.3 essential upsets per day, and a mean time of 80 h between essential upsets. With a 60 s scrub period the receiver is corrupted for a fraction 1.04 × 10⁻⁴ of the time, which at 10⁶ messages per day loses about 104 messages, far below the collision losses of Chapter 6. Without scrubbing, a single essential upset persists until the next reboot, and the loss is the time to the reboot. Scrubbing at 60 s means reading 30 Mbit per minute, 0.5 Mbit/s, which a configuration port handles easily.

### 5.8.3 Other mitigations

Triple modular redundancy (TMR) of critical logic, with voting, masks single upsets between scrubs at a cost of roughly three times the resources of the protected logic; it is applied to state machines and control registers, rarely to whole DSP chains whose transient errors corrupt only one message. Error-correcting codes protect block RAM and external memory. A watchdog in the payload's housekeeping processor resets the FPGA if the demodulator output stops or the message rate falls to zero while the noise floor is normal, which turns an undetected functional upset into a short outage. S6, *On-board Computers and FPGAs*, gives the methods in depth.

---

## 5.9 EOSAT-1/AIS: ADC sizing and power

#### Worked Example 5.2 — ADC dynamic range for the AIS channels

*Inputs.* Noise in 25 kHz with $T_{sys}$ = 344.7 K: −129.2 dBm (NUMBERS H1). Received power at nadir −95.9 dBm and at the horizon −110.0 dBm with a 0 dBi antenna (NUMBERS H1). Peak antenna gain 2.15 dBi, the half-wave dipole model of Chapter 3 for the monopoles of E2. Headroom 12 dB for the crest factor of several overlapping bursts plus AGC error [ASSUMPTION]. ADC noise 10 dB below receiver noise. AD9361: 12-bit, up to 61.44 MS/s [AD9361].

*Method.* The strongest in-band signal is a ship at nadir received at the antenna's peak gain, −95.9 + 2.15 = −93.75 dBm. The in-band spread to the weakest ship at the horizon on the 0 dBi budget is 16.25 dB. With the 12 dB headroom and the 10 dB margin, §5.2.5 gives the SNR the ADC must provide inside a 25 kHz channel:

$$\mathrm{SNR}_{ADC,25k} \geq (-93.75 + 12) - (-129.2) + 10 = 57.5\ \mathrm{dB}$$

This is then compared with what converters deliver after processing gain.

*Result.* Table 5.3.

**Table 5.3** — ADC SNR available inside one 25 kHz channel, against the 57.5 dB required (script `ch05_adc_sdr.py`, section D).

| Converter and rate | Full-band SNR (dB) | Processing gain to 25 kHz (dB) | SNR in 25 kHz (dB) |
|---|---|---|---|
| Ideal 12-bit, 61.44 MS/s | 74.0 | 30.9 | 104.9 |
| 12-bit with ENOB 10 [ASSUMPTION], 61.44 MS/s | 62.0 | 30.9 | 92.9 |
| 12-bit with ENOB 10, 1.92 MS/s | 62.0 | 15.8 | 77.8 |
| Ideal 8-bit, 1.92 MS/s | 49.9 | 15.8 | 65.8 |

At the design rate of 1.92 MS/s the converter needs an ENOB of at least 6.6 bits; the AD9361's 12-bit converters exceed this by a wide margin, and even an ideal 8-bit converter would pass.

*Sanity checks.* (a) The ideal 12-bit row reproduces $6.02 \times 12 + 1.76$ = 74.0 dB [KESTER-MT003]. (b) Limiting case: with no headroom and no margin, the requirement reduces to the in-band dynamic range, nadir to noise, 35.5 dB, which every row meets. (c) The 0.41 dB noise rise from a converter 10 dB below the receiver noise is the $10\log_{10}(1.1)$ of §5.2.5.

*Interpretation.* The in-band AIS signals leave a 12-bit converter with ample room. The gain distribution is sized by the out-of-channel energy that reaches the converter: the rest of the VHF maritime band inside the AD9361's minimum analogue bandwidth, and the spacecraft's own UHF beacon and S-band transmitters, which Chapter 4 showed reach the front end at levels far above any ship (WE4.2). These signals pass the analogue filters partly attenuated and occupy converter headroom, so the full-scale level must be set by the blocking analysis of Chapter 4. The 20 dB of spare in-channel SNR at the 1.92 MS/s design rate (47 dB at 61.44 MS/s) in Table 5.3 is the margin that allows it.

#### Worked Example 5.3 — Power budget of the SDR

*Inputs.* Two PSA4-5043+ LNAs at 5 V and 56 mA [MC-PSA4]; AD9361 receive-only, 2RX at 5 MHz bandwidth, 265 mA at 1.3 V (data sheet Table 5) [AD9361]; interface rails 0.05 W, FPGA running four DDC chains and demodulators 1.5 W, memory, TCXO and housekeeping microcontroller 0.3 W, point-of-load conversion efficiency 85 %, all [ASSUMPTION] in NUMBERS_ch05; allocation 3.5 W [EXTENSION E1].

*Method.* Sum the loads and divide by the conversion efficiency to obtain the power drawn from the EPS line.

*Result.* Table 5.4.

**Table 5.4** — Bottom-up DC power of the EOSAT-1/AIS receiver (script `ch05_adc_sdr.py`, section G).

| Item | Power (W) | Basis |
|---|---|---|
| Two LNAs (5 V × 56 mA each) | 0.56 | MC-PSA4 |
| AD9361 core, 2RX, receive-only | 0.34 | AD9361 data sheet Table 5 |
| AD9361 interface and GPO rails | 0.05 | Assumption |
| FPGA, four chains plus demodulators | 1.50 | Assumption |
| Memory, TCXO, housekeeping MCU | 0.30 | Assumption |
| Sum of loads | 2.75 | |
| Drawn from the EPS line at 85 % conversion | 3.24 | |
| Allocation E1 | 3.50 | EOSAT1_EXTENSIONS E1 |

The bottom-up estimate is 3.24 W, 0.26 W (8.0 %) inside the allocation. The FPGA could draw up to 1.72 W before the payload reaches 3.5 W. In STANDBY (E7: SDR booted, not demodulating), with LNAs and transceiver off and the FPGA idle at 0.5 W [ASSUMPTION], the payload draws 0.94 W.

*Sanity checks.* (a) The total sits inside the 2.5–3 W class range that E1 estimated for the RFIC and FPGA plus 0.56 W of LNAs. (b) Thermally, every watt drawn becomes heat on the payload board: 3.24 W into the S2 thermal model at the payload node, the same order as the imager electronics in STANDBY. (c) Power at the spacecraft level: the margin of NUMBERS H6 (18.7 W with 3.5 W of AIS) grows by 0.26 W if the bottom-up figure holds.

*Interpretation.* The allocation is consistent with the bottom-up estimate, and the FPGA is the term that decides whether it holds. Once a board is chosen, its measured power replaces 1.5 W; if a part needs more than 1.72 W, E1 grows or the receiver drops to two chains (one antenna) outside busy areas.

---

## 5.10 Verification of the digital receiver

The digital part of the receiver is verified by test against signals whose content is known, and by analysis where test cannot reach (Chapter 14 gives the full plan). Three tests are specific to this chapter. A two-tone and a multi-signal test at the ADC input, with the gain set by the AGC, confirms that the converter does not clip at the strongest planned input plus headroom and that its spurs stay below the channel noise floor. A channeliser test injects a tone stepped across the band and measures the response of each channel, which verifies the passband droop, the adjacent-channel rejection and the CIC alias rejection of Figure 5.3. A data-path test plays synthesised AIS bursts with known content from a generator through the whole receiver and compares the decoded records with the generator's log, exactly as satlink-sim does for O2's receivers; the same test with noise only must decode nothing.

In orbit the payload's housekeeping (E7: messages per minute per channel, noise floor per channel, store fill) is the evidence that the digital receiver still works. A noise floor that stays constant while the message rate collapses points at the digital chain; a noise floor that drops with the message rate points at the antenna or LNA (Chapter 15).

---

## Summary

Sampling theory sets the minimum rates: 82.6 kS/s complex for the two AIS channels with Doppler margin, or bandpass windows such as 40.75–44.57 MS/s for direct sampling of the 156–163 MHz band. Quantisation noise and processing gain set the ADC's useful dynamic range; inside a 25 kHz channel a 12-bit converter at the 1.92 MS/s design rate provides about 78 dB, against 57.5 dB needed for the EOSAT-1/AIS footprint, so the converter's headroom is spent on out-of-channel signals analysed in Chapter 4. A CIC, two half-band filters and a channel filter decimate by 40 with 92 dB alias rejection and a 0.24 dB droop, at an arithmetic load of 19 M MAC/s per channel. The bottom-up receiver power is 3.24 W against the 3.5 W allocation, with the FPGA the uncertain term. On the downlink, a refined capacity of 196.4 MB/day at HIGH (half the volume baseline's upper bound) holds decoded AIS at 24 % of HIGH; soft bits, IQ snippets and continuous IQ do not fit as routine products. Scrubbing at 60 s makes configuration upsets a negligible loss beside message collisions.

---

## Problems

**5.1** What minimum complex sample rate captures AIS 1 and AIS 2, each 25 kHz wide, with the ±3.81 kHz Doppler of EOSAT-1? What minimum real sample rate? *Answer: 82.6 kS/s complex; 165.2 kS/s real.*

**5.2** Compute the processing gain of decimating from 61.44 MS/s to 48 kS/s complex. *Answer: 31.1 dB.*

**5.3** How many orbits of decoded AIS fit in one 2500 MB memory segment at 10⁶ messages per day and 48 bytes per record? *Answer: 794 orbits (52.1 days).*

**5.4** If 20 % of the refined HIGH capacity (196.4 MB/day) is reserved for raw IQ at 384 kB/s, how many seconds of IQ can be captured per day, and what duty cycle is that? *Answer: 102 s/day; 0.12 %.*

**5.5** For a configuration memory of 30 Mbit with 10 % essential bits and 10⁻⁷ upsets per bit per day, find the mean time between essential upsets and the fraction of time the receiver is corrupted with a 60 s scrub. *Answer: 80 h; 1.04 × 10⁻⁴.*

**5.6** Compare, inside a 25 kHz channel, the SNR of an ideal 16-bit converter at 10 MS/s with an ideal 12-bit converter at 61.44 MS/s, for a spectrum monitor. *Answer: 121.1 dB against 104.9 dB.*

**5.7** What fraction of the day may the AIS receiver run if its decoded output must fit the LOW capacity of 30.9 MB/day? *Answer: 64 %.*

**5.8** Find the valid bandpass sampling window in Nyquist zone 8 for the band 156.0–163.0 MHz, and say whether the sampled spectrum is inverted. *Answer: 40.75–44.57 MS/s; inverted (even zone).*

**5.9** Compute the passband droop at 12.5 kHz and the attenuation of the first alias band of a fourth-order CIC that decimates by 10 at 1.92 MS/s. *Answer: −0.24 dB; −92.3 dB.*

**5.10** Show that a 4 MB bitstream needs 8000 s of uplink at 4000 bit/s, and estimate how many 7.4 min passes that represents. *Answer: 8000 s; about 18 passes.*
