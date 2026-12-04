# Chapter 12 — Feeds: Transmission Lines, Connectors, Filters and Matching

> **Recommended background.** Chapter 8 (impedance, reflection coefficient, VSWR), Chapter 10 (the patch model) and Chapter 13 (the self-compatibility criteria the diplexer must meet). The scikit-rf documentation [SKRF] describes the S-parameter and network-cascade tools that this chapter reproduces in a few lines of NumPy; ECSS-E-ST-20-01 and its handbook [ECSS_E20_01, ECSS_HB20_01] govern multipactor; ECSS-E-ST-20 [ECSS_E20] covers the electrical interfaces of RF units and their harness.

Between the power amplifier and the antenna, and between the antenna and the low-noise amplifier, lies the feed: cables, connectors, a switch, a diplexer, perhaps a hybrid and a matching network. On a large spacecraft the feed is a subsystem with its own engineer. On a 6U it is half a metre of cable and a handful of components, and it is tempting to cover it with a round number in the link budget. That number matters more than its size suggests. Every tenth of a decibel of feed loss comes off the EIRP directly and, on the receive side, adds noise ahead of the first amplifier; every mismatch reflects power, interacts with every other mismatch and makes the loss depend on cable lengths nobody controls; and the diplexer that lets one antenna serve both directions decides whether the spacecraft's own transmitter deafens its receiver. This chapter computes loss, mismatch and phase of a feed from S-parameters, designs matching networks, sizes the diplexer from the compatibility criteria of Chapter 13, and screens the chain for multipactor and passive intermodulation, all on the EOSAT-1 S-band chain.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Compute the loss, mismatch and phase of a feed chain from S-parameters, by two cascade methods, including the statistics of interacting mismatches.
2. Design a matching network (quarter-wave transformer, L-section, inset or probe position) for an antenna and compare their bandwidths.
3. Specify diplexers, filters, switches and hybrids, deriving the transmit-to-receive rejection from a self-compatibility criterion and the filter order and insertion loss from it.
4. Screen a low-power chain for multipactor and passive intermodulation and say what the screen does and does not prove.

---

## 12.1 Lines and connectors in a small spacecraft

### 12.1.1 Coaxial cable

The S-band link of a small spacecraft runs on coaxial cable: flexible or semi-rigid, with a PTFE or low-density dielectric, outer diameters from about 1 mm to 3.6 mm. Three properties of a cable matter to the RF engineer. Its characteristic impedance, set by the ratio of the conductor diameters and the dielectric, is 50 Ω in almost all space hardware. Its attenuation, in decibels per metre, grows roughly with the square root of frequency at the low end (conductor loss) and linearly at the high end (dielectric loss); thinner cables lose more. Its phase, $\beta\ell = 2\pi\ell\sqrt{\varepsilon_r}/\lambda_0$, matters whenever two paths must be combined in phase, as in a turnstile or a phased array, and changes with temperature and flexing.

Extension E10 sets the EOSAT-1 chain at about 0.3 m of RG-405-class cable (0.086-inch outer diameter) with SMA connectors. This chapter uses an attenuation of 1.0 dB/m at 2.2 GHz and 0.1 dB per mated SMA pair `[ASSUMPTION: both of the order published for this cable class and connector series; to be replaced by the datasheet values that E10 has yet to cite]`, which together give the 0.5 dB that E4 allocates to "coax and two SMA connectors". The cable's electrical length at 2200 MHz, with a PTFE permittivity of 2.1 `[ASSUMPTION]`, is 1149°, and each millimetre of length tolerance shifts the phase by 3.8°.

### 12.1.2 Connectors

SMA is the default connector on S-band space hardware: 50 Ω, rated to well above 2.2 GHz, threaded, and qualified in many space variants. It is large on a CubeSat board, so smaller push-on families (MMCX, SMP, U.FL-class micro-coaxial) appear inside units and on antenna boards; E10 uses MMCX on the UHF dipole board. The choice weighs size and mass against mating cycles, retention under vibration, repeatability of the interface (which matters for the reflection it adds) and the materials of the contact plating, which matter for passive intermodulation (Section 12.5). Every connector interface adds a small reflection, typically a VSWR of 1.05 or less for a good SMA pair, and a small loss. Each connector also adds a place where a loose or contaminated interface can turn up as a fault at integration.

### 12.1.3 Printed lines

