# Appendix A — Constants, Units and Conversions

This appendix collects the constants and conversions the volume uses, with their sources. The orbital constants are those of D1, *Concurrent Spacecraft Design*, Part V, and of the analysis scripts (`analysis/ch13_orbitlib.py`, `analysis/00_baseline_check.py`), so that the volumes agree. Values computed here are produced by `analysis/ch91_constants.py`.

## A.1 Earth and orbit

**Table A.1** — Earth constants used in the volume.

| Quantity | Symbol | Value | Source |
|---|---|---|---|
| Gravitational parameter | $\mu$ | 398 600.4418 km³/s² | WGS-84 |
| Equatorial radius | $R_E$ | 6 378.137 km | WGS-84 |
| Inverse flattening | $1/f$ | 298.257 223 563 | WGS-84 |
| Polar radius | $b = R_E(1-f)$ | 6 356.752 km | computed |
| Rotation rate | $\omega_E$ | 7.292 115 × 10⁻⁵ rad/s | WGS-84 |
| IGRF reference radius | $a$ | 6 371.2 km | NOAA-IGRF |
| Solar constant (simulator) | $S_0$ | 1 361 W/m² | `simulation.yaml` |

**Table A.2** — EOSAT-1 orbit values used throughout (NUMBERS.md H1).

| Quantity | Value | Note |
|---|---|---|
| TLE mean motion | 15.24 rev/day | `orbit.yaml` |
| Period | 94.49 min | 1 440 / 15.24 |
| Semi-major axis | 6 871.9 km | from the mean motion |
| Inclination | 97.39° | `orbit.yaml`, Sun-synchronous for the mean motion |
| Configured mean altitude | 513 km | simulator's ellipsoid with a 6 371 km equatorial radius |
| Mean WGS-84 geodetic altitude | 505.8 km (495.9–523.0 km) | SGP4 track; explained in Chapter 1, computed in Chapter 2 |
| Circular speed / mean speed relative to the atmosphere | 7.616 / 7.685 km/s | H1 |
| LTAN | about 10:00 | `orbit.yaml` |

## A.2 Radiation units

**Absorbed dose.** The gray is one joule per kilogram; 1 Gy = 100 rad. Device ratings are quoted in rad or krad of a named material, almost always silicon: 1 krad(Si) = 10 Gy(Si). The material matters because energy deposition per unit mass differs between materials for the same particle fluence.

**Linear energy transfer.** LET is energy deposited per unit path length divided by density, in MeV·cm²/mg. In silicon (density 2.329 g/cm³, 3.6 eV per electron–hole pair) an LET of 1 MeV·cm²/mg deposits 0.01037 pC of charge per micrometre of track, equivalently 22.47 MeV per picocoulomb. An ion of 40 MeV·cm²/mg therefore deposits 0.415 pC/µm.

**Fluence and flux.** Fluence is particles per unit area (cm⁻²), flux particles per unit area per unit time (cm⁻² s⁻¹). Omnidirectional flux counts particles crossing a small sphere per unit cross-section; unidirectional flux is per steradian. An integral spectrum counts particles above an energy, a differential spectrum per unit energy.

**Non-ionising energy loss.** NIEL is in MeV·cm²/g; displacement damage dose is NIEL times fluence, in MeV/g (Chapter 8).

## A.3 Solar and geomagnetic indices

**Solar flux unit.** F10.7 is the solar radio flux at 10.7 cm wavelength in solar flux units: 1 sfu = 10⁻²² W m⁻² Hz⁻¹ = 10⁴ Jy. "Observed" values are measured at Penticton; "adjusted" values are scaled to 1 AU. NRLMSIS expects observed values (Chapter 1).

**Kp and ap.** Kp is a quasi-logarithmic 3-hourly index in thirds (0o, 0+, 1−, 1o, ... 9o, written in the GFZ file as 0.000, 0.333, 0.667, 1.000, ...). Its linear equivalent ap, in units of about 2 nT, is given by a fixed table, reproduced in Table A.3 from the pairs found in the GFZ file itself. The daily Ap is the mean of the eight ap values of the day.

**Table A.3** — Kp to ap conversion (all pairs present in the GFZ Kp series, 1932–2026).

| Kp | 0o | 0+ | 1− | 1o | 1+ | 2− | 2o | 2+ | 3− | 3o | 3+ | 4− | 4o | 4+ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ap | 0 | 2 | 3 | 4 | 5 | 6 | 7 | 9 | 12 | 15 | 18 | 22 | 27 | 32 |

| Kp | 5− | 5o | 5+ | 6− | 6o | 6+ | 7− | 7o | 7+ | 8− | 8o | 8+ | 9− | 9o |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ap | 39 | 48 | 56 | 67 | 80 | 94 | 111 | 132 | 154 | 179 | 207 | 236 | 300 | 400 |

*[Source: computed, `analysis/ch91_constants.py` from the GFZ file [GFZ-KP].]*

**NOAA scales.** G1 to G5 correspond to Kp = 5 to 9; S1 to S5 to a ≥ 10 MeV proton flux of 10¹ to 10⁵ particles cm⁻² s⁻¹ sr⁻¹ (pfu); R1 to R5 to X-ray flares of class M1, M5, X1, X10 and X20 [SWPC-SCALES].

## A.4 Magnetic field

1 T = 10⁴ G; 1 nT = 10⁻⁹ T = 1 γ. IGRF-14 gives a surface field between 22.0 and 66.9 µT in 2026 (2° grid, `analysis/ch91_constants.py`); at EOSAT-1's altitude the field is 18.3 to 51.8 µT (Chapter 13). The IGRF-14 dipole for 2026.6 has $B_0$ = 29 706.9 nT at the reference radius and a moment of 7.683 × 10²² A·m².

**Størmer constant.** The vertical cutoff rigidity of a centred dipole is $R_c = C\cos^4\lambda_m/(r/a)^2$ with $C = \mu_0 M c/(16\pi a^2)$. For the 2026 dipole moment $C$ = 14.19 GV (Chapter 4; the often-quoted 14.9 GV corresponds to the stronger field of the 1950s, 14.86 GV for 1955).

## A.5 Atmosphere and surfaces

Densities are in kg/m³ (NRLMSIS output). Atomic-oxygen flux is in atoms cm⁻² s⁻¹ and fluence in atoms/cm². Erosion yield is volume removed per incident atom, cm³/atom; Kapton H is the reference material (Chapter 10). Outgassing screening quantities (TML, RML, CVCM, WVR) are percentages of initial mass (Chapter 11).

## A.6 Other constants

**Table A.4** — Physical constants (CODATA exact or recommended values as used by the scripts).

| Quantity | Value |
|---|---|
| Elementary charge | 1.602 176 634 × 10⁻¹⁹ C |
| Speed of light | 299 792 458 m/s |
| Vacuum permeability | 4π × 10⁻⁷ H/m (as used in the scripts) |
| Boltzmann constant | 1.380 649 × 10⁻²³ J/K |
| Stefan–Boltzmann constant | 5.670 374 × 10⁻⁸ W m⁻² K⁻⁴ |
| Proton rest energy | 938.272 MeV |
| Atomic mass unit | 1.660 539 × 10⁻²⁷ kg |
| Year (Julian) | 365.25 d = 3.155 76 × 10⁷ s |
