# Chapter 7 — ADS-B from Orbit

> **Recommended background.** Chapter 2 (link budgets from emitter to satellite and Doppler), Chapter 3 (antenna gain and isoflux coverage) and Chapter 6 (the collision model, which this chapter adapts to unslotted pulses). The open references are Report ITU-R M.2413 for the space link [ITU-M2413] and Junzi Sun's *The 1090 Megahertz Riddle* for the message structure [SUN2021]; the latter is licensed CC BY-NC-SA, so this chapter cites and paraphrases it and adapts nothing from it.

Aircraft over land are tracked by radar and by ground receivers of their own position broadcasts. Over the oceans and the polar regions there are no ground receivers, and air traffic control relies on procedural separation and periodic reports. Automatic dependent surveillance–broadcast (ADS-B) is the system by which an aircraft broadcasts the position its own navigation system has computed; received from orbit, it extends surveillance to the whole planet. Two small satellites demonstrated it in the early 2010s, and commercial constellations now provide it as a service.

EOSAT-1 carries no ADS-B payload, and this chapter does not add one to the EOSAT-1/AIS variant. It treats ADS-B as a what-if study on the EOSAT-1 bus: what a 6U at 513 km could receive with a small antenna, how far it would see, and how many aircraft it could serve. The numbers labelled what-if use assumptions recorded in NUMBERS_ch07 and are not extensions.

## Learning objectives

By the end of this chapter you will be able to:

1. Describe the Mode S extended squitter: 1090 MHz pulse-position modulation, the 8 µs preamble, the 112-bit DF17 frame, CRC-24 parity and compact position reporting.
2. Compute a satellite ADS-B link budget and the usable footprint for a given antenna, and reproduce the ITU-R M.2413 case.
3. Model garbling of overlapping squitters and compute the probability of a position update within a given interval.
4. Compare the flown demonstrations PROBA-V and GOMX-1 and state what a 6U can achieve.

---

## 7.1 ADS-B and Mode S in context

Secondary surveillance radar interrogates aircraft transponders on 1030 MHz and receives replies on 1090 MHz. The Mode S transponder adds a unique 24-bit aircraft address and selective interrogation. It also adds the squitter: a transmission sent without interrogation. The extended squitter, 112 bits long, carries ADS-B messages: position, velocity, identification and status, each broadcast at a fixed rate [SUN2021]. Because the transmitter already exists on almost every airliner, a satellite receiver gains a global surveillance source without any change to the aircraft.

The 1090 MHz extended squitter (1090ES) is the ADS-B link used internationally; a second link, the universal access transceiver at 978 MHz, is used by some general aviation in the United States and is not considered here. The frequency band 1087.7–1092.3 MHz is allocated to the aeronautical radionavigation service, and its reception by satellites was studied and agreed internationally through the ITU, with Report ITU-R M.2413 documenting the link assumptions and the compatibility studies [ITU-M2413].

---

## 7.2 The 1090ES signal

### 7.2.1 Pulse-position modulation and the preamble

A 1090ES transmission is amplitude-modulated pulses at 1 Mbit/s. It begins with a preamble of four 0.5 µs pulses at 0, 1.0, 3.5 and 4.5 µs, which receivers use to detect the frame and set its timing, followed after 8 µs by 112 data bits of 1 µs each (Figure 7.1). Each bit is a pulse in the first half of its microsecond for a 1 and in the second half for a 0 [SUN2021]. A frame therefore lasts 120 µs, and every bit carries its own reference: the decision compares the energy in the two halves of the bit, so no amplitude threshold has to be set and the decision is insensitive to slow changes of received power.

![Figure 7.1](figures/out/fig_P2_7_1_ppm.png)

**Figure 7.1** — The 1090ES DF17 frame. Top: preamble and the first 16 data bits of the example frame 8D4840D6202CC371C32CE0576098, as pulse-position modulation. Bottom: the field layout of the 112-bit frame.
*[Source: script `figures/scripts/fig_P2_7_1_ppm.py`, drawn from first principles from the frame structure described in [SUN2021] and [ITU-M2413].]*

### 7.2.2 The DF17 frame and CRC-24

