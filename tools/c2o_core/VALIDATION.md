# c2o_core validation cases

Run on 2026-12-01 with Python 3.13, numpy, sgp4 2.27: `pytest tools/c2o_core/tests`
gives 64 passed (0.1.0). Since 0.2.0 (2026-12-04): see §2a; the suite gives 126 passed. `c2o-core validate --report md` reproduces the benchmark table in
section 1. Status column: **V** = source looked up and confirmed on 2026-12-01;
**C** = known source not looked up in this pass (confirm before a volume cites it);
**closed form** / **consistency** = no external source needed or claimed.

EOSAT-1 inputs come from `sim/configs/eosat1/` (read as YAML): altitude 513.0 km,
inclination 97.39°, TLE mean motion 15.24 rev/day, RAAN 120° at 2026-08-20T12:00Z.

## 1. Published benchmarks (`benchmarks/*.yaml`)

| Case | Expected | Computed | Tolerance | Result | Source (status) |
|---|---|---|---|---|---|
| Period, 800 km circular | 6052.4 s | 6052.41 s | ±0.1 s | pass | TU Delft OCW, AE2104 *Flight and Orbital Mechanics*, lecture slides 10, eclipse exercise answers, <https://ocw.tudelft.nl/wp-content/uploads/AE2104-Orbital-Mechanics-Slides_10.pdf> (V) |
| Cylindrical eclipse, 800 km, β = 0 | 35.1 min | 35.133 min | ±0.05 min | pass | same deck, "Teclipse = 35.1 min" (V) |
| EOSAT-1 eclipse fraction, \|β\| = 20.8° | 0.372 | 0.3673 | ±0.01 | pass | consistency with `sim/tools/power_budget.py` (conical, SGP4) as quoted in TOOL_MAP §2.3 |
| EOSAT-1 eclipse fraction, \|β\| = 31.2° | 0.351 | 0.3540 | ±0.01 | pass | as above |

Notes. The TU Delft deck gives answers only; the altitude (800 km) is inferred from its
period answer with the deck's μ = 398600.4415 km³/s² and R = 6378.137 km, which reproduces
6052.4 s exactly. The same deck gives 34.93 min for the umbra case; c2o_core's conical umbra
model gives 34.99 min (0.06 min longer). It is not used as a test because the deck does not
state its Sun radius and distance. The EOSAT-1 differences (cylindrical vs conical, fixed
513 km vs 503–530 km) are the ones TOOL_MAP §2.3 asks to document; both are within 0.01.

## 2. Closed-form and independent-route checks (tests)

