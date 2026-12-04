# Chapter 4 — RF Front Ends: LNAs, Filters, Mixers and Oscillators

> **Recommended background.** Chapter 2 of this book (noise temperature and the Friis cascade) and Chapter 3 (antenna coupling on EOSAT-1). Analog Devices tutorial MT-003 on converter dynamic metrics [KESTER-MT003] is a useful companion for the linearity measures used here. D4, *Product Assurance and Reliability*, treats EEE parts selection and derating in general; S8, *Spacecraft Communications*, treats the TT&C transceivers whose emissions this chapter treats as interference.

The front end is everything between the antenna terminal and the analogue-to-digital converter: the filters, amplifiers, mixers and oscillators that set a receiver's noise floor, its selectivity and the largest signals it can survive. Chapter 2 sized the front end for noise. This chapter sizes it for the opposite end of the range, the strong signals, and shows that on a small satellite the strongest signals in the payload's antenna come from the spacecraft itself.

For EOSAT-1/AIS the question is concrete. The UHF beacon radiates 1.0 W at 437.5 MHz from a dipole that passes within 0.1 m of the zenith AIS monopole; the S-band transmitter radiates up to 5.0 W at 2200 MHz from patches on the same faces. Can the AIS receiver hear a ship at −118 dBm while they transmit? The chapter builds the tools to answer: receiver architecture, amplifier linearity, filter placement, mixer images, oscillator phase noise, a spur search over the spacecraft's transmitters and clocks, and the rules for flying commercial RF parts.

## Learning objectives

By the end of this chapter, you will be able to:

1. Specify an LNA by noise figure, gain, linearity (IP3, P1dB) and power, and select one from public data sheets.
2. Design a preselect filter against known strong out-of-band signals, including the spacecraft's own transmitters.
3. Compute image rejection, LO phase-noise reciprocal mixing and intermodulation products for a superheterodyne or zero-IF receiver.
4. Compute spurious-free dynamic range and blocking margin for a receiver in a crowded band.
5. State the environmental derating of COTS RF parts (temperature, radiation) and the ECSS rules that govern them.

---

## 4.1 Receiver architectures

Nearly every RF payload in this book uses one of the architectures drawn in Figure 4.1.

![Figure 4.1](figures/out/fig_P2_4_1_architectures.png)

**Figure 4.1** — Three receiver architectures for a VHF payload. The superheterodyne converts to a fixed intermediate frequency; the zero-IF receiver converts directly to baseband in quadrature; direct RF sampling digitises the whole band after the LNA and does the conversion in digital logic.

The **superheterodyne** mixes the incoming signal with a local oscillator (LO) to a fixed intermediate frequency (IF), where a sharp filter selects the channel and an amplifier with automatic gain control (AGC) raises it to the converter's level. Its strength is selectivity: the IF filter can be a crystal or ceramic part with steep skirts. Its weakness is the **image**: a signal on the far side of the LO by one IF also converts to the IF, and only a filter ahead of the mixer can remove it (Section 4.4). Ship-borne AIS transponders and most legacy VHF receivers use this architecture.

The **zero-IF** (direct-conversion) receiver sets the LO at the carrier frequency and mixes with two LO phases 90° apart, producing in-phase (I) and quadrature (Q) baseband signals. Low-pass filters select the channel, and the image problem becomes one of I/Q balance: the image is the signal's own mirror about zero frequency, suppressed only as well as the two paths match. DC offsets from LO leakage and flicker noise near zero frequency are its other weaknesses, corrected digitally. Its strength is integration: an RF transceiver chip such as the AD9361 covers 70 MHz to 6 GHz with tunable bandwidth from below 200 kHz to 56 MHz and 12-bit converters in one package [AD9361]. That integration suits a small-satellite software-defined radio, and this class of part is the basis of extension E1.

**Direct RF sampling** digitises the band after the LNA and an anti-alias filter, then converts and channelises in digital logic. At VHF it is practical with converters of a few hundred megasamples per second, or below that with bandpass sampling (Chapter 5). It removes the analogue mixer and its images, at the cost of converter power and of putting the full dynamic range of the band on the converter.

For EOSAT-1/AIS the zero-IF transceiver is the baseline [EXTENSION E1], with an external LNA and preselector ahead of it because the transceiver's own noise figure (2 dB) and linearity are not good enough on their own (Chapter 2, WE2.1, and Section 4.2).

---

## 4.2 Low-noise amplifiers

### 4.2.1 Noise figure, gain and stability

