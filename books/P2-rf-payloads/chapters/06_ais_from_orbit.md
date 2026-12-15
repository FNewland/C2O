# Chapter 6 — AIS from Orbit

> **Recommended background.** Chapter 2 (the ship-to-satellite budget H1, footprint H2 and Doppler H3), Chapter 3 (monopole patterns and diversity), Chapter 5 (the digital receiver and the downlink). The open references are Recommendation ITU-R M.1371-5 for the signal [ITU-M1371], Report ITU-R M.2084 for satellite detection [ITU-M2084] and Report ITU-R M.2169 for the long-range channels [ITU-M2169]. O2, *Signals from Orbit*, covers GMSK demodulation and HDLC framing in more depth.

Every large ship at sea broadcasts its identity, position, course and speed several times a minute on two VHF channels. The system was designed for ships to see each other and for coastal stations to see ships within about 40 nautical miles. In the 2000s several groups showed that a satellite could hear the same messages over a whole ocean, and satellite AIS became the most widely flown RF payload on small satellites. It is also the hardest of the simple payloads, because a satellite hears thousands of ships at once on a channel designed for a few hundred.

This chapter describes the signal, explains why its access scheme breaks down from orbit, builds a collision model and checks it against the ITU's own study, and applies it to EOSAT-1/AIS over the Canadian Arctic and the North Atlantic. It then turns to receiver design, the flown missions, and the products and latency the payload delivers.

## Learning objectives

By the end of this chapter you will be able to:

1. Describe the AIS physical and link layers (GMSK at 9600 bit/s on two channels, NRZI, HDLC framing, SOTDMA slots, message types) from ITU-R M.1371.
2. Model message collisions in a satellite footprint, including propagation-delay spread and the capture effect, and compute single-pass ship detection probability against ship count.
3. Design an AIS satellite receiver chain (antennas, front end, demodulator, collision mitigation) and relate it to the link budget.
4. Estimate the detection performance of EOSAT-1/AIS over a chosen sea area and compare it with flown missions.
5. Define AIS payload products and compute their latency through the EOSAT-1 ground network.

---

## 6.1 AIS in one page

The Automatic Identification System is a ship-to-ship and ship-to-shore reporting system in the VHF maritime mobile band, specified by Recommendation ITU-R M.1371 [ITU-M1371]. Carriage is mandatory for large and passenger ships under the international safety-of-life-at-sea rules, and voluntary Class B equipment is fitted to many smaller vessels. Each transponder takes its position and time from a GNSS receiver and broadcasts them, with its nine-digit Maritime Mobile Service Identity (MMSI), course, speed and heading, at an interval that depends on the ship's behaviour: from every 2 s for a fast ship changing course to every 3 min for a ship at anchor [ITU-M1371]. Static and voyage data (name, call sign, dimensions, destination) go out every 6 min in a separate message.

Users of coastal AIS are vessel-traffic services, port authorities and the ships themselves. Users of satellite AIS are those who need the picture beyond the coast: maritime domain awareness for coast guards and navies, fisheries control, search and rescue, Arctic shipping management, insurers and commodity analysts. For Canada, with a long Arctic coastline and growing traffic in Arctic waters, satellite AIS is the only way to see ships in most of its maritime area. The first Canadian AIS nanosatellite, NTS (CanX-6), went from concept to launch in seven months and demonstrated the idea in orbit [PRANAJAYA2009].

---

## 6.2 The signal

### 6.2.1 Channels, GMSK and NRZI, HDLC framing

AIS uses two 25 kHz channels: AIS 1 at 161.975 MHz (channel 87B) and AIS 2 at 162.025 MHz (channel 88B) [ITU-M1371]. Ships alternate their transmissions between the two. The modulation is Gaussian minimum-shift keying (GMSK) at 9600 bit/s with a modulation index of 0.5 and a Gaussian filter bandwidth–time product of 0.4 at the transmitter [ITU-M1371]. Data are NRZI-encoded, so a 0 is sent as a change of frequency and a 1 as no change, which makes the demodulated stream insensitive to an inversion.