| # | Quantity | Check | Result | Test |
|---|---|---|---|---|
| 1 | Unit conversions | round trip for km, deg, °C, Wh, bar, deg/day; `"6.8 grms"` and `"3 g"` refused; wrong dimension refused | pass | `test_units.py` |
| 2 | Stefan–Boltzmann | σ = 2π⁵k⁴/(15h³c²) from the exact SI constants equals CODATA 2018 5.670374419e-8 within 1e-9 | pass | `test_constants.py` |
| 3 | J2, J3, J4 | J_n = −√(2n+1) C̄n0 from the EGM96 normalised coefficients (C̄20 = −4.84165371736e-4, C̄30 = 9.57254173792e-7, C̄40 = 5.39873863789e-7) | pass | `test_constants.py` |
| 4 | WGS-84 b and IUGG R1 | b = a(1−f) = 6356752.314 m; (2a+b)/3 = 6371008.8 m | pass | `test_constants.py` |
| 5 | Agreement with SpaceCDF (MIT) | MU, c, AU, σ, J2, R_eq, μ parsed as text from `spacecdf-common` / `spacecdf-server` are identical; `physics/orbit.py` rounds J2 to 1.08263e-3 (difference 3e-9, accepted) | pass | `test_constants.py` |
| 6 | EOSAT-1 loader | 513.0 km, 97.39°, dry mass 12.0 kg (`prop.yaml` and `aocs.yaml`), propellant 0.400 kg, wet 12.40 kg; provenance file/key; blob SHA equals `git hash-object`; unknown keys refused; overlay tagged `[EXTENSION]`; conflicting or config-shadowing overlays refused; no file modified by a full load; no `smo_*` module imported | pass | `test_eosat1.py` |
| 7 | SSO inclination at 513 km | see §3 | 97.411° (Δ = 0.021°) | `test_orbit.py` |
| 8 | SSO inclination, second route | Brouwer mean a from the TLE via SGP4 (6868.9 km) with the J2 condition: 97.367° (Δ = 0.023°) | pass, < 0.05° | `test_orbit.py` |
| 9 | SSO limiting case | cos i = −(2/3) Ω̇ a^(7/2) / (J2 R² √μ) written out separately | equal to 1e-12 rad | `test_orbit.py` |
| 10 | RAAN rate for SSO | J2 rate at the SSO inclination: 0.985647°/day (≈ 0.9856); at the config's 97.39°: 0.98285°/day (within 0.005) | pass | `test_orbit.py` |
| 11 | RAAN rate, independent route | SGP4's secular node rate (J2, J4, J2²) for the canonical TLE: 0.985598°/day vs 0.98565 required (within 5e-4) | pass | `test_orbit.py` |
| 12 | Eclipse fraction β = 0, 513 km | equals asin(R/(R+h))/π = 0.376402 to 1e-12; numerical 3-D cylinder sampling (400 000 points) gives 0.37640 (within 2e-5); same for β = 20.8°, 31.2°, 60° | pass | `test_orbit.py` |
| 13 | TOOL_MAP §2.3 form | acos(√(h²+2Rh)/((R+h)cos β))/π equals the module result; 0.367 at 20.8°, 0.354 at 31.2° | pass | `test_orbit.py` |
| 14 | Shadow models | conical umbra 0.37492 < cylindrical 0.37640 < umbra+penumbra 0.37788; half the spread = ρ_sun/π within 5 % | pass | `test_orbit.py` |
| 15 | Sun vector | USNO formula worked by hand at J2000.0: L = 280.37472°, ε = 23.439°, vector equal to 1e-12; Dec −23.03°, RA 18.75 h; declination 23.44° at the June 2026 solstice; distance 0.9833 AU at perihelion | pass | `test_orbit.py` |
| 16 | Beta angle, geometric cases | Sun along +X: RAAN 90°, i 90° → 90°; RAAN 0, i 90° → 0°; RAAN 90°, i 97.39° → 82.61° | pass | `test_orbit.py` |
| 17 | Beta angle, hand case with the Sun | J2000.0, RAAN 0, i 90°: β = asin(−cos ε sin L) = asin(0.917484 × 0.983651) = 64.487°; module 64.4865° | pass | `test_orbit.py` |
| 18 | EOSAT-1 β over a year | LTAN-driven sweep from the TLE (SGP4 node rate): \|β\| 20.76–31.18°, all negative; sim `power_budget.py` reports 20.8–31.2° | pass (±0.3°) | `test_orbit.py` |
| 19 | Earth view factor of a plate | nadir value (R/(R+h))² = 0.8567; continuous at θ = 90° ± ρ; orientation average (1−cos ρ)/2 = 0.3107 (THERMAL_MODEL.md: 0.311); direct quadrature of the element-to-sphere integral at θ = 0, 45, 80, 90, 100° agrees within 2e-4 | pass | `test_orbit.py` |
| 20 | Margins, NUMBERS.md, bench, plotting, i18n, external, data, casefile, CLI | MoS = 300/(1.25·100) − 1 = 1.4; 45.1/28.8 = 1.57×; NUMBERS.md header once on append; failing benchmark detected; white background and Montserrat (or DejaVu Sans fallback); French fallback counted; subprocess with input/output files; SHA-256 mismatch refused | pass | `test_support_modules.py` |

### 2a. Checks added in 0.2.0 (2026-12-04)

| # | Quantity | Check | Result | Test |
|---|---|---|---|---|
| 21 | New units | 30 conversions (J/K, W/m/K, g/cm3, 1/K, ppm/K, rpm, T…nT, uN m, 1/s, GPa, kN, N/m, N/mm, kN/mm, N m^2, mm^4, kg/m^2, kg/m, K/min, MiB) against hand factors; round trips; dimension aliases; `"10 K"` accepted and `"10 degC"` refused as a temperature difference; wrong dimensions refused | pass | `test_c2o_core_units_additions.py` |
| 22 | Loader suffix fixes | every numeric key of `sim/configs/eosat1` (5729) read before and after: only the 28 keys listed in README "Suffix fixes" changed; `temp_coeff_per_c` −0.002 1/K; wheel 5500 rpm = 575.96 rad/s; star-tracker 6″ = 2.909e-5 rad; `_mb` unchanged in `get()`, `get_data_volume` = raw × 8 × 2²⁰ bit | pass | `test_c2o_core_eosat1_additions.py` |
| 23 | Orbit period, second route | 86400 / n equals the two-body period at a = (μ/n²)^(1/3) to 1e-12 | pass | as above |
| 24 | Battery and TCS views | 100 Wh, 28.8 V nominal = midpoint of 24.0–33.6 V (eps.yaml comment); 3.47 Ah; heater set points K = °C + 273.15; coating fractions sum to 1 on all 10 surfaces; +X α = 0.73·0.91 + 0.27·0.17 | pass | as above |
| 25 | GMST | J2000.0: 280.46061837° (constant term); Vallado, *Fundamentals of Astrodynamics*, Example 3-5, 1992-08-20 12:14 UT1 → 152.578788° (within 1e-5°); same angle one sidereal day later | pass | `test_c2o_core_geomag.py` |
| 26 | IGRF-14 table | `data/igrf14.yaml` SHA-256 in MANIFEST; all 195 (g, h) main-field and SV values compared with NOAA NCEI `igrf14coeffs.txt` on 2026-12-04 (0 differences); g10 = −29350.0 nT | pass | as above (table SHA); the NOAA comparison was a one-off check |
| 27 | IGRF dipole | B0 = √(g10² + g11² + h11²) = 29.73 µT at 2025.0; pole value twice the equator value; degree-1 synthesis equals the tilted-dipole formula at 20 random points (1e-10) | pass | as above |
| 28 | IGRF synthesis, independent route | B = −∇V: the scalar potential written out separately (Legendre polynomials from numpy, Schmidt factor by hand), differentiated numerically at four points to degree 8, matches B_r, B_θ, B_φ within 1e-5 | pass | as above |
| 29 | IGRF and GMST against tools/adcsbud | same field vector to 1e-12 and same GMST (skipped when adcsbud is absent) | pass | as above |
| 30 | Field magnitude in LEO | 15–55 µT at 507 km over 12 latitude/longitude points | pass | as above |
| 31 | i18n, data, casefile, bench, result | placeholder named `key` and `lang`; old `lang=` keyword calls; tool manifests (tables / files mapping / files list) and the eight finished tools' own manifests verify; `read_case` values identical to `load_case`; reference kept with its `Value`; lists summed; `20.0e9` warned, `2.0e+10` not; kind column only when set; Markdown report in en and fr | pass | `test_c2o_core_support_additions.py` |