The extended squitter from a transponder is downlink format 17 (DF17). Its 112 bits are the 5-bit format, a 3-bit capability field, the 24-bit ICAO aircraft address, the 56-bit message field (ME) and 24 bits of parity [SUN2021]. The first five bits of ME are the type code: 1 to 4 for identification and category, 9 to 18 for airborne position with barometric altitude, 19 for airborne velocity, 20 to 22 for airborne position with GNSS height [SUN2021].

The parity field is a cyclic redundancy check computed with the generator polynomial whose binary form is 1111111111111010000001001 (hexadecimal 1FFF409), 25 bits for a 24-bit remainder [SUN2021]. Dividing all 112 bits of a correct DF17 frame by the generator leaves a zero remainder. The check script `ch07_adsb.py` does this for three example frames given in [SUN2021] and in the pyModeS documentation [PYMODES]: all three leave zero, and flipping a single bit of the first leaves a non-zero remainder, as it must for a code that detects all single errors. The first frame decodes to the address 4840D6, type code 4 (identification) and the call sign KLM1023.

A 24-bit CRC does more than detect errors. Mode S receivers on the ground also use it to correct one or two bit errors by syndrome look-up, which raises the fraction of usable frames at low signal-to-noise ratio. A satellite receiver that corrects errors this way accepts a small risk of miscorrection, which the same plausibility checks as AIS (Chapter 6, §6.4.2) contain.

### 7.2.3 Compact position reporting

Latitude and longitude are each sent as 17-bit numbers, too few to cover the globe at the required resolution. Compact position reporting (CPR) solves this by dividing the globe into latitude zones and sending the position within a zone [SUN2021]. Two zone systems alternate: even frames use 60 latitude zones of 6° each and odd frames 59 zones of 360/59°. With 17 bits across a 6° zone the latitude resolution is about 5.1 m. Longitude zones narrow towards the poles; their number at a given latitude, NL, falls from 59 at the equator to 36 at 52° N and 20 at 70° N, according to a closed-form function of latitude with $N_Z$ = 15 [SUN2021]:

$$NL(\phi) = \left\lfloor \frac{2\pi}{\arccos\left(1 - \frac{1 - \cos(\pi / 2N_Z)}{\cos^2\phi}\right)} \right\rfloor$$

The expression keeps the east–west width of a longitude zone close to the north–south height of a latitude zone, so the position resolution stays roughly the same in both directions at every latitude. Evaluated by the check script, NL is 59 at the equator, 51 at 30°, 42 at 45°, 36 at 52°, 29 at 60°, 20 at 70°, 10 at 80°, 3 at 86° and 1 from 87° to the pole. EOSAT-1's sun-synchronous orbit spends a large share of its time above 60°, where zones are wide and the boundaries between NL values are close together; the global decoding test that the two frames have the same NL fails more often there for aircraft crossing a boundary between frames, which costs a few decodes on polar routes.

A receiver with one even and one odd frame received within a short interval can decode the position globally, without prior knowledge of where the aircraft is: the difference between the two zone systems identifies the zone index. The check script implements the global decoding and applies it to the even–odd pair of [SUN2021]. Taking the even frame as the more recent, it returns 52.25720° N, 3.91937° E, the position given there; using the odd frame's latitude instead gives 52.26578° N, the expected 1 km difference between the two frames' zone grids.

Global decoding has a consequence for a satellite. If garbling (§7.4) destroys every odd frame from an aircraft during a pass, the even frames alone cannot be decoded globally. Local decoding of a single frame needs a reference position within half a zone of the aircraft, about 334 km in latitude. The usable footprint of §7.5 has a radius of 1215 km, 3.6 times that, so the sub-satellite point is not a valid reference for most aircraft in view; the aircraft's own last decoded position is. An aircraft first seen in a pass therefore needs one clean even frame and one clean odd frame, and later frames can be decoded singly against its track. The receiver's software must handle both cases.

---

## 7.3 The space link: Report ITU-R M.2413

Report M.2413 sets out the satellite ADS-B link in terms that can be reproduced. Its receiver has a system noise temperature of 400 K in a 2.6 MHz bandwidth, antenna gains from 11 to 21.5 dBi, and a required carrier-to-noise-plus-interference ratio of 9 dB; with 11 dBi it gives C/N = 25.7 dB at 500 km and 16.2 dB at 1500 km [ITU-M2413]. The aircraft EIRP is implied rather than stated in the summary values, so it is backed out of the 500 km case.

#### Worked Example 7.1 — Reproducing ITU-R M.2413