An LNA is chosen first for noise figure and gain, and Chapter 2 showed what those buy: with 23.7 dB of gain at 162 MHz, the PSA4-5043+ makes the stages after it contribute about 2 K to a 371 K system. Gain also has a cost. Every decibel of LNA gain raises every signal, wanted or not, by the same amount at the next stage, and pushes strong signals towards the next stage's compression. Front-end design is therefore a balance: enough gain to bury the later stages' noise, not so much that the later stages saturate.

An amplifier must also be **unconditionally stable**: for any passive source and load impedance it must not oscillate. Data sheets state the stability factor across frequency; a deployable antenna whose impedance varies widely out of band (a 0.463 m monopole at 2.2 GHz, for example) presents just the kind of load that exposes a conditionally stable LNA. The check is part of the review of design for the front end.

### 4.2.2 Linearity: P1dB, IP3 and spurious-free dynamic range

A real amplifier's output is a nonlinear function of its input. For small signals, a memoryless polynomial captures the behaviour:

$$y = a_1 x + a_2 x^2 + a_3 x^3 + \cdots$$

with $a_3 < 0$ for a compressive amplifier. The cubic term causes both compression and intermodulation.

**Compression.** For a single tone $x = A\cos\omega t$, the cubic term adds $(3/4)a_3A^3$ at the fundamental, reducing the gain as $A$ grows. The **1 dB compression point** P1dB is the power at which the gain has fallen by 1 dB; data sheets quote it at the output (OP1dB), and the input-referred value is

$$\mathrm{IP1dB} \approx \mathrm{OP1dB} - G + 1 \quad \mathrm{[dBm]}$$

**Intermodulation.** For two tones at $f_1$ and $f_2$ of amplitude $A$ each, the cubic term produces products at $2f_1 - f_2$ and $2f_2 - f_1$ of amplitude $(3/4)|a_3|A^3$. These **third-order intermodulation** (IM3) products fall close to the tones and cannot be filtered off. Their power rises 3 dB for every 1 dB of input, while the fundamental rises 1 dB, so the two lines in a log–log plot cross at the **third-order intercept** IIP3 (input-referred) or OIP3 (output-referred, $\mathrm{OIP3} = \mathrm{IIP3} + G$). Equating the amplitudes gives $A_\mathrm{IP3}^2 = (4/3)a_1/|a_3|$, and from that, for equal input tones of power $P_\mathrm{in}$, the input-referred IM3 power is

$$P_\mathrm{IM3} = 3P_\mathrm{in} - 2\,\mathrm{IIP3} \quad \mathrm{[dBm]}$$

The **spurious-free dynamic range** (SFDR) is the range of input power over which the IM3 products stay below the noise floor $N$. Setting $P_\mathrm{IM3} = N$ gives the input level $P_\mathrm{in} = (2\,\mathrm{IIP3} + N)/3$, at which the fundamental is

$$\mathrm{SFDR} = \frac{2}{3}\left(\mathrm{IIP3} - N\right)$$

above the floor. For cascades, the input-referred intercept combines as $1/\mathrm{IIP3} = 1/\mathrm{IIP3}_1 + G_1/\mathrm{IIP3}_2 + \cdots$ in linear units: the later stages' linearity is divided by the gain ahead of them, the mirror image of the Friis noise formula. High LNA gain improves the cascade noise figure and degrades the cascade intercept.

### 4.2.3 The PSA4-5043+ at AIS frequencies

The PSA4-5043+ data sheet gives typical values at 5 V for 50, 500 and 1000 MHz and above [MC-PSA4]; interpolated linearly in log-frequency, they give at 161.975 MHz a gain of 23.7 dB, OP1dB 19.1 dBm and OIP3 31.6 dBm. The input-referred values are IP1dB = −3.6 dBm and IIP3 = 7.8 dBm. The amplifier draws 56 mA at 5 V and is rated from −40 °C to +85 °C at its ground pad; its absolute maximum RF input is 17 dBm continuous and 23 dBm for five minutes [MC-PSA4].

With the baseline cascade's noise floor of −128.9 dBm in 25 kHz (Chapter 2, $T_\mathrm{sys}$ = 371.3 K), the LNA's SFDR is $\frac{2}{3}(7.8 + 128.9) = 91.2$ dB, reached with two tones at −37.7 dBm each (Figure 4.2). The range from the noise floor to input compression is 125.3 dB.

![Figure 4.2](figures/out/fig_P2_4_2_sfdr.png)

