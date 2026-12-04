# Appendix A — Decibels, Constants and Units

Radio engineering is done in decibels because the quantities it multiplies (powers, gains, losses, noise temperatures, bandwidths) span twenty orders of magnitude, and multiplication becomes addition in logarithms. This appendix collects the forms used in the book, the constants and the conversion factors. Every constant below that is not an exact definition is computed by `analysis/a_units.py`, so a reader can check the last digit.

## A.1 Decibel forms

A ratio of powers $P_2/P_1$ expressed in decibels is $10\log_{10}(P_2/P_1)$. A ratio of amplitudes (voltages, currents, field strengths) across the same impedance is $20\log_{10}(V_2/V_1)$, because power goes as amplitude squared. A decibel value becomes an absolute level when the reference is named in a suffix.

**Table A.1** — Decibel units used in this book.

| Unit | Reference | Typical use |
|---|---|---|
| dB | a ratio, no reference | gain, loss, margin, $E_b/N_0$ |
| dBW | 1 W | transmitter power, EIRP |
| dBm | 1 mW | receiver levels, RSSI, sensitivity |
| dBi | an isotropic radiator | antenna gain, linear polarisation |
| dBic | an isotropic radiator, circularly polarised | patch and helix gain |
| dBK | 1 K | system noise temperature |
| dB/K | 1 K⁻¹ | figure of merit G/T |
| dB-Hz | 1 Hz | carrier-to-noise density $C/N_0$ |
| dBW/Hz, dBm/Hz | 1 W/Hz, 1 mW/Hz | noise and power spectral density |
| dB(W/m²) | 1 W/m² | power flux-density at the Earth (Chapter 15) |
| dBµV, dBµA | 1 µV, 1 µA | conducted emission (Chapter 13) |
| dBµV/m | 1 µV/m | radiated field strength (Chapter 13) |
| dBc | the carrier power | harmonics, spurious outputs, phase noise |

Two traps recur. A decibel quantity is added to another only if one of them is a ratio: dBW plus dB is dBW, but dBW plus dBW has no meaning. The conversion between dBW and dBm is 30 dB: 2.0 W is 3.01 dBW and 33.01 dBm.

## A.2 Constants

**Table A.2** — Physical constants in the forms used in link budgets.

| Quantity | Value | Note |
|---|---|---|
| Speed of light $c$ | 299 792 458 m/s | exact |
| Boltzmann constant $k$ | 1.380 649 × 10⁻²³ J/K | exact (SI 2019) |
| $10\log_{10}k$ | −228.60 dBW/(K·Hz) | the "−228.6" of every budget |
| Reference temperature $T_0$ | 290 K | IEEE convention for noise figure |
| $kT_0$ | −203.98 dBW/Hz = −173.98 dBm/Hz | "−174 dBm/Hz" |
| Impedance of free space $Z_0$ | 376.73 Ω | $\sqrt{\mu_0/\varepsilon_0}$ |
| Earth radius (EOSAT-1 configuration) | 6371.0 km | `orbit.yaml`; WGS-84 equatorial 6378.137 km |

*[Source: `analysis/a_units.py`]*

## A.3 Free-space path loss

The free-space path loss between isotropic antennas at distance $d$ and wavelength $\lambda = c/f$ is

$$L_{FS} = \left(\frac{4\pi d}{\lambda}\right)^2 = \left(\frac{4\pi d f}{c}\right)^2$$

In decibels with the units most often used:

$$L_{FS} = 32.45 + 20\log_{10} f_{\mathrm{MHz}} + 20\log_{10} d_{\mathrm{km}}\ \mathrm{dB}$$

$$L_{FS} = 92.45 + 20\log_{10} f_{\mathrm{GHz}} + 20\log_{10} d_{\mathrm{km}}\ \mathrm{dB}$$

$$L_{FS} = -147.55 + 20\log_{10} f_{\mathrm{Hz}} + 20\log_{10} d_{\mathrm{m}}\ \mathrm{dB}$$

The constants 32.45, 92.45 and −147.55 are $20\log_{10}(4\pi/c)$ with the unit factors folded in (computed values 32.448, 92.448, −147.552). The last form is the one the EOSAT-1 simulator's `ttc_basic.py` uses. For EOSAT-1 at the 5° mask ($d$ = 2110.8 km), the loss is 165.79 dB at 2200 MHz, 165.07 dB at 2025 MHz and 151.76 dB at 437.5 MHz (NUMBERS N1).

The slant range from a station at elevation $\varepsilon$ to a spacecraft at altitude $h$ above a spherical Earth of radius $R$ is

$$d = \sqrt{(R + h)^2 - R^2\cos^2\varepsilon} - R\sin\varepsilon$$

which reduces to $h$ at zenith and to $\sqrt{(R+h)^2 - R^2}$ at the horizon.

## A.4 The link equation

The forms used in Chapter 3 and onwards:

$$P_{EIRP} = P_{t} - L_{feed} + G_{t}\ \mathrm{dBW}$$

$$\frac{C}{N_0} = P_{EIRP} - L_{FS} - L_{atm} - L_{pol} - L_{impl} + \frac{G}{T} - 10\log_{10}k\quad (\mathrm{dB\,Hz})$$

$$\frac{E_b}{N_0} = \frac{C}{N_0} - 10\log_{10}R_b\ \mathrm{dB}$$

$$M = \frac{E_b}{N_0} - \left(\frac{E_b}{N_0}\right)_{req}\ \mathrm{dB}$$

