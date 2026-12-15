# Chapter 13 — EMC, RFI and Self-Compatibility

> **Recommended background.** ECSS-E-ST-20-07C Rev.2, *Electromagnetic compatibility* [ECSS_E20_07], and its handbook ECSS-E-HB-20-07A [ECSS_HB20_07]; MIL-STD-461G [MIL461G] for the test methods small-spacecraft EMC plans borrow; GSFC-STD-7000B (GEVS) [GEVS] §2.5 for EMC within an environmental test programme. This chapter uses the receiver specification of Chapter 6, the power amplifier of Chapter 7 and the feed chain of Chapter 12.

A radio that meets every line of its data sheet on the bench can still fail on the spacecraft, because on the spacecraft it shares a power bus, a structure, a harness and a few hundred cubic centimetres of air with a computer clocked at tens of megahertz, a dozen switching converters, a second transmitter and a GPS receiver listening for signals weaker than its own noise. Electromagnetic compatibility (EMC) is the discipline that makes these neighbours tolerate each other. For the radio engineer it has two faces. The radio is a victim: its receiver must not be desensitised by noise from the rest of the spacecraft. The radio is also an emitter: its transmitter is by far the strongest source of radio-frequency energy on board, and its harmonics, spurious outputs and supply-current ripple must not upset anything else. This chapter treats both, sets a quantitative self-compatibility criterion for EOSAT-1, screens every on-board frequency against every receiver, and closes with the compatibility analysis a design review would expect to see.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Write an EMC control plan for a small spacecraft based on ECSS-E-ST-20-07 and the MIL-STD-461 test methods, and say which tests a CubeSat programme keeps, tailors or replaces by analysis.
2. Quantify receiver desensitisation from in-band interference and set a self-compatibility criterion from the receiver's noise floor.
3. Screen harmonic and intermodulation products of on-board emitters against receivers, to a stated order, and judge which products need a level estimate.
4. Identify external interference risks (terrestrial emitters, other satellites) and their mitigation in the frequency plan and the receiver.

---

## 13.1 EMC as an interface requirement

### 13.1.1 What compatibility means on a spacecraft

ECSS defines electromagnetic compatibility as the ability of equipment to work in its electromagnetic environment without introducing intolerable disturbance to anything else in that environment [ECSS_E20_07]. The definition has two halves, and a spacecraft's EMC programme is organised around them: control what each unit emits, and make each unit tolerant of what it receives. Neither half can be closed inside one unit. The radio supplier can promise a conducted-emission level on the power input and a radiated-emission level at one metre, but whether that level disturbs the GPS receiver depends on where the GPS antenna is, how the harness is routed and what the structure does to the fields. EMC is therefore an interface requirement between units, owned at system level, and the systems engineer who leaves it to the suppliers discovers the gaps at integration, when the fixes are filters and shields bolted on after the mass budget has closed.

*[Source: ECSS-E-ST-20-07C Rev.2, scope and terms; ECSS-E-HB-20-07A, introduction]*

### 13.1.2 The control plan

The project document that organises the work is the EMC control plan. For a small spacecraft it can be short, but it should contain at least these items:

1. the electromagnetic environment: on-board emitters (frequencies, powers, waveforms), on-board receivers (frequencies, bandwidths, sensitivities), launch-vehicle and launch-site RF environment;
2. the design rules: grounding philosophy, bonding, harness classes and separation, shielding of units and cables, filtering of power inputs;
3. the emission and susceptibility requirements per unit, with the standard each one is tailored from;
4. the system-level self-compatibility criterion and the analysis that shows it is met;
5. the verification plan: which requirements are tested, at which level, and which are closed by analysis.

The plan is written in Phase B, when the frequency plan and the unit list exist, and is updated as units are bought. ECSS-E-ST-20-07 asks for an EMC control plan and gives its content as a document requirements definition; the handbook explains each requirement and the reasoning behind its limits [ECSS_E20_07, ECSS_HB20_07]. A CubeSat team that buys most of its units off the shelf will not be able to impose unit-level tests on its suppliers, so its control plan leans on a system-level analysis that uses the suppliers' published data, and a spacecraft-level test of the integrated vehicle in its flight configuration.

### 13.1.3 Margins

The EMC literature uses the idea of a safety margin between the level of a disturbance at a victim and the level at which the victim starts to misbehave. ECSS calls the ratio between the susceptibility threshold and the actual interference the electromagnetic interference safety margin (EMISM) and requires the project to specify and demonstrate it for critical circuits [ECSS_E20_07]. For a radio receiver the susceptibility threshold has a natural definition: the interference level at which the receiver's sensitivity, the requirement written in Chapter 1 and specified in Chapter 6, is degraded by a stated amount. Section 13.3 turns that into a number for EOSAT-1.

---

## 13.2 Emission and susceptibility: conducted and radiated

### 13.2.1 The four test families

Every EMC requirement belongs to one of four families, named by the path (conducted along wires, or radiated through space) and the direction (the unit as emitter, or as victim). MIL-STD-461G labels its test methods with two letters and a number on this pattern, and its labels have become the common vocabulary even in ECSS projects [MIL461G]:

- **CE, conducted emission**: noise current or voltage that a unit puts onto its power and signal leads. CE102 covers the power leads from 10 kHz to 10 MHz.
- **CS, conducted susceptibility**: the unit's tolerance of noise injected on its leads. CS101 (power-line ripple at audio frequencies), CS114 (bulk cable injection) and CS116 (damped sinusoidal transients) are the common ones.
- **RE, radiated emission**: electric and magnetic fields the unit and its cables radiate. RE102 covers the electric field from 10 kHz to 18 GHz, measured with antennas at 1 m.
- **RS, radiated susceptibility**: the unit's tolerance of an applied field. RS103 applies an electric field from 2 MHz to 18 GHz.

ECSS-E-ST-20-07 defines the same families with its own test methods and limits, and adds system-level requirements that MIL-STD-461 does not have because MIL-STD-461 is a unit standard: intra-system compatibility, the spacecraft's compatibility with the launcher, and the margins of Section 13.1.3 [ECSS_E20_07]. GEVS describes how EMC fits into a NASA environmental test programme and which MIL-STD-461 methods it calls for at component and system level [GEVS].

*[Source: MIL-STD-461G, test method index; ECSS-E-ST-20-07C Rev.2, clause structure]*

### 13.2.2 What a small spacecraft keeps

The full set of MIL-STD-461 tests on every unit would cost more than many CubeSat programmes. Figure 13.1 shows the tailored matrix this book adopts for EOSAT-1, and the reasoning behind each column.