GMSK suits AIS because its envelope is constant, so a ship's transmitter can run its power amplifier in saturation, and because its spectrum is compact. The simulation of Figure 6.1 gives a 99 % power bandwidth of 9.44 kHz for BT = 0.4, 0.98 times the bit rate. Adding the ±3.81 kHz maximum Doppler of EOSAT-1 (Chapter 2) gives a span of 17.1 kHz, inside the 25 kHz channel. The independent check is the limit of large BT, where GMSK becomes MSK and the 99 % bandwidth rises to about 1.18 times the bit rate (11.3 kHz); the Gaussian filter narrows the spectrum, as it should. The script also confirms that each bit advances the phase by exactly π/2, the defining property of a modulation index of 0.5.

![Figure 6.1](figures/out/fig_P2_6_1_gmsk.png)

**Figure 6.1** — Simulated AIS burst, GMSK with BT = 0.4 at 9600 bit/s. Left: spectrum without Doppler and with the largest EOSAT-1 Doppler shift, against the 25 kHz channel. Right: eye diagram of the instantaneous frequency, peak deviation ±2.4 kHz.
*[Source: script `figures/scripts/fig_P2_6_1_gmsk.py`; occupied bandwidth from `analysis/ch06_ais.py`, section G.]*

Each transmission occupies one slot of 26.67 ms, 256 bits at 9600 bit/s (Figure 6.2). It begins with an 8-bit ramp-up, a 24-bit training sequence of alternating bits for the receiver's timing and frequency recovery, and an HDLC start flag (01111110). Then come the data (168 bits for the position reports of messages 1, 2 and 3), a 16-bit CRC, an end flag, and a 24-bit buffer that absorbs bit stuffing and propagation delay [ITU-M1371]. The radio is therefore on for at most 232 bits, 24.17 ms, and silent for the last 2.5 ms of the slot. The 2.5 ms of guard corresponds to 750 km of propagation distance. HDLC bit stuffing inserts a 0 after five consecutive 1s in the data so that the flag pattern cannot occur inside a frame; the buffer allows for the bits this adds.

![Figure 6.2](figures/out/fig_P2_6_2_slots.png)

**Figure 6.2** — Top: the 256-bit AIS slot carrying a 168-bit position report. Bottom: arrival times at EOSAT-1 of three transmissions. A ship at the horizon transmitting in slot k arrives 7.0 ms after a ship near nadir in the same slot, and overlaps a nadir ship's transmission in slot k+1.
*[Source: script `figures/scripts/fig_P2_6_2_slots.py`, redrawn from the slot structure of ITU-R M.1371 [ITU-M1371]; delays from `analysis/ch06_ais.json`.]*

### 6.2.2 SOTDMA and why it breaks from orbit

Each channel is divided into frames of one minute holding 2250 slots, synchronised to UTC from GNSS [ITU-M1371]. A Class A transponder uses self-organising time-division multiple access (SOTDMA): it listens to the channel, builds a map of the slots its neighbours have announced they will use, picks free slots for its own future reports and announces them in its messages. Within radio range of each other, ships therefore avoid each other's slots.

The organisation is local. Two ships 500 km apart cannot hear each other and may choose the same slot without either knowing. A satellite at 513 km sees a disc of radius 2475 km (Chapter 2, NUMBERS H2) containing hundreds of such self-organised cells, each reusing the same 2250 slots. To the satellite, slot choices in different cells are independent, and two ships in different cells transmit in the same slot whenever their choices coincide.

Propagation delay adds a second effect. A ship at nadir is 513 km away and its signal arrives 1.71 ms after transmission; a ship at the horizon is 2608 km away and its signal arrives 8.70 ms after transmission. The 6.99 ms spread is 67 bit periods, almost three times the 2.5 ms guard. So a transmission in slot k from a distant ship can overlap a transmission in slot k+1 from a near ship, and the satellite loses messages to its neighbours' slots as well as to its own (Figure 6.2, bottom). From 950 km, the altitude of the ITU study, the spread is 8.86 ms.

### 6.2.3 Long-range message 27 and channels 75 and 76

Report ITU-R M.2169 describes the measures adopted to improve satellite detection [ITU-M2169], of which the most effective is a dedicated long-range broadcast. Class A transponders transmit message 27, a short position report with 96 data bits, on two further channels: 75 (156.775 MHz) and 76 (156.825 MHz), used for nothing else. The message is short enough that the transmission lasts about 160 bits including ramp, training, flags and CRC, 16.7 ms, which leaves a guard of 10 ms, larger than the 6.99 ms delay spread at 513 km. On those channels a satellite sees only same-slot collisions, and the low repetition rate keeps those rare. Section 6.3.4 quantifies the gain.