On the antenna and transceiver boards the RF path is microstrip. Its impedance depends on the strip width $W$, the substrate height $h$ and permittivity; the Hammerstad expression used in Chapter 10 gives, for RO4003C at $h$ = 1.524 mm, a width of 3.44 mm for 50 Ω (effective permittivity 2.78) and 0.42 mm for 128.5 Ω. A high-impedance line is narrow and sensitive to etching tolerance, which is one reason designers avoid quarter-wave transformers with very high impedance ratios.

---

## 12.2 S-parameters and cascades

### 12.2.1 S-parameters

A two-port component is described at each frequency by its scattering matrix,

$$\begin{pmatrix} b_1 \\ b_2 \end{pmatrix} = \begin{pmatrix} S_{11} & S_{12} \\ S_{21} & S_{22} \end{pmatrix}\begin{pmatrix} a_1 \\ a_2 \end{pmatrix}$$

where $a_i$ and $b_i$ are the incident and reflected wave amplitudes at port $i$, normalised to 50 Ω. $S_{11}$ and $S_{22}$ are the port reflection coefficients and $|S_{21}|^2$ the power transmission between matched terminations. A lossless component has a unitary matrix; a reciprocal one has $S_{12} = S_{21}$. Network analysers measure S-parameters directly, and suppliers publish them as Touchstone files that tools such as scikit-rf read [SKRF].

### 12.2.2 Cascading

S-parameters do not multiply when components are connected in series, because the waves at each joint travel both ways. Two standard ways round this are the wave-cascading (T) matrix,

$$\mathbf{T} = \frac{1}{S_{21}}\begin{pmatrix} -\det\mathbf{S} & S_{11} \\ -S_{22} & 1 \end{pmatrix}$$

whose product for components in series gives the T-matrix of the whole chain, and the ABCD (chain) matrix, which relates voltage and current at the input to those at the output and also multiplies. Converting the result back to S-parameters gives the chain's reflection and transmission with every internal multiple reflection included. `analysis/ch12_feed_cascade.py` implements both routes; on the EOSAT-1 chain they agree to 2 × 10⁻¹⁶, which is rounding error, and the matched-reference chain returns exactly its 1.0 dB of dissipative loss.

### 12.2.3 Delivered power and mismatch

What the link budget needs is the power that reaches the antenna as a fraction of the power the transmitter could deliver into a matched load. For a source with reflection coefficient $\Gamma_S$, a load (the antenna) with $\Gamma_L$ and a chain with S-parameters $\mathbf{S}$, the transducer gain is

$$G_T = \frac{(1 - |\Gamma_S|^2)\,|S_{21}|^2\,(1 - |\Gamma_L|^2)}{|1 - S_{22}\Gamma_L|^2\,|1 - \Gamma_S\Gamma_{in}|^2}, \qquad \Gamma_{in} = S_{11} + \frac{S_{12}S_{21}\Gamma_L}{1 - S_{22}\Gamma_L}$$

The numerator's last factor is the familiar mismatch loss of the antenna alone, $-10\log_{10}(1 - |\Gamma_L|^2)$: 0.18 dB for a VSWR of 1.5. The denominators are the interactions. Between a source of reflection $\Gamma_S$ and a load of reflection $\Gamma_L$, with the phase between them unknown, the delivered power can vary by

$$\Delta = 20\log_{10}\left(1 \pm |\Gamma_S\Gamma_L|\right)$$

about the mean, the mismatch uncertainty. For a transmitter output VSWR of 1.3 and a patch VSWR of 1.5 it is −0.23 dB to +0.22 dB. Which value applies depends on the electrical length between them, which on a spacecraft is set by cable routing and temperature, and is not controlled to a fraction of a wavelength.

---

## 12.3 Matching networks

### 12.3.1 Why match, and where

Matching transforms a load impedance to the system impedance over a band. It recovers the mismatch loss, protects the PA from reflected power, and on the receive side sets the source impedance the LNA sees, which affects its noise figure. The match belongs as close to the antenna as possible, because a mismatched line between antenna and match turns a fixed reflection into one whose phase rotates with frequency and narrows the matched band.

### 12.3.2 Quarter-wave transformer

A line a quarter of a guided wavelength long, of impedance $Z_T$, transforms a resistive load $R$ into $Z_T^2/R$. Matching $R$ to $Z_0$ therefore needs

$$Z_T = \sqrt{Z_0 R}$$

It is exact at one frequency and degrades as the line's electrical length departs from 90°. For high transformation ratios the line becomes very narrow (high impedance) and its bandwidth shrinks; multi-section and tapered transformers widen the band at the cost of length.

### 12.3.3 L-section

