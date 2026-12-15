# Appendix A — Constants, units and property tables

The values below are the ones the book's scripts use. Each table names where the value comes from; where a chapter derived or checked it, the chapter is given. All quantities are SI; temperatures are quoted in °C where the text does and are converted with T(K) = T(°C) + 273.15.

## A.1 Physical constants and solar and Earth values

**Table A.1** — Constants.

| Quantity | Symbol | Value | Source |
|---|---|---|---|
| Stefan–Boltzmann constant | σ | 5.670374419 × 10⁻⁸ W m⁻² K⁻⁴ | CODATA 2018 (exact in the 2019 SI); as in the simulator's `thermal_network.py` |
| Zero of the Celsius scale | K₀ | 273.15 K | SI |
| Solar constant at 1 AU (nominal total solar irradiance) | S₀ | 1361 W/m² | IAU 2015 Resolution B3 [IAU-2015-B3]; `simulation.yaml tcs.environment` |
| Nominal solar radius | R☉ | 6.957 × 10⁸ m | [IAU-2015-B3] |
| Sun effective temperature (blackbody check) | T☉ | 5772 K | [IAU-2015-B3]; Chapter 2 reproduces S₀ to 0.2 W/m² |
| Earth orbit eccentricity | e | 0.0167 | [TFAWS-2023] |
| Solar flux at perihelion / aphelion | | 1407.6 / 1316.7 W/m² | Chapter 2, from S₀ and e |
| Earth radius, simulator | R | 6371 km | `orbit.yaml earth_radius_km` |
| Earth equatorial radius, WGS-84 | | 6378.137 km | D1; changes the nadir view factor by 10⁻⁴ (NUMBERS H2) |
| Earth gravitational parameter | μ | 398 600.4418 km³/s² | WGS-84 value used in `analysis/00_baseline_check.py` |

## A.2 EOSAT-1 orbit and environment

**Table A.2** — EOSAT-1 orbit values used in the thermal analysis.

| Quantity | Value | Source |
|---|---|---|
| Mean altitude | 513 km | `orbit.yaml`; SGP4 mean on WGS-84 505.8 km (series baseline) |
| Inclination; RAAN at epoch 2026-08-20T12:00Z | 97.39°; 120° | `orbit.yaml` |
| Period | 94.49 min | 15.24 rev/day (`orbit.yaml` TLE) |
| LTAN | about 10:00 | NUMBERS H1 |
| β over a year | −31.2° to −20.8° | NUMBERS H1, Chapter 2 |
| Eclipse fraction | 0.354–0.367 cylindrical; 0.351–0.372 propagator | NUMBERS H1, Appendix B.2 |
| H = (R + h)/R; nadir view factor; sphere-average view factor | 1.0805; 0.8565; 0.3106 | NUMBERS H2, Appendix B.1 |

**Table A.3** — Orbital environment sets.

| Set | S (W/m²) | Albedo | OLR (W/m²) | Use in this book | Source |
|---|---|---|---|---|---|
| Nominal | 1361 | 0.30 | 237 | All nominal cases | `simulation.yaml tcs.environment` |
| Simulator hot | 1414 | 0.35 | 261 | Comparisons with simulator runs (Chapters 11–15) | THERMAL_MODEL.md §4 (closed source, finding in Chapter 2) |
| Simulator cold | 1322 | 0.25 | 218 | as above | as above |
| TM hot, 90 min (body nodes) | 1407.6 | 0.321 | 244 | Design analysis, internal nodes | Chapter 2 from [TM-2001-211221] [EXTENSION X4] |
| TM cold, 90 min | 1316.7 | 0.311 | 193 | as above | as above |
| TM hot, 896 s (panels, radiators) | 1407.6 | 0.261 | 294 | Design analysis, external nodes | as above |
| TM cold, 896 s | 1316.7 | 0.381 | 148 | as above | as above |

## A.3 Surface properties

**Table A.4** — Coatings on EOSAT-1 and their beginning-of-life properties.

| Coating | α | ε | Where on EOSAT-1 | Source |
|---|---|---|---|---|
| Triple-junction GaAs cells with ceria-doped coverglass | 0.91 | 0.85 | Body faces ±X, ±Y, +Z; wing fronts | [AZUR-3G30A] (α ≤ 0.91), [SPECTROLAB-ITJ] (ε 0.85) |
| Z-93 white (zinc oxide in potassium silicate) | 0.17 | 0.92 | Non-cell areas; 85 % of the −Z radiator | [RP-1121] |
| Black paint, aperture and baffle (Chemglaze Z306 class) | 0.90 | 0.88 | 15 % of −Z | [RP-1121] |
| Bare PCB (wing backs) | 0.75 | 0.85 | Wing backs, 16 % of wing fronts | `tcs.yaml` (engineering estimate) |

Area-weighted face values (Chapter 3, Table 3.1): ±X 0.71/0.87, ±Y 0.78/0.86, +Z 0.76/0.86, −Z 0.28/0.91, wing front 0.88/0.85. A loaded cell face's effective absorptance is lower by about 0.21 at beginning of life because the cells remove electrical power (Chapter 3, `eps.yaml` loss stack K = 292 W/m²). End-of-life values follow X3; Chapter 3 brackets the Z-93 increase with Δα = 0.02, 0.05 and 0.10 pending the value in [TP-2005-212792].