---

## 6.3 Satellite detection

### 6.3.1 Ships in view and slots per frame

With $N$ ships in the footprint, each reporting every $\Delta T$ seconds and alternating between channels, each channel carries $N \cdot 60 / (2\Delta T)$ messages per minute in 2250 slots. Report ITU-R M.2084 uses an average Class A reporting interval of about 7 s for its capacity figures [ITU-M2084], so each ship sends 4.29 messages per minute on each channel. At $N$ = 525 the channel is fully loaded on average (one message per slot); above that every slot carries more than one message on average and almost every message collides.

### 6.3.2 A collision model with delay spread and capture

Let the wanted ship be at Earth central angle $\theta_0$ from the sub-satellite point, at slant range $d_0$ and delay $\tau_0 = d_0/c$, and let another ship be at $\theta_1$ with delay $\tau_1$. The wanted message occupies the interval $[\tau_0, \tau_0 + T_{tx}]$ of slot $k$, with $T_{tx}$ = 24.17 ms. The other ship's message in slot $k + j$ overlaps it if

$$|j T_{slot} + \tau_1 - \tau_0| < T_{tx}$$

For $j = 0$ this always holds. For $j = +1$ it holds when $\tau_1 - \tau_0 < -(T_{slot} - T_{tx})$, that is when the other ship is closer by more than the 2.5 ms guard; for $j = -1$ when it is farther by more than the guard. Larger $|j|$ never overlaps, because the delay spread is smaller than a slot. The number of slots in which one other ship can hit the wanted message is therefore

$$v(\theta_0, \theta_1) = 1 + \mathbb{1}[\tau_1 - \tau_0 > T_g] + \mathbb{1}[\tau_1 - \tau_0 < -T_g]$$

A collision is survived if the wanted signal exceeds the interferer by the capture ratio, 10 dB at 20 % packet error rate in Report M.2084 [ITU-M2084]. Writing $P(\theta)$ for the received power, an interferer is harmless if $P(\theta_0) - P(\theta_1) \geq 10$ dB. Each other ship occupies a given slot of one channel with probability $m/2250$, where $m$ is its message rate per channel per minute, so the number of harmful overlaps is Poisson with mean

$$\mu(\theta_0) = (N-1)\,\frac{m}{2250}\,\int v(\theta_0,\theta_1)\,\mathbb{1}\left[P(\theta_0)-P(\theta_1) < 10\ \mathrm{dB}\right] w(\theta_1)\, d\theta_1$$

with $w(\theta_1) \propto \sin\theta_1$ the distribution of ships uniform over the spherical cap. The message succeeds with probability $p(\theta_0) = e^{-\mu(\theta_0)}$.

A ship is detected in a pass if at least one of its messages succeeds. A ship at cross-track central angle $\psi$ stays in view while the along-track angle $\alpha$ satisfies $\cos\psi \cos\alpha \geq \cos\lambda$, with $\lambda$ = 22.26° the footprint half-angle. Summing over its messages, at rate $2m/60$ per second on the two channels,

$$P_d(\psi) = 1 - \exp\left[\frac{2m}{60}\int \ln\left(1 - p(\theta(t))\right) dt\right]$$

and the fraction of ships detected in one pass is the average of $P_d(\psi)$ over ships spread uniformly across the swath. Ships near the ground track stay in view for up to 703 s at 513 km and are seen near nadir; ships near the edge of the swath are seen for a short time and only at long range. The mean visibility over the swath is 559 s.

### 6.3.3 Checking the model against Report ITU-R M.2084

Report M.2084 is the open benchmark. It assumes Class A ships only, a mean reporting interval of 7 s, a 950 km polar orbit, a footprint radius of 3281 km, an antenna with 6 dBi at nadir, a capture ratio of 10 dB and a fixed visibility of 818 s for a ship at 40° N [ITU-M2084]. Its analytic model takes a single-message success probability $P_{1,1} = 1 - k(\tau/\Delta T)/2$ against one other ship, with $\tau$ = 26.7 ms and a collision factor $k$ ≈ 1.6 that accounts for overlap of two slots, raises it to the power $N-1$, and detects a ship if one of $M = T_{vis}/\Delta T$ messages succeeds. Its result is that 80 % of ships are detected in a single pass with 1420 ships in view [ITU-M2084].