![Figure 13.1](figures/out/fig_s8_13_1_emc_matrix.png)

**Figure 13.1** — Emission and susceptibility verification matrix for the EOSAT-1 RF units and the integrated spacecraft. Radiated-emission tests are tailored (T*) so that their limits protect the two on-board receivers that matter: the 2025 MHz telecommand receiver and the GPS L1 receiver.

*[Source: matrix constructed for this book from the test families of MIL-STD-461G and ECSS-E-ST-20-07C Rev.2; script `figures/scripts/fig_s8_13_1_emc_matrix.py`]*

Conducted emission and susceptibility on the power inputs are kept as unit tests for every powered unit. They are cheap (a line impedance stabilisation network, a current probe and a spectrum analyser), they can be run on the engineering model, and they protect the shared 28.8 V bus that every unit depends on. Radiated emission is kept as a unit test only in a tailored form: the limit is relaxed across most of the spectrum, where nothing on EOSAT-1 listens, and tightened in narrow windows around the receiver bands. Radiated susceptibility of the RF units is closed largely by analysis, because the strongest field any EOSAT-1 unit will see is the spacecraft's own S-band transmitter, whose field near the patches can be computed (Section 13.7). The system column is the integrated self-compatibility test of Chapter 14: every unit on, every transmitter keyed in turn, every receiver monitored for degradation.

The same reduced set appears in NASA Goddard's handbook for CubeSat mission success, which asks for a look at each flight receive antenna port with a spectrum analyser while the spacecraft steps through its modes, and for full-power transmission from each antenna on the integrated spacecraft [GSFC_8007]. Two flight programmes show what the system test is there to find. On the SUNSAT microsatellite, harmonics of a switching regulator drifted through the VHF receiver's band and cost up to 18 to 19 dB of sensitivity until the regulators were filtered and boxed [SUNSAT_RFI]. On the RAX CubeSat the integrated spacecraft could not obtain a GPS fix because of emissions from its own electronics near the antenna, which was cured with distance, absorber and a change of board order [RAX_GPS]. Neither problem was visible in a unit test.

### 13.2.3 Tailoring a radiated-emission limit to protect a receiver

A tailored RE102 limit starts from the receiver it protects. Suppose the S-band telecommand receiver must see no more than $I_{max}$ in its channel. The power an antenna of gain $G$ delivers from a plane wave of field strength $E$ is

$$P = \frac{E^2}{Z_0} A_e = \frac{E^2}{Z_0}\frac{G \lambda^2}{4\pi}$$

with $Z_0 = 376.7\ \Omega$ the impedance of free space and $A_e$ the effective aperture. Inverting this for the field that produces $I_{max}$ at the receiver gives the field limit at the antenna; the limit at the 1 m measurement distance of the unit test then follows from the separation between the unit and the antenna, and from whatever shielding the structure provides. Problem 13.4 carries this through for EOSAT-1: a field of −4.1 dBµV/m at the patch, in the channel, is enough to reach the criterion of Section 13.3. That is a very small field, and it shows why radiated-emission limits are tightened in the receiver band and nowhere else: a limit that low across the whole spectrum could not be met by any digital unit.

### 13.2.4 Conducted paths the radio engineer cares about

Three conducted paths link the radio to the rest of EOSAT-1 (Chapter 1, Figure 1.1). The `ttc_rx` line feeds the always-on receiver and the UHF beacon; the switched `ttc_tx` line feeds the S-band transmitter and power amplifier; and the data interface to the on-board computer carries frames and commands. The `ttc_tx` line is the one that matters for emission: it carries 0.382 A at 11 W from the 28.8 V bus while the PA is on (Section 13.7.4), switches on and off with every pass, and feeds a converter inside the transceiver whose ripple current is the strongest conducted emission the radio makes. The `ttc_rx` line matters for susceptibility: anything on it reaches the receiver's local oscillator and its low-noise amplifier bias, so ripple on that line appears as sidebands on every received signal.

---

## 13.3 Receiver desensitisation and the self-compatibility margin

### 13.3.1 Desensitisation

A receiver's sensitivity is set by its noise floor. Interference that falls inside the receiver's channel bandwidth and looks like noise (broadband emission, or a modulated signal wider than the channel) adds to that floor. If $N$ is the receiver noise power in the channel and $I$ the interference power in the same bandwidth, the effective noise becomes $N + I$, and the sensitivity worsens by the desensitisation

$$D = 10 \log_{10}\left(1 + \frac{I}{N}\right)\ \mathrm{dB}$$

The limiting cases check the formula: with no interference $D \to 0$; with interference equal to the noise floor, $D = 3.01$ dB, the familiar doubling of noise power. The inverse gives the interference-to-noise ratio that produces a chosen desense,

$$\frac{I}{N} = 10 \log_{10}\left(10^{D/10} - 1\right)\ \mathrm{dB}$$

which is what a self-compatibility requirement needs: decide how much sensitivity loss is tolerable, and the interference limit follows. Figure 13.2 plots $D$ against $I/N$.

![Figure 13.2](figures/out/fig_s8_13_2_desense.png)

**Figure 13.2** — Desensitisation of a receiver by in-band, noise-like interference, as a function of the interference-to-noise ratio. The EOSAT-1 criterion (Section 13.3.3) allows 0.41 dB.

*[Source: computed, `analysis/ch13_desense.py`; figure `figures/scripts/fig_s8_13_2_desense.py`]*

**Table 13.1** — Interference-to-noise ratio for a given desensitisation.

| Desense $D$ (dB) | 0.1 | 0.41 | 0.5 | 0.97 | 1.0 | 3.0 |
|---|---|---|---|---|---|---|
| $I/N$ (dB) | −16.3 | −10.0 | −9.1 | −6.0 | −5.9 | 0.0 |

*[Source: `analysis/ch13_desense.py`]*

Narrowband interference behaves differently. A continuous-wave spur inside the channel of a coherent BPSK demodulator does not add to the noise in the same way: depending on its offset from the carrier it can pull the carrier loop, bias the bit decisions or, if it falls on the carrier itself, be acquired in place of the wanted signal. The desense formula is still the right planning tool, because a requirement that keeps a CW spur 10 dB below the noise floor also keeps it far below the level at which a loop can lock to it, but the test of Chapter 14 looks for loop effects as well as sensitivity loss.

### 13.3.2 The noise floor of the EOSAT-1 receiver