**Figure 4.2** — Spurious-free dynamic range of the EOSAT-1/AIS LNA at 162 MHz, with the input levels of the strongest (Class A at nadir) and weakest (Class B at the horizon) ships marked.

The ships themselves never come near these limits. Two Class A ships at nadir, the strongest in-band pair, produce IM3 at −303 dBm, 174 dB below the floor. The wanted signals of Chapter 2 span 22.1 dB and sit 90 dB below the point where IM3 appears. The linearity requirement on an AIS front end in orbit comes from the spacecraft's own transmitters, which Section 4.7 examines.

---

## 4.3 Filters and where to put them

A preselect filter has two jobs: remove out-of-band signals before they reach a stage that they can overload, and limit the noise bandwidth before the converter. The filter technologies used in payloads are these.

- **Surface acoustic wave (SAW)** filters give steep skirts in a small package at VHF to low gigahertz, with insertion losses of a few decibels and limited power handling. Their stopband rejection is high near the passband but can degrade far from it, where spurious acoustic responses appear.
- **LC filters** (lumped inductors and capacitors) give low loss (a few tenths of a decibel) and handle high power, with gentle skirts that need several sections to be steep. Parasitic capacitance and inductance limit their rejection well above cutoff.
- **Cavity and ceramic resonator** filters give low loss and high selectivity at UHF and above, at a size that is large at VHF.
- **Digital filters** after the converter give arbitrary selectivity once the signal is digitised, but cannot protect the analogue stages.

Chapter 2 showed that a 2 dB SAW ahead of the LNA costs 1.99 dB of system noise, and E3 therefore places the SAW after the LNA. That leaves the LNA exposed to everything the antenna picks up. The right answer is usually a split: a low-loss filter ahead of the LNA that removes only the strong, distant interferers, and the sharp filter after it. An $n$-section Butterworth low-pass with cutoff $f_c$ has attenuation

$$A(f) = 10\log_{10}\left[1 + \left(\frac{f}{f_c}\right)^{2n}\right] \quad \mathrm{[dB]}$$

so it can be made almost transparent at 162 MHz and strongly rejecting at 437.5 MHz. WE4.2 sizes it.

---

## 4.4 Mixers and image rejection

A mixer multiplies the RF signal by the LO. For a superheterodyne with IF $f_\mathrm{IF}$, the wanted signal at $f_\mathrm{RF}$ and the **image** at $f_\mathrm{im}$ both convert to the IF:

$$f_\mathrm{im} = f_\mathrm{RF} \pm 2f_\mathrm{IF}$$

with the sign set by whether the LO sits above (+) or below (−) the carrier. For an AIS receiver with the common 10.7 MHz IF, high-side injection puts the LO at 172.675 MHz and the image at 183.375 MHz; low-side injection puts them at 151.275 and 140.575 MHz. The image filter ahead of the mixer must reject the image by enough that the strongest signal expected at the image frequency falls below the weakest wanted signal by the capture margin. If a −60 dBm signal could appear at the image (an assumed level for a strong terrestrial transmitter in the footprint) and the weakest wanted signal is −110 dBm with a 10 dB margin, the filter needs 60 dB of image rejection (Problem 4.2). A higher IF moves the image further out and eases the filter; a lower IF eases the IF filter. That is the superheterodyne's central trade.

A zero-IF receiver has no separate image frequency; the image is the mirror of the band about the LO, and its suppression is set by the match between the I and Q paths. For a gain imbalance $\varepsilon$ (linear ratio) and a phase imbalance $\phi$, the image rejection ratio is

$$\mathrm{IRR} = \frac{1 + 2g\cos\phi + g^2}{1 - 2g\cos\phi + g^2}, \qquad g = 1 + \varepsilon$$

which for small errors approaches $4/(\varepsilon^2 + \phi^2)$. A 0.2 dB, 1° imbalance gives 36.8 dB (36.7 dB by the small-error form); 0.1 dB and 0.5° give 42.8 dB; 0.5 dB and 3° give 28.2 dB. For AIS this matters because the two channels sit 50 kHz apart: with the LO centred between them, each channel is the other's image, and a strong ship on AIS 1 leaks into AIS 2 at the IRR. Transceivers of the AD9361 class calibrate the imbalance digitally; the residual is what the specification should state, and it should be verified across temperature (Chapter 14).

---

## 4.5 Oscillators: stability, phase noise and reciprocal mixing

### 4.5.1 Frequency stability

