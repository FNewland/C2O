# Chapter 6 — Transceiver Architectures and Software-Defined Radios

> **Recommended background.** CCSDS 401.0-B-32, *Radio Frequency and Modulation Systems — Part 1*, sections on frequency stability, turnaround ratios and acquisition; ECSS-E-ST-50-02C, *Ranging and Doppler tracking*; JPL DESCANSO Vol. 9, *Autonomous Software-Defined Radio Receivers for Deep Space Applications*; JPL DSN 810-005 Module 214 on pseudo-noise and regenerative ranging; Chapter 7 of Yuen (ed.), *Deep Space Telecommunications Systems Engineering*. Chapter 3 of this book for the uplink budget and Chapter 5 for the telecommand decoder that sits behind the receiver. The ground receiver, its noise and its tracking loops are treated in O2, *Signals from Orbit*.

The transceiver is the box that turns the modem's symbols into a radio-frequency carrier and the antenna's microvolts back into bits. On EOSAT-1 it is a cold-redundant pair of S-band units, each with an always-on receiver tuned to 2025.0 MHz and a switched transmitter at 2200.0 MHz, built in the class of the EnduroSat S-band transceiver that `eps.yaml` uses for its power figures [ES_SBAND]. That part's stated supply range is 11 to 28 V, against a bus that runs from 24.0 to 33.6 V; Section 6.7 treats the mismatch as design-review finding S8-DR-24. This chapter is about specifying such a unit: choosing its architecture, setting the receiver's noise figure, sensitivity, dynamic range and acquisition window, specifying the frequency reference and its phase noise, deciding whether the unit must be a coherent transponder, and arranging redundancy so that the spacecraft stays commandable after a failure.

## Learning outcomes

By the end of this chapter you will be able to:

1. Compare superheterodyne, direct-conversion and direct-sampling transceiver architectures for a small spacecraft, including the impairments each introduces.
2. Specify a spacecraft receiver: noise figure, system noise temperature at a stated reference plane, sensitivity, selectivity, dynamic range, acquisition range and tracking bandwidth.
3. Explain coherent transponders, turnaround ranging and two-way Doppler, and decide when a non-coherent transceiver is sufficient.
4. Specify the frequency reference and estimate the demodulation loss that its phase noise causes.
5. Evaluate a software-defined radio against a fixed-function radio and design the redundancy of the receive chain.
6. Read a purchased radio or antenna unit by its interface class (supply range, control bus, data path, RF connector, availability of its interface document) and check it against the spacecraft bus.

---

## 6.1 Architectures

A transceiver has three jobs: amplify a very weak received signal without adding much noise, translate it to a frequency where it can be filtered and digitised, and do the reverse for transmission. The architectures differ in where the translation happens and where the boundary between analogue and digital circuits lies (Figure 6.1).

![Figure 6.1](figures/out/fig_s8_06_1_architectures.png)

**Figure 6.1** — Three receiver architectures for a small-spacecraft transceiver. Shaded blocks (green) are digital. The transmit side mirrors each chain with a digital-to-analogue converter, an up-converter and the power amplifier of Chapter 7.

### 6.1.1 Superheterodyne

The superheterodyne receiver mixes the received signal with a local oscillator (LO) to a fixed intermediate frequency (IF), where a narrow, steep filter (often a surface-acoustic-wave device) selects the wanted channel and an amplifier with automatic gain control (AGC) brings it to a constant level. A second conversion, or a low-rate analogue-to-digital converter (ADC), then takes it to baseband. Its strengths are selectivity, because the IF filter can be very sharp at a fixed frequency, and dynamic range, because the AGC and filtering happen before the ADC.

Its weakness is the image. A mixer driven at $f_{LO}$ converts both $f_{LO} + f_{IF}$ and $f_{LO} - f_{IF}$ to the IF, so a receiver tuned to $f_{RF}$ also responds to the image frequency

$$f_{image} = f_{RF} \pm 2 f_{IF}$$

with the plus sign for a high-side LO and the minus sign for a low-side LO. The RF filter in front of the mixer must reject the image. For EOSAT-1's 2025.0 MHz receiver, a 70 MHz IF with a high-side LO at 2095 MHz puts the image at 2165 MHz; a low-side LO at 1955 MHz puts it at 1885 MHz. One choice must be avoided on any spacecraft with a frequency-division duplex link: an IF of half the transmit-receive separation. EOSAT-1's separation is 175 MHz, so a high-side LO with an 87.5 MHz IF would place the image exactly on the spacecraft's own 2200.0 MHz downlink, which arrives at the receiver input attenuated only by the diplexer.

*[Source: image frequencies from `analysis/ch06_receiver_spec.py`.]*

### 6.1.2 Direct conversion and its impairments

A direct-conversion (zero-IF) receiver mixes the RF signal straight to baseband with an LO at the carrier frequency, using two mixers in quadrature to produce in-phase (I) and quadrature (Q) components. There is no image in the usual sense and no IF filter; channel selection is done by low-pass filters and in digital processing. The architecture is compact and is the basis of most integrated RF transceiver chips that small-spacecraft radios use.

The cost is a set of impairments that a superheterodyne largely avoids. LO energy leaking to the antenna port and back into the mixer appears as a DC offset in the baseband. Unequal gain or a phase error between the I and Q paths (I/Q imbalance) converts part of the signal into its own mirror image; Chapter 4 relates the transmit-side version of this impairment to the CCSDS401 limits. Low-frequency flicker noise in the baseband amplifiers adds to the signal near zero frequency, which hurts narrow signals most. And even-order distortion of a strong interferer produces a baseband product at DC. All of these are calibrated or corrected digitally in a modern design, so the specification must name the residual levels after correction.

### 6.1.3 Direct sampling and the software-defined radio

In a direct-sampling receiver, the ADC samples the RF signal itself, either at more than twice the carrier frequency or, more often, by bandpass (under-) sampling, in which the ADC's sample rate is chosen so that the wanted band folds cleanly into the first Nyquist zone. Everything after the ADC, including down-conversion, channel filtering, carrier and symbol tracking, demodulation and decoding, is digital and can be changed by reprogramming. This is the software-defined radio (SDR) in its purest form; DESCANSO9 discusses the receiver functions such a radio must perform autonomously [DESCANSO9].

Two physical limits govern direct sampling. The first is clock jitter. Sampling a sinusoid of frequency $f$ with a clock whose timing error has standard deviation $\sigma_j$ limits the signal-to-noise ratio to

$$SNR_j = -20 \log_{10}(2\pi f \sigma_j)$$