## 3. The SSO check at 513 km, stated

orbit.yaml's 513 km is a **mean geodetic altitude** of the propagated TLE, not a height above
the equatorial radius. The mean WGS-84 geocentric radius under a 97.39° ground track is
6367.6 km (`orbit.mean_ground_track_radius`), so a = 6880.6 km. The J2 secular condition
(node rate 360° per mean tropical year, 0.985647°/day, WGS-84 μ and R_eq, EGM96 J2) gives
**i = 97.411°**, 0.021° from the configured 97.39°: inside the 0.05° tolerance. Using
a = R_eq + 513 km instead gives 97.451°, the interim value orbit.yaml records as retired.
The configured 97.39° comes from SGP4's mean elements with J2 and J4; the J2-only formula
here sits 0.02° either side of it depending on which semi-major axis is used.

## 4. Open finding for the author

**Mean altitude of the canonical TLE.** Propagating the orbit.yaml TLE with the open `sgp4`
package (WGS-72 or WGS-84 constants) gives a height above the WGS-84 ellipsoid of
**505.8 km mean (495.8–523.0 km)** over one orbit and over 48 h. orbit.yaml states
"503–530 km, mean 513 km" measured with the simulator's own propagator. The 27 km spread
agrees; the mean differs by 7.2 km. c2o_core cannot read the simulator's Python (GPL boundary),
so the cause is not identified here; candidates are the altitude definition (geodetic vs a
spherical radius) or the Earth-fixed conversion in the simulator. The test
`test_sgp4_altitude_vs_config` pins 505.8 km and requires agreement with the config within
10 km. Values that depend on altitude (eclipse fraction, SSO inclination at "513 km") change
by less than 0.002 and 0.03° respectively over this 7 km.

## 5. Sources

| Source | Supports | Status |
|---|---|---|
| TU Delft OpenCourseWare, AE2104 *Flight and Orbital Mechanics*, lecture slides 10, <https://ocw.tudelft.nl/wp-content/uploads/AE2104-Orbital-Mechanics-Slides_10.pdf> | 800 km period and eclipse benchmarks | V (2026-12-01) |
| US Naval Observatory, *Computing Approximate Solar Coordinates*, <https://aa.usno.navy.mil/faq/sun_approx> (about 1 arcmin within two centuries of 2000) | `sun_vector_eci` formulas | V (2026-12-01) |
| BIPM, *The International System of Units*, 9th ed. (2019); CODATA 2018 | c, k, h exact; σ | C |
| NGA.STND.0036_1.0.0_WGS84 (2014); IERS Conventions (2010), TN36 | μ, a, f, ω | C |
| Lemoine et al. 1998, *The Development of the Joint NASA GSFC and NIMA Geopotential Model EGM96*, NASA/TP-1998-206861 | C̄20, C̄30, C̄40 → J2, J3, J4 | C |
| IAU 2012 Resolution B2 | AU | C |
| IAU 2015 Resolution B3 (Prša et al. 2016, AJ 152:41, arXiv:1605.09788); Kopp & Lean 2011, GRL 38, L01706 | 1361 W/m², nominal solar radius | C |
| Moritz 1980, Geodetic Reference System 1980 | IUGG mean radius R1 | C |
| Howell, *A Catalog of Radiation Heat Transfer Configuration Factors*, thermalradiation.net | plate-to-sphere view factor form (checked here by direct quadrature) | V in TOOL_MAP §6 |
| `docs/plan_2026-11/THERMAL_MODEL.md` | sphere-average view factor 0.311 at 513 km | project document |
| `tools/TOOL_MAP.md` §0, §2.3 | sim `power_budget.py` results (\|β\| 20.8–31.2°, eclipse 0.351–0.372) | project document |
| IAGA Working Group V-MOD, IGRF-14 coefficients, NOAA NCEI <https://www.ngdc.noaa.gov/IAGA/vmod/coeffs/igrf14coeffs.txt> | `data/igrf14.yaml` | V (downloaded and compared 2026-12-04) |
| Vallado, *Fundamentals of Astrodynamics and Applications*, IAU 1982 GMST (eq. 3-45) and Example 3-5 | `orbit.gmst` | C |