Two reactances, one in series and one in shunt, match any load to $Z_0$ at one frequency. For a load resistance larger than $Z_0$ the shunt element goes at the load and the series element at the $Z_0$ side; the loaded $Q$ is $\sqrt{R/Z_0 - 1}$ (Chapter 9 used the mirror case for a load below $Z_0$). At S-band the component values become small: a fraction of a picofarad or a few nanohenries, comparable to the parasitics of the components and pads themselves, so a lumped match at 2.2 GHz is usually realised with distributed elements (short lines and stubs) or as the inset or probe position of the antenna.

### 12.3.4 Feeding at the right point

The cheapest match is no network at all: feed the antenna at a point where its impedance is already 50 Ω. A patch's input resistance falls from its edge value towards the centre (Chapter 10), so an inset microstrip feed or a coaxial probe at the right distance from the edge presents 50 Ω at resonance. The bandwidth is then the patch's own, and no extra component adds loss or a failure mode.

---

## 12.4 Diplexers, filters, switches and hybrids

### 12.4.1 The diplexer

A spacecraft that transmits and receives through one antenna separates the two directions with a diplexer: two band-pass filters joined at a common port, one passing the transmit band to the antenna and blocking it from the receiver, the other passing the receive band from the antenna to the receiver and blocking the transmitter's noise in that band. Chapter 13 identified the two requirements and they are different. The receive arm must attenuate the transmit carrier enough that it does not compress the low-noise amplifier (blocking). The transmit arm must attenuate the PA's broadband output noise at the receive frequency, which no filter in the receiver can remove because it is in the receiver's own channel. A diplexer specified only by "isolation" leaves out one of the two.

### 12.4.2 Filter order and loss

A Chebyshev band-pass filter with $N$ resonators, passband ripple $L_r$ and fractional bandwidth $\Delta$ about the centre frequency $f_0$ attenuates a frequency $f$ outside its band by

$$A(f) = 10\log_{10}\left[1 + \varepsilon^2 T_N^2(\Omega)\right], \qquad \Omega = \frac{1}{\Delta}\left(\frac{f}{f_0} - \frac{f_0}{f}\right), \qquad \varepsilon^2 = 10^{L_r/10} - 1$$

with $T_N$ the Chebyshev polynomial of order $N$. Each extra resonator steepens the skirt. The price is passband insertion loss, set by the resonators' unloaded quality factor $Q_u$:

$$IL \approx 4.343\,\frac{\sum_k g_k}{\Delta\,Q_u}\ \mathrm{dB}$$

where $g_k$ are the low-pass prototype element values (1.0316, 1.1474, 1.0316 for $N$ = 3 and 0.1 dB ripple, which the script reproduces). The equation explains the central trade of diplexer design: a narrow passband needs fewer resonators for a given rejection but loses far more for a given $Q_u$, because the loss scales as $1/\Delta$.

### 12.4.3 Switches and hybrids