The check runs in two steps.

1. *The published method with the published inputs.* With $\tau$ = 26.7 ms, $\Delta T$ = 7 s, $k$ = 1.6 and 818 s, $P_{1,1}$ = 0.99695, $M$ = 116.9, and the 80 % capacity is 1405 ships, 1.0 % below the published 1420. The difference is within the rounding of the report's inputs.
2. *This chapter's model on the same geometry.* With the M.2084 reporting rate, altitude and capture ratio, but with the overlap factor and visibility computed from the geometry instead of fixed, the 80 % capacity is 1527 ships, 7.5 % above the published value. The geometric overlap factor averaged over the footprint is 1.48 at 950 km, below M.2084's 1.6, and the swath-averaged visibility is 821 s, close to the report's 818 s. The model's slightly smaller overlap factor explains most of the difference.

A third, independent check tests the analytic integral against a Monte Carlo simulation that draws ship positions, slot occupancy and arrival times explicitly. At 513 km the single-message success probability is 0.2887 analytically and 0.2893 by Monte Carlo (40 000 trials) for 500 ships, and 0.0262 against 0.0262 for 1500 ships. The analytic model is therefore an exact evaluation of its own assumptions, and the comparison with M.2084 tests the assumptions.

### 6.3.4 Doppler and time of arrival as discriminants

Two messages that overlap in time are not always lost. If they arrive with different Doppler shifts, which they do whenever the two ships are at different along-track positions, a receiver that estimates frequency can separate them partly. The frequency resolution available from one transmission is about $1/T_{tx}$ = 41 Hz, and the Doppler span across the footprint is 7.6 kHz, so in principle about 184 distinguishable frequency cells exist. Arrival-time differences of a few bit periods also allow a receiver that tracks two training sequences to separate the stronger message and subtract it. These techniques, applied on board or on the ground to IQ snippets (Chapter 5), recover part of the collided traffic. They need computation and, on the ground, downlink capacity that EOSAT-1 does not have for routine use (Chapter 5, Worked Example 5.1).

#### Worked Example 6.1 — Ships in view and detection probability over the North Atlantic and the Canadian Arctic

*Inputs.* Altitude 513.0 km and Earth radius 6371.0 km (`orbit.yaml`). Slot structure: 2250 slots per minute, 256 bits per slot, 24-bit buffer [ITU-M1371]. Mean Class A reporting interval 7 s and capture ratio 10 dB [ITU-M2084]. Spacecraft antenna 0 dBi (E2, the H1 budget), so received power falls as $20\log_{10} d$. Ship counts in the 513 km footprint: Canadian Arctic in summer 150, North Atlantic 1500, busy regional sea 3000 [ASSUMPTION: scenario values chosen to bracket the M.2084 capacity; replace with counts from an open AIS archive].

*Method.* The model of §6.3.2 evaluated over the swath, after the checks of §6.3.3.

*Result.* The 80 % single-pass capacity at 513 km is 1542 ships, against 1527 at 950 km with the same model. Table 6.1 gives the scenarios and Figure 6.3 the full curve.

**Table 6.1** — Single-message success and single-pass detection probability at 513 km (script `ch06_ais.py`, sections B and D).

| Scenario | Ships in view | Single-message success | Ships detected in one pass |
|---|---|---|---|
| Canadian Arctic, summer | 150 | 0.688 | > 0.9999 |
| North Atlantic | 1500 | 0.026 | 0.826 |
| Busy regional sea | 3000 | 0.0011 | 0.078 |

![Figure 6.3](figures/out/fig_P2_6_3_detection.png)

**Figure 6.3** — Probability of detecting a ship in one pass, against the number of ships in view, at 513 km and at 950 km, with the single-message success probability at 513 km. The point marks the 80 % capacity of Report ITU-R M.2084.
*[Source: script `figures/scripts/fig_P2_6_3_detection.py`, data `analysis/ch06_ais.json`.]*