Chapter 6 specified the EOSAT-1 S-band receiver `[EXTENSION]` E5: antenna temperature 290 K, 0.5 dB of front-end loss ahead of a receiver with a 3.5 dB noise figure. The receiver's own noise temperature is $T_{rx} = T_0(F - 1) = 290 \times (10^{0.35} - 1) = 359.2$ K. Referred to the receiver input, the system temperature is

$$T_{sys} = \frac{T_{ant}}{L} + T_0\left(1 - \frac{1}{L}\right) + T_{rx}$$

with $L = 10^{0.05}$ the linear loss, which gives 649.2 K, the 649 K of E5. The noise density is $kT_{sys}$, or −170.5 dBm/Hz, and the noise power in the 4 kHz telecommand channel (BPSK at 4 kBd, noise bandwidth taken equal to the symbol rate) is

$$N = -170.5 + 10\log_{10}(4000) = -134.5\ \mathrm{dBm}$$

Adding the required 9.6 dB of $E_b/N_0$ gives the sensitivity of −124.9 dBm at 4 kbit/s that E5 states, so the two routes agree. The noise floor is the reference level for everything that follows.

*[Source: `analysis/ch13_desense.py`; E5 in EOSAT1_EXTENSIONS.md]*

Chapter 12 found that the receive path ahead of the LNA loses 1.68 dB with an air-cavity diplexer, not E5's 0.5 dB (S8-DR-18). A larger front-end loss raises the noise temperature referred to the antenna port and lowers the sensitivity there, but the criterion below is defined at the receiver input relative to the receiver's own noise floor, so its value in dBm at that plane is unchanged; referred to the antenna port it moves with the loss.

### 13.3.3 Choosing the criterion

How much desensitisation is acceptable? Two arguments pull in opposite directions. A link with 39.7 dB of uplink margin at the 5° mask (Chapter 3, NUMBERS N3, and finding S8-DR-05 on how that figure is stated) could tolerate an enormous loss of sensitivity and still close: keeping 3 dB of margin would allow $I/N$ up to 36.7 dB, an interference level of −97.8 dBm in the channel. But the receiver is specified by its sensitivity, and the sensitivity is a verified requirement (Chapter 14), while the 39.7 dB rests on a ground EIRP of 53 dBW that the spacecraft does not control, on stations that may change over a mission, and on an uplink figure that is itself an open question to the author (Chapter 3). An EMC criterion that consumes link margin turns a property of the spacecraft into a property of the ground segment. The usual practice, and the one adopted here, protects the specified sensitivity and leaves the margin to the link budget.

The criterion E11 proposed in the volume's extensions is in-band interference at least 10 dB below the receiver noise floor. From Table 13.1 that costs 0.41 dB of sensitivity, which is small against the 0.5 dB to 1 dB tolerances of the other terms in the uplink budget. With the noise floor of Section 13.3.2 the criterion is

$$I_{max} = -134.5 - 10 = -144.5\ \mathrm{dBm\ in\ 4\ kHz}$$

**Design-review finding S8-DR-20 (register in Appendix F).** Extension E11 states the criterion in words as "−10 dB relative to the receiver noise floor" and in numbers as "≤ −135 dBm in the 4 kHz TC bandwidth". The two disagree: −135 dBm is the noise floor itself (−134.5 dBm), and interference at that level gives $I/N = -0.5$ dB and a desense of 2.7 dB, not 0.4 dB. The words are the intended criterion and the number is a slip. This chapter uses −144.5 dBm. Options: (a) correct E11 to −144.5 dBm and keep 0.4 dB of desense, the recommendation; (b) keep −135 dBm and accept 2.7 dB of sensitivity loss, which the link margin would absorb but which makes the receiver fail its own sensitivity requirement in the presence of interference that meets the EMC limit. The analysis is in `analysis/ch13_desense.py`.

### 13.3.4 The transmitter as the receiver's worst neighbour

The strongest interferer of the S-band receiver is the spacecraft's own S-band transmitter, 175 MHz away. Its effect divides into three mechanisms, and each is controlled by a different part of the design.

- **Blocking.** The 2 W carrier at 2200 MHz reaches the receiver input through the diplexer's finite receive-arm rejection. It falls outside the receiver channel, but if it is strong enough it compresses the low-noise amplifier and desensitises the receiver to every wanted signal. Chapter 12 (Worked example 12.3) sized the diplexer rejection at 2200 MHz for this case.
- **Transmitter noise in the receive band.** Along with the modulated carrier, the PA amplifies the thermal noise of every stage ahead of it, across its whole bandwidth. Unless a filter after the PA removes it, that broadband noise sits at 2025 MHz exactly where the receiver listens, and no receiver filter can separate it from the wanted signal. Only the transmit arm of the diplexer can.
- **Spurious outputs.** Mixing products and synthesiser spurs of the transmitter that land in the receive band. These are specified by the radio supplier and are covered by the screen of Section 13.4.

The second mechanism is easy to forget and sets a hard number. With an assumed transmit-chain gain of 50 dB from modulator to PA output and a cascade noise figure of 6 dB `[ASSUMPTION: chain gain 50 dB, NF 6 dB; to be replaced by the supplier's measured output noise density]`, the PA output noise density is

$$N_{tx} = kT_0 + NF + G = -174.0 + 6 + 50 = -118.0\ \mathrm{dBm/Hz}$$

or −82.0 dBm in the 4 kHz channel. Meeting the −144.5 dBm criterion then needs 62.5 dB of rejection at 2025 MHz between the PA output and the receiver input, provided by the transmit-arm filter of the diplexer. That is a separate requirement from the blocking requirement at 2200 MHz, and a diplexer specification that states only one of the two is incomplete. Chapter 12 (Worked example 12.3) designs both arms to these figures: 93 dB of receive-arm rejection at 2200 MHz against the −60 dBm blocking criterion, and 62.5 dB of transmit-arm rejection at 2025 MHz, met by eight- and six-resonator Chebyshev filters across the full bands.

*[Source: `analysis/ch13_desense.py`]*

---

## 13.4 Harmonics, intermodulation and frequency planning

### 13.4.1 Which products exist

Any non-linear element (a PA, a mixer, a saturated LNA, a corroded connector) driven by two signals at $f_1$ and $f_2$ produces outputs at

$$f_{m,n} = m f_1 + n f_2,\quad m, n \in \mathbb{Z},$$