An RF switch (Chapter 11's choice for the two patches, finding S8-DR-14) is specified by insertion loss, isolation between its outputs, switching time, power handling, and its behaviour when unpowered. A 90° hybrid divides power equally between two outputs in quadrature and is the natural feed for a dual-fed circularly polarised patch (Chapter 10); its fourth port is terminated, and the power reflected by a mismatched patch is largely dissipated there instead of returning to the source. A Wilkinson or hybrid splitter feeding two antennas costs 3.01 dB per antenna plus its excess loss, against about 0.5 dB for a switch; Chapter 11 showed what the splitter also does to the pattern.

---

## 12.5 Multipactor and passive intermodulation at low power

### 12.5.1 Multipactor

In vacuum, an electron in an RF gap is accelerated by the field. If it crosses the gap in an odd number of half-periods and strikes the far surface with enough energy to release more than one secondary electron, the process repeats in step with the field and the electron population grows until it detunes, heats or damages the component. This is multipactor, and ECSS-E-ST-20-01 sets the design and test rules that prevent it, by equipment type and verification route; the handbook gives the background and secondary-emission data [ECSS_E20_01, ECSS_HB20_01].

The classical first-order theory for two parallel surfaces a distance $d$ apart gives the condition directly. An electron leaving one surface with negligible velocity at RF phase $\phi$, under a field $(V_0/d)\sin(\omega t + \phi)$, reaches the other surface in half a period when

$$V_0 = \frac{m\omega^2 d^2}{e\,(\pi\cos\phi + 2\sin\phi)}$$

The threshold is lowest at $\tan\phi = 2/\pi$ (32.5°), where the denominator is $\sqrt{\pi^2 + 4}$. It scales as $(fd)^2$, which is why multipactor charts are drawn against the frequency–gap product. Resonance alone is not enough: the impact energy must exceed the surface's first crossover energy, the energy above which the secondary emission yield exceeds one. From the same solution, the impact energy is $\frac{1}{2}m v^2$ with $v = 2\cos\phi\,eV_0/(m\omega d)$.

`analysis/ch12_multipactor.py` evaluates this for the two gaps of the EOSAT-1 chain that could be in vacuum, and integrates the electron's equation of motion numerically as a check: the integrated transit time is exactly one half-period at the closed-form voltage.

### 12.5.2 Passive intermodulation

Passive intermodulation (PIM) is the generation of mixing products by passive components that should be linear: metal-to-metal contacts, loose or corroded joints, ferromagnetic materials such as nickel plating, and some cable braids. Two or more carriers in such a component produce products at $mf_1 \pm nf_2$, and a product that falls in a receive band can raise its noise floor far above the thermal level. On a spacecraft with one carrier per antenna, as on EOSAT-1's S-band chain, there is nothing to intermodulate with on the transmit side; the received uplink, about −84 dBm at 5°, is some 117 dB weaker than the 33 dBm transmitted carrier and its products are negligible. The S-band chain does carry the UHF beacon's harmonics if they couple in (Chapter 11), and the harmonic screen of Chapter 13 found no product within 15 MHz of the receiver to fifth order. The practical PIM controls are therefore good practice: non-magnetic plating on connectors and contacts, torque-controlled connector mating, no loose metal-to-metal joints in the antenna's near field, and an integrated self-compatibility test (Chapter 14) that would reveal a product anyway.

---

## 12.6 EOSAT-1's feed chain

Figure 12.1 draws the chain. In the transmit direction: PA, diplexer transmit arm, SMA, 0.3 m of coax, SMA, the SPDT switch of E3, and one of the two patches; in the receive direction the same in reverse through the diplexer's receive arm to the LNA.

![Figure 12.1](figures/out/fig_s8_12_1_feed_chain.png)

**Figure 12.1** — The EOSAT-1 S-band feed chain with the E4 allocation of the 2.0 dB implementation loss (coax and connectors 0.5 dB, switch 0.5 dB, mismatch 0.3 dB, modem 0.7 dB) and the diplexer arms sized in Worked example 12.3, whose loss is not in E4.

*[Source: E3, E4, E10; `analysis/ch12_diplexer_isolation.py`; `figures/scripts/fig_s8_12_1_feed_chain.py`]*

### 12.6.1 Worked example 12.1: the implementation loss as a cascade

**Inputs.** E4: 2.0 dB implementation loss (`ttc.yaml` `implementation_loss_db`) broken down as 0.5 dB coax and two SMA connectors, 0.5 dB RF switch, 0.3 dB mismatch (VSWR 1.5 at the patch) and 0.7 dB modem implementation. Component reflections: patch VSWR 1.5 (E4); switch ports VSWR 1.2, SMA pairs VSWR 1.05, transceiver output VSWR 1.3 `[ASSUMPTION: all three, pending datasheets]`; losses as Section 12.1.1.

**Method.** Each component modelled as a lossless junction with its port reflection, a matched lossy section and a second junction, which keeps every block passive and reciprocal. Cascade by T-matrices, checked by ABCD matrices; transducer gain from Section 12.2.3; 20 000 Monte Carlo draws with the phase of every reflection uniformly distributed, standing for the uncontrolled electrical lengths between them.

**Result.** The patch's own mismatch loss is 0.18 dB; E4's 0.3 dB corresponds to a VSWR of 1.70. The dissipative loss of the chain is 1.0 dB. With all the reflections interacting, the coax-switch-patch part of the chain loses 1.31 dB on average, against the 1.3 dB that E4 allocates to it (0.5 + 0.5 + 0.3). The allocation is therefore a good mean, but the loss depends on the unknown phases: it ranges from 1.02 dB to 2.13 dB over the draws, its 95th percentile is 1.72 dB, and 44 % of draws exceed 1.3 dB. The two cascade methods agree to 2 × 10⁻¹⁶.

**Sanity check.** The mean loss sits close to the sum of the dissipative loss and the mismatch losses of the individual reflections, as it should when the phases average out; the extreme values lie within the mismatch-uncertainty bounds built from the products of the reflection magnitudes; and the minimum, 1.02 dB, cannot fall below the 1.0 dB of dissipation, which the physically consistent junction model guarantees.

**Verification.** By test: the chain's insertion loss and return loss are measured with a network analyser from the transceiver connector to each patch's connector, in the flight harness routing, before and after environmental tests. The budget then uses the measured value, and the Monte Carlo spread above becomes a statement about what to expect if the harness is re-routed.

### 12.6.2 Worked example 12.2: matching the patch

**Inputs.** The square patch of Chapter 10 (closed-form side 35.98 mm on RO4003C) and its transmission-line model; design frequency 2200 MHz; 50 Ω.

**Method.** (1) Evaluate the closed-form patch, fed at its own 50 Ω inset, at 2200 MHz. (2) Retune the side so that the transmission-line model resonates at 2200 MHz. (3) Match the retuned patch's edge impedance three ways: a quarter-wave microstrip transformer, an L-section and a probe inset. (4) Return loss against frequency; −10 dB and 2:1 VSWR bandwidths; the transformer's input recomputed by an ABCD matrix as a second route. In `analysis/ch12_matching.py`.

**Result.** Built from the closed form, the patch resonates at 2222.6 MHz in the line model and its return loss at 2200 MHz is only 4.9 dB, a mismatch loss of 1.72 dB: the 1 % disagreement between the two design methods in Chapter 10 is as large as the patch's whole bandwidth. Lengthening the side by 0.37 mm to 36.35 mm brings the resonance to 2200.0 MHz, with an edge resistance of 330 Ω. The quarter-wave transformer needs $Z_T$ = 128.5 Ω, a line 0.42 mm wide and 21.7 mm long ($\varepsilon_{eff}$ = 2.47). The L-section needs a shunt capacitor of 0.52 pF at the patch and a series inductor of 8.56 nH, with a loaded $Q$ of 2.37. The probe inset is 13.4 mm. All three give more than 50 dB of return loss at 2200 MHz and almost the same bandwidth: 20.6, 20.8 and 21.4 MHz at −10 dB, and 22.2, 22.0 and 22.6 MHz at a 2:1 VSWR (Figure 12.2). The transformer computed by the line equation and by its ABCD matrix agrees to 7 × 10⁻¹⁵ dB.

![Figure 12.2](figures/out/fig_s8_12_2_matching.png)

**Figure 12.2** — Reflection of the retuned EOSAT-1 patch fed at its edge, unmatched and with three matches: a 128.5 Ω quarter-wave transformer, a lumped L-section and a probe 13.4 mm in from the edge. The bandwidth is the patch's own in every case; neither band edge reaches the 2025 MHz uplink.

*[Source: `analysis/ch12_matching.py`, `figures/scripts/fig_s8_12_2_matching.py`]*

**Sanity check.** The matched bandwidth of a single resonant antenna cannot exceed what its own $Q$ allows, about 22 MHz here (Chapter 10), and all three matches reach it; the matching network adds no bandwidth, and the probe, having no extra element, loses least. The L-section's 0.52 pF is smaller than the pad capacitance of a typical surface-mount part, which confirms that a lumped match is impractical here.

**Verification.** The trim is a test result. The patch is etched slightly long, its return loss measured, and the length or the probe position adjusted; the closed form and the line model only fix the starting point. The measured return loss of each feed port, and of the hybrid input, is the verification of record.

The choice for EOSAT-1 is the probe at the 50 Ω point, which is what E1's dual feed implies, with the side set from a measured engineering model. The finding of Chapter 10 that one thin patch cannot serve 2025 MHz as well as 2200 MHz (S8-DR-10) is visible in Figure 12.2: no single-resonance match changes it.

### 12.6.3 Worked example 12.3: diplexer rejection, order and loss

**Inputs.** PA output 2.0 W, 33 dBm (`ttc.yaml` `pa_ref_power_w`); blocking criterion at the LNA input −60 dBm and transmitter output noise density −118 dBm/Hz, both from Chapter 13 with its stated assumptions; receiver criterion −144.5 dBm in the 4 kHz telecommand channel (Chapter 13, the corrected E11 value); passbands either fixed channels 10 MHz wide at 2025 and 2200 MHz or the full bands 2025–2110 MHz and 2200–2290 MHz (`ttc_basic` validators and CCSDS401); Chebyshev response with 0.1 dB ripple; resonator $Q_u$ of 500 (ceramic coaxial) or 2000 (air cavity or combline) `[ASSUMPTION: representative of each technology]`.

**Method.** Rejection requirements from the level chain; smallest $N$ meeting each at the nearest frequency of the other band (2200 MHz for the receive arm; the receive band's upper edge for the transmit arm); insertion loss from Section 12.4.2; the receive front-end loss ahead of the LNA as the diplexer's receive arm plus the 1.0 dB of the feed chain, and the sensitivity at the antenna port that follows from E5's −124.9 dBm, which assumed 0.5 dB.

**Result.** The receive arm must reject the transmit carrier by 33 − (−60) = 93 dB. The transmitter's noise in the 4 kHz channel is −82.0 dBm, so the transmit arm must reject it by 62.5 dB at the receive frequency. Table 12.1 gives the filters.

**Table 12.1** — EOSAT-1 diplexer arms (Chebyshev, 0.1 dB ripple) meeting the Chapter 13 requirements.

| Design | Receive arm order | Transmit arm order | Receive arm loss, $Q_u$ 500 / 2000 | Transmit arm loss, $Q_u$ 500 / 2000 |
|---|---|---|---|---|
| Fixed channels, 10 MHz passbands | 4 | 3 | 8.80 / 2.20 dB | 6.14 / 1.53 dB |
| Full bands, 85 and 90 MHz passbands | 8 | 6 | 2.73 / 0.68 dB | 1.93 / 0.48 dB |

*[Source: `analysis/ch12_diplexer_isolation.py`]*

The narrow fixed-channel design needs only four and three resonators, but at $Q_u$ = 500 its passband loss would be 8.8 dB and 6.1 dB, which no link should pay. The full-band design needs eight and six resonators, and loses 0.68 dB and 0.48 dB with air-cavity resonators, or 2.73 dB and 1.93 dB with ceramic ones. With the full-band cavity diplexer, the loss ahead of the LNA is 1.68 dB against E5's 0.5 dB, and the receiver's sensitivity at the antenna port is −123.7 dBm against −124.9 dBm; with ceramic resonators it is 3.73 dB and −121.7 dBm. On the transmit side, the 0.48–1.93 dB of the transmit arm is not in E4's 2.0 dB at all. Figure 12.3 shows the full-band responses against the two requirements.

![Figure 12.3](figures/out/fig_s8_12_3_diplexer.png)

**Figure 12.3** — Lossless responses of the full-band diplexer arms (receive arm $N$ = 8, 2025–2110 MHz; transmit arm $N$ = 6, 2200–2290 MHz), with the Chapter 13 requirements of 93 dB receive-arm rejection across the transmit band and 62.5 dB transmit-arm rejection across the receive band.

*[Source: `analysis/ch12_diplexer_isolation.py`, `figures/scripts/fig_s8_12_3_diplexer.py`]*

**Sanity check.** The fixed-channel and full-band designs bracket the trade of Section 12.4.2: the full-band filter needs twice the resonators but, with a passband about eight times wider, loses about a third as much. The prototype element values reproduce the tabulated 0.1 dB Chebyshev set. With the receive arm at the noise criterion and a 4 kHz channel, a 1 dB change in the assumed transmitter noise density or chain gain moves the transmit-arm requirement by 1 dB, so the order is insensitive to small errors and sensitive only to the assumptions Chapter 13 flags. A front-end loss of 1.68 dB still leaves the uplink with about 38 dB of margin at 5° (NUMBERS N3).

**Verification.** By test of the diplexer unit (transmission, rejection and return loss of each arm with a network analyser, over temperature), and by the integrated self-compatibility test with the transmitter on and the receiver's sensitivity measured (Chapters 13 and 14).

### 12.6.4 Worked example 12.4: multipactor screening at 2 W

**Inputs.** 2.0 W at 2200 MHz in a 50 Ω line; standing wave from the patch's VSWR of 1.5 (E4); two candidate vacuum gaps: an air-spaced 50 Ω coaxial section with an SMA-size 1.27 mm inner conductor (outer diameter for 50 Ω, 2.92 mm; gap 0.83 mm), and the fringing gap at the patch's radiating edge, taken as the substrate height 1.524 mm, where each of the two feeds delivers 1 W into a 330 Ω edge resistance.

**Method.** First-order threshold and impact energy of Section 12.5.1; peak RF voltage $\sqrt{2PZ}$, times $(1 + |\Gamma|)$ for the standing wave; margin $20\log_{10}(V_{th}/V_{peak})$; numerical integration of the electron trajectory as a check.

**Result.** For the coaxial gap ($fd$ = 1.82 GHz·mm) the lowest first-order threshold is 199 V at 32.5° (236 V at 0°), with an impact energy of 76 eV. The line's peak voltage is 14.1 V matched and 17.0 V at the standing-wave maximum, so the margin is 21.4 dB; the chain would have to carry about 275 W before this gap reached threshold. For the patch edge ($fd$ = 3.35 GHz·mm) the threshold is 678 V against 25.7 V, a margin of 28.4 dB. The integrated trajectory crosses each gap in exactly one half-period at the closed-form voltage.

**Sanity check.** The threshold scales as $(fd)^2$, and the ratio of the two thresholds, 3.40, equals the square of the ratio of the gaps, $(1.524/0.826)^2$ = 3.40. A 2 W, 2.2 GHz chain is in the regime where multipactor is a screening exercise; the margins are of the order of 20–30 dB.

**Verification.** By analysis, documented as ECSS-E-ST-20-01 requires; the standard sets the margin required for each equipment type and verification route [ECSS_E20_01], and the margins here are large against such requirements. Two cautions keep the analysis honest. Small gaps lower the threshold as the square of the gap: a 0.3 mm vacuum gap at a connector interface would have a first-order threshold of only 26 V, a margin of 3.8 dB (Problem 12.6), saved only because its impact energy, about 10 eV, is low. And dielectric-filled connectors are free of multipactor only where the dielectric fills the gap, so the screen must list every vacuum gap in the actual parts, including the venting gaps of connectors and the inside of the switch.

### 12.6.5 Design-review findings

**S8-DR-17 — the implementation-loss breakdown omits the diplexer and treats mismatch as a mean.** E4's 2.0 dB contains no diplexer, whose transmit arm adds 0.48 dB (air cavity) to 1.93 dB (ceramic) to the downlink, and its 0.3 dB mismatch allocation matches the mean of the interacting reflections but is exceeded in 44 % of phase combinations, by up to 0.83 dB. With the cavity diplexer and the 95th-percentile mismatch, the downlink loses about 0.9 dB against the budget; HIGH at Troll at 5° falls from 26.0 dB to about 25 dB and still closes. Options: (a) add a diplexer line to E4 and raise `implementation_loss_db` to reflect the measured chain loss once the units are bought (recommended); (b) keep 2.0 dB and record the shortfall against the margin; (c) specify a transmitter with an isolator at its output, which reduces the source reflection and the mismatch spread.

**S8-DR-18 — E5's 0.5 dB front-end loss is too small for the chain as built.** The receive path ahead of the LNA contains the patch switch, the cable, two connectors and the diplexer's receive arm: 1.68 dB with an air-cavity diplexer and 3.73 dB with a ceramic one. The receiver sensitivity at the antenna port is therefore −123.7 dBm or −121.7 dBm against E5's −124.9 dBm. The uplink margin absorbs it. Options: (a) restate E5's sensitivity at the antenna port with the measured front-end loss and keep −124.9 dBm as the sensitivity at the receiver connector (recommended); (b) move the LNA ahead of the switch and diplexer, which is not possible with a shared transmit path without a second diplexer; (c) use the manual's conservative 800 K in all uplink budgets, which already carries about 0.9 dB more noise than E5's chain.

**S8-DR-19 — the patch trim must come from measurement.** The closed-form patch is off resonance by 22.6 MHz in the transmission-line model, its whole bandwidth, and loses 1.72 dB at 2200 MHz if built as calculated. Options: (a) etch long, measure and trim on an engineering model, then fix the flight dimensions (recommended); (b) design with a full-wave solver before the first etch, then trim; (c) widen the bandwidth with a thicker or stacked patch (S8-DR-10), which also reduces the sensitivity to the error.

### 12.6.6 How the feed is verified

Component S-parameters (cable, connectors, switch, diplexer, hybrid) are verified by test with a calibrated network analyser at unit level, using a calibration whose reference planes are at the component's connectors. The assembled chain's insertion and return loss are verified by test in the flight routing, for each switch position, before and after the vibration and thermal tests, because connector torque and cable flexing change them. Rejection of the diplexer arms is a unit test with a dynamic range above 93 dB, which needs care in the test set-up (Chapter 14). Multipactor is verified by analysis, with a test only if the margin falls below the standard's requirement. PIM is covered by materials control (inspection of platings), torque control during integration and the system self-compatibility test.

---

## Summary

A feed is described by S-parameters and cascaded by T or ABCD matrices; delivered power then follows from the transducer gain, which separates dissipation, mismatch and the interaction between mismatches. On EOSAT-1 the chain's 1.0 dB of dissipation and a patch VSWR of 1.5 give 1.31 dB on average, matching E4's allocation, but the uncontrolled phases spread it from 1.02 dB to 2.13 dB. Matching recovers mismatch but cannot add bandwidth: the quarter-wave transformer, the L-section and the probe inset all give the retuned patch about 22 MHz at 2:1 VSWR, and the probe costs nothing, while the closed-form patch, built as calculated, would sit 22.6 MHz off resonance. The diplexer must reject the transmit carrier by 93 dB in its receive arm and the transmitter's noise by 62.5 dB in its transmit arm; full-band eight- and six-resonator cavity filters do it with 0.68 dB and 0.48 dB of loss, and narrow-band filters would lose several decibels. At 2 W and 2.2 GHz multipactor margins are 21–28 dB for the gaps examined, but small vacuum gaps must be listed and screened. The findings ask the project to put the diplexer in the implementation loss, restate the receiver sensitivity at the antenna port, and set the patch trim from measurement.

---

## Problems

**12.1** Three identical sections, each with 0.3 dB of dissipative loss and a VSWR of 1.2 at both ports, are cascaded between matched terminations with uncontrolled electrical lengths. Find the range and mean of the total loss, and compare with the sum of the dissipative losses.

**12.2** Design a quarter-wave microstrip transformer on RO4003C ($h$ = 1.524 mm) that matches a 100 Ω load to 50 Ω at 2200 MHz: give its impedance, width and length.

**12.3** The EOSAT-1 receive arm must reject the 2200 MHz carrier by 80 dB with a passband of 2025–2110 MHz. Find the order of a 0.1 dB Chebyshev filter that does it and its passband loss with resonators of $Q_u$ = 2000. Compare with the 93 dB design of Worked example 12.3.

**12.4** A splitter with 0.3 dB of excess loss feeds EOSAT-1's two patches instead of a switch with 0.5 dB of insertion loss. How much EIRP does the spacecraft lose towards a station that only one patch sees?

**12.5** A turnstile's two feed cables are cut to the same length within ±1 mm at 2200 MHz in PTFE cable ($\varepsilon_r$ = 2.1). What phase error can this produce, and what axial-ratio penalty does it imply qualitatively?

**12.6** A connector interface contains a 0.3 mm vacuum gap. Find its first-order multipactor threshold at 2200 MHz and the impact energy at threshold, and the margin against the EOSAT-1 chain's 17.0 V peak. Is multipactor likely? What would you check?

**12.7** Choose connectors for (a) the S-band transceiver output, (b) the patch feed behind the face panel and (c) the UHF dipole board, stating the criteria you used.

### Answers

12.1 0.91 dB to 1.03 dB, mean 0.97 dB; the dissipative sum is 0.90 dB, so the reflections add about 0.07 dB on average and up to 0.13 dB.

12.2 $Z_T$ = 70.7 Ω, width 1.86 mm, length 20.9 mm.

12.3 $N$ = 7, about 0.58 dB of passband loss; one resonator fewer and 0.10 dB less loss than the 93 dB, $N$ = 8 design.

12.4 3.01 + 0.3 − 0.5 = 2.81 dB.

12.5 3.8° per millimetre, so up to 7.7° between two cables at opposite tolerance limits; a quadrature error of that size raises the axial ratio by a fraction of a decibel, small against the turnstile's pattern effects but worth controlling by phase-matched cable pairs.

12.6 26.3 V threshold, 10 eV impact energy, margin 3.8 dB against 17.0 V. The resonance condition is met at modest power, but 10 eV is likely below the first crossover energy of common surfaces, so sustained multipactor is unlikely; check the secondary-emission data for the actual plating in ECSS_HB20_01, whether the gap really is in vacuum, and higher-order modes.

12.7 For example: (a) SMA, for power handling, repeatability and space heritage; (b) SMA or a qualified SMP-class connector if space behind the panel is short, with torque or retention control; (c) MMCX on the board (E10) for size, with strain relief and a retention check after vibration. Criteria: frequency range, size and mass, mating cycles, retention under vibration, non-magnetic plating (PIM) and qualification status.

*[Source: `analysis/ch12_problems.py`, `analysis/ch12_feed_cascade.py`, `analysis/ch12_matching.py`, `analysis/ch12_diplexer_isolation.py`, `analysis/ch12_multipactor.py`]*

## References

- [ECSS_E20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022.
- [ECSS_E20_01] ECSS, *Space engineering — Multipactor design and test*, ECSS-E-ST-20-01C, 15 June 2020.
- [SKRF] scikit-rf developers, *scikit-rf documentation* (BSD-licensed Python RF/microwave package: Touchstone, network cascades, VNA calibration).