At 2025 MHz, 1 ps of jitter limits the SNR to 37.9 dB and 0.1 ps to 57.9 dB; at a 70 MHz IF the same clocks give 67.1 dB and 87.1 dB. Jitter matters for the strongest signal in the band, including the spacecraft's own transmitter leakage, since its noise floor falls on the weak wanted signal. The second limit is ADC dynamic range: a converter that sees hundreds of megahertz of spectrum must handle every signal in that band at once. Digital filtering then recovers processing gain, 51.0 dB from a 500 MHz Nyquist band to a 4 kHz channel, but only for noise that is spread evenly; a strong in-band interferer that clips the ADC is lost.

*[Source: jitter and processing-gain numbers from `analysis/ch06_problems.py`.]*

The S-band radios that small spacecraft fly today, listed in NASA's state-of-the-art survey with units from EnduroSat, IQ spacecom and Syrlinks among them [NASA_SOA9], and UHF units such as the GomSpace AX100 (0.18 W receiving, 24.5 g) [GS_AX100], are built around integrated transceiver chips. Most small-spacecraft SDRs are in practice a hybrid: an integrated direct-conversion RF front end with a wide-band ADC, followed by an FPGA or processor. Their software-defined part is the digital back end, which can switch modulation, rate and coding in orbit.

## 6.2 The receiver

### 6.2.1 Front end, noise and the reference plane

The receiver's noise performance is set by its first stages. For a cascade of stages with gains $G_i$ and noise factors $F_i$ (linear), the Friis formula gives the overall noise factor

$$F = F_1 + \frac{F_2 - 1}{G_1} + \frac{F_3 - 1}{G_1 G_2} + \cdots$$

and the receiver's equivalent noise temperature is $T_{rx} = T_0(F - 1)$ with $T_0 = 290$ K. A passive lossy component at physical temperature $T_0$ with loss $L$ (linear) has $F = L$; a lossy diplexer or cable in front of the LNA adds its whole loss, in decibels, to the noise figure.

The system noise temperature combines the antenna temperature, the front-end loss and the receiver. It must always be stated at a reference plane, and the gain used in G/T must be stated at the same plane. Referred to the receiver input (after a front-end loss $L$),

$$T_{sys,rx} = \frac{T_{ant}}{L} + T_0\left(1 - \frac{1}{L}\right) + T_{rx}$$

and referred to the antenna port,

$$T_{sys,ant} = T_{ant} + T_0(L - 1) + L\,T_{rx} = L\,T_{sys,rx}$$

The two differ by the factor $L$, and so does the antenna gain at the two planes, so G/T is the same. EOSAT-1's extension E5 takes an antenna temperature of 290 K (an antenna that sees the warm Earth over much of its beam), a front-end loss of 0.5 dB and a receiver noise figure of 3.5 dB. Then $T_{rx}$ = 359.2 K, $T_{sys}$ = 649.2 K at the receiver input and 728.5 K at the antenna port, and with the 3.0 dBi antenna gain at the port (2.5 dBi at the receiver input) both give G/T = −25.62 dB/K. The manual's 800 K with 3.0 dBi gives −26.03 dB/K, 0.41 dB more pessimistic. The baseline value of 649 K quoted in NUMBERS.md (N3) is the receiver-input value; quoting it against the antenna-port gain would overstate G/T by 0.5 dB.

*[Source: `analysis/ch06_receiver_spec.py`; inputs E5 and `ttc.yaml`.]*

### 6.2.2 Sensitivity and the line-up

Sensitivity is the input power at which the receiver delivers the required Eb/N0:

$$P_{sens} = \left(\frac{E_b}{N_0}\right)_{req} + 10\log_{10}(k\,T_{sys}) + 10\log_{10} R_b$$

With 9.6 dB (uncoded BPSK at 10⁻⁵), $T_{sys}$ = 649.2 K and 4000 bit/s, the noise density at the receiver input is −170.48 dBm/Hz and the sensitivity is −124.86 dBm. The noise power in a 4 kHz bandwidth is −134.46 dBm.

A specification of NF ≤ 3.5 dB must be shown to be achievable with real parts. Figure 6.2 shows a superheterodyne line-up [ASSUMPTION: stage gains and noise figures typical of S-band receiver components; illustrative values chosen for this book]: an LNA with 15 dB gain and 1.6 dB noise figure, a 2 dB band-pass filter, a 15 dB gain block, a mixer with 7.5 dB conversion loss, a 6 dB SAW filter and an IF amplifier with AGC. The cascade noise figure is 2.11 dB, of which the LNA contributes 1.60 dB; the requirement is met with 1.4 dB to spare, which is the margin that covers component spread, temperature and ageing.

![Figure 6.2](figures/out/fig_s8_06_2_level_diagram.png)

**Figure 6.2** — Receiver level diagram for the assumed line-up: signal level at 5° elevation with the nominal 53 dBW ground EIRP, and noise in a 4 kHz bandwidth, at each stage output. The signal-to-noise ratio is set at the LNA and changes little after it.

*[Source: `analysis/ch06_receiver_spec.py`.]*

The level diagram shows what the Friis formula says in numbers: after the LNA the signal-to-noise ratio in 4 kHz is fixed to within a fraction of a decibel, and later stages only need enough gain to bring the signal to the ADC's input range.

### 6.2.3 Dynamic range and AGC

The receiver must handle the weakest signal it is specified for and the strongest it can receive without compressing. At 5° elevation with 53 dBW of ground EIRP and all losses of the baseline budget (2.87 dB atmosphere, 0.3 dB polarisation, 2.0 dB implementation), the received power is −84.23 dBm at the antenna port and −84.73 dBm at the receiver input, 40.12 dB above sensitivity. That figure is the uplink margin of Chapter 3 seen from the receiver side; it agrees with the cascade route to the Eb/N0 (49.72 dB, margin 40.12 dB) and with the manual-temperature route (49.31 dB) within the 0.41 dB difference in G/T. This bookkeeping subtracts the 2.0 dB implementation allowance from the power so that the power above sensitivity equals the margin. Chapter 3 keeps the allowance out of the power, because it degrades $E_b/N_0$ and leaves the power unchanged: the physical power at the receiver input, the level a test sets and the AGC reports, is −82.73 dBm, 42.1 dB above sensitivity, and the margin is the same 40.12 dB.

At zenith the path is 12.29 dB shorter in loss, and the received power at the receiver input is −70.08 dBm with nominal ground EIRP. The worst case for overload is a station transmitting at its full 66.0 dBW (NUMBERS.md N3 check: a 9 m dish with a 200 W amplifier) to a spacecraft overhead with the patch's 6.5 dBi boresight pointing at it: −53.58 dBm at the receiver input. Extension E5 sets the maximum input at −50 dBm, which leaves 3.58 dB of headroom. The dynamic range from sensitivity to maximum input is 74.86 dB, and the span of signals the receiver will actually see from 5° at nominal power to zenith at full power is 31.16 dB, which the AGC must follow without disturbing the carrier loop. A ground station that commands at full power to a spacecraft overhead is one of the few ways to overload a small-spacecraft receiver, and the operations data set (Chapter 15) should state the ground EIRP range the receiver was specified for.