with order $|m| + |n|$. Harmonics are the special cases with one coefficient zero. The level of a product falls with its order, roughly in proportion to the order for a weakly non-linear device (a third-order product rises 3 dB for every 1 dB of drive, a fifth-order one 5 dB), so a screen to a finite order catches the products that can matter. The number of distinct positive-frequency products of order up to $N$ from two incommensurate tones is $N^2 + N$: 12 to third order, 30 to fifth, 56 to seventh and 90 to ninth. The screen of Section 13.7.2 counts them by enumeration and reproduces the closed form exactly, which checks the enumeration.

With more than two emitters, the products include every combination $\sum_i k_i f_i$, and the count grows quickly. A screening tool enumerates them all to a chosen order and lists only those that fall inside a victim window, with a level estimate for each hit. The proposed C2O tool `spurscan` (TOOLS.md §2.3) does exactly that; it does not yet exist, so the screen in this chapter is computed by the volume's own script.

### 13.4.2 Where products come from on a small spacecraft

The emitters worth screening on EOSAT-1 are of four kinds:

1. the transmitters: S-band at 2200.0 MHz and the UHF beacon at 437.5 MHz (`ttc.yaml`);
2. digital clocks: the on-board computer runs at 80 MHz (series baseline; S6, *On-board Computers and FPGAs*, E1), and its square-wave clock has harmonics at every multiple of 80 MHz with levels falling about 20 dB per decade above the edge-rate corner;
3. switching converters: every DC/DC converter switches at a few hundred kilohertz to a few megahertz, and its harmonics form a dense comb that extends into the gigahertz range at very low level;
4. local oscillators and reference oscillators inside the radios themselves, which only the supplier knows.

The victims are the receivers: the S-band telecommand receiver at 2025.0 MHz with its preselector passing 2025–2110 MHz, and the GPS receiver at L1, 1575.42 MHz. GPS L2 at 1227.60 MHz is added to the screen because a dual-frequency receiver is a plausible upgrade and costs nothing to check [ISGPS200].

### 13.4.3 Two kinds of hit

A product inside the victim's channel is an in-band hit and must be estimated in level and compared with the criterion of Section 13.3. A product inside the victim's front-end passband but outside its channel is an in-preselector hit. Although it adds no noise directly, it reaches the first amplifier and mixer unattenuated and can generate further products there, or block the receiver if it is strong. In-preselector hits are recorded and their levels checked against the blocking limit rather than the noise criterion.

### 13.4.4 Frequency planning as the first EMC control

The cheapest EMC fix is the one made in the frequency plan, before any hardware exists. Chapter 2 chose the EOSAT-1 channels inside the 2025–2110 MHz and 2200–2290 MHz allocations [ITU_RR, CCSDS401]. The spur screen is the check on that choice: if a low-order product of two on-board frequencies landed on the receiver channel, the right response would be to move a channel or a clock rather than add a filter. Clock frequencies are often more negotiable than radio channels, because the computer designer can pick any crystal within a range, so the screen's results go to the S6 designer as well as to the radio engineer.

---

## 13.5 Grounding, shielding, harness and DC/DC converters

### 13.5.1 Grounding and bonding

The grounding architecture decides where noise currents flow. ECSS-E-ST-20 and ECSS-E-ST-20-07 describe the options for a spacecraft: a single-point ground, where each unit's power return is isolated from its chassis and joined at one point; a distributed ground, where returns are tied to structure at each unit; and hybrids that are single-point at low frequency and distributed at high frequency through capacitors [ECSS_E20, ECSS_E20_07]. A CubeSat built from commercial boards on a common stack connector usually ends up with a de facto distributed ground, because the boards' returns are already tied together through the connector. The radio engineer's concern is narrower: the RF chain needs a low-impedance bond between the transceiver chassis, the coaxial cable shields and the antenna ground planes, so that the patch's ground plane (the ±Z face panel, `[EXTENSION]` E1) is at the same RF potential as the transceiver case. That bond makes the RF chain a multi-point ground by intent: each coaxial shield ties the transceiver's case and 0 V to structure at the antenna, whatever the power system does. NASA's grounding handbook treats multi-point grounding as normal for RF circuits and discourages it for power [NASA_HDBK4001]. The practical consequences are that the radio's power arrives on a twisted pair whose return does not rely on the coax, and that the ground diagram of the spacecraft shows the coaxial bonds as deliberate paths, so that an isolation measurement taken with the RF cables fitted is read correctly (S3, *Spacecraft Power Systems*, owns the diagram). Bonding resistance between structure parts is checked by inspection and a milliohm measurement at integration; the ECSS standard states the bonding requirements and the handbook discusses the values [ECSS_E20_07, ECSS_HB20_07].

### 13.5.2 Shielding

A shield attenuates a field by reflection at its surface and absorption in its thickness; the shielding effectiveness (SE) in decibels is the ratio of the field without and with the shield. A closed aluminium box has an SE far above anything a small spacecraft needs at radio frequencies. What limits a real enclosure is its apertures and seams: a slot of length comparable to half a wavelength radiates almost as well as an antenna. At 2025 MHz half a wavelength is 74 mm, close to the length of a connector panel cut-out or a seam between two lid screws on a 100 mm board. Unit enclosures near the receiver bands therefore need conductive gaskets or closely spaced fasteners, and the SE needed is set by the coupling budget: Problem 13.6 works an example in which a clock harmonic inside a unit must be attenuated by 44.5 dB to reach the receiver criterion.

### 13.5.3 Harness

Cables couple to each other and to fields. The control plan divides the harness into classes (power, digital signals, analogue and sensor signals, RF) and requires separation between classes and twisting of power pairs, so that the loop area, and with it the magnetic emission and pickup, is small. RF cables are coaxial and their shields are bonded at both ends. On EOSAT-1 the S-band coaxial runs are short (under 0.3 m, `[EXTENSION]` E10) and the RF-class rule mostly concerns the UHF dipole feed, which runs from the beacon to the deployable dipole across the structure.

### 13.5.4 DC/DC converters

A switching converter draws current from its input in pulses at its switching frequency $f_{sw}$. The current that the input capacitor cannot supply flows back along the supply line as ripple, and its harmonics appear on the bus and radiate from the bus harness. For a ripple current of triangular shape with peak-to-peak amplitude $I_{pp}$, the fundamental has peak amplitude

$$I_1 = \frac{8}{\pi^2}\,\frac{I_{pp}}{2}$$

