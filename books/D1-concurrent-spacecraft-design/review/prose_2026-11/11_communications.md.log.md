# Prose rewrite change log: 11_communications.md

Agent P1b, 2026-11-29. 33 changes, in document order. Each BEFORE/AFTER gives the full sentence(s) affected.

### Learning objectives
- BEFORE: Vendor products named in this chapter are representative examples, not endorsements; prices and licensing fees are indicative (2026).
- AFTER: Vendor products named in this chapter are representative examples and are not endorsed; prices and licensing fees are indicative (2026).

### 11.1 The link budget concept
- BEFORE: Every gain and every loss from transmitter to receiver is tallied in **decibels (dB)** to determine whether the link "closes" — meaning the received signal is strong enough to decode with an acceptable error rate.
- AFTER: Every gain and every loss from transmitter to receiver is tallied in **decibels (dB)** to determine whether the link "closes", that is, whether the received signal is strong enough to decode with an acceptable error rate.

### 11.1 The link budget concept
- BEFORE: The fundamental question: **does the received signal have enough energy per bit, relative to the noise, to achieve the required bit error rate?** This is quantified by $E_b/N_0$ — the ratio of energy per information bit to noise spectral density.
- AFTER: The budget tests whether **the received signal has enough energy per bit, relative to the noise, to achieve the required bit error rate**. The measure is $E_b/N_0$, the ratio of energy per information bit to noise spectral density.

### 11.2 The complete link budget equation
- BEFORE: **Physical interpretation:** FSPL is not "energy absorption" — no energy is lost. It is the geometric spreading of radiated power over a sphere of radius $d$.
- AFTER: **Physical interpretation:** FSPL involves no absorption, and no energy is lost; it is the geometric spreading of radiated power over a sphere of radius $d$.

### 11.2 The complete link budget equation
- BEFORE: The $\lambda^2$ dependence arises because a receive antenna's effective aperture scales as $A_{\text{eff}} = G\lambda^2/(4\pi)$ — at higher frequencies the receive antenna "captures" less of the available flux (unless the antenna is physically larger).
- AFTER: The $\lambda^2$ dependence arises because a receive antenna's effective aperture scales as $A_{\text{eff}} = G\lambda^2/(4\pi)$, so at higher frequencies the receive antenna "captures" less of the available flux (unless the antenna is physically larger).

### 11.3 Antenna types — physics and selection
- BEFORE: **Figure 11.2** — Gain patterns at 2.25 GHz of a 3 m parabolic dish (35 dBi; narrow 3° main lobe, pronounced sidelobes) and an S-band patch antenna (6 dBi; broad, near-hemispherical lobe). The dish (here a ground-station antenna) must be pointed to within a fraction of its beamwidth — by its tracking mount on the ground, or by the AOCS for a high-gain antenna on a spacecraft; the patch
- AFTER: **Figure 11.2** — Gain patterns at 2.25 GHz of a 3 m parabolic dish (35 dBi; narrow 3° main lobe, pronounced sidelobes) and an S-band patch antenna (6 dBi; broad, near-hemispherical lobe). The dish (here a ground-station antenna) must be pointed to within a fraction of its beamwidth, by its tracking mount on the ground or by the AOCS for a high-gain antenna on a spacecraft; the patch

### 11.3.1 Antenna types for spacecraft
- BEFORE: At 437 MHz (UHF), $\lambda = 0.686$ m, so a monopole is 17.2 cm long — easily deployable from a CubeSat using a spring-loaded tape measure or nitinol wire.
- AFTER: At 437 MHz (UHF), $\lambda = 0.686$ m, so a monopole is 17.2 cm long and easily deployable from a CubeSat using a spring-loaded tape measure or nitinol wire.

### 11.3.1 Antenna types for spacecraft
- BEFORE: At S-band (2.25 GHz), a patch is approximately 40 × 40 mm — small enough to mount on a CubeSat face.
- AFTER: At S-band (2.25 GHz), a patch is approximately 40 × 40 mm, small enough to mount on a CubeSat face.

### 11.3.1 Antenna types for spacecraft
- BEFORE: At Ka-band, even a small dish provides high gain — but the beamwidth is so narrow that sub-degree pointing accuracy is essential. This is why Ka-band CubeSat links require a star-tracker and reaction-wheel AOCS (Chapter 10 §10.1).
- AFTER: At Ka-band, even a small dish provides high gain, but its beamwidth is so narrow that it needs sub-degree pointing accuracy. Ka-band CubeSat links therefore require a star-tracker and reaction-wheel AOCS (Chapter 10 §10.1).

### 11.4 Free-space path loss by band
- BEFORE: At a fixed slant range, higher-frequency bands lose more signal — but this is offset by the ability to use smaller, higher-gain antennas at higher frequencies.
- AFTER: At a fixed slant range, higher-frequency bands lose more signal, but this is offset by the ability to use smaller, higher-gain antennas at higher frequencies.

### 11.4.2 FSPL by band and geometry
- BEFORE: This is a significant loss and is why contact time at high elevations is much more valuable than contact time at low elevations.
- AFTER: This is a significant loss, so contact time at high elevations is worth much more than contact time at low elevations.

### 11.5.1 Band comparison table
- BEFORE: The effect scales approximately as $f^2$ — negligible below 4 GHz, significant above 10 GHz, and severe above 20 GHz.
- AFTER: The effect scales approximately as $f^2$: it is negligible below 4 GHz, significant above 10 GHz and severe above 20 GHz.

### 11.6.1 Modulation — how information becomes RF
- BEFORE: so each step up the family packs more bits into every hertz of bandwidth — at the price of states that sit closer together and need a stronger signal to tell apart:
- AFTER: so each step up the family packs more bits into every hertz of bandwidth, at the price of states that sit closer together and need a stronger signal to tell apart:

### 11.6.1 Modulation — how information becomes RF
- BEFORE: - **BPSK (binary PSK)** — two states, 0° and 180°:
- AFTER: - **BPSK (binary PSK).** Two states, 0° and 180°:

### 11.6.1 Modulation — how information becomes RF
- BEFORE: - **QPSK (quadrature PSK)** — four states, 90° apart:
- AFTER: - **QPSK (quadrature PSK).** Four states, 90° apart:

### 11.6.1 Modulation — how information becomes RF
- BEFORE: - **8PSK** — eight states:
- AFTER: - **8PSK.** Eight states:

### 11.6.1 Modulation — how information becomes RF
- BEFORE: - **16APSK** — sixteen states on two rings,
- AFTER: - **16APSK.** Sixteen states on two rings,

### 11.6.1 Modulation — how information becomes RF
- BEFORE: A QPSK signal can be seen as two BPSK signals on carriers 90° apart — the in-phase and quadrature components — each carrying half of the bits.
- AFTER: A QPSK signal can be seen as two BPSK signals on carriers 90° apart (the in-phase and quadrature components), each carrying half of the bits.

### 11.6.1 Modulation — how information becomes RF
- BEFORE: The horizontal distance between the uncoded and coded curves at a given BER is the coding gain — about 5.5 dB
- AFTER: The horizontal distance between the uncoded and coded curves at a given BER is the coding gain: about 5.5 dB

### 11.6.2 Forward error correction (FEC) — coding gain
- BEFORE: With LDPC coding, this drops to 2.0 dB — a coding gain of 8.5 dB.
- AFTER: With LDPC coding, this drops to 2.0 dB, a coding gain of 8.5 dB.

### 11.6.2 Forward error correction (FEC) — coding gain
- BEFORE: This means the channel data rate must be $R_{\text{channel}} = R_{\text{info}} / r$ — a rate-1/2 code requires twice the channel bandwidth for a given information rate.
- AFTER: The channel data rate must therefore be $R_{\text{channel}} = R_{\text{info}} / r$, so a rate-1/2 code requires twice the channel bandwidth for a given information rate.

### 11.6.3 Complete modulation and coding table
- BEFORE: This is the sweet spot: about 6.5–9 dB coding gain with manageable complexity. Many COTS S-band CubeSat transmitters (Endurosat, NanoAvionics, AAC Clyde Space — representative examples) offer
- AFTER: This combination gives about 6.5–9 dB of coding gain at manageable complexity. Many COTS S-band CubeSat transmitters (representative examples are Endurosat, NanoAvionics and AAC Clyde Space) offer

### 11.7 Ground stations
- BEFORE: The ground-segment architecture as a whole — stations, networks, mission control and data systems — is the subject of Chapter 17.
- AFTER: The ground-segment architecture as a whole (stations, networks, mission control and data systems) is the subject of Chapter 17.

### 11.7.2 Contact geometry and pass duration
- BEFORE: sufficient for robust command links even with low-gain spacecraft receive antennas.
- AFTER: sufficient for reliable command links even with low-gain spacecraft receive antennas.

### 11.8.1 EOSat-3U — S-band downlink
- BEFORE: **Design insight:** The generous margin shows that the link is power-rich at 1 Mbit/s. The data rate could be raised considerably:
- AFTER: The generous margin shows that the link is power-rich at 1 Mbit/s, and the data rate could be raised considerably:

### 11.8.1 EOSat-3U — S-band downlink
- BEFORE: In practice the channel, not the power, is the limit.
- AFTER: In practice the channel bandwidth sets the limit.

### 11.8.2 Returning to UniSat-1: UHF link budget at 437 MHz and 9600 bit/s
- BEFORE: Below the 3 dB requirement — the link does not meet the specification**
- AFTER: Below the 3 dB requirement, so the link does not meet the specification**

### 11.8.2 Returning to UniSat-1: UHF link budget at 437 MHz and 9600 bit/s
- BEFORE: = **+8.3 dB** — meets the requirement, but the Faraday fades remain.
- AFTER: = **+8.3 dB**, which meets the requirement, but the Faraday fades remain.

### 11.8.2 Returning to UniSat-1: UHF link budget at 437 MHz and 9600 bit/s
- BEFORE: = **+13.8 dB** — **Pass**; even uncoded the margin would be 8.3 dB.
- AFTER: = **+13.8 dB**. **Pass**; even uncoded the margin would be 8.3 dB.

### 11.8.2 Returning to UniSat-1: UHF link budget at 437 MHz and 9600 bit/s
- BEFORE: **This is why circular polarisation is mandatory for reliable UHF satellite links.**
- AFTER: **Circular polarisation is therefore mandatory for reliable UHF satellite links.**

### 11.8.2 Returning to UniSat-1: UHF link budget at 437 MHz and 9600 bit/s
- BEFORE: **The data budget does not close with a single ground station** — roughly eight passes a day are needed.
- AFTER: **The data budget does not close with a single ground station**: roughly eight passes a day are needed.

### 11.8.2 Returning to UniSat-1: UHF link budget at 437 MHz and 9600 bit/s
- BEFORE: **Key lesson from the UniSat-1 link budget:** UHF links are power-starved compared with S-band or X-band.
- AFTER: The UniSat-1 link budget shows that UHF links are power-starved compared with S-band or X-band.

### 11.9 Data budget
- BEFORE: If $C_{\text{downlink}} < V_{\text{gen}}$ on a sustained basis, the backlog grows without limit — the mission cannot sustain its data generation rate.
- AFTER: If $C_{\text{downlink}} < V_{\text{gen}}$ on a sustained basis, the backlog grows without limit and the mission cannot sustain its data generation rate.