### 6.2.4 Selectivity and the own transmitter

The receiver and transmitter share an antenna through a diplexer, and the transmitter is 175 MHz away at 33 dBm. If an LNA with an input 1 dB compression point of −20 dBm [ASSUMPTION] is to see the transmitter at least 10 dB below compression, the diplexer must attenuate the 2200 MHz signal by 63.0 dB at the receiver port. That is the blocking requirement; the second requirement, that the transmitter's noise in the 2025 MHz receive band stays below the receiver's noise floor, is usually the harder one and is treated with the EMC criteria of Chapter 13 and the diplexer design of Chapter 12.

### 6.2.5 Acquisition and carrier tracking

Before it can demodulate, the receiver must find the carrier in frequency and lock a tracking loop to it. The uncertainty it must search is the sum of the Doppler shift and the frequency errors of both oscillators.

*Doppler.* For a circular orbit of radius $a = R + h$ and a station on a non-rotating spherical Earth, the range rate is largest at the elevation mask, and the maximum Doppler shift is

$$f_{d,max} = \frac{f}{c}\, v\, \frac{R \cos e_{min}}{R + h}$$

with $v = \sqrt{\mu/a}$. For EOSAT-1 at 513 km, $v$ = 7609.4 m/s, and at 2025.0 MHz with a 5° mask $f_{d,max}$ = ±47.39 kHz (±51.48 kHz on the 2200 MHz downlink). The Doppler rate is largest at the closest approach of an overhead pass. With $\rho^2 = a^2 + R^2 - 2aR\cos(nt)$, the second derivative of range at $t = 0$ is $aRn^2/h = v^2 R/(a h)$, giving 705.6 Hz/s at 2025 MHz. Figure 6.3 shows the profiles for passes with maximum elevations of 90°, 30° and 10°, computed numerically from the same geometry; the numerical maxima (47.39 kHz and 705.6 Hz/s for the overhead pass) agree with the closed forms. Earth rotation, ignored here and in NUMBERS.md N5, changes the range rate by at most the station's surface speed projected on the line of sight: 209 m/s at O'Higgins and 206 m/s at Iqaluit, falling to 95 m/s at Svalbard, which bounds the error at under 3 % of the 7016 m/s maximum range rate.

![Figure 6.3](figures/out/fig_s8_06_3_acquisition.png)

**Figure 6.3** — Uplink Doppler at 2025 MHz across passes with maximum elevation 90°, 30° and 10° (5° mask, spherical non-rotating Earth), the TCXO offset band added to the overhead-pass extreme, and the ±60 kHz acquisition window of extension E5.

*[Source: `analysis/ch06_acquisition.py`.]*

*Oscillator.* A temperature-compensated crystal oscillator (TCXO) of ±2 ppm (E5) contributes ±4.05 kHz at 2025 MHz. E5 quotes ±4.4 kHz, which is the same 2 ppm at the 2200 MHz downlink; for the receiver's acquisition window the 2025 MHz value is the relevant one. With the overhead-pass Doppler the search must cover ±51.44 kHz, and the ±60 kHz window of E5 leaves 8.56 kHz of guard. Crystal oscillators age. An ageing rate of 1 ppm per year [ASSUMPTION, a typical TCXO figure] over the 3-year design life adds 3 ppm, the total offset becomes ±10.12 kHz and the guard shrinks to 2.49 kHz. These guards come from the spherical, non-rotating closed form. The SGP4-propagated passes of Chapter 2 (Worked Example 2.2), which include the Earth's rotation and the TLE's lower mean altitude, give ±47.9 kHz and leave 8.1 kHz at the beginning of life and 2.0 kHz at the end (Table 2.3); the propagated figures are the ones Chapters 14 and 15 carry. Over 5 years the window would be exceeded (problem 6.7). The window should therefore be specified at end of life, with the oscillator's ageing as a stated input, or the ground should pre-compensate the uplink.

*Pre-compensation.* A ground station that knows the orbit can offset its uplink frequency by the predicted Doppler, so that the signal arrives near the nominal frequency. The residual is the prediction error. A timing error of 1 s in the prediction, the kind an old two-line element set can produce, leaves at most 706 Hz of residual Doppler at the overhead pass's highest rate, which is easily inside the window. Pre-compensation is standard practice at network stations; the spacecraft's window must still cover the uncompensated case, because the first contact after separation and every contingency pass may have to work without a good orbit.

*Tracking loop.* After acquisition, a carrier loop (a Costas loop for suppressed-carrier BPSK) keeps the local reference aligned with the received carrier. A second-order type-2 loop with damping $\zeta$ = 0.707 and one-sided noise bandwidth $B_L$ has natural frequency $\omega_n = 2B_L/(\zeta + 1/4\zeta)$, and when the input frequency ramps at $\dot{f}$ Hz/s it tracks with a steady-state phase error

$$\theta_{ss} = \frac{2\pi \dot{f}}{\omega_n^2}$$

Table 6.1 evaluates this for the overhead pass's 705.6 Hz/s. A 30 Hz loop lags by 79.4°, which is close to losing lock; a 100 Hz loop lags by 7.1°; a 300 Hz loop by 0.8°. The loop's thermal noise is no constraint: with the uplink C/N0 of 85.7 dB-Hz at 5°, the loop SNR is above 60 dB for any of these bandwidths.

**Table 6.1** — Carrier-loop options for the EOSAT-1 telecommand receiver: phase error on the worst Doppler rate, loop SNR at 5° and frequency-sweep acquisition time over ±60 kHz.

| $B_L$ (Hz) | $\omega_n$ (rad/s) | Phase error at 705.6 Hz/s (deg) | Loop SNR at 85.7 dB-Hz (dB) | Sweep time over ±60 kHz (s) |
|---|---|---|---|---|
| 30 | 56.6 | 79.38 | 70.9 | 471.2 |
| 100 | 188.6 | 7.14 | 65.7 | 42.4 |
| 300 | 565.7 | 0.79 | 60.9 | 4.7 |

*[Source: `analysis/ch06_acquisition.py`. Sweep rate taken as half of $\omega_n^2/2\pi$, a common design allowance.]*