*Sanity checks.* (a) Limiting case: as $N \to 1$ the message success tends to 1 and every ship is detected. (b) Capture matters little with a 0 dBi antenna: removing it lowers the 513 km capacity from 1542 to 1505 ships, because the received power varies by only 14.1 dB across the footprint and few pairs of ships differ by 10 dB. (c) The 513 km and 950 km capacities are almost equal although the 950 km footprint is 1.74 times larger in area. The reason is that the capacity is expressed in ships in view: the higher orbit sees the same number of ships spread over a larger area, keeps each in view longer and has a larger delay spread, and the effects nearly cancel. For a fixed ship density the lower orbit has fewer ships in view and does better.

*Interpretation.* Over the Canadian Arctic the receiver is not collision-limited: two out of three messages arrive clean and every ship is detected on every pass. Over the North Atlantic at 1500 ships in view the payload detects 83 % of ships on a pass while decoding only 2.6 % of messages. In a busy regional sea the payload sees fewer than one ship in ten per pass. The sensitivity of these figures to ship density is steep: holding the North Atlantic density fixed (7.9 × 10⁻⁵ ships per km²), the 80 % point is reached at an altitude of 528 km, so a satellite only 15 km higher than EOSAT-1 would fall below it.

*Design-review finding P2-DR-08.* EOSAT-1/AIS on AIS 1 and AIS 2 alone reaches its 80 % single-pass capacity at about 1540 ships in view, which a busy ocean area reaches. The EOSAT-1/AIS concept (E1) lists channels 75/76 as an option. Options: (1) make the long-range channels part of the baseline, which costs four more DDC chains in all (Chapter 5: 74.9 M MAC/s more, within the FPGA estimate) and no hardware; (2) rely on multi-pass accumulation, which raises the fraction of ships seen per day but not per pass; (3) on-ground de-collision of IQ snippets, which the downlink cannot carry routinely (P2-DR-06). Recommendation: option 1. Under an assumed rate of one message 27 per 3 min on each long-range channel, the single-message success at 1500 ships is 0.80 and the single-pass detection probability rises above 0.9999; at 3000 ships it is 0.998. NorSat-1's in-orbit data show the same direction: long-range messages, about 5 % of its traffic, allowed about 20 % more ships to be detected globally, and in the Mediterranean the median count of ships per day rose by 61 % [ERIKSEN2019].

---

## 6.4 Receiver design

### 6.4.1 Front end and antenna diversity

The front end of EOSAT-1/AIS (E3) is an LNA with a noise figure of 0.75 dB [MC-PSA4] behind each antenna, a SAW preselector after the LNA, and an AD9361-class transceiver tuned to 162 MHz (Chapters 2, 4 and 5). Its noise temperature, dominated by the 290 K of the Earth seen by the antenna, is 344.7 K with the LNA alone and 371.3 K with cable and filter (Chapter 2).

The two monopoles of E2, one along +X and one along +Z, differ in pattern and in polarisation. Chapter 3 shows that the +Z monopole has its null at nadir and its maximum towards the limb, while the +X monopole covers nadir and the along-track limb unevenly. Their combination fills the footprint more evenly than either alone. Polarisation is the larger effect. The ship antennas are vertical whips, the spacecraft antennas are linear and fixed to the body, and Faraday rotation in the ionosphere turns the plane of polarisation of a VHF wave by a large and varying angle (D3, *Space Environment*), so the polarisation mismatch on each branch is effectively random from message to message. The budget of Chapter 2 uses its average, 3 dB; a message whose polarisation is crossed on one antenna is often matched on the other.

#### Worked Example 6.2 — Diversity gain of two orthogonal monopoles

*Inputs.* The footprint, ship EIRP 37.97 dBm and noise of H1; half-wave dipole patterns of peak directivity 2.15 dBi for both monopoles (Chapter 3); polarisation loss $\cos^2\chi$ with $\chi$ uniformly random and independent on each antenna for each message [ASSUMPTION: ionospheric Faraday rotation randomises the plane of polarisation at VHF]; required C/N 10 dB (NUMBERS A3) and capture ratio 10 dB; mean reporting interval 7 s.

*Method.* Monte Carlo, 30 000 messages per case. For each wanted message the script draws its ship's position, the number of interferers in the three slots that can overlap it, their positions and arrival times, and all polarisation angles. It computes the C/N and the signal-to-interference ratio (against the power sum of all overlapping interferers) on each antenna separately, and counts a success on an antenna if both exceed 10 dB. Selection diversity succeeds if either antenna succeeds.

