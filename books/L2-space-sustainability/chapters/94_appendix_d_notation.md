# Appendix D — Notation and Constants

This appendix collects the constants, conventions and symbols used in the volume. The analysis scripts take their constants from `analysis/00_baseline_check.py`, which every chapter script imports or repeats, and from the chapter scripts named in the tables. Where a chapter used a symbol in a sense of its own, the chapter is given.

## D.1 Constants and fixed inputs

**Table D.1** — Constants and fixed model inputs.

| Symbol | Quantity | Value | Unit | Source |
|---|---|---|---|---|
| $\mu$ | Earth's gravitational parameter | 398 600.4418 | km³/s² | prop.yaml (WGS 84 value) |
| $R_E$ | Earth's equatorial radius, used for altitudes | 6 378.137 | km | WGS 84; NUMBERS.md assumption (as prop.yaml's Δv formula) |
| — | Spherical display radius of the simulator | 6 371.0 | km | orbit.yaml `earth_radius_km`; not used for altitudes in this book |
| $g_0$ | Standard gravity | 9.80665 | m/s² | 3rd CGPM, exact |
| yr | Year used in lifetimes | 365.25 | days | Julian year |
| — | Re-entry altitude at which a lifetime ends | 120 | km | prop.yaml |
| — | Atmosphere for lifetimes | CIRA-72 exponential, as tabulated by Vallado (further reading) | — | prop.yaml; `00_baseline_check.py` |
| $k_{\min}$ | Density scaling for solar minimum | 0.35 | — | prop.yaml calibration |
| $k_{d}$ | Density scaling for the design case (F10.7 ≈ 150) | 1.136 | — | prop.yaml |
| $C_D$ | Drag coefficient | 2.2 | — | aocs.yaml `disturbances.cd` |
| $B$ | Ballistic coefficient behind every compliance number | 77.9 | kg/m² | prop.yaml; NUMBERS.md N-1 |
| — | Human cross-section in the casualty area | 0.36 | m² | ESSBSTU004 |
| — | Kinetic energy above which a fragment counts | 15 | J | ESSBSTU004 |
| — | Break-up altitude in demise screening | 78 | km | ESSBHBU003 |
| — | Brightness recommendation; ESA target | $7.0 + 2.5\log_{10}(h/550\ \mathrm{km})$, with a floor of 7.0 in ESA's requirement | Vmag | DQSCRP17; ESSBSTU007 5.6 |
| $m_\odot$ | Apparent visual magnitude of the Sun | −26.76 | Vmag | Chapter 11 |
| $\alpha,\ \beta,\ \gamma$ | SSR Mission Index constants | 10, 50, 3 | — | SSR2021 (Chapter 14) |
| $w_a,\ w_r$ | SSR absolute and relative weights | 0.4, 0.1 | — | SSR2021 ($w_a = 4w_r$, sum 0.5) |

## D.2 Regulatory thresholds used in the book

These are quoted from their sources rather than computed, and are listed here for convenience (NUMBERS.md note N-4).

**Table D.2** — Thresholds.

| Quantity | Value | Instrument |
|---|---|---|
| Post-mission orbital lifetime in LEO | 25 years | IADC2025; ISO 24113 via ECSSUAS10C |
| Post-mission orbital lifetime in LEO | 5 years | ESSBSTU007; FCC2274; ISEDSMSE00926 D10 |
| Probability of successful disposal | ≥ 0.90 (0.95 large constellations); 0.99 goal or target | ESSBSTU007; IADC2025; ISEDSMSE00926 D11; Zero Debris Charter |
| Casualty risk per re-entry | ≤ 10⁻⁴ (10⁻⁶ per spacecraft in large constellations) | ESSBSTU004; ESSBSTU007 |
| Collision probability per conjunction (manoeuvrable spacecraft) | < 10⁻⁴ | ESSBSTU007 5.3.3.3 |
| Cumulative probability of collision with objects > 1 cm (small spacecraft guidance) | < 10⁻³ | ESACubeSatSDM2025 |
| Passivation probability | ≥ 0.90 (0.95) | ESSBSTU007 5.3.2.2 |
| Orbit accuracy for shared ephemerides in LEO | 100 m | ESSBSTU007 5.3.3.5 |
| GEO re-orbit perigee increase | $235\ \mathrm{km} + 1000\,C_R A/m$ | IADC2025 §5.3.1.1 |

