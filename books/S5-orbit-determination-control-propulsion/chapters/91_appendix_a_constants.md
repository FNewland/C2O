# Appendix A — Constants, conventions and notation

This appendix collects the constants, conventions and symbols used throughout the volume. The analysis scripts take their constants from `tools/c2o_core/src/c2o_core/constants.py`, which records the source of each, or from `analysis/ch09_common.py` and `analysis/ch02_astro.py`, which repeat the same values; where a chapter used a value not in those files, it is listed here with its chapter.

## A.1 Physical and astronomical constants

**Table A.1** — Constants used in the volume.

| Symbol | Quantity | Value | Unit | Source |
|---|---|---|---|---|
| $\mu$ | Earth's gravitational parameter | 398 600.4418 | km³/s² | WGS 84 (NGA.STND.0036, 2014) |
| $R_E$ | Earth's equatorial radius | 6378.137 | km | WGS 84 |
| $f$ | Earth's flattening | 1/298.257223563 | – | WGS 84 |
| $\omega_E$ | Earth's rotation rate | 7.292115 × 10⁻⁵ | rad/s | WGS 84 |
| $J_2$ | Second zonal harmonic | 1.08262668 × 10⁻³ | – | EGM96, tide-free |
| $J_3$ | Third zonal harmonic | −2.53265649 × 10⁻⁶ | – | EGM96 |
| $J_4$ | Fourth zonal harmonic | −1.61962159 × 10⁻⁶ | – | EGM96 |
| $\mu_\odot$ | Sun's gravitational parameter | 1.32712440018 × 10¹¹ | km³/s² | IAU 2015 nominal value (Chapter 3) |
| $\mu_☾$ | Moon's gravitational parameter | 4902.800066 | km³/s² | JPL DE430 value (Chapter 3) |
| AU | Astronomical unit | 149 597 870.7 | km | IAU 2012 (exact) |
| $S_0$ | Solar irradiance at 1 AU | 1361 | W/m² | `c2o_core` constants |
| $\dot\Omega_\odot$ | Mean motion of the Sun (SSO node rate) | 0.98565 | °/day | 360° per tropical year of 365.2422 days |
| $g_0$ | Standard gravity | 9.80665 | m/s² | 3rd CGPM, exact |
| $c$ | Speed of light | 299 792 458 | m/s | SI, exact |
| $k_B$ | Boltzmann constant | 1.380649 × 10⁻²³ | J/K | SI, exact |
| $R_u$ | Universal gas constant | 8.314462618 | J/(mol K) | SI (CODATA 2018) |
| $\sigma$ | Stefan–Boltzmann constant | 5.670374419 × 10⁻⁸ | W/(m² K⁴) | SI (CODATA 2018) |
| $q$ | Elementary charge | 1.602176634 × 10⁻¹⁹ | C | SI, exact |
| u | Atomic mass constant | 1.66053906660 × 10⁻²⁷ | kg | CODATA 2018 |
| $\varepsilon_0$ | Vacuum permittivity | 8.8541878128 × 10⁻¹² | F/m | CODATA 2018 |
| – | Julian year | 365.25 × 86 400 | s | IAU |

The SGP4 propagator uses its own WGS-72 constants, as the theory requires; Chapter 8 explains why they must not be mixed with the WGS 84 values above.

## A.2 Molar masses and propellant properties used

**Table A.2** — Molar masses and properties used in Part IV.

| Substance | Value | Basis |
|---|---|---|
| Nitrogen, $M$ | 28.0134 g/mol; $\gamma$ = 1.40 | standard values |
| Helium, $M$ | 4.0026 g/mol | standard value |
| Xenon, iodine, indium (ion mass) | 131.293, 126.904, 114.818 u | standard atomic weights |
| LMP-103S density (former module) | 1240 kg/m³ | former `prop.yaml`; confirmed by [ECAPS-1N] density impulse |
| LMP-103S volumetric expansion (former module) | 5 × 10⁻⁴ K⁻¹ | [ASSUMPTION] Chapter 13 |
| Iodine (solid) density; melting point | 4.933 g/cm³; 113.7 °C | [RSC-IODINE], Chapters 12, 14 |
| Iodine vapour-pressure fit | $\ln(P/\mathrm{kPa}) = 21.576 - 7383/T$ | `prop.yaml`; Chapter 14 |
| Indium melting point | about 157 °C | [ASSUMPTION: handbook value] Chapter 14 |
| Nitrogen density at 0 °C, 1 atm | 1.2506 kg/m³ | standard value, Chapter 16 |