The noise power in a bandwidth $B$ at system temperature $T_{sys}$ is $N = kT_{sys}B$, or in dBm, $-198.6 + 10\log_{10}T_{sys} + 10\log_{10}B$. The receiver sensitivity at bit rate $R_b$ is the input level at which $E_b/N_0$ equals its required value: $S = 10\log_{10}(kT_{sys}) + (E_b/N_0)_{req} + 10\log_{10}R_b$. For EOSAT-1's receiver ($T_{sys}$ = 649 K, 9.6 dB, 4 kbit/s) it is −124.9 dBm.

## A.5 Noise figure and noise temperature

A two-port with noise factor $F$ (noise figure $NF = 10\log_{10}F$) has an equivalent input noise temperature $T_e = T_0(F - 1)$. A passive loss $L$ (linear, $L \ge 1$) at physical temperature $T_p$ has $T_e = (L - 1)T_p$ and, at $T_p = T_0$, a noise figure equal to its loss in decibels. For a cascade, referred to the input of the first stage,

$$T_e = T_1 + \frac{T_2}{G_1} + \frac{T_3}{G_1 G_2} + \cdots$$

**Table A.3** — Noise figure and noise temperature.

| NF (dB) | 0.5 | 1.0 | 1.5 | 2.0 | 3.0 | 3.5 | 5.0 | 6.0 |
|---|---|---|---|---|---|---|---|---|
| $T_e$ (K) | 35.4 | 75.1 | 119.6 | 169.6 | 288.6 | 359.2 | 627.1 | 864.5 |

## A.6 Antennas

Gain and effective aperture are related by $A_e = G\lambda^2/(4\pi)$; in decibels $A_e = G - 10.99 + 20\log_{10}\lambda$ dB(m²). The isotropic aperture $\lambda^2/(4\pi)$ is −28.30 dB(m²) at 2200 MHz. A uniform radiator over a hemisphere has a gain of 2, or 3.01 dBi; a half-wave dipole has 1.64, or 2.15 dBi, and a radiation resistance of 73.1 Ω (Appendix C).

## A.7 Matching

For a load of impedance $Z_L$ on a line of characteristic impedance $Z_0$, the reflection coefficient is $\Gamma = (Z_L - Z_0)/(Z_L + Z_0)$, and

$$\mathrm{VSWR} = \frac{1 + |\Gamma|}{1 - |\Gamma|},\qquad RL = -20\log_{10}|\Gamma|,\qquad L_{mis} = -10\log_{10}\left(1 - |\Gamma|^2\right)$$

**Table A.4** — VSWR, return loss and mismatch loss.

| VSWR | 1.1 | 1.2 | 1.5 | 2.0 | 3.0 |
|---|---|---|---|---|---|
| $|\Gamma|$ | 0.048 | 0.091 | 0.200 | 0.333 | 0.500 |
| Return loss (dB) | 26.4 | 20.8 | 14.0 | 9.5 | 6.0 |
| Mismatch loss (dB) | 0.010 | 0.036 | 0.177 | 0.512 | 1.249 |

The uncertainty caused by two mismatched ports ($\Gamma_1$, $\Gamma_2$) in a power measurement lies between $20\log_{10}(1 - |\Gamma_1||\Gamma_2|)$ and $20\log_{10}(1 + |\Gamma_1||\Gamma_2|)$ (Chapter 14).

## A.8 Field strength, flux density and conducted levels

For a plane wave in free space, power flux-density $S$ and electric field $E$ are related by $S = E^2/Z_0$. In decibel units,

$$E_{\mathrm{dB\mu V/m}} = S_{\mathrm{dB(W/m^2)}} + 145.76$$

A power $P$ into 50 Ω corresponds to a voltage $V_{\mathrm{dB\mu V}} = P_{\mathrm{dBm}} + 106.99$. A current $I$ in dBµA into the 50 Ω of a line impedance stabilisation network gives $V_{\mathrm{dB\mu V}} = I_{\mathrm{dB\mu A}} + 33.98$.

*[Source: `analysis/a_units.py`]*

## A.9 Units and symbols

SI units are used throughout, with kilometres for orbital distances and megahertz for radio frequencies. Symbols follow Table A.5; where a symbol has two uses (for example $L$ for loss and for patch length) the text defines it at the point of use.

**Table A.5** — Principal symbols.

| Symbol | Meaning | Unit |
|---|---|---|
| $f$, $\lambda$ | frequency, wavelength | Hz, m |
| $d$, $h$, $R$ | slant range, altitude, Earth radius | km |
| $\varepsilon$ | elevation angle | deg |
| $P_t$, $P_{EIRP}$ | transmitter power, EIRP | W, dBW |
| $G$, $D$ | gain, directivity | dBi |
| $T_{sys}$, $T_{ant}$, $T_0$ | system, antenna, reference temperature | K |
| $F$, $NF$ | noise factor, noise figure | —, dB |
| $C/N_0$ | carrier-to-noise density | dB-Hz |
| $E_b/N_0$ | energy per bit to noise density | dB |
| $R_b$, $R_s$ | bit rate, symbol rate | bit/s, sym/s |
| $\alpha$ | SRRC roll-off factor | — |
| $\Gamma$ | reflection coefficient | — |
| $M$ | link margin | dB |
| $I/N$ | interference-to-noise ratio | dB |
| $S$, $E$ | power flux-density, electric field | W/m², V/m |
| $Z_0$ | characteristic impedance; impedance of free space | Ω |