## A.4 Materials

**Table A.5** — Thermal conductivity at 293 K (NIST cryogenic material property fits, evaluated in Chapter 5) and specific heat as configured.

| Material | k (W/m·K) | c_p (J/kg·K) | Source |
|---|---|---|---|
| Aluminium 6061-T6 | 154.4 | 896 | k: [NIST-CRYO] via `analysis/ch05_conductance.py`; c_p: `tcs.yaml` |
| Titanium Ti-6Al-4V | 7.37 | — | [NIST-CRYO] |
| Copper, OFHC (RRR 50) | 392.8 | — | [NIST-CRYO] |
| G-10 CR, normal to cloth / in cloth | 0.596 / 0.851 | — | [NIST-CRYO] |
| Lithium-ion cell (BPX pack) | — | 900 | `tcs.yaml` (830–1040 range cited there) |
| Green monopropellant (ADN/HAN class) | — | 2000 | `tcs.yaml` before 4 December 2026 (former module; the iodine unit's two nodes are configured as capacitances, 600 and 200 J/K) |
| Panels, units (wall + PCB + parts, lumped) | — | 900 | `tcs.yaml` |

## A.5 EOSAT-1 unit allowable ranges

**Table A.6** — Allowable ranges [EXTENSION X1].

| Unit | Operating (°C) | Non-operating (°C) | Source |
|---|---|---|---|
| Battery, GomSpace BPX 100 Wh | charge 0 … +45; discharge −20 … +60 | discharge range | [BPX] |
| OBC, ISIS iOBC class | −25 … +65 | operating range | [iOBC] |
| Imager, Simera TriScape100 | −10 … +50 | −25 … +65 | [TriScape100] |
| S-band transceiver, AOCS units, wings | not yet sourced for EOSAT-1; representative ranges by unit type in Table A.7 | | X1 |
| Iodine reservoir | hold +85 … +95; arm ≥ +80; limit +110 (melts +113.7) | | `tcs.yaml`, `prop.yaml` |

Chapter 13 (finding S2-DR-13 in Appendix F) discusses why taking the datasheet ranges as allowables puts protoflight test levels outside the units' ratings.

**Table A.7** — Operating temperature ranges stated in published datasheets of representative units, by unit type. They are not EOSAT-1's units and not allowables; each is to be confirmed against the datasheet named, and non-operating ranges were not collected.

| Unit type | Operating range stated (°C) | Datasheet behind the value |
|---|---|---|
| Star tracker | −20 … +40 | AAC Hyperion ST200 and ST400 (15 November 2021); Sodern Auriga CP (2025) [ST200-DS; ST400-DS; AURIGA-CP] |
| Star tracker | −40 … +50 | Rocket Lab ST-16RT2 ICD rev 1.32 [ST16RT2-ICD] |
| Reaction wheel | −40 … +75 (at the mounting base) | Rocket Lab RW-0.01 / RW-0.03 ICD rev 2.0 [RW003-ICD] |
| Reaction wheel | −20 … +60 | AAC Hyperion RW210 (15 November 2021) [RW210-DS] |
| Magnetorquer rod | −20 … +60 | NewSpace NCTR-M002 [NCTR-M002] |
| GNSS receiver | −40 … +85 | AAC Hyperion GNSS200 V2.1; Spacemanic Celeste (19 February 2026) [GNSS200-DS; CELESTE-DS] |
| S-band transmitter | −25 … +51 | AAC Pulsar STX (6 August 2021) [PULSAR-STX] |
| Deployable wings | not published | [ENDURO-6U-DSA] |

*[Source: vendor datasheets as read by the series research pass of 15 December 2026; URLs in SOURCES.md.]*

The narrow class is the star tracker. A tracker rated to +40 °C would sit below the hot-case maximum that Table 11.1 gives the AOCS node, +43.6 °C before any uncertainty, where the OBC's +65 °C leaves room. When EOSAT-1's trackers are selected, their range goes into Table A.6 and the hot case is margined for them; on these representative values the tracker would set the hot-case limit of the bus units, 25 K below the OBC's.

## References

- [AZUR-3G30A], [BPX], [iOBC], [RP-1121], [SPECTROLAB-ITJ], [TFAWS-2023], [TM-2001-211221], [TP-2005-212792], [TriScape100]: see SOURCES.md.
- [IAU-2015-B3] IAU 2015 Resolution B3 on recommended nominal conversion constants, cited in Chapter 2.
- [NIST-CRYO] NIST cryogenic material property database, cited in Chapter 5.
- [ST200-DS], [ST400-DS], [AURIGA-CP], [ST16RT2-ICD], [RW003-ICD], [RW210-DS], [NCTR-M002], [GNSS200-DS], [CELESTE-DS], [PULSAR-STX]: unit datasheets behind Table A.7; see SOURCES.md.