and the $n$-th odd harmonic falls as $1/n^2$, that is 40 dB per decade. A rectangular current pulse falls only as $1/n$ (20 dB per decade) until its edge-rate corner, so a converter with fast edges has much stronger high-order harmonics than the triangular model suggests. The input filter of the converter, an LC low-pass ahead of the switching stage, is what controls the conducted emission. A single LC section attenuates by 40 dB per decade above its corner frequency, and two sections in cascade by 80 dB per decade (ideally; in practice the parasitic capacitance of the inductors and the inductance of the capacitors put a floor under the attenuation at high frequency). Section 13.7.4 sizes the filter for the EOSAT-1 transceiver.

The converter's switching frequency also appears on its output, as ripple on the regulated rail that feeds the PA and the synthesiser. Supply ripple on a PA modulates its output in amplitude and phase, which produces sidebands at $f_c \pm k f_{sw}$ around the carrier. For EOSAT-1 with an assumed 500 kHz converter those sidebands sit at 2199.5 and 2200.5 MHz, 2199.0 and 2201.0 MHz, and so on. The HIGH rung's out-of-band domain ends 250 % of its 99.5 kHz necessary bandwidth from the centre, about ±249 kHz (Section 4.4), so even the first pair of sidebands falls in the spurious domain, which the Regulations define by offset from the carrier and not by the edges of the allocation; the 2199.5 MHz sideband is also outside the allocation. Their level is therefore held to the space-station spurious limit, 46.0 dBc in a 4 kHz reference bandwidth at 2 W [ITU_RR, Appendix 3], and to the −60 dBc that CCSDS 401 recommends [CCSDS401 §2.4.16]. Their level is specified and measured as part of the transmitter's spurious-output test in Chapter 14.

---

## 13.6 External interference

### 13.6.1 Terrestrial emitters in the uplink band

The 2025–2110 MHz band is shared. Article 5 of the Radio Regulations allocates it to the space operation, space research and Earth exploration-satellite services in the Earth-to-space direction, and also to the fixed and mobile services [ITU_RR]. A spacecraft receiver at 513 km sees a footprint thousands of kilometres across, and every fixed link or mobile transmitter in that footprint whose antenna has a sidelobe towards the sky adds to the receiver's noise floor. The aggregate is not something the spacecraft engineer can compute without a database of terrestrial assignments, which is the subject of interference studies by administrations, but the single-emitter case is instructive. Problem 13.7 takes a fixed-service emitter radiating 30 dBW EIRP towards the horizon, seen by EOSAT-1 at 2000 km through a patch sidelobe of −3 dBi: the interference at the receiver is −107.6 dBm, 26.9 dB above the noise floor, and the receiver is desensitised by 26.9 dB. The uplink would still close, with 12.8 dB of margin, which is why a strong uplink is a defence against terrestrial interference. A link designed with 3 dB of uplink margin would be lost over that emitter.

### 13.6.2 Other satellites

Downlinks of other spacecraft in the 2200–2290 MHz band do not reach EOSAT-1's receiver at 2025 MHz, because they are 175 MHz or more away and spacecraft transmit away from each other. Other spacecraft's uplink stations do: a ground station commanding another mission at a nearby frequency illuminates EOSAT-1 when the two spacecraft are close in the station's beam. Frequency coordination in the filing process (Chapter 15) is the control. On the downlink, a ground station receiving EOSAT-1 can be interfered with by another mission's downlink on an adjacent channel during a conjunction in the station's beam; that is a ground-side problem (O2, *Signals from Orbit*) with a spacecraft-side mitigation, the narrow occupied bandwidth of Chapter 4.

### 13.6.3 The UHF band

The UHF beacon is a transmitter only, so external interference matters for it only on the ground. The 435–438 MHz amateur-satellite segment is busy, and a university station receiving the beacon competes with every other amateur-satellite downlink in view [IARU_SAT]. This is one of the reasons the beacon budget of Chapter 3 carries 29.1 dB of margin, and one of the questions L1, *Space Law, Licensing and Export*, and Chapter 15 address under the beacon-band finding (S8-DR-04, E12).

### 13.6.4 Mitigation

The mitigation tools available on board are few: the receiver's selectivity (preselector and channel filter), the narrow telecommand bandwidth, the coding of Chapter 5, which lets the decoder correct isolated errors from impulsive interference, and the link margin. On the ground the tools are larger antennas with lower sidelobes, interference monitoring, and scheduling around known emitters. The operations data set of Chapter 15 records the elevations and regions where the uplink has shown degraded performance, so that the planner can avoid them for critical commanding.

---

## 13.7 EOSAT-1's compatibility analysis

This section works the analysis that EOSAT-1's critical design review would see. It uses the receiver of E5, the criterion of Section 13.3.3 and the configuration in `sim/configs/eosat1/`. All numbers come from three scripts: `analysis/ch13_desense.py`, `analysis/ch13_spur_scan.py` and `analysis/ch13_conducted_emission.py`; their outputs are recorded in `analysis/NUMBERS_ch13.md`.

### 13.7.1 Worked example 13.1: the desense criterion

**Inputs.** Receiver per `[EXTENSION]` E5: $T_{ant}$ = 290 K, front-end loss 0.5 dB, noise figure 3.5 dB; channel 4 kHz (`ttc.yaml` `tc_uplink_rate_bps` 4000, BPSK); required $E_b/N_0$ 9.6 dB (`ttc.yaml` `required_eb_n0_db`); uplink margin 39.7 dB at 5° (NUMBERS N3).

**Method.** Noise cascade of Section 13.3.2; desense formula of Section 13.3.1; criterion $I/N = -10$ dB.

**Result.** $T_{sys}$ = 649.2 K at the receiver input; noise floor −134.5 dBm in 4 kHz; sensitivity −124.9 dBm. The interference limit is −144.5 dBm in any 4 kHz inside the telecommand channel, costing 0.41 dB of sensitivity. At that level the uplink margin at 5° falls from 39.7 dB to 39.3 dB. For comparison, the interference that would leave only 3 dB of margin is −97.8 dBm, 46.7 dB stronger than the criterion.

**Sanity check.** $kT_0$ computed in the script is −174.0 dBm/Hz, the textbook value; the sensitivity rebuilt from the N3 route ($-228.6 + 10\log 649 + 30 + 9.6 + 10\log 4000$) agrees to 0.05 dB; and the desense function returns 3.01 dB at $I/N$ = 0 dB and zero in the limit of no interference. The finding on E11's numerical value (S8-DR-20) is recorded in Section 13.3.3.

**Verification.** The criterion is verified at system level by the self-compatibility test of Chapter 14: with every unit operating, the receiver's sensitivity is measured through the spacecraft's RF test port and compared with its value with the other units off. A degradation of more than about 0.5 dB, the measurement uncertainty of the sensitivity test (Chapter 14, Worked example 14.2), is investigated.