*Acquisition strategy.* A classical receiver sweeps its reference across the window until the loop locks; the sweep rate must stay below about $\omega_n^2/2\pi$ or the loop slides past the signal. With a 100 Hz loop the sweep takes 42.4 s, which is a noticeable part of a 7-minute pass and is repeated at every acquisition. A digital receiver can instead take a block of samples, compute a fast Fourier transform and find the carrier as the largest bin. A 10 ms block gives 100 Hz bins, 1200 of them across ±60 kHz, with 2560 samples at a 256 kHz sample rate; the signal's SNR in its bin is 65.7 dB at 5°, so detection is immediate and the loop can be started on the right frequency. For EOSAT-1's strong uplink, FFT acquisition followed by a loop of a few hundred hertz is the natural design.

## 6.3 Frequency generation

### 6.3.1 TCXO and OCXO

Every frequency in the transceiver derives from one reference oscillator. A TCXO compensates the crystal's temperature coefficient with a network or a digital correction and typically holds a few parts per million over temperature at a fraction of a watt. An oven-controlled oscillator (OCXO) holds the crystal at a constant temperature and reaches parts per billion, at the cost of watts of heater power and a warm-up time, which on a small spacecraft with an always-on receiver is a continuous drain. A coherent transponder (Section 6.4) does not need either for its downlink frequency, because it derives the downlink from the received uplink; a non-coherent transceiver's downlink is only as accurate as its reference.

For EOSAT-1 the reference is a ±2 ppm TCXO (E5). On the downlink the ground receiver must search ±4.40 kHz of oscillator error plus ±51.48 kHz of Doppler. The OBC clock is a different oscillator with its own drift of 12 ppm (series baseline, `obdh.yaml`); it times the packets and has nothing to do with the RF carrier, but the two are sometimes confused in anomaly investigations because both are called "the clock".

### 6.3.2 Synthesisers and phase noise

The LO is produced by a phase-locked synthesiser that multiplies the reference up to RF. Inside the synthesiser's loop bandwidth the output's phase noise follows the reference multiplied by $20\log_{10}(f_{out}/f_{ref})$; outside it follows the voltage-controlled oscillator. The demodulator sees the combined phase noise of the spacecraft and ground oscillators, reduced by its own carrier loop, which tracks slow phase wander and passes fast jitter.

The simulator models phase noise as a Wiener (random-walk) process with a Lorentzian linewidth $\Delta\nu$ (`rfsim.yaml` `phase_noise_linewidth_hz`, 10 Hz, with the comment "cubesat TCXO ~10-100 Hz"). For this model the phase changes over an interval $\tau$ with variance $2\pi\Delta\nu\tau$, and its two-sided power spectral density is $S_\phi(f) = \Delta\nu/(2\pi f^2)$. Over one 4 kbit/s symbol the rms phase step is 7.18°. A first-order carrier loop of bandwidth $B_L$ passes the fraction $f^2/(f^2 + f_c^2)$ of the phase noise, with $f_c = 4B_L/2\pi$, and the residual phase variance is

$$\sigma_\phi^2 = \int_{-\infty}^{\infty} \frac{\Delta\nu}{2\pi f^2}\cdot\frac{f^2}{f^2+f_c^2}\,df = \frac{\pi\,\Delta\nu}{4 B_L}$$

to which the loop's thermal jitter $B_L/(C/N_0)$ is added. The script checks the closed form by numerical integration; the two agree to four significant figures in every case.

A phase error $\phi$ reduces the BPSK decision distance by $\cos\phi$, and the bit error rate averaged over a Gaussian $\phi$ is

$$\bar{P}_b = E_\phi\left[\tfrac{1}{2}\,\mathrm{erfc}\left(\sqrt{E_b/N_0}\cos\phi\right)\right]$$

The loss is the extra Eb/N0 needed to bring $\bar{P}_b$ back to 10⁻⁵. Figure 6.4 plots it against loop bandwidth. With the configured 10 Hz linewidth, a 100 Hz loop leaves 16.06° rms and costs 1.39 dB; a 300 Hz loop leaves 9.27° and costs 0.15 dB. A 1 Hz linewidth costs 0.01 dB with the 300 Hz loop. A 100 Hz linewidth, the upper end of the simulator's comment, produces an error floor above 10⁻⁵ at every loop bandwidth up to 300 Hz in this Gaussian model.

![Figure 6.4](figures/out/fig_s8_06_4_phase_noise_loss.png)

**Figure 6.4** — BPSK Eb/N0 loss at a bit error rate of 10⁻⁵ caused by carrier-loop phase jitter, for Wiener phase noise of 1, 10 and 100 Hz linewidth at the 4 kbit/s uplink, against carrier-loop noise bandwidth. Missing segments are error floors above 10⁻⁵.

*[Source: `analysis/ch06_phase_noise.py`.]*

The small-angle estimate of the loss, $10\log_{10}(e)\,\sigma_\phi^2$ dB, gives 0.34 dB for the 100 Hz loop with 10 Hz linewidth against the 1.39 dB of the full average: at a low target error rate, the tails of the phase distribution dominate, and the small-angle formula should only be used for jitter of a few degrees. And the loop bandwidth that the Doppler rate needs (Table 6.1) and the one that phase noise needs point the same way for EOSAT-1: a loop of about 300 Hz, 7.5 % of the symbol rate, tracks the worst Doppler rate with 0.8° of error and keeps the phase-noise loss at 0.15 dB. For a weaker link, thermal jitter would push the other way and the loop bandwidth would be an optimisation between the two.

The specification that follows is written in the language of the hardware, as a single-sideband phase-noise mask in dBc/Hz at offsets from 100 Hz to 1 MHz, and the analysis above is how the mask is derived from the demodulation loss the budget can afford.

## 6.4 Transponders and ranging

### 6.4.1 Coherent and non-coherent operation

A coherent transponder locks its downlink carrier to the received uplink carrier with a fixed ratio. For the 2 GHz band CCSDS401 specifies the turnaround ratio 240/221 [CCSDS401]. The ground then compares its received downlink with its own transmitted uplink, both referenced to the station's hydrogen maser or rubidium standard, and measures the two-way Doppler free of the spacecraft oscillator's error. A non-coherent transceiver generates its downlink from its own reference, and the ground can only measure one-way Doppler corrupted by the spacecraft's oscillator offset and drift.

EOSAT-1's pair is not coherent (finding S8-DR-03). The configured uplink of 2025.0 MHz would give a coherent downlink of 2199.095 MHz, and a coherent 2200.0 MHz downlink would need an uplink of 2025.833 MHz (NUMBERS.md N5). The configured 2200.0 MHz is 905 kHz from the coherent value. Extension E6 therefore treats the unit as a non-coherent transceiver: there is no coherent loop and no two-way Doppler, and range-rate is not a tracking data type for EOSAT-1.