Every frequency the receiver generates is derived from a reference oscillator, and its error appears directly as a carrier offset. A temperature-compensated crystal oscillator (TCXO) with an assumed stability of ±2 ppm puts the LO up to ±324 Hz off at 162 MHz. That is small beside the ±3.81 kHz of orbital Doppler (Chapter 2), so for AIS demodulation a TCXO is enough. For Doppler-based geolocation the same error becomes a measurement bias (Chapter 8), and the reference must be better or calibrated. For comparison, EOSAT-1's OBC clock is configured with a 12 ppm drift (`subsystems/obdh.yaml`; EOSAT1_SERIES_BASELINE), which at 162 MHz would be 1.94 kHz; the payload should not take its RF reference from the OBC clock.

### 4.5.2 Phase noise and reciprocal mixing

A real oscillator's spectrum is a line broadened by **phase noise**, stated as $\mathcal{L}(\Delta f)$ in dBc/Hz: the single-sideband noise power in 1 Hz at offset $\Delta f$ from the carrier, relative to the carrier. In a mixer, a strong signal at offset $\Delta f$ from the wanted channel mixes with the LO's phase noise at that offset and lands in the channel. This **reciprocal mixing** adds noise of power

$$N_\mathrm{RM} = P_\mathrm{blocker} + \mathcal{L}(\Delta f) + 10\log_{10}B \quad \mathrm{[dBm]}$$

For an LO with −100 dBc/Hz at 25 kHz offset and a 25 kHz channel, the reciprocal-mixing noise is 56.0 dB below the blocker. To keep it below the −128.9 dBm floor, a blocker in the adjacent channel must be weaker than −72.9 dBm. The strongest ship (−95.9 dBm at nadir) produces −151.9 dBm, 23 dB below the floor, so adjacent-channel ships are not a problem with such an LO. A strong out-of-band signal at a large offset is a different matter, and WE4.2 checks the beacon.

---

## 4.6 Self-interference on a small spacecraft

### 4.6.1 Harmonics and intermodulation of on-board transmitters

The spacecraft's transmitters radiate at their carriers, at harmonics of their carriers, and, when both pass through a nonlinear element (a payload LNA, a corroded joint, a diode), at mixing products $|mf_1 + nf_2|$ of order $|m| + |n|$. A spur search lists every product up to a chosen order and checks whether any falls in a payload's receive band.

### 4.6.2 Worked example WE4.1: spur search for EOSAT-1/AIS

**Inputs.** UHF beacon 437.5 MHz and S-band downlink 2200 MHz (`subsystems/ttc.yaml`); tunable ranges 435–438 MHz (beacon band_mhz) and 2200–2290 MHz (the downlink allocation); OBC clock 80 MHz (EOSAT1_SERIES_BASELINE). Receive bands: AIS 1 and 2 (161.975 and 162.025 MHz, ±12.5 kHz), long-range channels 75 and 76 (156.775 and 156.825 MHz), and the ADS-B band 1087.7–1092.3 MHz for the Chapter 7 what-if.

**Method.** Enumerate $|m \cdot 437.5 + n \cdot 2200|$ MHz for all integers with $1 \le |m| + |n| \le 7$ and test each against the bands; check by a brute-force grid with independent loop structure; repeat for every beacon frequency in 435–438 MHz at 25 kHz steps and every S-band frequency in 2200–2290 MHz at 0.5 MHz steps up to order 5; list OBC clock harmonics near the bands. Script `analysis/ch04_front_end.py`.

**Results.** No product of order 7 or less falls in any payload band, nor within 25 MHz of one; the brute-force check also finds none. Across the tunable ranges, no product of order 5 or less reaches AIS 1 or 2. The reason is arithmetic: 437.5 and 2200 MHz are both multiples of 12.5 MHz, so every mixing product lies on a 12.5 MHz grid. The grid points nearest the payload bands are 162.5 MHz, 0.525 MHz above AIS 1, and 1087.5 MHz, 2.5 MHz below 1090 MHz; the lowest orders that reach them are 78 and 100. Figure 4.3 shows the products up to order 7.

![Figure 4.3](figures/out/fig_P2_4_3_spurs.png)

**Figure 4.3** — Spur chart of EOSAT-1's transmitters: harmonics (teal) and mixing products (purple) of the 437.5 MHz beacon and the 2200 MHz downlink up to order 7, the OBC clock harmonics (grey ticks), and the payload receive bands.

**Checks.** The grid argument is the independent route: $\gcd(437\,500, 2\,200\,000)$ kHz = 12 500 kHz, and 161.975 MHz is not a multiple of 12.5 MHz, so no finite-order product can land exactly on AIS 1. The minimum orders come from solving $35m + 176n = k$ for the grid indices $k$ = 13 (162.5 MHz) and 87 (1087.5 MHz).