### 13.7.2 Worked example 13.2: harmonic and intermodulation screen

**Inputs.** S-band transmitter 2200.0 MHz and UHF beacon 437.5 MHz (`ttc.yaml` `dl_freq_mhz`, `beacon.dl_freq_mhz`); S-band receiver 2025.0 MHz (`ttc.yaml` `ul_freq_mhz`) with preselector 2025–2110 MHz; GPS L1 1575.42 MHz and L2 1227.60 MHz [ISGPS200]; OBC clock 80 MHz (series baseline); transceiver DC/DC converter 500 kHz `[ASSUMPTION: switching frequency 500 kHz, a common value for small point-of-load converters; replace with the supplier's value]`. Screening window ±15 MHz around each victim, as in NUMBERS S3.

**Method.** Enumerate $m f_S + n f_U$ for $|m| + |n| \le 7$; harmonics $k f_{clk}$; mixing of the S-band and UHF carriers with clock harmonics $f \pm k f_{clk}$ for $k \le 5$; converter sidebands on the carrier. Report in-band hits, in-preselector hits and the nearest product to each victim.

**Result.** Table 13.2 summarises the screen; Figure 13.3 shows it on a frequency axis.

**Table 13.2** — Spur screen of EOSAT-1's on-board emitters against its receivers (window ±15 MHz).

| Family | Order screened | Nearest product to S-band RX | Nearest to GPS L1 | Nearest to GPS L2 | In-window hits | In preselector (2025–2110 MHz) |
|---|---|---|---|---|---|---|
| $m \times 2200 + n \times 437.5$ | ≤ 7 (56 products) | 2187.5 MHz (5 × UHF), +162.5 MHz | 1750.0 MHz (4 × UHF), +174.6 MHz | 1312.5 MHz (3 × UHF), +84.9 MHz | none | none |
| 80 MHz clock harmonics | all | 2000 MHz (25th), −25.0 MHz | 1600 MHz (20th), +24.6 MHz | 1200 MHz (15th), −27.6 MHz | none | 2080 MHz (26th) |
| 2200 MHz ± $k$ × 80 MHz | $k \le 5$ | 2040 MHz ($k = -2$), +15.0 MHz | — | — | at window edge | 2040 MHz |
| 500 kHz converter on carrier | ±3 | sidebands at 2200 ± 0.5, 1.0, 1.5 MHz | — | — | none | none |

*[Source: `analysis/ch13_spur_scan.py`]*

![Figure 13.3](figures/out/fig_s8_13_3_spur_chart.png)

**Figure 13.3** — Spur chart for EOSAT-1. Shaded bands are the ±15 MHz screening windows around the three receiver frequencies; the bar at the foot marks the S-band receiver's preselector. Line height in the top row falls with product order.

*[Source: computed, `figures/scripts/fig_s8_13_3_spur_chart.py`]*

No two-transmitter product up to seventh order falls within 15 MHz of any receiver, which extends the fifth-order result of NUMBERS S3; the seventh-order screen adds no new near product. Two clock-related products need a level estimate. The 26th harmonic of the OBC clock, 2080 MHz, falls inside the S-band preselector band, 55 MHz above the channel. And the product of the S-band carrier with the second harmonic of the clock, 2200 − 160 = 2040 MHz, falls inside the preselector, 15.0 MHz above the channel, exactly on the edge of the screening window. That product needs a non-linearity carrying both signals at once. The likely place is the PA, if clock energy reaches its supply or bias, or a corroded or loose connector in the feed chain; Chapter 12 discusses passive intermodulation. Neither product falls in the 4 kHz channel, so the noise criterion does not apply; the check is that their levels at the receiver input stay well below the blocking limit, and that the receiver's IF filtering rejects them by the margin its specification states. A clock at 75 MHz or 84 MHz would move both products away, and the screen's output goes to the S6 designer with that observation.

**The thruster as an emitter.** The emitter list above was drawn up before EOSAT-1's propulsion changed to an iodine gridded-ion thruster (series baseline, 4 December 2026), and S5, *Orbit Determination, Control and Propulsion*, hands this volume the check of the S-band and UHF receivers against that unit. The thruster adds two emitters while it fires: a radio-frequency plasma discharge at a few megahertz, and the converters that raise the bus voltage to the kilovolt level of the grids (S5 Chapter 14). Neither frequency is published for the reference unit, so the screen cannot yet be run for them, and Table 13.2 is unchanged [TO BE CONFIRMED against the thruster supplier's emission data]. What can be said is where to look. Harmonics of a discharge at a few megahertz reach 437.5 MHz only at orders of about one hundred and 2025 MHz at several hundred, where a harmonic of a well-filtered source is weak; the more likely paths are conducted noise from the discharge and the high-voltage converters onto the bus that the always-on receiver shares, broadband noise from the plasma itself, and mixing of the discharge frequency with the S-band carrier in the PA, which would put sidebands a few megahertz either side of 2200 MHz and well clear of the 2025 MHz channel. The GPS receiver is a third victim, as S5 notes. The inputs the screen needs from the supplier are the discharge frequency and its tolerance, the converter switching frequencies, and conducted and radiated emission plots with the unit firing. The burn plan gives a second control: if the test of Chapter 14 shows degradation while the thruster fires, firing arcs and station passes can be kept apart by an operations rule.

**Sanity check.** By hand, the nearest UHF harmonic to 2025 MHz is $5 \times 437.5 = 2187.5$ MHz, as NUMBERS S3 found; $2025/80 = 25.3$, so the nearest clock harmonics are the 25th and 26th, at 2000 and 2080 MHz. The enumeration counts 12, 30 and 56 distinct products at orders 3, 5 and 7, which equals $N^2 + N$ in each case.

**Verification.** The screen is an analysis; it is re-run whenever a frequency changes, including a clock. Its in-preselector hits become test points in the spacecraft-level radiated-emission and self-compatibility tests of Chapter 14, where the spectrum analyser is tuned to 2040 MHz and 2080 MHz while the transmitter is keyed and the computer runs.

### 13.7.3 Worked example 13.3: the UHF beacon's fifth harmonic

**Inputs.** Beacon RF power 1.0 W, 30.0 dBm (`ttc.yaml` `beacon.rf_power_w`); fifth harmonic at 2187.5 MHz; coupling loss from the UHF dipole to an S-band patch at 2187.5 MHz 30 dB, including the dipole's gain at the harmonic `[ASSUMPTION: the dipole and the patches are on different faces]`, and the 23.5 dB that Chapter 11's Friis estimate gives for the dipole and the zenith patch (S8-DR-16); blocking criterion at the low-noise amplifier input −60 dBm, 10 dB below the receiver's maximum input of −50 dBm (E5) `[ASSUMPTION]`; diplexer receive-arm rejection at 2187.5 MHz 0 dB (worst case) or 40 dB (Chapter 12 class of filter).