Ranging is a separate matter. The configuration commands it (`TTC_RANGING_START`, `TTC_RANGING_STOP`), reports it (`ranging_status`, 0x0508) and the flight manual lists ranging for orbit determination. A ranging channel does not depend on carrier coherence. The ranging signal is a modulation: the transceiver demodulates it from the uplink and re-modulates it on its own downlink carrier, so the round-trip time is preserved whatever the ratio of the two carriers. E6 therefore keeps a ranging channel in the non-coherent transceiver, and S5, *Orbit Determination, Control and Propulsion*, uses the resulting two-way range from the five stations in its examples, with GPS as the primary source (S5 extension X2). The slant range in the parameter list (`range_km`, 0x0509) is the ground's product and is marked as ground-derived in the configuration. What a non-coherent ranging channel costs is calibration: the delay through the transceiver enters the range directly and has to be measured before launch and over temperature (§6.4.2). The reference radio class does not advertise a ranging channel, so this is one more function of the generic modem of E7 [TO BE CONFIRMED against the reference transceiver's datasheet].

### 6.4.2 What coherent operation would add

If a later mission phase or a different mission needed two-way Doppler as well as range, Worked Example 6.4 shows the changes. The uplink moves to 2025.833 MHz so that 240/221 of it lands on 2200.0 MHz. The receiver's carrier loop drives the transmitter's synthesiser, and its loop bandwidth and the turnaround ratio become part of the downlink phase-noise budget. A ranging channel is added. In a transparent (bent-pipe) transponder the ranging signal on the uplink, tones or a pseudo-noise (PN) code, is demodulated and re-modulated onto the downlink with its noise; in a regenerative transponder the PN code is tracked on board and a clean code is retransmitted, which improves the ranging signal-to-noise ratio [CCSDS414_1; DSN214; ECSS_E50_02].

The accuracy budget has three dominant entries. The PN chip sets the coarse resolution: at an illustrative chip rate of 1 Mchip/s [ASSUMPTION], one chip is 300 m of two-way path, 150 m of one-way range, and the tracking loop divides this by a large factor. The transponder's internal group delay must be calibrated on the ground before launch and over temperature; each nanosecond of uncalibrated delay is 0.150 m of one-way range error. And two-way Doppler converts to range rate at $c/(2f)$ per hertz, 68.1 mm/s per hertz at 2200 MHz. The first two entries apply to EOSAT-1's non-coherent ranging channel as they stand; the third needs the coherent pair. GPS orbit determination for a LEO spacecraft is typically better than ranging from a single station, which is why GPS is EOSAT-1's primary source; ranging earns its place when GPS is lost, for independent verification of the orbit, or beyond GPS altitude. S5 assumes 10 m of range noise and a 5 m station bias for it. In transponder delay alone, 5 m of one-way range is 33 ns, so the delay calibration and its drift with temperature have to be held well inside that figure. No delay budget has been made for the reference radio class, and the item stays open between this volume and S5.

*[Source: `analysis/ch06_phase_noise.py` for the frequencies and conversion factors.]*

## 6.5 Redundancy, cross-strapping and the always-on receiver

### 6.5.1 The always-on receiver

The receiver is the one radio function that must work after any single failure, because every recovery starts with a command. EOSAT-1 powers its receivers from the unswitchable `ttc_rx` line (1.5 W including the UHF beacon receiver, `eps.yaml` `transponder_rx_power_w`) and its transmitters from the switchable `ttc_tx` line (manual §2.2). The always-on receiver costs 2.37 Wh per orbit. It removes the most dangerous commanding error, switching off the receiver, from the command set altogether: no power-line command can de-energise it.

### 6.5.2 Cold redundancy and the command-loss timer

EOSAT-1 carries two transponders in cold standby: only one is powered. Cold standby avoids ageing the spare and halves the receive power, but the spare cannot receive a command while it is off. The design closes this gap with the command-loss timer: if no valid telecommand is accepted for `cmd_loss_switch_timeout_s` (86 400 s), the spacecraft switches to the other unit and keeps switching every 24 h until a command is accepted (`ttc.yaml`, FDIR rule TTC-01).

The timer's length is a trade. A short timer recovers quickly from a failed receiver but switches units spuriously whenever the ground simply has nothing to send; a long timer avoids spurious switching but leaves the spacecraft deaf for longer. At 51.5 contacts per day (sim/tools/power_budget.py, the contact statistics in O1's number log), the 24 h timer means about 51.5 contact opportunities pass before the spare is tried. That is acceptable for a mission whose ground segment commands every day and whose spacecraft is safe without commands for a day; it would not be for a mission with a critical event scheduled in the first hours after a fault.