*Inputs.* $T_{sys}$ = 400 K, $B$ = 2.6 MHz, $G_r$ = 11 dBi, C/N = 25.7 dB at 500 km [ITU-M2413]; $f$ = 1090 MHz; Boltzmann's constant −228.6 dBW K⁻¹ Hz⁻¹.

*Method.* Noise $N = k + 10\log_{10} T_{sys} + 10\log_{10} B$; EIRP $= N + \mathrm{C/N} - G_r + L_{fs}(500\ \mathrm{km})$; then C/N at 1500 km with the same EIRP and gain.

*Result.* The noise is −108.4 dBm, the published figure. The implied aircraft EIRP is 53.45 dBm (221 W) towards the satellite. At 1500 km the model gives 16.16 dB against the published 16.2 dB.

*Sanity checks.* (a) The difference between 500 and 1000 km is 6.02 dB, the inverse-square law. (b) The 0.04 dB difference at 1500 km is the rounding of the published values. 

The same budget shows why M.2413 considers gains up to 21.5 dBi. At the horizon of a 513 km satellite, 2608 km away, 11 dBi gives 11.4 dB of C/N, 2.4 dB above the requirement, and 21.5 dBi gives 21.9 dB. The extra gain buys margin for interference from the many aircraft and ground transmitters in a satellite's view, which M.2413's compatibility studies treat in detail [ITU-M2413].

---

## 7.4 Garbling and update probability

### 7.4.1 Unslotted overlap

Squitters are not slotted. Each transponder transmits at its own pseudo-random times, so from the satellite's point of view the frame start times form a Poisson process with rate $\Lambda = N_a r$, where $N_a$ is the number of aircraft in the usable footprint and $r$ the number of squitters each sends per second. A frame of duration $T_f$ = 120 µs is overlapped by another if the other starts within $T_f$ before or after it, a vulnerable window of $2T_f$. The probability that a frame is not overlapped, the classical unslotted ALOHA result, is

$$P_{clean} = e^{-2 \Lambda T_f}$$

For small load this reduces to $1 - 2\Lambda T_f$; at 10 aircraft the exact and linear values are 0.98523 and 0.98512, which checks the expression.

The rate $r$ depends on the aircraft's equipment and state. Airborne position and velocity squitters are each sent twice per second and identification once every 5 s, and acquisition squitters and other extended squitters add to the channel load [SUN2021]. This chapter uses a total of 6.2 transmissions per second per aircraft, all treated as 120 µs frames [ASSUMPTION: a conservative total channel load per aircraft, recorded in NUMBERS_ch07], and counts only the two airborne position squitters per second as position updates.

### 7.4.2 Update probability

An aircraft's position is updated if at least one position squitter in the interval $U$ arrives clean and is decoded:

$$P_{upd}(U) = 1 - \left[1 - P_{clean}(1 - P_{fe})\right]^{2U}$$

where $P_{fe}$ is the frame error probability from noise (§7.5.2). Figure 7.2 and Table 7.1 give the result.

**Table 7.1** — Garbling and position-update probability against aircraft in the usable footprint (script `ch07_adsb.py`, section E).

| Aircraft in view | One squitter clean | Update within 1 s | Update within 4 s | Update within 8 s |
|---|---|---|---|---|
| 100 | 0.862 | 0.981 | > 0.9999 | > 0.9999 |
| 250 | 0.689 | 0.903 | 0.9999 | > 0.9999 |
| 500 | 0.475 | 0.724 | 0.994 | > 0.9999 |
| 1000 | 0.226 | 0.401 | 0.871 | 0.983 |
| 2000 | 0.051 | 0.099 | 0.342 | 0.567 |

![Figure 7.2](figures/out/fig_P2_7_2_garbling.png)

**Figure 7.2** — Probability that one squitter is ungarbled, and that at least one position report is received in 1, 4 or 8 s, against the number of aircraft in the usable footprint.
*[Source: script `figures/scripts/fig_P2_7_2_garbling.py`, model of `analysis/ch07_adsb.py`.]*

With the 95 % criterion for an update within 8 s, the satellite serves 1188 aircraft in its usable footprint. The capture effect, ignored here, raises this: a frame overlapped by a much weaker one is often still decoded, and the power spread across a 1090 MHz footprint is larger than that of AIS because the usable footprint is set by a gain pattern (§7.5). The model is therefore a lower bound on capacity, in the same sense as the no-capture AIS curve of Chapter 6.