**Method.** Level chain: $P_{h5} = P_{UHF} - S_{h5} - L_{coupling} - R_{presel}$, required $P_{h5} \le -60$ dBm, solved for the harmonic suppression $S_{h5}$.

**Result.** With 30 dB of coupling and no preselector rejection at 2187.5 MHz the beacon's fifth harmonic must be suppressed by 60.0 dB below its carrier. With 40 dB of rejection from the diplexer's receive arm the requirement relaxes to 20.0 dBc, which any transmitter with a harmonic filter meets. With Chapter 11's 23.5 dB coupling the two figures become 66.5 dBc and 26.5 dBc. The full-band receive arm of Chapter 12, whose rejection exceeds 90 dB across the transmit band, provides far more than 40 dB at 2187.5 MHz, so either coupling is covered. The harmonic falls 162.5 MHz above the receiver channel and 77.5 MHz above the preselector's upper edge, so the diplexer's receive arm does the work for the receiver; the requirement on the beacon itself is then set by the regulatory limit in the next paragraph.

There is a second reason to care about this harmonic. At 2187.5 MHz it lies 12.5 MHz below the S-band downlink channel, in the 2170–2200 MHz range that is allocated to other services. With a 40 dBc harmonic and a 0 dBi dipole gain at the harmonic, its EIRP is −40.0 dBW, against the S-band downlink's 6.0 dBW in-band EIRP. The Radio Regulations set the acceptable level: for a space station, spurious emissions must be attenuated below the total mean power by 43 + 10 log₁₀ P dB (P in watts) or 60 dBc, whichever is less stringent, measured in a 4 kHz reference bandwidth [ITU_RR, Appendix 3; ITU_SM329]. For the 1 W beacon that is 43 dBc, so a 40 dBc harmonic would fail by 3.0 dB. The regulatory limit, and not the self-compatibility case, therefore sets the beacon's harmonic requirement once the diplexer carries the in-band rejection: at least 43 dBc at 2187.5 MHz (`analysis/ch13_spurious_limit.py`), which a low-pass harmonic filter on the beacon output provides easily. The transmitter's spurious test in Chapter 14 measures the actual level.

**Sanity check.** The harmonic frequency is exact; the coupling is the weak link, and the two estimates (30 dB assumed, 23.5 dB by Friis in the near field) differ by 6.5 dB. A 10 dB error in the coupling moves the beacon's requirement by 10 dB, so the conclusion that the diplexer's receive arm should carry the rejection holds for any coupling between about 20 dB and 50 dB.

**Verification.** Harmonic levels of the beacon are a unit test (conducted spurious emission, Chapter 14 §14.2.1). The dipole-to-patch coupling at the harmonic is measured on the spacecraft during the self-compatibility test with the beacon keyed and the S-band receiver monitored.

### 13.7.4 Worked example 13.4: conducted emission on the `ttc_tx` line

**Inputs.** Bus 28.8 V nominal (`eps.yaml` `battery.voltage_nom`); transmitter DC power 11 W at NOMINAL 2 W RF and 5 W on the lower level (`eps.yaml` `transponder_hi_power_w`, `transponder_power_w`); receiver line 1.5 W (`transponder_rx_power_w`). Converter input ripple 10 % peak-to-peak of the DC input current, triangular, at 500 kHz `[ASSUMPTION]`; differential-mode conducted-emission limit on the `ttc_tx` line at 500 kHz of 20 dBµA `[ASSUMPTION: placeholder until S3, Spacecraft Power Systems, sets the bus ripple allocation per load]`; bus source impedance 0.05 Ω at the PCDU output `[ASSUMPTION]`.

**Method.** DC currents from $I = P/V$; ripple fundamental from the triangular-wave Fourier coefficient of Section 13.5.4, checked by a numerical FFT; required filter attenuation as the difference between the emission and the limit; filter corner frequency from the 40 dB per decade law of one LC section and the 80 dB per decade law of two.

**Result.** The transmitter draws 0.382 A at 11 W and 0.174 A at 5 W; the receiver line draws 0.052 A. Switching the PA from the 5 W level to 11 W is a 0.208 A load step, which on a 0.05 Ω bus is a 10 mV transient, and switching it on from off is a 19 mV transient: small against the bus protection levels of S3. The ripple is 38.2 mA peak-to-peak; its fundamental at 500 kHz is 10.9 mA rms, or 80.8 dBµA (114.8 dBµV across a 50 Ω line impedance stabilisation network). Meeting a 20 dBµA limit needs 60.8 dB of attenuation at 500 kHz. A single LC section must then have its corner at 15.1 kHz, which needs large components and invites resonance with the bus; two cascaded sections need a corner of 86.9 kHz each, a more practical design. Most commercial transceivers include an input filter, and the supplier's conducted-emission data shows whether it is enough; if it is not, an external filter on the `ttc_tx` line is the fix, sized as above.

**Sanity check.** The numerical FFT of a sampled triangular wave gives a fundamental amplitude of 15.48 mA peak, matching the closed form $8/\pi^2 \times I_{pp}/2$ to six significant figures. The corner frequency, put back into $40\log_{10}(f_{sw}/f_c)$, returns the 60.8 dB required.

**Verification.** CE on the transceiver's power input is a unit test on the engineering model with a line impedance stabilisation network and a current probe (Chapter 14 §14.5). The 20 dBµA figure is a placeholder; the requirement is final only when S3 has allocated the bus ripple and when the susceptibility of the other loads on the bus is known.

### 13.7.5 Findings and the compatibility statement

The compatibility analysis supports the statement a review would want: EOSAT-1's on-board emitters produce no harmonic or intermodulation product to seventh order inside either receiver's channel, two clock-related products inside the S-band preselector band need level verification, the transmit-chain noise in the receive band sets a 62.5 dB rejection requirement on the diplexer's transmit arm, and the UHF beacon's fifth harmonic is controlled by the diplexer's receive arm. One design-review finding is raised here, S8-DR-20 on the numerical value of E11, and the coupling estimate of Chapter 11 (S8-DR-16) is folded into the fifth-harmonic budget. Two open items are passed to other volumes: the 80 MHz clock frequency to S6 (products at 2040 and 2080 MHz), and the bus-ripple allocation for the `ttc_tx` line to S3. One is received: the thruster's discharge and high-voltage converters, handed over by S5, are not yet in the compatibility statement, which holds for the spacecraft with the thruster off until the supplier's emission data and the firing test of Chapter 14 are in hand.

