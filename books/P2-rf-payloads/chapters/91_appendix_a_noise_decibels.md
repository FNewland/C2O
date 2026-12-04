# Appendix A — Noise, Decibels and Link-Budget Reference

This appendix collects the formulae, constants and conversions used throughout the book, with the tables a payload engineer looks up most often. Every number in the tables is computed by `analysis/app_reference_tables.py`; the EOSAT-1 geometry is that of `orbit.yaml` (513 km altitude on the simulator's 6371 km sphere).

---

## A.1 Decibels

A power ratio $P_2/P_1$ in decibels is $10\log_{10}(P_2/P_1)$; a ratio of voltages or field strengths across the same impedance is $20\log_{10}(V_2/V_1)$. An absolute power carries its reference in the unit: dBW is relative to 1 W, dBm to 1 mW, so that $P_\mathrm{dBm} = P_\mathrm{dBW} + 30$. Gains of antennas are in dBi (relative to an isotropic radiator) or dBic for circular polarisation; dBd (relative to a half-wave dipole) is 2.15 dB less than dBi. Radar cross-section is in dBsm (relative to 1 m²) and normalised backscatter σ⁰ in dB (m²/m²).

Decibels add where linear quantities multiply. A chain of gains and losses in decibels is a sum; noise powers from independent sources must be added in linear units and converted back.

Table A.1 converts common power levels.

**Table A.1** — Power in watts and dBm.

| Power | dBm | Power | dBm |
|---|---|---|---|
| 1 fW (10⁻¹⁵ W) | −120.0 | 1 W | 30.0 |
| 1 pW (10⁻¹² W) | −90.0 | 2 W (S-band PA, nominal) | 33.0 |
| 1 mW | 0.0 | 5 W (S-band PA, high) | 37.0 |
| 100 mW | 20.0 | 12.5 W (AIS Class A) | 41.0 |
| | | 4 kW (ICEYE-class SAR peak) | 66.0 |

*[Source: `analysis/app_reference_tables.py`]*

---

## A.2 Thermal noise

**Boltzmann's constant** $k$ = 1.380 649 × 10⁻²³ J/K, exactly, which is −228.6 dBW/(K Hz).

**Noise power** available from a matched resistor at temperature $T$ in bandwidth $B$:

$$N = k T B$$

At the reference temperature $T_0$ = 290 K, $kT_0$ = −204.0 dBW/Hz = −174.0 dBm/Hz.

**Noise temperature and noise figure.** A two-port with effective input noise temperature $T_e$ has noise factor $F = 1 + T_e/T_0$ and noise figure $NF = 10\log_{10}F$. Conversely $T_e = T_0(F - 1)$.

Table A.2 converts between the two.

**Table A.2** — Noise figure and effective noise temperature (T₀ = 290 K).

| NF (dB) | $T_e$ (K) | | $T_e$ (K) | NF (dB) |
|---|---|---|---|---|
| 0.50 | 35.4 | | 35 | 0.49 |
| 0.75 | 54.7 | | 50 | 0.69 |
| 1.00 | 75.1 | | 75 | 1.00 |
| 1.50 | 119.6 | | 100 | 1.29 |
| 2.00 | 169.6 | | 150 | 1.81 |
| 3.00 | 288.6 | | 290 | 3.01 |
| 4.00 | 438.4 | | 500 | 4.35 |
| 6.00 | 864.5 | | 1000 | 6.48 |
| 10.00 | 2610.0 | | | |

**A passive loss** $L$ (linear, ≥ 1) at physical temperature $T_p$ has gain $1/L$ and noise temperature $T_e = (L - 1)T_p$; at $T_p = T_0$ its noise figure equals its loss in decibels.

**Friis cascade.** For stages with gains $G_i$ (linear) and noise temperatures $T_i$, referred to the input of the first stage:

$$T_e = T_1 + \frac{T_2}{G_1} + \frac{T_3}{G_1 G_2} + \cdots$$

**System noise temperature** at the antenna terminal: $T_\mathrm{sys} = T_\mathrm{ant} + T_e$, with $T_e$ the cascade from the antenna terminal onward (including any cable before the LNA). Chapter 2 builds the EOSAT-1/AIS cascade: 371.3 K for the E3 front end, 397.9 K with the pre-LNA low-pass filter of Chapter 4.

Table A.3 gives the noise power for the bandwidths and system temperatures used in the chapters.

**Table A.3** — Noise power at 290 K in the bandwidths used in this book, and in 25 kHz for several system temperatures.

| Bandwidth | Noise at 290 K (dBm) | | $T_\mathrm{sys}$ in 25 kHz | Noise (dBm) |
|---|---|---|---|---|
| 1 Hz | −174.0 | | 300 K | −129.8 |
| 25 kHz (AIS channel) | −130.0 | | 345 K | −129.2 |
| 2.046 MHz (GPS L1 C/A null-to-null) | −110.9 | | 400 K | −128.6 |
| 2.6 MHz (ADS-B, ITU-M2413) | −109.8 | | 600 K | −126.8 |
| 100 MHz (SAR range bandwidth) | −94.0 | | 1000 K | −124.6 |
| 1 GHz (radiometer channel) | −84.0 | | | |

*[Source: `analysis/app_reference_tables.py`]*

---

## A.3 Signal-to-noise quantities

Table A.4 defines the signal-to-noise measures used in the book and converts between them.

**Table A.4** — Signal-to-noise quantities and their conversions.

| Quantity | Definition | Conversion |
|---|---|---|
| C/N | carrier power / noise power in the receiver bandwidth $B$ | |
| C/N₀ (dB-Hz) | carrier power / noise spectral density | C/N₀ = C/N + 10 log B |
| Eb/N₀ | energy per bit / noise spectral density | Eb/N₀ = C/N₀ − 10 log $R_b$ = C/N + 10 log($B/R_b$) |
| G/T (dB/K) | antenna gain / system noise temperature | C/N₀ = EIRP − $L$ + G/T − k (all in dB) |

For AIS in a 25 kHz channel at 9600 bit/s, Eb/N₀ = C/N + 4.16 dB. Sensitivity in dBm is the noise in the bandwidth plus the required C/N: for EOSAT-1/AIS, −128.6 dBm + 9.9 dB = −118.8 dBm at 20 % PER (Chapter 14).

---

## A.4 Link budget

**Free-space path loss** for a range $d$ and wavelength $\lambda = c/f$:

$$L_\mathrm{fs} = \left(\frac{4\pi d}{\lambda}\right)^2, \qquad L_\mathrm{fs,dB} = 20\log_{10}\frac{4\pi d f}{c}$$

with $c$ = 299 792 458 m/s exactly.

**Received power** (emitter to satellite, Chapter 2):

$$P_r = \mathrm{EIRP} - L_\mathrm{pol} - L_\mathrm{fs} - L_\mathrm{atm} + G_r \quad \text{(dB)}$$

**Geometry** on a spherical Earth of radius $R_E$ for altitude $h$: Earth central angle to the horizon $\lambda_0 = \arccos(R_E/(R_E + h))$; horizon slant range $\sqrt{(R_E + h)^2 - R_E^2}$; slant range at elevation $\varepsilon$, $d = \sqrt{(R_E + h)^2 - R_E^2\cos^2\varepsilon} - R_E\sin\varepsilon$. For EOSAT-1 the horizon range is 2608 km and the nadir-to-horizon spread of path loss is 20 log(2608/513) = 14.12 dB at every frequency.

Table A.5 lists the free-space loss at nadir and at the horizon for the frequencies of the book.

**Table A.5** — Free-space path loss at EOSAT-1 nadir (513 km) and horizon (2608 km), and wavelength.

| Frequency | Wavelength (m) | Nadir (dB) | Horizon (dB) |
|---|---|---|---|
| AIS 161.975 MHz | 1.851 | 130.84 | 144.96 |
| UHF beacon 437.5 MHz | 0.685 | 139.47 | 153.59 |
| ADS-B 1090 MHz | 0.275 | 147.40 | 161.52 |
| GPS L1 1575.42 MHz | 0.190 | 150.60 | 164.72 |
| S-band 2200 MHz | 0.136 | 153.50 | 167.62 |
| X-band 9.65 GHz | 0.0311 | 166.34 | 180.46 |
| 183.31 GHz | 0.0016 | 191.91 | 206.04 |

*[Source: `analysis/app_reference_tables.py`; geometry from `orbit.yaml`]*

**Antenna relations.** Gain $G = 4\pi A_e/\lambda^2$ with effective area $A_e = \eta_a A$; half-power beamwidth of an aperture of size $D$ about $\lambda/D$ radians times a factor near 1 that depends on the illumination; polarisation mismatch between linear antennas at angle ψ, $\cos^2\psi$ (Chapter 3).

**Doppler.** $f_D = -(f/c)\,\dot{r}$; for EOSAT-1 the largest range rate on an overhead pass is 7.048 km/s, giving ±3.81 kHz at 161.975 MHz and ±25.6 kHz at 1090 MHz (NUMBERS H3).

---

## A.5 Receiver linearity

Table A.6 collects the linearity relations of Chapter 4.

**Table A.6** — Receiver linearity relations.

| Quantity | Relation |
|---|---|
| Input and output intercepts | OIP3 = IIP3 + G (dB) |
| Third-order product (input-referred) | $P_\mathrm{IM3} = 3P_\mathrm{in} - 2\,\mathrm{IIP3}$ (dBm) |
| Compression | IP1dB ≈ OP1dB − G + 1 (dB) |
| Spurious-free dynamic range | SFDR = $\frac{2}{3}$(IIP3 − N) (dB), N the noise floor in the channel |
| Cascaded IIP3 (linear powers) | $1/\mathrm{IIP3} = 1/\mathrm{IIP3}_1 + G_1/\mathrm{IIP3}_2 + G_1G_2/\mathrm{IIP3}_3 + \cdots$ |
| ADC ideal SNR | SNR = 6.02N + 1.76 dB for an N-bit full-scale sine [KESTER-MT003] |
| Processing gain of decimation | 10 log($f_s/2B$) for a bandwidth $B$ out of a Nyquist band $f_s/2$ |

---

## A.6 Radiometer and radar relations

**Rayleigh–Jeans brightness temperature**: power in bandwidth $B$ from a matched antenna viewing a scene at $T_B$, $P = kT_BB$.

**Radiometer equation** (total power): $\Delta T = T_\mathrm{sys}/\sqrt{B\tau}$; with gain fluctuations $\Delta G/G$, $\Delta T = T_\mathrm{sys}\sqrt{1/(B\tau) + (\Delta G/G)^2}$ (Chapter 9).

**SAR resolution**: slant range $c/(2B)$; azimuth $L/2$ for a stripmap antenna of length $L$ (times $v_g/v_s$ in orbit). **Minimum antenna area**: $A_\mathrm{min} = 4v\lambda R\tan\theta_i/c$. **NESZ**: Chapter 12 and Section 13.1.1.

**Y-factor**: $Y = (T_h + T_e)/(T_c + T_e)$; $T_e = (T_h - YT_c)/(Y - 1)$; $T_h = T_0(1 + \mathrm{ENR})$ (Chapter 14).

**Trihedral corner reflector** with inner edge $a$: peak σ = $4\pi a^4/(3\lambda^2)$ (Chapter 14).

---

## A.7 Constants used in the book

Table A.7 lists the constants the scripts use.

**Table A.7** — Physical constants and reference values used in the book.

| Constant | Value | Note |
|---|---|---|
| Speed of light $c$ | 299 792 458 m/s | exact (SI) |
| Boltzmann constant $k$ | 1.380 649 × 10⁻²³ J/K | exact (SI) |
| Reference temperature $T_0$ | 290 K | noise-figure definition |
| Earth gravitational parameter μ | 398 600.4418 km³/s² | as in the volume's scripts |
| Earth radius (simulator sphere) | 6371.0 km | `orbit.yaml` earth_radius_km |
| WGS-84 equatorial radius, flattening | 6378.137 km, 1/298.257 223 563 | geodetic sites (Chapters 5–8, 15) |
| EOSAT-1 altitude | 513.0 km | `orbit.yaml` altitude_km |
| EOSAT-1 orbital speed | 7.616 km/s | from the TLE mean motion 15.24 rev/day |
| GPS L1 carrier / C/A chipping rate | 1575.42 MHz / 1.023 Mchip/s | [ISGPS200] |