## A.3 Conventions

**Altitude.** Three altitudes appear for EOSAT-1, and Chapter 1 explains each. The configuration's 513 km is used with a spherical radius $r = R_E + 513$ km = 6891.1 km wherever `prop.yaml` used it (drag make-up, disposal, the Δv budget), so that the book reproduces the configured numbers. The TLE's mean motion gives a Keplerian semi-major axis of 6871.9 km (Brouwer value 6868.9 km). The mean geodetic altitude above the WGS 84 ellipsoid is 505.8 km, which is the altitude a density model expects (finding S5-DR-01).

**Frames.** GCRF is the inertial frame; TEME is the frame of SGP4 and the TLE; ITRF (realised through WGS 84) is Earth-fixed. Local orbital frames: RSW (radial, along-track, cross-track), also called RIC or RTN, and LVLH. Chapter 2 defines them and their transformations; the polar motion and UT1−UTC terms are neglected in the simulator, which costs about 12.5 m at EOSAT-1's altitude (Chapter 2).

**Time.** UTC for operations, TAI and GPS time for on-board time tags (GPS = TAI − 19 s), TT for ephemerides, UT1 for Earth rotation. The leap-second offset TAI − UTC is 37 s from 1 January 2017. Chapter 2 gives the full relations and the CUC epoch observation for the on-board clock.

**Units and spelling.** SI throughout; pressures in bar where the configuration uses bar (1 bar = 0.1 MPa); temperatures in °C for hardware, K in equations. UK spelling as in D1 and O1.

**Terms.** ECSS terms are used, with the NASA equivalent given at first use: Phase A–F, PDR, CDR, QR (qualification review), AR (acceptance review); protoflight model (PFM); MEOP and MDP (Chapter 16).

**Labels.** In the text, `[ASSUMPTION: …]` marks an assumed value, `[EXTENSION Xn]` a value the volume adds to EOSAT-1 (`EOSAT1_EXTENSIONS.md`), `[ESTIMATE: …]` a value estimated by scaling, and `S5-DR-nn` a design-review finding (Appendix F). Source keys in brackets refer to `SOURCES.md`.

## A.4 Notation

**Table A.3** — Principal symbols.

| Symbol | Meaning | Unit |
|---|---|---|
| $a, e, i, \Omega, \omega, \nu, M$ | semi-major axis, eccentricity, inclination, right ascension of the ascending node, argument of perigee, true anomaly, mean anomaly | km, –, rad, rad, rad, rad, rad |
| $n$ | mean motion | rad/s |
| $T$ | orbital period | s |
| $\mathbf r, \mathbf v$ | position and velocity vectors | km, km/s |
| $R, S, W$ | radial, along-track, cross-track components (of a perturbing acceleration or a burn) | m/s², m/s |
| $B$ | ballistic coefficient $m/(C_D A)$ | kg/m² |
| $C_D, C_R$ | drag and radiation-pressure coefficients | – |
| $\rho$ | atmospheric density, or propellant density (context) | kg/m³ |
| $H$ | density scale height; or angular momentum (Chapter 13) | km; N m s |
| F10.7, Ap | solar radio flux index, geomagnetic index | sfu, – |
| $\beta$ | solar β angle | deg |
| $\mathbf x, \mathbf P, \boldsymbol\Phi$ | state vector, covariance, state-transition matrix | – |
| $\mathbf H, \mathbf R, \mathbf Q$ | measurement partials, measurement noise covariance, process noise | – |
| $P_c$ | probability of collision | – |
| HBR | combined hard-body radius | m |
| $\Delta v$ | velocity change | m/s |
| $F, \dot m$ | thrust, mass flow | N, kg/s |
| $I_{sp}, c, v_e$ | specific impulse, effective exhaust velocity, exhaust velocity | s, m/s, m/s |
| $c^*, C_F$ | characteristic velocity, thrust coefficient | m/s, – |
| $P, V_t, V_u$ | tank pressure, tank volume, ullage volume | bar, cm³, cm³ |
| $\gamma$ | ratio of specific heats | – |
| $\eta$ | electric thruster total efficiency | – |
| $\alpha$ | power-system specific mass | kg/W |
| $j_{proof}, j_{burst}$ | proof and burst factors | – |
| MEOP, MDP | maximum expected operating pressure, maximum design pressure | bar |