---

## Summary

EMC is an interface property of the spacecraft, organised in an EMC control plan around four test families: conducted and radiated, emission and susceptibility. A small spacecraft keeps the cheap unit tests (conducted emission and susceptibility on power inputs), tailors radiated-emission limits to protect its receivers, closes radiated susceptibility of RF units largely by analysis, and tests self-compatibility on the integrated vehicle. The receiver's sensitivity sets the self-compatibility criterion: in-band interference 10 dB below the noise floor costs 0.41 dB of sensitivity. For EOSAT-1's 649 K receiver the floor is −134.5 dBm in 4 kHz and the criterion −144.5 dBm, which corrects the numerical value given in extension E11. The transmitter is the receiver's worst neighbour by three mechanisms; its broadband noise at 2025 MHz needs 62.5 dB of rejection after the PA. A spur screen to seventh order finds no product of the two transmitters near any receiver, but the 80 MHz computer clock puts its 26th harmonic and a mixing product with the S-band carrier inside the receiver's preselector. Converter ripple and the beacon's fifth harmonic are controlled by filters whose sizes follow from simple level chains. The RF chain is a deliberate multi-point ground through its coaxial shields and is recorded as such. The iodine thruster's megahertz discharge and kilovolt converters are new emitters whose data come from the supplier; until they are screened and tested, the compatibility statement covers the spacecraft with the thruster off.

## Problems

**13.1** A spur at −130 dBm falls inside EOSAT-1's 4 kHz telecommand channel. Compute $I/N$, the desensitisation, and the uplink margin left at 5° from the 39.7 dB of NUMBERS N3.

**13.2** A 1 W transmitter at 525.14 MHz on a future EOSAT-1 variant has its third harmonic exactly on GPS L1. The isolation from that transmitter's antenna to the GPS antenna is 40 dB. The GPS receiver has a 2 dB noise figure and a 2.046 MHz bandwidth. Using the criterion $I/N = -10$ dB, find the harmonic suppression the transmitter needs.

**13.3** List the third-order intermodulation products of the S-band transmitter (2200.0 MHz) and the UHF beacon (437.5 MHz), and find the offset of the nearest one from GPS L2.

**13.4** Find the field strength, in dBµV/m, of a plane wave at 2025 MHz that delivers the −144.5 dBm criterion to the EOSAT-1 receiver through a 3 dBi patch. Comment on what this means for an RE102-type limit in the receiver band.

**13.5** The transceiver's 500 kHz converter has a triangular input ripple whose fundamental is 80.8 dBµA. What harmonic number falls at 2025 MHz, and what is its level if harmonics fall as $1/n^2$? Is it a threat to the receiver?

**13.6** A clock harmonic inside a unit has an equivalent radiated level of −70 dBm. The coupling loss from the unit's location to the S-band patch port is 30 dB. If the harmonic fell in the telecommand channel, what shielding effectiveness would the unit need to meet the −144.5 dBm criterion?

**13.7** A fixed-service station radiates 30 dBW EIRP at 2025 MHz towards the horizon. EOSAT-1 sees it at 2000 km slant range through a patch sidelobe of −3 dBi. Compute the free-space loss, the interference power, $I/N$, the desensitisation and the uplink margin left.

**13.8** How many distinct positive-frequency products of order up to nine do the S-band and UHF transmitters produce? How many fall within ±15 MHz of 2025 MHz? Check the count against the closed form.

### Answers

13.1: $I/N$ = 4.5 dB; desense 5.8 dB; margin left 33.9 dB.
13.2: GPS noise floor −108.9 dBm; criterion −118.9 dBm; suppression 108.9 dBc, most of which a filter after the PA has to provide.
13.3: 1325.0, 3075.0, 3962.5 and 4837.5 MHz; nearest to L2 is 1325.0 MHz, 97.4 MHz away.
13.4: effective aperture 3.48 × 10⁻³ m²; field −4.1 dBµV/m; the limit can be met only in a narrow window around the receiver band.
13.5: harmonic number 4050; roll-off 144.3 dB; level −63.5 dBµA, far below any threat.
13.6: 44.5 dB.
13.7: free-space loss 164.6 dB; interference −107.6 dBm; $I/N$ = 26.9 dB; desense 26.9 dB; margin left 12.8 dB.
13.8: 90 products (closed form $N^2 + N = 90$); none within ±15 MHz of 2025 MHz.

*[Source: `analysis/ch13_problems.py`]*

## References

[CCSDS401] CCSDS, *Radio Frequency and Modulation Systems — Part 1: Earth Stations and Spacecraft*, CCSDS 401.0-B-32, October 2021.
[ECSS_E20] ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022.
[ECSS_E20_07] ECSS, *Space engineering — Electromagnetic compatibility*, ECSS-E-ST-20-07C Rev.2, 3 January 2022.
[ECSS_HB20_07] ECSS, *Space engineering — Electromagnetic compatibility handbook*, ECSS-E-HB-20-07A, 5 September 2012.
[GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021.
[GSFC_8007] NASA GSFC, *CubeSat mission success handbook*, GSFC-HDBK-8007, 2019.
[IARU_SAT] IARU, "Satellites" coordination page.
[ISGPS200] US Space Force, *NAVSTAR GPS Space Segment/Navigation User Segment Interfaces*, IS-GPS-200N, 1 August 2022.
[ITU_RR] ITU, *Radio Regulations*, Edition of 2024.
[ITU_SM1541] ITU-R, *Unwanted emissions in the out-of-band domain*, Recommendation SM.1541-7, 09/2024.
[ITU_SM329] ITU-R, *Unwanted emissions in the spurious domain*, Recommendation SM.329-13, 09/2024.
[NASA_HDBK4001] NASA, *Electrical Grounding Architecture for Unmanned Spacecraft*, NASA-HDBK-4001A, 2025.
[RAX_GPS] Spangelo, S. et al., on GPS interference in the integrated RAX CubeSat.
[SUNSAT_RFI] Milne, G. et al., on radio-frequency interference in the SUNSAT microsatellite.
[MIL461G] US Department of Defense, *Requirements for the Control of Electromagnetic Interference Characteristics of Subsystems and Equipment*, MIL-STD-461G, 11 December 2015.