### 7.4.3 Comparing with AIS

The two systems fail differently under load. AIS messages last 26.7 ms in a slotted channel, so the satellite's capacity is a matter of slots per minute, and a ship sending one message every 7 s gives the satellite about 80 chances per pass (Chapter 6). ADS-B frames last 120 µs and an aircraft sends two position frames per second, so even at 50 % garbling an aircraft is updated every few seconds. An AIS slot is about 220 times longer than an ADS-B frame, and the satellite capacity in aircraft is of the same order as its AIS capacity in ships, although ADS-B traffic sends 6.2 messages per second per aircraft instead of one per 7 s per ship.

---

## 7.5 Receiver design and antennas

### 7.5.1 What the antenna has to do

The aircraft antenna radiates mainly towards the horizon and below; its gain towards the zenith is low. A satellite sees aircraft near nadir through that weak upward pattern and aircraft near its horizon at long range and low elevation, through the stronger part of the pattern but with up to 14.1 dB more path loss (the isoflux spread of Chapter 3 at 513 km). M.2413's 11 to 21.5 dBi antennas are phased arrays or helices with beams that concentrate gain towards the edge of coverage [ITU-M2413]. On a 6U the obvious candidates are a nadir patch of about 3 dBi, which fits the nadir face, and a deployable helix such as GOMX-1's, which gives more gain in a narrower cone [ALMINDE2014].

#### Worked Example 7.2 — What-if: a 3 dBi nadir patch on EOSAT-1

*Inputs.* Altitude 513.0 km and Earth radius 6371.0 km (`orbit.yaml`); aircraft EIRP 53.45 dBm from Worked Example 7.1; 3 dBi nadir patch with constant gain over the region of interest [ASSUMPTION, what-if only]; noise −108.4 dBm (400 K, 2.6 MHz); required C/N 9 dB [ITU-M2413].

*Method.* C/N at nadir from the budget; largest slant range with C/N ≥ 9 dB from $d_{max} = h \cdot 10^{(\mathrm{C/N}_{nadir} - 9)/20}$; elevation at that range from the law of cosines in the triangle formed by the Earth's centre, the satellite and the aircraft:

$$\cos\eta = \frac{(R_E + h)^2 + d^2 - R_E^2}{2 (R_E + h) d}, \qquad \cos\varepsilon = \frac{(R_E+h)\sin\eta}{R_E}$$

with $\eta$ the nadir angle and $\varepsilon$ the elevation; the Earth central angle is $\lambda = 90° - \varepsilon - \eta$ and the ground radius $R_E \lambda$.

*Result.* C/N at nadir is 17.5 dB. The usable slant range is 1361 km, reached at a nadir angle of 62.5° and an elevation of 16.6°; the usable ground radius is 1215 km. At the horizon (2608 km) C/N would be 3.4 dB. The usable footprint covers 4.62 × 10⁶ km², 24 % of the area within EOSAT-1's horizon. Figure 7.3 plots C/N against slant range for this case and for the M.2413 case.

![Figure 7.3](figures/out/fig_P2_7_3_adsb_cn.png)

**Figure 7.3** — C/N in 2.6 MHz against slant range for the M.2413 case (11 dBi) and the EOSAT-1 what-if (3 dBi), with M.2413's published points and the 9 dB requirement.
*[Source: script `figures/scripts/fig_P2_7_3_adsb_cn.py`, data `analysis/ch07_adsb.json` and NUMBERS H4.]*

*Sanity checks.* (a) Geometry closure: computing the slant range back from the 16.6° elevation with the independent closed form $d = \sqrt{(R_E+h)^2 - R_E^2\cos^2\varepsilon} - R_E\sin\varepsilon$ returns 1361.35 km, equal to $d_{max}$ to 10⁻¹⁰ km. (b) The model with 11 dBi at 1361 km gives 17.0 dB, 8 dB above the 3 dBi case, as the 8 dB gain difference requires. (c) The usable radius is about half the AIS radius (2475 km, NUMBERS H2), as the baseline check predicted.

*Interpretation.* A patch the size of the nadir face gives the EOSAT-1 bus a usable ADS-B footprint 2430 km across. To reach the horizon the antenna needs 8.65 dBi towards a nadir angle of 67.7° while keeping about 3 dBi towards nadir, an antenna with about 5.6 dB more gain towards the limb than towards nadir. A full isoflux pattern, which would equalise C/N across the footprint, needs 14.1 dB. A deployable helix or a small array can provide that; a single patch cannot.