*Reliability.* With a constant unit failure rate $\lambda$, a single unit survives the mission time $t$ with $R = e^{-\lambda t}$, and a cold-standby pair with perfect switching with $R = e^{-\lambda t}(1 + \lambda t)$. For an illustrative $\lambda = 2 \times 10^{-6}$ per hour [ASSUMPTION; the dependability analysis of the actual parts is D4's subject] over the 3-year design life, $R$ rises from 0.9488 to 0.99866. The perfect-switch assumption is the weak point: the command-loss timer, the switch and the power line to the spare are themselves single points of failure unless they are designed and tested as carefully as the units.

### 6.5.3 Cross-strapping

Cross-strapping connects each transponder to each antenna, each OBC interface and each power line, so that any combination of surviving units can work. EOSAT-1's two patches feed the selected transponder through the RF switch of extension E3 and a diplexer per unit; the UHF beacon is a separate radio on a separate antenna and power arrangement (Chapter 1). Full cross-strapping adds switches and connectors, each with insertion loss (Chapter 12) and its own failure modes, so the design starts from the failures the cross-strapping must survive, taken from a failure-mode analysis, and adds only the paths those failures require.

### 6.5.4 SDR or fixed-function radio

A software-defined radio can change modulation, rate, coding and even frequency plan in orbit, can host new functions such as a different ranging scheme, and can be updated to work around a fault. Against that it usually draws more power (an FPGA or processor running continuously on the always-on line), carries more radiation-sensitive memory, and its flexibility has to be verified: every configuration that can be uploaded is a configuration that must work, and an upload that leaves the radio unable to receive is a loss of the mission. A practical rule is to keep the receive and telecommand path fixed and verified, with any reconfigurable functions on the transmit and payload side, and to keep a fallback configuration that the radio reverts to on a watchdog timeout. Problem 6.5 quantifies the power cost: an SDR receiver at 3.5 W instead of 1.5 W on the always-on line costs 3.16 Wh more per orbit, 48 Wh per day.

## 6.6 EOSAT-1's transceiver specification

### Worked Example 6.1 — Receiver specification from E5

*Inputs.* E5: $T_{ant}$ 290 K, front-end loss 0.5 dB, NF 3.5 dB, maximum input −50 dBm. `ttc.yaml`: 2025.0 MHz, 4000 bit/s, 3.0 dBi, losses. N3: ground EIRP 53 dBW (66.0 dBW at full power).

*Method.* Section 6.2.1 for $T_{sys}$ at two reference planes; sensitivity formula; received power from the uplink budget at 5° and at zenith.

*Result.* $T_{sys}$ 649.2 K (receiver input), 728.5 K (antenna port); G/T −25.62 dB/K at either plane. Sensitivity −124.86 dBm at 4 kbit/s and 9.6 dB. Received power at the receiver input −84.73 dBm at 5°, −70.08 dBm at zenith, −53.58 dBm at zenith with full ground power and the patch peak. Headroom to −50 dBm: 3.58 dB. Dynamic range 74.86 dB. An illustrative line-up reaches NF 2.11 dB.

*Sanity check.* The received-power route and the C/N0 route give the same margin (40.12 dB); the cascade G/T is 0.41 dB better than the manual's 800 K, consistent with NUMBERS.md N3 check (2). The two reference planes give identical G/T, as they must.

### Worked Example 6.2 — Acquisition window

*Inputs.* 513 km, R 6371 km (`orbit.yaml`); 2025.0 MHz; 5° mask; TCXO ±2 ppm (E5); window ±60 kHz (E5); ageing 1 ppm per year [ASSUMPTION].

*Method.* Closed-form and numerical Doppler (Section 6.2.5); oscillator offset at the receive frequency.

*Result.* Doppler ±47.39 kHz; TCXO ±4.05 kHz; required window ±51.44 kHz; guard 8.56 kHz at beginning of life, 2.49 kHz after 3 years of ageing. With the propagated Doppler of Table 2.3 the guards are 8.1 and 2.0 kHz. Maximum Doppler rate 705.6 Hz/s.

*Sanity check.* The range rate at the mask, 7016 m/s (NUMBERS.md N5), is below the orbital speed, and the Doppler rate from the numerical derivative equals the closed form $v^2 R/(a h)$. The UHF beacon Doppler of ±10.2 kHz (N5) scales from the S-band value by the frequency ratio.

*Recommendation.* Specify the window at end of life: ±60 kHz is adequate for 3 years at 1 ppm per year but has no room for a worse oscillator. Either tighten the TCXO ageing requirement to 1 ppm per year with verification by test, or widen the window to ±65 kHz, which an FFT acquisition costs nothing to provide.

### Worked Example 6.3 — Phase noise at 4 kbit/s

*Inputs.* Wiener phase noise with 10 Hz linewidth (`rfsim.yaml`); 4000 sym/s; C/N0 85.7 dB-Hz.

*Method.* Section 6.3.2.

*Result.* Per-symbol phase step 7.18° rms. With $B_L$ = 100 Hz: 16.06° rms residual, 1.39 dB loss. With $B_L$ = 300 Hz: 9.27° rms, 0.15 dB loss.

*Sanity check.* Closed-form and numerical integration of the residual phase variance agree. With no phase error the required Eb/N0 returns to 9.59 dB, the uncoded value of Chapter 5. Halving the linewidth halves the variance, as the closed form requires.

### Worked Example 6.4 — Coherent ranging for EOSAT-1

*Inputs.* 2200.0 MHz downlink; turnaround ratio 240/221 (CCSDS401); illustrative 1 Mchip/s PN code.

*Result.* Uplink 2025.833 MHz; 905 kHz above the configured value. One chip is 150 m of one-way range; 1 ns of group delay is 0.150 m; 1 Hz of two-way Doppler is 68.1 mm/s.

*Sanity check.* 2025.833 × 240/221 returns 2200.000 MHz; the configured 2025.0 MHz returns 2199.095 MHz.

### Worked Example 6.5 — Cold redundancy and the 24 h switch

*Inputs.* `cmd_loss_switch_timeout_s` 86 400; 51.5 contacts per day (power_budget.py); λ = 2 × 10⁻⁶ per hour [ASSUMPTION]; 3 years.

*Result.* About 51.5 contacts pass before the spare is tried; 3-year reliability 0.9488 for one unit and 0.99866 for the pair with perfect switching.

*Sanity check.* For $\lambda t \to 0$ both expressions tend to 1, and the pair's unreliability tends to $(\lambda t)^2/2$, which is 1.38 × 10⁻³ here against the exact 1.34 × 10⁻³.

### 6.6.1 The specification

Table 6.2 collects the receiver and transceiver requirements that this chapter supports. Each has a verification method that Chapter 14 turns into a test.

**Table 6.2** — EOSAT-1 S-band transceiver specification (receive side, frequency generation and the electrical interface).

| Parameter | Requirement | Basis | Verification |
|---|---|---|---|
| Receive frequency | 2025.0 MHz | `ttc.yaml` | Test |
| Noise figure (receiver input) | ≤ 3.5 dB | E5; 2.11 dB line-up | Test |
| Sensitivity, 4 kbit/s, BER 10⁻⁵ | ≤ −124.9 dBm | Section 6.2.2 | Test |
| Maximum input without degradation | ≥ −50 dBm | E5; −53.6 dBm worst case | Test |
| Acquisition range | ≥ ±60 kHz at end of life | E5; ±51.4 kHz + ageing | Test, analysis |
| Doppler rate tracked | ≥ 706 Hz/s with ≤ 2° phase error | Table 6.1 | Test |
| Carrier-loop bandwidth | about 300 Hz | Sections 6.2.5, 6.3.2 | Inspection, test |
| Reference stability | ±2 ppm over temperature, ageing stated | E5 | Test |
| Phase-noise loss at 4 kbit/s | ≤ 0.2 dB | Section 6.3.2 | Analysis, test |
| Image rejection | IF chosen so no image falls on 2200 MHz | Section 6.1.1 | Inspection, test |
| Transmit rejection at receiver port | ≥ 63 dB at 2200 MHz | Section 6.2.4 | Test |
| Mode | Non-coherent, with a ranging channel (E6) | N5; `tc_catalog.yaml` ranging commands; S5 X2 | Inspection, test |
| Transponder delay for ranging | calibrated before launch and over temperature; value open | Section 6.4; S5 X2 | Test |
| Supply voltage | operate over the whole bus range, 24.0 to 33.6 V | `eps.yaml` `soc_0_v`, `soc_100_v`; finding S8-DR-24 | Test |
| Control and data interface | as S6 and S7 define for EOSAT-1 (CAN bus; CCSDS frames to the FPGA) | S6 E6; S7 E-1; Section 6.7 | Inspection, test |
| RF connectors | type and gender stated per port in the ICD | Chapter 12 | Inspection |
| Redundancy | Two units, cold standby, 24 h command-loss switch | `ttc.yaml` | Test |

## 6.7 Radios and antennas as purchased items

The specification of Table 6.2 describes a radio by what it does at its RF ports. A team that buys its radio meets a second description, which decides whether the unit can be connected at all: the supply it accepts, the bus that controls it, the path its data take, its RF connector, and whether its interface control document can be read before purchase. These properties differ far more between products than RF performance does.

### 6.7.1 Interface classes

Table 6.3 lists published headline values for several S-band and X-band radios and two antenna systems. It is a snapshot of vendor pages and datasheets on the dates given in SOURCES.md, taken from a survey made for the author's GenCube project; it is here to show the spread, and a team must read the current datasheet of any unit it considers [GC_UNITS].

**Table 6.3** — Electrical and data interfaces of some purchased radios and antenna systems, as published. No pin assignments are given: those come from the vendor's interface control document.

| Unit | Supply | Control | Data path | RF connector | Interface document |
|---|---|---|---|---|---|
| AAC Clyde Space Pulsar STX (S-band transmitter) | 6 to 12 V (5 V alternative); under 5 W | I2C | SPI | SMA | datasheet public, 2021 |
| GomSpace NanoCom AX2150 (S-band transceiver) | 4.8 to 5.3 V | CAN, I2C or serial, all with CSP | same links | MCX | datasheet and manuals public, 2026 |
| EnduroSat S-band transceiver (EOSAT-1's reference part) | 11 to 28 V; 1.2 W receiving, 11 W at 33 dBm | two CAN FD ports, vendor variant of CSP | same links | SMP | product page public; datasheet on request |
| CubeCom XTX (X-band transmitter) | 7 to 20 V; under 15 W | I2C and CAN | LVDS and SpaceWire | not stated | on request |
| IQ Spacecom XLink-X (X-band transceiver) | 6 to 18 V (28 V option) | Ethernet | Ethernet; SPI over LVDS or RS-422; CCSDS transfer frames | SMP | datasheet public, 2022 |
| ISISPACE deployable antenna system (UHF and VHF) | 3.3 V (5 V on request); about 2 W for under 3 s per element at release | I2C, with a redundant controller | none (passive RF) | MMCX or SSMCX | datasheet public, 2020 |
| Anywaves S-band TT&C patch | none (passive) | none | none | SMA | third-party listing |

*[Source: GC_UNITS §4.1, §4.2, which cites each vendor document with its revision and the date read; values marked there as confirmed from the product page or datasheet named. The EnduroSat datasheet was not public and its values are those of the product page.]*

The supply column alone sorts these radios into classes that cannot share a connection. One expects a regulated 5 V rail. Two expect an unregulated battery rail of a two-cell to four-cell pack. One accepts 11 to 28 V. A power system offers one or two of these, so the choice of radio and the choice of bus voltage are one decision, taken with S3, *Spacecraft Power Systems*.

The control column sorts them again. A radio controlled over I2C with a register map, a radio that is a CSP node on CAN, and a radio reached over Ethernet need three different drivers and three different harnesses; S7, *Flight Software*, Chapter 4, treats the protocol families and what a driver for each involves. The data path is often separate from the control path on a high-rate transmitter, with the payload data arriving over SPI, LVDS or Ethernet from the payload processor while housekeeping travels on the control bus. And the antenna release is itself a unit with a supply, a bus address and a deployment current, which Chapter 9 sizes.

The last column sets how early these questions can be answered. Where the interface document is public, the team can check supply, bus, protocol and connector before it commits. Where it comes only on request or under a non-disclosure agreement, the team should ask for it before the trade study closes, since a supply range or a protocol found after purchase is found too late. The books of this series print no vendor pin tables; the pin level belongs in the project's own ICD, written from the vendor's document under the vendor's terms.

### 6.7.2 Reading EOSAT-1's reference part this way

`eps.yaml` names the EnduroSat S-band transceiver as the reference part for EOSAT-1's radio power figures and records its supply range in the same comment: 11 to 28 V. EOSAT-1's bus is the battery rail, 24.0 V at empty to 33.6 V at full charge, with a nominal 28.8 V (`eps.yaml` `soc_0_v`, `soc_100_v`, `voltage_nom`).

**S8-DR-24 — The reference transceiver's stated supply range ends below the top of the bus range.** *Observation.* The stated range of the reference part ends at 28 V. The bus exceeds 28 V whenever the battery is above (28.0 − 24.0)/(33.6 − 24.0) = 41.7 % state of charge on the configuration's linear voltage model, and the nominal bus voltage of 28.8 V is itself 0.8 V above the range. At full charge the bus is 5.6 V, or 20 %, above it. The receiver half of the radio is on the unswitchable line, so the unit sees the bus at every state of charge. *Analysis.* S3 works the power side and finds that the switched transmitter line is both powered and inside the unit's range only between 27.2 V and 28.0 V (S3-DR-29); D2 records the missing voltage entry in the interface requirement (D2-DR-22) and D4 the stress ratio of 1.21 at the 34.0 V over-voltage flag (D4-DR-18). The stated range is a product-page figure; the datasheet, with its absolute maximum input, was not public when this was written [TO BE CONFIRMED against the EnduroSat S-band transceiver datasheet]. *Options.* (1) Obtain the datasheet and ask the supplier whether the unit tolerates the full bus range or is offered with a higher-voltage input. (2) Feed the radio through a regulator or a converter that holds its input inside the range, and carry the converter's loss, its switching frequency (Chapter 13) and its failure modes into the budgets. (3) Choose a radio whose range contains the bus. (4) Choose a bus that the radio accepts, which reopens S3's architecture. *Disposition.* None is chosen. By the author's ruling of 15 December 2026 the mismatch is taught as a design-review finding, in the same way as the thruster's 12 to 28 V range on the same bus (S5; S3-DR-28), and the configuration is left unchanged. *Owner.* S8 for the unit, with S3 for the bus.

The reading shows two more things about the reference part. Its control interface is two CAN FD ports carrying the vendor's variant of CSP, which is not the CCSDS frame interface to the FPGA that S7 assumes, and which would have to be written into the interface control document for the CAN buses, where the EOSAT-1 baseline defines no higher layer (S6 Chapter 6, §6.2.3); and its waveform is GFSK at 10 to 125 kbit/s, which is not the BPSK and QPSK of the configured rate ladder (Chapter 4, extension E7). The reference part therefore anchors mass and power, as `eps.yaml` uses it, and nothing else. A flight project would either adopt the part's interfaces and waveform throughout, changing the ladder, the frame layer and the driver, or specify a radio to Table 6.2 and buy what meets it. A second, buildable example built with GenCube is planned.

A supply range that does not contain the bus is cheap to catch at the review where the unit is chosen: it needs one row in the interface table and one comparison. Problem 9 gives the check for a different bus.

## Summary

Of the two halves of a small-spacecraft radio, the receiver carries the greater safety weight: it is always on, it must work after any single failure, and every recovery starts with it. For EOSAT-1 its specification follows from the uplink budget and the orbit. With E5's front end the system noise temperature is 649.2 K at the receiver input (728.5 K at the antenna port) and G/T is −25.62 dB/K; the sensitivity at 4 kbit/s is −124.86 dBm, and the signal at 5° is 40.12 dB above it. The receiver must cover ±47.39 kHz of Doppler and ±4.05 kHz of TCXO offset, a window of ±51.44 kHz that the specified ±60 kHz covers with 8.56 kHz of guard at beginning of life and 2.49 kHz after three years of assumed ageing (8.1 and 2.0 kHz with the propagated Doppler of Chapter 2). A carrier loop of about 300 Hz tracks the 705.6 Hz/s Doppler rate with 0.8° of error and holds the loss from the simulator's 10 Hz phase noise to 0.15 dB.

The configured frequency pair is not a 240/221 coherent pair, so EOSAT-1 flies a non-coherent transceiver and determines its orbit from GPS, with two-way range through a ranging channel as the independent check that the configuration commands and S5 uses; two-way Doppler would need an uplink of 2025.833 MHz, and either form of ranging needs a calibrated transponder delay. Cold redundancy with a 24-hour command-loss switch raises the illustrative 3-year reliability from 0.9488 to 0.99866, provided the switch itself is designed and verified as carefully as the units.

Purchased radios differ more in their electrical and data interfaces than in RF performance: published supply ranges run from a regulated 5 V rail to 11 to 28 V, control buses from I2C to CAN with CSP to Ethernet, and some interface documents are available only on request. EOSAT-1's reference part is stated for 11 to 28 V on a bus that reaches 33.6 V, which is taught as finding S8-DR-24 with no design fix chosen; the part anchors mass and power only.

## Problems

1. **Image frequency.** For a 140 MHz IF, find the LO frequency and image frequency of the 2025.0 MHz receiver with a low-side and with a high-side LO. Which choice puts the image closer to EOSAT-1's downlink band (2200–2290 MHz)?
2. **A lossy diplexer.** A 1.2 dB diplexer is placed in front of the 2.11 dB line-up of Section 6.2.2. What is the total noise figure, and what is the system noise temperature at the antenna port with $T_{ant}$ = 290 K? Does the receive chain still meet the E5 budget of 0.5 dB front-end loss plus 3.5 dB receiver noise figure?
3. **Blocking.** If the transmitter were run at the configured 5.0 W level instead of 2.0 W, what diplexer rejection would keep it 10 dB below the −20 dBm input compression point of the LNA?
4. **Acquisition time.** Compute the sweep time over ±60 kHz with a 100 Hz loop, and the number of FFT bins in a 10 ms FFT acquisition over the same window.
5. **SDR power.** An SDR receiver draws 3.5 W on the always-on line instead of the 1.5 W of the baseline. What is the extra energy per orbit (94.74 min) and per day?
6. **Ranging error.** The transponder's group delay varies by 3 ns over temperature and is not calibrated. What range error does this cause?
7. **TCXO ageing.** A TCXO of ±2 ppm ages at 1 ppm per year. After 5 years, what is its offset at 2025 MHz, what window does the receiver need with the overhead-pass Doppler, and what is left of the ±60 kHz window?
8. **Cold redundancy.** With λ = 5 × 10⁻⁶ per hour, compute the 3-year reliability of one transponder and of the cold-standby pair with perfect switching.
9. **Supply range.** A 3U spacecraft has a two-cell battery rail of 6.0 to 8.4 V and regulated 3.3 V and 5 V rails. Using the supply column of Table 6.3, say which of the three S-band units could be connected to which rail without a converter. For EOSAT-1's 24.0 to 33.6 V bus, compute the state of charge above which a unit rated to 28 V is outside its range on a linear voltage model.

### Answers

1. Low side: LO 1885 MHz, image 1745 MHz. High side: LO 2165 MHz, image 2305 MHz, 15 MHz above the top of the downlink band, so the high-side choice puts the image much closer to it.
2. NF 3.31 dB; $T_{sys}$ 621 K at the antenna port; yes, 3.31 dB is inside the 4.0 dB that E5 allows for front end plus receiver.
3. 67.0 dB (against 63.0 dB at 2.0 W).
4. 42.4 s; 1200 bins.
5. 3.16 Wh per orbit; 48 Wh per day.
6. 0.45 m.
7. 14.18 kHz; 61.56 kHz; the window is exceeded by 1.56 kHz.
8. 0.8768; 0.9921.
9. The 6 to 12 V transmitter on the battery rail (6.0 V is at the edge of its range, so the margin at end of discharge must be checked); the 4.8 to 5.3 V transceiver on the regulated 5 V rail; the 11 to 28 V transceiver on none of them. For EOSAT-1: (28.0 − 24.0)/(33.6 − 24.0) = 41.7 %.

*[Source: `analysis/ch06_problems.py`.]*

## References

- [CCSDS401] CCSDS 401.0-B-32, *Radio Frequency and Modulation Systems — Part 1: Earth Stations and Spacecraft*, 2021.
- [CCSDS414_1] CCSDS 414.1-B-3, *Pseudo-Noise (PN) Ranging Systems*, 2022.
- [DESCANSO9] Hamkins, J. & Simon, M. K. (eds.), *Autonomous Software-Defined Radio Receivers for Deep Space Applications*, JPL DESCANSO Vol. 9, 2006.
- [DSN214] JPL, *Pseudo-Noise and Regenerative Ranging*, DSN 810-005 Module 214, Rev. C, 2023.
- [ECSS_E50_02] ECSS-E-ST-50-02C, *Ranging and Doppler tracking*, 2008.
- [ES_SBAND] EnduroSat, "S-Band Transceiver" product page.
- [GC_UNITS] GenCube project, research note 07, *Non-core COTS units: radios, antennas and other units*, 15 December 2026.
- [GS_AX100] GomSpace, *NanoCom AX100 Datasheet*, Rev. 3.7, 2019.
- [NASA_SOA9] NASA, *State-of-the-Art of Small Spacecraft Technology*, Chapter 9 "Communications", 2026.
- [YUEN82] Yuen, J. H. (ed.), *Deep Space Telecommunications Systems Engineering*, JPL Publication 82-76, 1982.