**Interpretation.** The transmitters cannot generate an intermodulation product in the payload bands at any order that matters. The OBC clock is a different case. Its second harmonic is 160.000 MHz, 1.975 MHz below AIS 1 (79 channels of 25 kHz), 2.025 MHz below AIS 2 and 3.175 MHz above channel 76. That is outside the AIS channels but inside the passband of any preselector broad enough to pass both the standard and the long-range channels. The digital channel filters reject it easily if the converter is not overloaded, so the risk is a raised noise floor if the harmonic is strong, and the control is an emission limit on the bus at the antenna terminals (IR-EMC-01, Table 1.5).

> **Design-review finding P2-DR-05 (OBC clock harmonic).** The second harmonic of the 80 MHz OBC clock falls at 160.000 MHz, inside the AIS preselector passband and 1.975 MHz from AIS 1. *Options:* (a) set a radiated-emission limit at the monopole terminals in 156–163 MHz of the receiver noise floor in 25 kHz less 6 dB, verified on the integrated spacecraft (IR-EMC-01); (b) narrow the preselector to 161.9–162.1 MHz and give up channels 75 and 76; (c) derive the OBC clock from a frequency whose harmonics avoid 156–163 MHz. *Recommendation:* (a), with (b) as a fallback if the EMC test fails; (c) is a change to S6's design and not justified by a harmonic that falls 79 channels away.

### 4.6.3 Switching regulators and digital clocks