### 7.5.2 Demodulation and frame error rate

The ideal PPM detector compares the energy of the two half-bits. Treating each half-bit as a matched-filter output with Gaussian noise, the bit error probability is

$$P_b = Q\left(\sqrt{E_b/N_0}\right)$$

which is the result for orthogonal signalling with coherent detection; a non-coherent detector loses a fraction of a decibel at the error rates of interest. The relation between the link budget's C/N and $E_b/N_0$ follows from the definitions: with $C$ the mean power over the 112 µs data block, $E_b = C T_b$ with $T_b$ = 1 µs, and $N = N_0 B$ with $B$ = 2.6 MHz, so

$$\frac{E_b}{N_0} = \frac{C}{N} \cdot B T_b$$

or C/N + 4.15 dB. A 112-bit frame without error correction is correct with probability $(1 - P_b)^{112}$.

#### Worked Example 7.3 — Frame success against C/N by simulation

*Inputs.* The example DF17 frame 8D4840D6202CC371C32CE0576098; PPM at 8 samples per microsecond; complex white Gaussian noise scaled to C/N in 2.6 MHz.

*Method.* For each C/N value the script modulates the frame, adds noise, demodulates by comparing half-bit energies, and counts frames that reproduce the transmitted bits and pass the CRC-24, over 3000 trials. The theoretical frame success is computed from the expression above. This replaces the plan's lab with recorded frames, which cannot be repeated without a recording; Appendix D gives the lab with pyModeS [PYMODES] on recordings.

*Result.* Table 7.2.

**Table 7.2** — DF17 frame success, ideal PPM detector, against C/N in 2.6 MHz (script `ch07_adsb.py`, section G).

| C/N (dB) | Monte Carlo | Theory $(1-P_b)^{112}$ |
|---|---|---|
| 0 | 0.0023 | 0.0021 |
| 2 | 0.095 | 0.091 |
| 4 | 0.548 | 0.551 |
| 6 | 0.928 | 0.930 |

At the required 9 dB the ideal detector has $P_b$ = 2.8 × 10⁻⁶ and a frame error probability of 3.1 × 10⁻⁴.

*Sanity checks.* (a) Simulation and theory agree within the binomial scatter of 3000 trials at every point. (b) The 50 % point near 4 dB C/N lies 5 dB below M.2413's 9 dB requirement. The requirement includes interference (the "+I"), preamble detection, which fails before bit decisions do, timing error and implementation loss, so a gap of this size is expected between an ideal bit detector and an operational requirement.

### 7.5.3 Doppler and timing

The largest Doppler shift at 1090 MHz from 513 km is ±25.6 kHz (NUMBERS H3), 2.0 % of the 2.6 MHz receiver bandwidth: it has no effect on a PPM detector, which does not track carrier phase. The time-scale compression over one 120 µs frame is 2.8 ns, 0.6 % of a half-bit. The range changes by 0.85 m during a frame. ADS-B is in this respect easier than AIS, whose narrow channel makes Doppler 30 % of the channel width (Chapter 2).

### 7.5.4 Receiver architecture

A satellite ADS-B receiver is an LNA with a 1090 MHz bandpass filter, a down-converter or direct sampler at a few megasamples per second, a preamble detector running continuously on the sample stream, and a bit-decision and CRC stage. The integrated transceiver of Chapter 5 covers 1090 MHz with a channel bandwidth of a few megahertz [AD9361], so the EOSAT-1/AIS hardware could in principle host an ADS-B mode in software with a different antenna. The data products are short: a decoded DF17 frame is 14 bytes before time and signal tags, so even a million frames per day is tens of megabytes, within the downlink capacities of Chapter 5.

### 7.5.5 Data volume and on-board thinning

ADS-B produces far more frames than AIS. Every aircraft sends 6.2 transmissions per second, so a receiver that keeps every decoded frame fills its downlink quickly, and the payload has to choose on board which frames to keep.

#### Worked Example 7.4 — ADS-B data volume on the EOSAT-1 downlink