*Result.* Table 6.2.

**Table 6.2** — Message success with one and two antennas (script `ch06_ais.py`, section E).

| Ships in view | +X monopole only | +Z monopole only | Both, selection diversity | Ratio both / +X |
|---|---|---|---|---|
| 150 | 0.636 | 0.654 | 0.752 | 1.18 |
| 1500 | 0.0448 | 0.0348 | 0.0599 | 1.34 |
| 3000 | 0.0028 | 0.0016 | 0.0038 | 1.33 |
| 1500, fixed 3 dB polarisation | 0.0299 | 0.0228 | 0.0300 | 1.00 |

*Sanity checks.* (a) With polarisation held fixed at its 3 dB average, the diversity gain disappears (ratio 1.00): pattern differences alone barely change which messages survive collisions, so the gain in the other rows comes from polarisation. (b) The ratio grows with traffic, as the diversity gain should when the limit is interference rather than noise: with few ships, losses come from polarisation nulls on the single antenna; with many, the second antenna offers a second, partly independent signal-to-interference ratio. (c) Benchmark against flight data: NorSat-1, with two orthogonal monopoles, decoded 1.83 times as many messages per day with both antennas as with one over the Mediterranean and 1.64 times over the North Atlantic, while the count of distinct ships rose by factors of 1.51 and 1.01 [ERIKSEN2019]. The model predicts a message ratio of 1.33 to 1.34 in busy conditions, the right direction and about half of the measured increase. The real receiver also benefits from fading and from multipath on the spacecraft body that the model omits. The model's ship ratio, from the per-pass detection formula with about 80 messages per ship per pass, is 1.02 at 1500 ships and 1.28 at 3000, which reproduces the flight pattern: diversity adds many messages but few new ships unless the area is saturated.

*Design-review finding P2-DR-07.* EOSAT1_EXTENSIONS E2 states that NorSat-1 "roughly doubled its ship count over one antenna in a busy area" [ERIKSEN2019]. The paper's Table 4 gives a factor of 1.51 in ships and 1.83 in messages for the Mediterranean, and 1.01 in ships over the North Atlantic. Option: amend E2's reasoning to "increased messages by a factor of about 1.8 and ships by about 1.5 in the Mediterranean"; the design choice of two monopoles stands.

### 6.4.2 Demodulation, de-collision and reprocessing on the ground