Switching regulators produce harmonics of their switching frequency (hundreds of kilohertz to a few megahertz) that extend into the VHF band as a comb, and fast digital edges radiate broadband noise from every unshielded trace and cable. Their levels are design-specific and cannot be computed from the configuration; they are controlled by layout, filtering on the payload's supply input, shielding of the RF section and an EMC test campaign under ECSS-E-ST-20-07C [ECSS-E-20-07]. The payload's own SDR is also an emitter (its FPGA clocks and the transceiver's LO), and IR-EMC-02 (Table 1.5) protects the spacecraft's S-band and UHF receivers from it.

---

## 4.7 Worked example WE4.2: blocking by the spacecraft's transmitters

**Inputs.**

- UHF beacon: 437.5 MHz, 1.0 W (30.0 dBm) (`subsystems/ttc.yaml` beacon.dl_freq_mhz, rf_power_w). It keys a 28-byte packet at 1000 bit/s every 30 s, so each transmission lasts 0.224 s and the duty cycle is 0.75 %.
- S-band: 2200 MHz, 2.0 W (33.0 dBm) nominal and 5.0 W (37.0 dBm) maximum (pa_nominal_power_w, pa_max_power_w).
- Isolation from the beacon dipole to the AIS LNA input: 20 dB (assumed; Chapter 3 found the dipole within 0.1 m of the zenith monopole, in its reactive near field).
- Isolation from the S-band patches to the AIS LNA input: 30 dB (assumed).
- LNA (PSA4-5043+ class, interpolated from the data sheet [MC-PSA4]): at 437.5 MHz gain 22.3 dB, OP1dB 19.3 dBm, so IP1dB −2.0 dBm; at 2200 MHz gain 12.6 dB, OP1dB 20.8 dBm, so IP1dB 9.2 dBm. Absolute maximum input 17 dBm continuous.
- E3 baseline: no filter ahead of the LNA; SAW after it, with 40 dB stopband rejection at 437.5 MHz (assumed).

**Method.** Compute the input level at the LNA for each transmitter and compare it with IP1dB and the absolute maximum. Size a pre-LNA low-pass filter for 10 dB of backoff from IP1dB. Recompute the noise cascade with the filter. Follow the beacon through the chain to the transceiver and estimate reciprocal mixing with far-out LO phase noise of −150 dBc/Hz (assumed). Check the IM3 formula against a numerical two-tone simulation. Script `analysis/ch04_front_end.py`.

**Results without a pre-LNA filter.** Table 4.1 gives the level each transmitter delivers at the LNA input.

**Table 4.1** — Out-of-band transmitters at the unprotected AIS LNA input (E3 baseline).

| Transmitter | Input level (dBm) | IP1dB at that frequency (dBm) | Above (+) or below (−) IP1dB (dB) | Below absolute maximum (dB) | Isolation needed for 10 dB backoff (dB) |
|---|---|---|---|---|---|
| UHF beacon, 1.0 W | +10.0 | −2.0 | +12.0 | 7.0 | 42.0 |
| S-band, 2.0 W | +3.0 | 9.2 | −6.2 | 14.0 | 33.8 |
| S-band, 5.0 W | +7.0 | 9.2 | −2.3 | 10.0 | 37.7 |

*[Source: analysis/ch04_front_end.py]*

Each time the beacon keys, the LNA is driven 12 dB past its compression point, so every AIS signal in both channels is suppressed for the 0.224 s of the transmission (about eight AIS slots of 26.67 ms, up to ten when the transmission straddles slot boundaries). The input stays 7 dB below the continuous absolute maximum, so the LNA survives, but the margin is smaller than a derating policy would accept for a part that sees the stress 2880 times a day (Section 4.8). The S-band transmitter at its maximum level drives the LNA to within 2.3 dB of compression for the whole of a dump.

> **Design-review finding P2-DR-04 (UHF beacon blocks the AIS front end).** With the E3 baseline (no filter ahead of the LNA) and an assumed 20 dB antenna isolation, the UHF beacon drives the AIS LNA 12.0 dB into compression during every transmission (0.75 % of the time), and the S-band transmitter at 5.0 W brings it within 2.3 dB of compression during dumps. *Options:* (a) a low-loss LC low-pass filter ahead of the LNA; (b) blank AIS reception while the beacon keys, losing 0.75 % of slots, which does nothing for the S-band case; (c) raise the antenna isolation by layout, which Chapter 3 shows is limited by the near-field geometry of the zenith monopole; (d) a higher-intercept LNA, which raises the compression point by a few decibels at most and costs noise or power. *Recommendation:* (a), sized below, with (b) available in software as a second line, and the isolation measured on the flight configuration (Section 3.8) to replace the assumption. E3 should be amended to place a low-pass filter ahead of the LNA.

**Sizing the pre-LNA filter.** The beacon needs at least 22.0 dB of rejection at 437.5 MHz for 10 dB of backoff; the S-band at 5 W needs 7.7 dB at 2200 MHz. A Butterworth low-pass of order 4 with cutoff at 230 MHz would give the 22 dB; order 7 gives margin. Table 4.2 shows a seven-section filter with 0.3 dB passband loss (assumed for good LC parts) and its stopband capped at 50 dB, since parasitics limit a real LC filter well before the ideal curve does.

**Table 4.2** — Effect of a pre-LNA seventh-order Butterworth low-pass, cutoff 230 MHz, 0.3 dB passband loss.

| Quantity | Value |
|---|---|
| Ideal attenuation at 161.975 MHz | 0.03 dB |
| Ideal attenuation at 437.5 MHz | 39.1 dB |
| Ideal attenuation at 2200 MHz | 137 dB (taken as 50 dB) |
| Beacon at LNA input | −29.1 dBm, 27.1 dB below IP1dB |
| S-band (5 W) at LNA input | −43.0 dBm, 52.3 dB below IP1dB |
| System noise temperature, baseline cascade | 371.3 K |
| System noise temperature with the filter | 397.9 K (+0.30 dB) |
| Horizon C/N, Class A ship | 18.6 dB (margin 8.6 dB over 10 dB) |

*[Source: analysis/ch04_front_end.py]*

**Level diagram.** With the filter, the beacon arrives at the LNA input at −29.4 dBm (after the 0.3 dB cable), leaves it at −7.1 dBm without compression, and reaches the AD9361 at −47.1 dBm after the SAW's assumed 40 dB stopband. Without the filter, the LNA saturates and the transceiver sees about −19.7 dBm of beacon. At −47.1 dBm, the beacon's reciprocal mixing with far-out LO phase noise of −150 dBc/Hz puts −153.1 dBm into a 25 kHz channel at the transceiver input, which referred to the antenna through the 21.1 dB of gain ahead of it is −174.2 dBm, 45.3 dB below the noise floor.

**Checks.**

1. IM3 formula. A two-tone simulation of a memoryless cubic amplifier calibrated to IIP3 = 7.8 dBm gives IM3 levels that agree with $3P_\mathrm{in} - 2\,\mathrm{IIP3}$ to 10⁻⁷ dB at −60, −40 and −30 dBm per tone, and the simulated fundamental shows the expected onset of compression (0.004 dB at −30 dBm).
2. The filter's noise cost equals its loss (0.30 dB), as Chapter 2 predicts for a loss at 290 K ahead of a 290 K antenna.
3. Limiting case: with infinite isolation the beacon disappears from Table 4.1, and the S-band backoff becomes the binding case, needing 7.7 dB of extra rejection.

**Interpretation.** A filter with 0.3 dB of loss costs 0.3 dB of horizon margin (9.3 dB with the LNA alone, 8.9 dB with the full baseline chain, 8.6 dB with the filter) and turns a receiver that is blinded 2880 times a day into one that does not notice the beacon. The system noise temperature with the filter, 397.9 K, still meets the 400 K of IR-RF-01, though with only 2.1 K to spare; if the measured cable or filter loss is higher, the requirement or the design must move. The SAW after the LNA remains the channel-defining filter, and the transceiver's own selectivity handles what is left. The assumed isolations are the weakest inputs in this example, and Section 3.8 lists their measurement as a verification item.

---

## 4.8 Parts for orbit: COTS, derating, radiation

The EOSAT-1/AIS front end is built from commercial parts: an LNA, LC and SAW filters, and an RF transceiver designed for terrestrial use. Flying them is normal practice in small satellites and is governed by ECSS product-assurance standards.

**Selection and screening.** ECSS-Q-ST-60-13C sets the requirements for using commercial EEE components in space projects: how they are selected, procured, screened and qualified, and what evidence is needed for each component class [ECSS-Q-60-13]. For an RF part the evidence includes the manufacturer's qualification data, lot traceability, and project-specific tests where the data sheet does not cover the space environment (thermal cycling, vacuum, outgassing of packages and coatings).

**Derating.** ECSS-Q-ST-30-11C specifies derating rules for EEE components: the fraction of each rated stress (power, voltage, current, temperature, and for RF parts input power) that the design may apply [ECSS-Q-30-11]. The PSA4-5043+ is rated for 17 dBm of continuous RF input; the beacon's +10 dBm in the unfiltered baseline is 7 dB below that, applied in 0.224 s pulses 2880 times a day over a three-year design life. Whether that satisfies the derating rules for RF input power is a check the project must make against the standard; with the filter of WE4.2 the input falls to −29.1 dBm and the question disappears. The operating temperature range of −40 °C to +85 °C at the ground pad [MC-PSA4] must likewise be compared with the payload board's predicted range after derating (IR-THM-01; S2 owns the prediction).

**Radiation.** ECSS-Q-ST-60-15C sets the radiation hardness assurance process for EEE components: define the environment, determine each part's sensitivity to total ionising dose, displacement damage and single-event effects, and show margin [ECSS-Q-60-15]. The series baseline fixes 2.5 mm of aluminium equivalent as the minimum shielding for avionics at 513 km and assigns the environment to D3, *Space Environment* (EOSAT1_SERIES_BASELINE). A COTS LNA's data sheet does not state radiation tolerance, so the evidence must come from published test data for the same part and process or from a lot-specific test. For the CMOS transceiver and the FPGA, single-event latch-up is the most serious effect: a latch-up draws a high current that destroys the part unless the supply is cut. The `rf_payload` line's overcurrent protection (EPS trip settings are in `simulation.yaml`) is therefore part of the payload's radiation mitigation, and Chapter 5 treats single-event upsets in the configuration memory and their scrubbing.

---

## Summary

Receivers come in three architectures. The superheterodyne trades a fixed IF and sharp filters against an image frequency; the zero-IF transceiver integrates everything but must keep I and Q matched (0.2 dB and 1° give 36.8 dB of image rejection); direct sampling moves the conversion into digital logic. EOSAT-1/AIS uses an AD9361-class zero-IF transceiver behind an external LNA.

Linearity is set by compression (IP1dB) and intermodulation (IIP3). IM3 rises 3 dB per decibel of input, and the SFDR is two-thirds of the distance from the noise floor to IIP3. For the PSA4-5043+ at 162 MHz, IIP3 is 7.8 dBm, IP1dB −3.6 dBm and the SFDR 91.2 dB in 25 kHz; ships never approach these limits, and two nadir ships produce IM3 174 dB below the floor.

The spacecraft does approach them. With the E3 baseline and an assumed 20 dB of isolation, the 1.0 W UHF beacon drives the LNA 12 dB into compression whenever it keys (P2-DR-04). A seventh-order LC low-pass ahead of the LNA, with 0.3 dB of loss, rejects the beacon by 39 dB and the S-band by more than its parasitics allow, at a cost of 0.30 dB of noise; the system noise temperature becomes 397.9 K and the horizon margin 8.6 dB. No mixing product of the beacon and the S-band transmitter can reach the AIS or ADS-B bands below order 78, because both frequencies are multiples of 12.5 MHz. The 80 MHz OBC clock's second harmonic, 1.975 MHz from AIS 1, needs an emission limit (P2-DR-05). Commercial RF parts fly under ECSS-Q-ST-60-13C for selection, ECSS-Q-ST-30-11C for derating and ECSS-Q-ST-60-15C for radiation, and the payload's power-line protection is part of its latch-up mitigation.

---

## Problems

**4.1** An LO has phase noise of −100 dBc/Hz at 25 kHz offset. For a 25 kHz channel and the baseline noise floor of −128.9 dBm, find the strongest adjacent-channel signal that keeps reciprocal-mixing noise at or below the floor, and the reciprocal-mixing noise produced by a Class A ship at nadir (−95.9 dBm) in the adjacent channel.

**4.2** An AIS receiver uses a 10.7 MHz IF. Find the LO and image frequencies for high-side and low-side injection. If a −60 dBm signal can appear at the image and the weakest wanted signal is −110 dBm, what image rejection is needed for a 10 dB margin?

**4.3** Compare two LNAs for an ADS-B receiver at 1090 MHz with a 290 K antenna and a 2.6 MHz bandwidth: the PSA4-5043+ (interpolated: NF 0.78 dB, gain 17.8 dB, OIP3 33.4 dBm) and a hypothetical LNA-B (NF 1.5 dB, gain 15 dB, OIP3 40 dBm). Compute each one's system noise temperature, noise floor, IIP3 and SFDR. Which would you choose, and on what grounds?

**4.4** Recompute the EOSAT-1/AIS system noise temperature and horizon C/N with the 0.3 dB pre-LNA filter of WE4.2, and compare with the requirement IR-RF-01 (400 K). What is the largest filter loss that still meets it?

**4.5** Which ECSS standard governs the use of a COTS LNA, and what must a project show before flying one? Which standard governs its derating, and which its radiation hardness assurance?

**4.6** Show that every mixing product $|m f_1 + n f_2|$ of EOSAT-1's beacon and S-band frequencies lies on a 12.5 MHz grid. Find the grid points nearest AIS 1 and 1090 MHz and the lowest order that reaches each.

**4.7** A zero-IF receiver has a gain imbalance of 0.2 dB and a phase imbalance of 1° between I and Q. Compute the image rejection ratio exactly and by the small-error approximation. Why does it matter for a receiver that covers AIS 1 and AIS 2 with one LO?

**4.8** What order of Butterworth low-pass with a 230 MHz cutoff gives at least 22 dB of rejection at 437.5 MHz? What attenuation does it have at 162 MHz?

### Answers

4.1 −72.9 dBm; −151.9 dBm, 23.0 dB below the floor.
4.2 High-side: LO 172.675 MHz, image 183.375 MHz. Low-side: LO 151.275 MHz, image 140.575 MHz. Rejection 60 dB.
4.3 PSA4: 346.9 K, −109.0 dBm, IIP3 15.6 dBm, SFDR 83.1 dB. LNA-B: 409.6 K (+0.72 dB), −108.3 dBm, IIP3 25.0 dBm, SFDR 88.9 dB. For a satellite ADS-B receiver with no strong out-of-band transmitters, the PSA4's 0.72 dB noise advantage matters more; LNA-B is the better choice if the payload shares the spacecraft with a transmitter close in frequency.
4.4 397.9 K and 18.6 dB; the requirement holds up to 0.32 dB of filter loss (the 400 K limit leaves 2.1 K, and each 0.01 dB of loss at 290 K adds about 0.9 K).
4.5 ECSS-Q-ST-60-13C (selection, procurement, screening and evidence for commercial EEE parts); ECSS-Q-ST-30-11C (derating); ECSS-Q-ST-60-15C (radiation hardness assurance).
4.6 gcd(437.5, 2200) MHz = 12.5 MHz. Nearest points 162.5 MHz (0.525 MHz above AIS 1, order 78) and 1087.5 MHz (2.5 MHz below 1090 MHz, order 100).
4.7 36.8 dB exactly, 36.7 dB by 4/(ε² + φ²). With the LO between the channels, each channel is the other's image, so a strong ship on one leaks into the other at −36.8 dB.
4.8 Order 4 (22.4 dB at 437.5 MHz); 0.26 dB at 162 MHz for order 4, against 0.03 dB for order 7; WE4.2 uses seven sections to keep the in-band loss small.