## D.3 Symbols

**Table D.3** — Symbols.

| Symbol | Meaning | Unit | Chapters |
|---|---|---|---|
| $a$ | Semi-major axis | m, km | 3, 6 |
| $e$ | Eccentricity | — | 3, 6 |
| $h$ | Altitude above $R_E$ | km | all |
| $h_a,\ h_p$ | Apogee and perigee altitudes | km | 6, 15 |
| $r_1,\ r_p$ | Radius of the circular orbit and of the target perigee | m | 6, 13 |
| $v$ | Orbital speed | m/s | 3, 6, 9 |
| $\Delta v$ | Velocity change | m/s | 6, 9, 15 |
| $\rho$ | Atmospheric density | kg/m³ | 3 |
| $H$ | Density scale height | km | 2, 3 |
| $B = m/(C_D A)$ | Ballistic coefficient | kg/m² | 3, 6, 10, 15 |
| $A$ | Cross-sectional or drag area | m² | 2, 3, 9, 10 |
| $L$ | Orbital lifetime (time to 120 km) | yr | 3, 6 |
| $F_{10.7}$ | Solar radio flux at 10.7 cm | sfu | 3, 5 |
| $I_{sp}$ | Specific impulse | s | 6 |
| $S$ | Spatial density of objects | km⁻³ | 2, 9 |
| $F$ | Flux of objects through a cross-section | m⁻² yr⁻¹ | 2, 9, 10 |
| $N$ | Expected number of collisions or impacts | — | 2, 9, 10 |
| $P_c$ | Probability of collision for one conjunction | — | 9 |
| $R_{HB}$ | Hard-body radius | m | 9 |
| $\tau$ | Residence time in a shell | yr | 2, 10 |
| $P_d$ | Probability of successful disposal | — | 6, 10, 13–15 |
| $R_i$ | Reliability of unit $i$ | — | 6, 13, 15 |
| $\lambda$ | Constant failure rate | yr⁻¹ | 6, 15 |
| $A_c$ | Casualty area | m² | 8 |
| $E_c$ | Casualty expectation | — | 8 |
| ATP | Area-time product, $A \times$ years in orbit | m²·yr | 10, 14, 15 |
| $I,\ I_r,\ \hat{I}$ | Environmental index; relative to a reference; normalised by capacity | — | 10, 14 |
| $S_a,\ S_r,\ S_i$ | SSR absolute, relative and Mission Index scores | — | 14 |
| $m_V$ | Apparent visual magnitude | Vmag | 11 |
| $\alpha$ (Chapter 11) | Solar absorptivity of a surface | — | 11 |
| $p$ | Pressure | bar, Pa | 7 |
| $E$ | Stored energy | J | 7 |

## D.4 Conventions

- **Altitudes** are above the WGS 84 equatorial radius, as in prop.yaml's Δv formula. EOSAT-1's 513 km is the configuration's mean geodetic altitude; the TLE's mean motion corresponds to a different mean altitude, which S5 and D3 explain.
- **Solar activity** is represented by the prop.yaml scalings of the CIRA-72 mean table (×1 mean, ×0.35 solar minimum, ×1.136 design case) unless a chapter states an NRLMSIS case or an ensemble (Chapters 3 and 5).
- **Lifetimes** are quoted as mean-activity and solar-minimum values, and as percentiles where an ensemble was run; the percentile asked for by each rule is stated.
- **Labels on inputs** follow the number logs: [C] configuration, [D] derived, [E] estimated, [A] assumed; `[EXTENSION]` marks a value defined in `EOSAT1_EXTENSIONS.md`.
- **Finding identifiers** have the form `L2-DR-nn` (Appendix F); findings of other volumes keep their own prefixes (for example S5-DR-04).
- **Units** are SI with the exceptions customary in the field: km for altitudes, years for lifetimes, bar for tank pressures, Vmag for brightness and MHz for frequencies.