The demodulator works on the 48 kS/s channel stream of Chapter 5 (five samples per bit). It detects the training sequence and start flag, estimates the frequency offset (up to ±3.81 kHz of Doppler plus the oscillator error of ship and satellite) and the symbol timing, demodulates GMSK either with a frequency discriminator or coherently, NRZI-decodes, removes HDLC bit stuffing and checks the CRC. Messages that pass the CRC become decoded records (48 bytes, E5). The CRC is the only integrity check AIS has: a demodulator that tries many hypotheses on a collided burst raises the chance that a corrupted message passes by accident, so aggressive multi-hypothesis decoding needs a plausibility check on the content (is the position consistent with the ship's last known track?).

Ground reprocessing goes further. With IQ snippets of collided bursts, a ground processor can estimate the stronger signal, regenerate it, subtract it and decode the weaker one, or use both antennas' snippets jointly. Chapter 5 showed that EOSAT-1 can downlink snippets for about 3 % of all bursts after the decoded records, so ground de-collision is a calibration and research mode for this payload. The open-source decoder AIS-catcher implements a dual-channel software receiver that runs on recordings and is the reference decoder for the labs of Appendix D [AISCATCHER]; GNU Radio provides the flowgraph framework for the channeliser [GNURADIO].

---

## 6.5 Flown missions

Three open sources trace the development of small-satellite AIS. NTS (CanX-6), a nanosatellite carrying a COM DEV AIS receiver, was conceived, built and launched in seven months, and showed that a nanosatellite could detect AIS from orbit [PRANAJAYA2009]. AISSat-1, a Norwegian nanosatellite for the high-latitude waters of Norway, gave the early operational results from a single monopole and a two-channel receiver [NARHEIM2011]. NorSat-1 and NorSat-2, Norwegian microsatellites in 590–630 km sun-synchronous orbits, carry a four-channel receiver that runs continuously on AIS 1 to AIS 4 and supports up to four antennas [ERIKSEN2019]. On 6 August 2017 NorSat-1 decoded 1 472 273 messages from 50 864 distinct ships, 2.8 times the messages of AISSat-2 and about 78 % more ships [ERIKSEN2019].

The NorSat paper also shows the limits of satellite AIS in dense traffic. Over the North Atlantic, the four Norwegian satellites together observed 517 ships per day in its reference area, and over the Mediterranean 2203; in the Mediterranean, 58 % of the ships NorSat-1 saw were seen only once in a day [ERIKSEN2019]. These figures, from receivers with more channels and better antennas than EOSAT-1/AIS, are consistent with the collision-limited behaviour of Figure 6.3.

---

## 6.6 EOSAT-1/AIS performance

### 6.6.1 Coverage of the Canadian Arctic

EOSAT-1's sun-synchronous orbit crosses high latitudes on every revolution, and the AIS receiver sees to the horizon. Worked Example 6.3 computes how often the payload covers a point in the Beaufort Sea and how quickly a detection there reaches the ground.

#### Worked Example 6.3 — Revisit of the Beaufort Sea and detection latency

*Inputs.* EOSAT-1 TLE and the five ground stations with their 5° masks (`orbit.yaml`); target at 70° N, 135° W, in the Beaufort Sea north of the Mackenzie Delta [choice]; receiver horizon at 0° elevation.

*Method.* The TLE is propagated with SGP4 for 48 h at 10 s steps. The script computes the elevation of EOSAT-1 from the target and from each station, the passes over the target, the gaps between them, and for every instant at which the target is in view the time until any station is in view (the latency of a detection whose record is downlinked at the first contact).

*Check.* The same code with Inuvik's coordinates and 5° mask gives 10.5 passes per day, the value in the O1 number log.

*Result.* Figure 6.4 shows the ground track, the target's visibility circle and the northern stations. The target is in view on 12.5 passes per day (10.5 above 5°), each lasting 9.4 min on average, for a total of 118 min per day (8.2 % of the time). The median gap between passes is 83 min; the longest gap in 48 h is 383 min, because sun-synchronous passes at 70° N group around two local times. For 81 % of the time that the target is in view, a ground station (almost always Inuvik, about 200 km south-east of the target) is in view at the same moment, so the median latency of a detection over the Beaufort Sea is zero and the 95th percentile is 41 min. For a detection made anywhere on the orbit the mean wait for the next contact is 16.6 min, the median 13.5 min and the maximum 78.3 min, close to the 79.3 min maximum gap of the O1 number log.

![Figure 6.4](figures/out/fig_P2_6_4_arctic.png)

**Figure 6.4** — EOSAT-1 ground track for 24 h north of 40° N (polar azimuthal projection), the visibility circle of the Beaufort Sea target at 0° elevation, and the three northern ground stations.
*[Source: script `figures/scripts/fig_P2_6_4_arctic.py`, SGP4 from `orbit.yaml`.]*

*Sanity checks.* (a) Coverage fraction: a satellite whose footprint covers 3.73 % of the Earth (H2) spends more than that fraction over a 70° N point because its ground tracks converge towards the pole; 8.2 % is plausible. (b) The latency maximum agrees with the station network's maximum gap.

*Interpretation.* The station network chosen for an optical mission happens to suit an Arctic AIS mission well: Inuvik sits beside the Beaufort Sea, and records from that area can be downlinked in the same pass in which they are made, provided the HIGH or LOW slot of that pass is not taken by imagery (Chapter 15).

### 6.6.2 End-to-end budget with diversity

Combining Chapters 2, 3 and this chapter, the EOSAT-1/AIS link closes at the horizon with 9.3 dB of margin over a 10 dB required C/N on a 0 dBi antenna (NUMBERS H1), and the two-monopole diversity raises the message success in busy traffic by a factor of about 1.33 (Worked Example 6.2). The payload's performance is therefore set by collisions everywhere except over the emptiest seas: in the Canadian Arctic the link and the antennas are what matter, while over the North Atlantic the slot capacity and the long-range channels matter.

---

## 6.7 Products and users

The primary product is the decoded-record stream: one 48-byte record per message, with receive time, channel, Doppler, received power and quality tags (E5). From it the ground segment builds a ship-position product (latest position per MMSI with time), tracks (time-ordered positions per MMSI), and statistics (ships per area per day, messages per ship). The receive time and Doppler in each record support a check that is impossible with the message content alone: a position report whose Doppler and arrival time are inconsistent with the stated position is either corrupted or false, which is the basis of AIS spoofing detection (Chapter 8 develops the geolocation that does this).

Latency is set by the ground network and the downlink plan. Worked Example 6.3 gives the physical lower bound: a median of 13.5 min after detection for a record from anywhere and zero for a record from the Beaufort Sea, if the next pass is used for AIS. Users of fisheries and environmental products accept hours; search and rescue and maritime security want minutes. A mission that wants to serve the second group plans AIS playback on every pass and keeps LOW-rate downlink of the most recent records as the default.

AIS messages are broadcast openly for safety, but the aggregated picture has commercial and security value. Data policy, licensing of a receive-only payload and the handling of personal information (small vessels can identify their owners) are treated in Chapter 1 §1.4.3, Chapter 15 and L1, *Space Law, Licensing and Export*.

---

## Summary

AIS packs 168-bit position reports into 26.67 ms slots on two 25 kHz VHF channels, with GMSK at 9600 bit/s and a 99 % bandwidth of 9.44 kHz. SOTDMA organises slots locally, so a satellite that sees hundreds of cells receives independent slot choices, and the 6.99 ms propagation-delay spread at 513 km makes messages overlap their neighbours' slots as well. A collision model with delay spread and capture reproduces Report ITU-R M.2084's 80 % single-pass capacity to within 7.5 %, and its published method to within 1.0 %. At 513 km EOSAT-1/AIS detects every ship over the Canadian Arctic, 83 % of ships on a pass at 1500 ships in view, and 8 % at 3000. Two orthogonal monopoles raise message success in busy traffic by about a third through polarisation diversity, in line with NorSat-1's flight data. The long-range channels 75 and 76, whose short message fits inside the delay spread, restore detection in busy seas and are recommended for the baseline. The network gives a median latency of 13.5 min from anywhere, and zero over the Beaufort Sea when Inuvik is in view.

---

## Problems

**6.1** A ship reports every 10 s, alternating channels. How many messages does it send in 12 h, and what fraction must be received for one position per 12 h? Repeat for the 7 s mean interval of M.2084. *Answer: 4320 messages, 2.3 × 10⁻⁴; 6171 messages.*

**6.2** Using the model of §6.3.2 (or Figure 6.3), what fraction of ships does EOSAT-1/AIS detect in one pass with 3000 ships in view? *Answer: 0.078.*

**6.3** Explain why message 27 on channels 75/76 suffers only same-slot collisions at 513 km, and compute its single-message success at 1500 ships in view for one message per 3 min per channel. *Answer: transmission 16.7 ms, guard 10.0 ms > 6.99 ms delay spread; success 0.80.*

**6.4** For a fixed ship density of 7.9 × 10⁻⁵ km⁻² (1500 ships in the 513 km footprint), find the altitude at which single-pass detection falls to 80 %. *Answer: 528 km.*

**6.5** What frequency resolution does one AIS transmission allow, and how many such cells span the Doppler range of EOSAT-1? *Answer: about 41 Hz; about 184 cells across 7.6 kHz.*

**6.6** Using the five-station network, what is the mean time from a detection at a random point of the orbit to the next ground contact? *Answer: 16.6 min (median 13.5 min, maximum 78.3 min).*

**6.7** Reproduce the M.2084 capacity with its own formula: $\tau$ = 26.7 ms, $\Delta T$ = 7 s, $k$ = 1.6, 818 s visibility, 80 % detection. *Answer: 1405 ships (published 1420).*

**6.8** Compute the arrival-time spread of AIS messages across the footprint at 513 km and at 950 km, in milliseconds and in bit periods. *Answer: 6.99 ms (67 bits); 8.86 ms (85 bits).*

**6.9** Run AIS-catcher [AISCATCHER] on a synthesised file with known content (Appendix D) and on a noise-only file. State the pass criterion of each run. *Answer: all generated messages decoded with no false decodes on the first; zero decodes on the second.*