*Inputs.* An orbit-average of 200 aircraft in the usable footprint [ASSUMPTION: the satellite spends most of each orbit over oceans and polar regions with light traffic, and a short time over dense airspace]; 6.2 frames per second per aircraft; garbling and frame error from §7.4; a 24-byte record per decoded frame (the 14-byte frame plus time, signal level and quality tags) [ASSUMPTION]; payload capacity at HIGH above 10° of 196.4 MB/day (Chapter 5, Worked Example 5.1).

*Method.* Decoded frames per day equal $N_a r P_{clean}(1 - P_{fe})$ times 86 400 s. The thinned product keeps one position record per aircraft per 8 s.

*Result.* With 200 aircraft in view the single-frame clean probability is 0.742 and the receiver decodes 7.95 × 10⁷ frames per day, 1909 MB/day, 9.7 times the HIGH capacity. Keeping one position per aircraft per 8 s reduces this to 2.16 × 10⁶ records and 51.8 MB/day, 26 % of the HIGH capacity, about the same load as decoded AIS in Chapter 5.

*Sanity checks.* (a) Dimensional: aircraft × frames s⁻¹ × s day⁻¹ × B frame⁻¹ = B day⁻¹. (b) The thinned volume does not depend on garbling as long as each aircraft delivers at least one clean position report per 8 s, which Table 7.1 shows holds above 99 % at 200 aircraft.

*Interpretation.* An ADS-B payload on a store-and-forward 6U must decode, track and thin on board, and the thinning rule is a mission choice: one position per 8 s serves traffic analysis and flight tracking; air traffic surveillance would need every position report and a latency of seconds, which a store-and-forward satellite with the 13.5 min median contact latency of Chapter 6 cannot provide. The traffic density at which the satellite reaches the 95 % update capacity of §7.4 is one aircraft per 3890 km² over the whole usable footprint; oceanic traffic is far sparser on average, and busy continental airspace is denser.

### 7.5.6 Integrity of what is received

ADS-B messages carry no authentication. A transmitter on the ground can broadcast false positions with a valid CRC, and a satellite receiver cannot tell from the content alone. The physical layer gives independent evidence: the Doppler shift and arrival time of a frame are fixed by where the transmitter really is, and a frame whose Doppler is inconsistent with its reported position by more than the measurement error comes from somewhere else. Chapter 8 develops the geolocation measurements that support this check. A payload that records Doppler and time of arrival in each record, as the AIS record of E5 does, makes the check possible on the ground at the cost of a few bytes per record.

---

## 7.6 Flown demonstrations

PROBA-V, an ESA small satellite, carried a DLR ADS-B receiver that its authors describe as the first in space; its results showed the reception of aircraft over Europe and the oceans and informed the later commercial systems [DELOVSKI2014]. GOMX-1, a 2 kg CubeSat from GomSpace, carried an ADS-B receiver with a deployable helical antenna for 1090 MHz and received more than 3.5 million frames during its mission [ALMINDE2014]. The two missions bracket what this chapter has computed: a small satellite with a modest antenna receives ADS-B well within a footprint of the order of a thousand kilometres in radius, and the limit on what it delivers is garbling in busy airspace and coverage of the edge of the footprint.

The commercial constellations that followed use larger antennas with beams shaped towards the edge of coverage, hosted on communication satellites, which places them closer to M.2413's 21.5 dBi end of the range than to a 6U's 3 dBi.

---

## 7.7 What-if: ADS-B on EOSAT-1

Drawing the chapter together, an ADS-B mode on the EOSAT-1 bus would look as follows. With a 3 dBi nadir patch it receives aircraft within 1215 km of the sub-satellite point at C/N ≥ 9 dB, with 17.5 dB at nadir. It serves about 1190 aircraft in that footprint with a 95 % probability of a position update in 8 s, before any credit for capture. Its Doppler is negligible for the detector, and its data volume fits the existing downlink. The obstacles on the EOSAT-1 bus are physical: the nadir face already carries the imager aperture and the nadir S-band patch (`geometry.yaml`), so an L-band patch competes for that face (Chapter 3), and a helix needs a deployment mechanism and a clear field of view. The requirements for such a payload would follow the pattern of the AIS interface requirements of Chapter 1, with the antenna pattern, the C/N at the edge of coverage and the update probability as the verifiable performance figures.

## 7.8 Verifying an ADS-B receiver

The verification of an ADS-B payload follows the pattern of Chapter 14 with three items specific to 1090ES. A frame-error test plays DF17 frames with known content from a signal generator at stepped power levels into the receiver and measures frame success against C/N; the result is compared with Table 7.2 and with the 9 dB requirement, and the difference is the receiver's implementation loss. A garbling test plays two or more frame sources with controlled overlap and power difference, which measures the receiver's capture behaviour, the parameter this chapter has set to zero. An antenna test measures the gain pattern on a range and checks the gain towards the edge of coverage, because the edge gain sets the usable footprint while the 8.5 dB of margin at nadir in the 3 dBi what-if sets nothing. The data path is checked as for AIS, with a generator log compared against decoded records and a noise-only control that must decode nothing; the open decoder pyModeS [PYMODES] is a convenient independent reference for the decoded content.

---

## Summary

The 1090ES extended squitter is a 120 µs PPM frame at 1 Mbit/s with a 24-bit address, a 56-bit message and CRC-24 parity, whose positions are encoded in CPR zones that need even and odd frames, or a reference position, to decode. The ITU-R M.2413 link reproduces to within 0.04 dB with an implied aircraft EIRP of 53.45 dBm. On the EOSAT-1 bus a 3 dBi nadir patch gives 17.5 dB C/N at nadir and a usable footprint of 1215 km radius, a quarter of the area within the horizon; covering the horizon needs 8.65 dBi towards the limb. Unslotted garbling with 120 µs frames allows about 1190 aircraft in view for a 95 % chance of an update in 8 s. An ideal PPM detector reaches 50 % frame success near 4 dB C/N, well below the 9 dB operational requirement, which includes interference and implementation losses. Doppler, at 2 % of the bandwidth, does not affect the detector. Keeping every decoded frame from an orbit-average of 200 aircraft would need 9.7 times the EOSAT-1 HIGH capacity; thinning on board to one position per aircraft per 8 s brings it to 26 %, so an ADS-B payload on a store-and-forward 6U tracks and thins on board. It serves flight tracking and traffic analysis; real-time surveillance needs a latency of seconds that store-and-forward cannot give.

---

## Problems

**7.1** What is the probability that a squitter is ungarbled with 500 aircraft in view, each sending 6.2 frames of 120 µs per second? *Answer: 0.475.*

**7.2** What antenna gain towards the horizon would give EOSAT-1 C/N = 9 dB at 2608 km with the M.2413 aircraft EIRP? *Answer: 8.65 dBi.*

**7.3** Compute the largest Doppler shift at 1090 MHz from 513 km and compare it with the receiver bandwidth and with the half-bit duration. *Answer: ±25.6 kHz, 2.0 % of 2.6 MHz; time-scale error 2.8 ns per frame against 500 ns.*

**7.4** How many aircraft in the usable footprint allow a 95 % probability of at least one position update in 8 s (no capture, ideal detector at 9 dB)? *Answer: 1188 aircraft.*

**7.5** Write five verifiable requirements for an ADS-B payload on an EOSAT-class bus: antenna gain at nadir and at the edge of coverage, C/N at the edge, update probability, data latency, and coexistence with the S-band downlink. State a verification method for each. *Answer: open; each requirement must name a number, a condition and a method (test, analysis, review of design, inspection).*

**7.6** What C/N would an 11 dBi antenna give at the 1361 km edge of the 3 dBi footprint? *Answer: 17.0 dB.*

**7.7** How many CPR longitude zones does an even frame use at 70° N, and what is the zone width there? *Answer: NL = 20; 18° of longitude.*

**7.8** Show that $E_b/N_0$ exceeds C/N by 4.15 dB for 1 µs bits in a 2.6 MHz bandwidth, and compute the frame error probability of an ideal PPM detector at 9 dB C/N. *Answer: $10\log_{10}(2.6)$ = 4.15 dB; 3.1 × 10⁻⁴.*

**7.9** An ADS-B payload sees an orbit-average of 200 aircraft and keeps 24 bytes per decoded frame. Compute the daily volume if every frame is kept and if one position per aircraft per 8 s is kept, and compare both with the 196.4 MB/day HIGH capacity of Chapter 5. *Answer: 1909 MB/day (9.7 times HIGH); 51.8 MB/day (26 %).*

**7.10** Using the M.2413 aircraft EIRP, what C/N do 11 dBi and 21.5 dBi antennas give at EOSAT-1's horizon? *Answer: 11.4 dB and 21.9 dB.*
